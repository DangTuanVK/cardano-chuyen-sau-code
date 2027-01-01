#!/usr/bin/env python3
"""Chi hai lần trên mạng bị cắt: ba pool, k = 40, f = 0,2. Cắt nút 3 khỏi nút 1 và 2; gửi giao dịch A trả người bán tới nút 3 và giao dịch B
tiêu cùng đầu vào tới nút 1; giao dịch C không xung đột với ai, chỉ gửi tới nút 3. Nối lại khi A đủ số xác nhận; gửi lại A và C.
Chạy: python3 chi_hai_lan.py <thư mục chưa tồn tại> ["3 6"]  -> ket-qua/chi_hai_lan.txt; mỗi số xác nhận một mạng, chạy cùng lúc"""
import json, os, subprocess, sys, time
G = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [G, G + '/../thuvien']
os.environ.update(NUT='3', HESO='0.2', K='40')
from mang import Mang, Loi
from cay import Cay
from duong_truyen import DuongTruyen
out = []
def ghi(*a): s = ' '.join(map(str, a)); print(s, flush=True); out.append(s)
ADA = 10 ** 6
if len(sys.argv) < 4:                                                # tiến trình chính: mở mỗi trường hợp một tiến trình
    ds = (sys.argv[2] if len(sys.argv) > 2 else '3 6').split()
    ps = [subprocess.Popen([sys.executable, __file__, f'{sys.argv[1]}-{x}', x, 'con'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True) for x in ds]
    ghi('k = 40, f = 0,2, slot 0,1 giây; nút 1 và 2 giữ 2/3 cổ phần, nút 3 giữ 1/3; A và B tiêu cùng một đầu vào')
    for p in ps: ghi(p.communicate()[0].rstrip())
    open(G + '/ket-qua/chi_hai_lan.txt', 'w').write('\n'.join(out) + '\n'); sys.exit()

xn = int(sys.argv[2]); dt = DuongTruyen.truoc(sys.argv[1])
def loi(e): e = str(e); return next((x for x in ('BadInputsUTxO', 'All inputs are spent') if x in e), e[-200:])
with Mang(sys.argv[1], epoch=2000) as m:
    def cli(i, *a, js=True):
        """cardano-cli nối vào nút i."""
        r = subprocess.run(['cardano-cli', 'conway', *map(str, a)], capture_output=True, text=True, env={**os.environ, 'CARDANO_NODE_SOCKET_PATH': f'{m.d}/socket/node{i}/sock', 'CARDANO_NODE_NETWORK_ID': '42'})
        if r.returncode: raise Loi(r.stderr)
        return json.loads(r.stdout) if js else r.stdout.strip()
    def co(i, tx): return 'có' if cli(i, 'query', 'utxo', '--tx-in', tx + '#0', '--output-json') else 'không'
    def dinh(i): return cli(i, 'query', 'tip')['block']
    def cho_vao(i, tx):
        t = time.time()
        while co(i, tx) == 'không':
            if time.time() - t > 60: raise Loi('giao dịch không vào khối')     # khối chứa giao dịch đã thua khối khác cùng độ cao
            time.sleep(.1)
        return dinh(i)
    def dung(ten, vao, *ra):
        r = [x for a, v in ra for x in ('--tx-out', f'{a}+{v}')]; m.tx('build-raw', '--tx-in', vao, *r, '--fee', 200000, '--out-file', f'{m.d}/{ten}')
        return m.ky(f'{m.d}/{ten}', 1)
    def gui(i, tep):
        try: cli(i, 'transaction', 'submit', '--tx-file', tep, js=False); return 'nhận'
        except Loi as e: return 'từ chối, ' + loi(e)
    def cho_mem(i, tx): return 'có' if cli(i, 'query', 'tx-mempool', 'tx-exists', tx)['exists'] else 'không'
    goc = m.tien(1); v = m.utxo(goc)[goc]['value']['lovelace']; An, Ban = m.vi[1], m.vi[2]
    f, chia = dung('chia', goc, (An, 100 * ADA), (An, 100 * ADA), (An, v - 200 * ADA - 200000)); m.gui(f, chia)
    c = Cay(m.d, 3); cho_vao(3, chia)
    A = dung('A', chia + '#0', (Ban, 99_800_000)); B = dung('B', chia + '#0', (An, 99_800_000)); C = dung('C', chia + '#1', (Ban, 99_800_000))
    dt.cat(2); t0 = time.time(); time.sleep(.5); r = [gui(3, A[0]), gui(1, B[0]), gui(3, C[0])]
    ba = cho_vao(3, A[1]); cho_vao(1, B[1]); cho_vao(3, C[1])
    ghi(f'\nNgười bán ở nút 3 chờ {xn} xác nhận'); ghi(f'  mạng đã cắt; gửi A tới nút 3: {r[0]}; B tới nút 1: {r[1]}; C tới nút 3: {r[2]}; gửi thêm B tới nút 3 sau khi A vào khối: {gui(3, B[0])}')
    while True:
        c.doc(); a, _, b = c.dinh_cuoi(); x, y, g = c.tach(a, b)
        if dinh(3) - ba >= xn and x > y: break
        if time.time() - t0 > 90: raise Loi('nhánh của nút 1 và 2 không dài hơn')
        time.sleep(.05)
    ghi(f'  sau {time.time()-t0:.1f} giây: tách sau khối {g}, nhánh nút 1 và 2 dài {x}, nhánh nút 3 dài {y}; có ít nhất {xn} khối nối sau khối chứa A')
    ghi(f'  trước khi nối lại, trong UTXO của nút 3: A {co(3, A[1])}, B {co(3, B[1])}, C {co(3, C[1])}; của nút 1: A {co(1, A[1])}, B {co(1, B[1])}, C {co(1, C[1])}')
    c.doc(); cu = c.dinh_cuoi(); dt.noi(); t1 = time.time(); bo = [0] * 3
    while time.time() - t1 < 10 and not any(bo):
        c.doc(); d = c.dinh_cuoi(); bo = [c.tach(cu[i], d[i])[0] for i in range(3)]; time.sleep(.01)
    ghi(f'  nối lại; sau {time.time()-t1:.2f} giây số khối nút 1, 2, 3 đã bỏ: {bo}; lý do ở nút 3: {[z[2] for z in c.dinh[2] if z[1] == "SwitchedToAFork"][-1:]}')
    ghi(f'  vùng chờ của nút 3 ngay sau đó: A {cho_mem(3, A[1])}, C {cho_mem(3, C[1])}; UTXO của nút 3: A {co(3, A[1])}, B {co(3, B[1])}, C {co(3, C[1])}')
    ghi(f'  gửi lại A tới nút 3: {gui(3, A[0])}; gửi lại C tới nút 1: {gui(1, C[0])}'); t2 = time.time()
    while co(1, C[1]) == 'không' and time.time() - t2 < 10: time.sleep(.1)
    ghi(f'  sau thêm {time.time()-t2:.1f} giây, UTXO của nút 1: A {co(1, A[1])}, B {co(1, B[1])}, C {co(1, C[1])}')
