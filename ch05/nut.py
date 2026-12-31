#!/usr/bin/env python3
"""So máy CEK của cek.py với nút thật: kịch bản UPLC viết tay khóa một đầu ra trên mạng cục bộ, đọc đơn vị thực thi do nút tính.
Chạy: python3 nut.py <thư mục chưa tồn tại>  -> ket-qua/nut.txt"""
import json, os, re, sys, time
G = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [G, G + '/../thuvien']
import cbor, cek, uplc
from mang import Mang, Loi
from vi_du import VD
out = []
def ghi(*a): s = ' '.join(map(str, a)); print(s, flush=True); out.append(s)
def duoi(e):
    """Giữ phần nói về lỗi của máy, bỏ ngữ cảnh kịch bản in kèm."""
    s = re.sub(r'\s+', ' ', str(e)); open(m.d + '/loi.txt', 'a').write(str(e) + '\n=====\n')
    i = max(s.find(k) for k in ('Script evaluation error:', 'Script debugging logs:')); return re.split(r' Script base64|\\n?Base64|; note that|Negative numbers', s[i:] if i > 0 else s[max(0, s.find('The plutus evaluation error')):])[0]
def gon(e): s = re.sub(r'\s+', ' ', str(e)).split(' CallStack')[0]; return re.sub(r'([0-9a-f]{8})[0-9a-f]{20,}', r'\1…', re.sub(r'Script debugging logs:.*?(?=Script|$)', '', s))
BO = lambda h, kq='(con unit ())': f'(lam ctx [(lam r {kq}) {h}])'                     # chạy h, bỏ kết quả, trả unit
TONG = '[(lam f [f f (con integer {n})]) (lam s (lam n (case [(builtin equalsInteger) n (con integer 0)] [(builtin addInteger) n [s s [(builtin subtractInteger) n (con integer 1)]]] (con integer 0))))]'
KB = [('ví dụ xuyên suốt', BO(VD), '1.1.0'), ('tổng 1..100', BO(TONG.format(n=100)), '1.1.0'), ('tổng 1..17000', BO(TONG.format(n=17000)), '1.1.0'),
      ('ifThenElse và delay', BO('(force [(force (builtin ifThenElse)) [(builtin equalsInteger) (con integer 0) (con integer 0)] (delay (con integer 7)) (delay [(builtin divideInteger) (con integer 1) (con integer 0)])])'), '1.1.0'),
      ('blake2b_256 trên 100 byte', BO(f'[(builtin blake2b_256) (con bytestring #{"ab" * 100})]'), '1.1.0'),
      ('đọc ngữ cảnh: serialiseData', '(lam ctx [(lam r (con unit ())) [(builtin serialiseData) ctx]])', '1.1.0'),
      ('trả 25, không phải unit', f'(lam ctx {VD})', '1.1.0'), ('error', '(lam ctx (error))', '1.1.0'), ('chia cho 0', BO('[(builtin divideInteger) (con integer 1) (con integer 0)]'), '1.1.0'),
      ('vòng lặp vô hạn', BO('[(lam x [x x]) (lam x [x x])]'), '1.1.0'), ('tổng 1..17500', BO(TONG.format(n=17500)), '1.1.0'),
      ('phiên bản 1.0.0', BO(VD), '1.0.0'), ('phiên bản 1.2.0', BO(VD), '1.2.0'), ('biến tự do', '(lam ctx khong_co)', '1.1.0'),
      ('hàm chưa có ở giao thức 11 (policies)', '(lam ctx [(lam r (con unit ())) (builtin policies)])', '1.1.0')]
if __name__ == '__main__':
  with Mang(sys.argv[1]) as m:
    d, an = m.d, m.vi[1]
    pp = m.cli('query', 'protocol-parameters', js=True); v3 = pp['costModels']['PlutusV3']; mc = cek.MH['tham_so']['PlutusV3']
    ghi('giao thức', pp['protocolVersion']['major'], '| tham số V3 của mạng cục bộ:', len(v3), '| khác mạng chính ở', [i for i, (a, b) in enumerate(zip(v3, mc)) if a != b], '| hạn mức giao dịch', pp['maxTxExecutionUnits'], '| giá', pp['executionUnitPrices'])
    han = (pp['maxTxExecutionUnits']['steps'], pp['maxTxExecutionUnits']['memory']); cho = []
    # chia ví: một đầu ra thế chấp, mỗi kịch bản một đầu ra
    dc, them = [], []
    for i, (ten, vb, pb) in enumerate(KB):
        b = uplc.ma(tuple(map(int, pb.split('.'))), uplc.doc_hang(vb)); f = f'{d}/kb{i}.plutus'
        json.dump({'type': 'PlutusScriptV3', 'description': '', 'cborHex': cbor.ma(cbor.ma(b)).hex()}, open(f, 'w'))
        try: a = m.cli('address', 'build', '--payment-script-file', f)
        except Loi as e: dc.append((f, 'cardano-cli từ chối khi đọc: ' + gon(e).split('Error: ')[-1], len(b), None)); continue
        them += ['--tx-out', f'{a}+5000000']; dc.append((f, a, len(b), len(them) // 2))
    them += ['--tx-out', f'{dc[0][1]}+5000000']; SO = len(them) // 2 + 1                  # thêm một đầu ra cho phép thử thiếu ngân sách
    t = d + '/chia'; m.tx('build', '--tx-in', m.tien(1), '--tx-out', f'{an}+5000000', *them, '--change-address', an, '--out-file', t); tep, i0 = m.ky(t, 1); m.gui(tep, i0)
    for i, (ten, vb, pb) in enumerate(KB):
        f, a, n, vt = dc[i]; t = f'{d}/tieu{i}'; may = cek.May(han=han)
        try:
            if vt is None: raise Loi(a)
            m.tx('build', '--tx-in', f'{i0}#{vt}', '--tx-in-script-file', f, '--tx-in-redeemer-value', '0', '--tx-in-collateral', f'{i0}#0', '--change-address', an, '--out-file', t)
            tep, ma = m.ky(t, 1); g = cbor.giai(bytes.fromhex(json.load(open(tep))['cborHex']))[0]; r = g[1][5]; r = list(r.values())[0] if isinstance(r, dict) else r[0]; mem, cpu = r[-1]
            phi = g[0][2]; m.tx('submit', '--tx-file', tep); cho.append(ma); kq = f'nút: cpu {cpu}, mem {mem}; phí {phi}; nút nhận'
        except Loi as e: kq = 'nút: ' + gon(duoi(e))[:420]
        if 'ngữ cảnh' in ten or pb == '1.2.0' or 'policies' in vb or 'khong_co' in vb: tay = 'không chạy bằng cek.py'
        else:
            try: r = may.chay(('app', uplc.doc_hang(vb), ('con', 'data', ('I', 0)))); tay = f'cek.py: cpu {may.cpu}, mem {may.mem}, trả {uplc.in_hang(cek.giai_nen(r))}'
            except cek.LoiChay as e: tay = f'cek.py: {type(e).__name__}: {e}'
        ghi(f'\n{ten} ({pb}, flat {n} byte)\n  {tay}\n  {kq}')
    ghi('\nhạn mức khai trong redeemer, ví dụ xuyên suốt (build-raw):')
    v = m.tien(1); A = m.utxo(v)[v]['value']['lovelace']; json.dump(pp, open(d + '/pp.json', 'w')); v2 = f'{i0}#{SO - 1}'
    for cpu, mem in ((480261, 1903), (480260, 1904), (480261, 1904)):
        t = f'{d}/raw{cpu}{mem}'
        m.tx('build-raw', '--tx-in', v2, '--tx-in-script-file', dc[0][0], '--tx-in-redeemer-value', '0', '--tx-in-execution-units', f'({cpu},{mem})', '--tx-in-collateral', f'{i0}#0', '--tx-out', f'{an}+4000000', '--fee', 1000000, '--protocol-params-file', d + '/pp.json', '--out-file', t)
        tep, ma = m.ky(t, 1)
        try: m.tx('submit', '--tx-file', tep); cho.append(ma); ghi(f'  cpu {cpu}, mem {mem}: nút nhận')
        except Loi as e: ghi(f'  cpu {cpu}, mem {mem}:', gon(duoi(e))[:700])
    for _ in range(100):
        if all(m.utxo(x + '#0') for x in cho): break
        time.sleep(.5)
    ghi('\ngiao dịch đã vào khối:', sum(bool(m.utxo(x + '#0')) for x in cho), 'trên', len(cho))
  open(G + '/ket-qua/nut.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
