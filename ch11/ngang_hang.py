#!/usr/bin/env python3
"""Nhìn từ phía máy chủ: sáu máy chủ Python đóng vai nút thượng nguồn của một cardano-node (localRoots, hotValency 2, warmValency 4).
Ghi lúc nào nút mở kết nối, khởi chạy giao thức nào, chọn điểm giao nào, công bố giao dịch ra sao và thay một nút hot bị mất thế nào.
Chạy: python3 ngang_hang.py <thư mục chưa tồn tại>  -> ket-qua/ngang_hang.txt
      python3 ngang_hang.py <thư mục chưa tồn tại> xacdinh  -> ket-qua/ngang_hang_loi.txt: máy chủ mã hóa danh sách trong RequestTxs bằng mảng độ dài xác định, trái với CDDL"""
import json, threading
from giao_thuc import *
sys.path += [G + '/../ch10']
from nut import Nut
LOI = 'xacdinh' in sys.argv; ghi = Ghi('ngang_hang_loi' if LOI else 'ngang_hang'); SO, HOT, WARM = 6, 2, 4
class May:
    """Máy chủ giả: chấp nhận mọi điểm giao đầu tiên nút đưa ra, coi đó là đỉnh chuỗi của mình, sau đó không có khối mới."""
    def __init__(s, i):
        s.i, s.sk, s.k, s.sk2, s.nhan_moi = i, [], None, [0], True; s.sv = socket.create_server(('127.0.0.1', 0)); s.cong = s.sv.getsockname()[1]; threading.Thread(target=s.nghe, daemon=True).start()
    def nghe(s):
        while s.nhan_moi:
            o, _ = s.sv.accept()
            if not s.nhan_moi: return o.close()
            s.k = Noi(o, 1); s.sk2.append(len(s.sk)); s.ghi('kết nối'); threading.Thread(target=s.phuc_vu, args=(s.k,), daemon=True).start()
    def hot(s):
        y = [t for _, t, _ in s.sk[s.sk2[-1]:]]; return 'FindIntersect' in y and y[-1] != 'đóng'
    def ghi(s, t, x=None): s.sk.append((time.time(), t, x))
    def phuc_vu(s, k):
        dinh = None; fifo = 0
        try:
            p = k.nhan(BAT_TAY)[1]; v = max(x for x in p if x <= 15); k.gui(BAT_TAY, [1, v, [42, True, 0, False]]); s.ghi('bắt tay', {a: b for a, b in p.items()})
            while True:
                so, *_ = k.doc_khung()
                while (r := k.co(so)):
                    m = r[0]; s.ghi(ten(so, m), m)
                    if so == SONG and m[0] == 0: k.gui(SONG, [1, m[1]])
                    if so == CHUOI and m[0] == 4: d = m[1][0]; dinh = [d, 0]; moi = True; k.gui(CHUOI, [5, d, dinh])
                    if so == CHUOI and m[0] == 0:
                        if moi: moi = False; k.gui(CHUOI, [3, dinh[0], dinh])
                        else: k.gui(CHUOI, [1])
                    if so == GD and m[0] == 6: k.gui(GD, [0, True, 0, 3])
                    if so == GD and m[0] == 1: k.gui(GD, [2, [m[1][0][0]]] if LOI else b'\x82\x02\x9f' + cbor.ma(m[1][0][0]) + b'\xff')      # bộ giải mã của nút đòi danh sách độ dài không xác định
                    if so == GD and m[0] == 3: k.gui(GD, [0, True, 1, 3])
        except (Dong, OSError) as e: s.ghi('đóng')
if __name__ == '__main__':
    ms = [May(i) for i in range(SO)]
    with Nut(sys.argv[1], k=200, epoch=4000, cong=4150) as m:
        m.sua('configuration.yaml', lambda c: c['Configuration']['HermodTracing']['TraceOptions'].update({'Net.PeerSelection': {'severity': 'Debug'}}))
        m.sua('node-data/node1/topology.json', lambda t: t['localRoots'][0].update(accessPoints=[{'address': '127.0.0.1', 'port': x.cong} for x in ms], hotValency=HOT, warmValency=WARM))
        m.sua('byron-genesis.json', lambda g: g['protocolConsts'].update(k=200))                 # bộ kết hợp kỷ nguyên lấy k từ genesis Byron
        h = m.cli('byron', 'genesis', 'print-genesis-hash', '--genesis-json', m.d + '/byron-genesis.json'); m.sua('configuration.yaml', lambda c: c['Configuration']['Protocol'].update(ByronGenesisHash=h))
        m.chay(); t0 = m.t0; m.cho(lambda t: t.get('block', 0) >= 120)
        hot = lambda: [x for x in ms if x.hot()]
        ghi('A. trạng thái sau 120 khối (giây kể từ lúc hệ thống bắt đầu)')
        for x in ms:
            dau = {}
            for t, n, _ in x.sk: dau.setdefault(n, t - t0)
            ghi(f'máy {x.i}: ' + (', '.join(f'{n} {t:.2f}' for n, t in dau.items()) or 'không có kết nối'))
        b = next(d for x in ms for _, n, d in x.sk if n == 'bắt tay'); ghi('ProposeVersions của nút:', b)
        # B: một giao dịch
        K = m.d + '/utxo-keys/utxo1/utxo'; vi = m.cli('address', 'build', '--payment-verification-key-file', K + '.vkey'); T = ('conway', 'transaction')
        u = m.cli('query', 'utxo', '--address', vi, '--output-json', js=True); v, tien = max(((a, b['value']['lovelace']) for a, b in u.items()), key=lambda x: x[1])
        m.cli(*T, 'build-raw', '--tx-in', v, '--tx-out', f'{vi}+{tien - 10**6}', '--fee', 10**6, '--out-file', m.d + '/t'); m.cli(*T, 'sign', '--tx-body-file', m.d + '/t', '--signing-key-file', K + '.skey', '--out-file', m.d + '/tk')
        cho = hot(); t = time.time(); m.cli(*T, 'submit', '--tx-file', m.d + '/tk'); g = time.time(); time.sleep(1)
        ghi(f'B. gửi một giao dịch vào nút bằng cardano-cli (lệnh mất {1000 * (g - t):.0f} ms)')
        for x in ms:
            y = [(a, n, d) for a, n, d in x.sk if a >= t and n in ('ReplyTxIds', 'ReplyTxs')]
            ghi(f'máy {x.i}:', '; '.join(f'{n} ' + (f'mã {d[1][0][0][1].hex()[:12]}..., cỡ {d[1][0][1]}' if n == 'ReplyTxIds' else f'thân {len(d[1][0][1].gt)} byte') + f', {1000 * (a - y[0][0]):.1f} ms' for a, n, d in y) or 'không nhận gì')
        if LOI:                                                                                 # mọi máy đều mắc cùng một lỗi mã hóa
            time.sleep(14)
            for x in ms:
                y = [(a, n) for a, n, _ in x.sk if a >= t and n in ('kết nối', 'FindIntersect', 'ReplyTxIds', 'đóng')]; ghi(f'   máy {x.i}:', '; '.join(f'{n} +{1000 * (a - t):.0f} ms' for a, n in y))
            ld = [re.search(r'DeserialiseFailure \d+ \\"[^\\]*', l) for l in open(m.nk, errors='replace')]
            ghi('   lý do trong nhật ký:', *dict.fromkeys(x[0].replace(chr(92), '') + '"' for x in ld if x)); ghi.luu(); sys.exit()
        # C: mất một nút hot
        n0 = m.dinh()['block']; mat = cho[0]; mat.nhan_moi = False; t = time.time(); mat.k.o.shutdown(socket.SHUT_RDWR); h = time.time() + 15
        while time.time() < h and not any(x not in cho for x in hot()): time.sleep(.02)
        time.sleep(.3); moi = next(x for x in hot() if x not in cho); a, _, d = next(y for y in moi.sk if y[1] == 'FindIntersect'); n1 = d[1]
        ghi(f'C. ngắt máy {mat.i} khi đỉnh chuỗi là khối {n0}: máy {moi.i} nhận FindIntersect sau {1000 * (a - t):.0f} ms, {len(n1)} điểm')
        so = {}                                                                                 # slot -> số khối, đọc lại chuỗi của nút
        k = Noi.toi(m.cong); k.bat_tay(); k.gui(CHUOI, [4, [GOC]]); k.nhan(CHUOI)
        while True:
            k.gui(CHUOI, [0]); r = k.nhan(CHUOI)
            if r == [1]: break
            if r[0] == 2: p, s, *_ = diem_cua(r[1]); so[p[1]] = s
        k.dong(); y = [so.get(p[1]) if p else 'gốc' for p in n1]; ghi('   số khối của các điểm:', *y); ghi('   khoảng lùi so với điểm đầu:', *[y[0] - a for a in y if isinstance(a, int)])
        time.sleep(max(0, 4 - (time.time() - t)))
        for x in ms:
            y = [(a, n) for a, n, _ in x.sk if a >= t and n not in ('KeepAlive', 'RequestNext')]
            if y: ghi(f'   máy {x.i}:', '; '.join(f'{n} +{1000 * (a - t):.0f} ms' for a, n in y))
        ghi('D. nhật ký bộ điều khiển (Net.PeerSelection), 3 giây sau khi ngắt'); dem = {}
        for a, n, d in m.su_kien('Net.PeerSelection'):
            n = n.split('.')[-1]; dem[n] = dem.get(n, 0) + 1
            if t - t0 - .05 <= a <= t - t0 + 3 and 'Counters' not in n and 'Churn' not in n: ghi(f'   {1000 * (a + t0 - t):8.1f} ms  {n}')
        open(m.d + '/dem', 'w').write(json.dumps(dem, indent=0))
    ghi.luu()
