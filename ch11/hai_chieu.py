#!/usr/bin/env python3
"""Vòng đời của kết nối nhìn từ hai đầu: dùng lại một kết nối theo cả hai chiều, hạn chờ khi không còn giao thức nào chạy, và PeerSharing.
Nút tạo khối được khai sáu máy chủ Python làm nút gốc cục bộ, cho phép quảng bá địa chỉ, bật PeerSharing.
Chạy: python3 hai_chieu.py <thư mục chưa tồn tại>  -> ket-qua/hai_chieu.txt"""
import json, threading
from giao_thuc import *
sys.path += [G + '/../ch10']
from nut import Nut
ghi = Ghi('hai_chieu')
class May:
    """Máy chủ trả lời bắt tay (cờ chỉ khởi xướng = False) và KeepAlive; các giao thức khác chỉ nhận và bỏ qua."""
    def __init__(s): s.sv = socket.create_server(('127.0.0.1', 0)); s.cong = s.sv.getsockname()[1]; s.k = None; s.nghe_ = threading.Event(); threading.Thread(target=s.nghe, daemon=True).start()
    def nghe(s):
        while True:
            o, a = s.sv.accept(); k = Noi(o, 1); s.tu = a[1]; p = k.nhan(BAT_TAY)[1]; k.gui(BAT_TAY, [1, 15, [42, False, 1, False]]); s.k = k
            threading.Thread(target=s.phuc_vu, args=(k,), daemon=True).start()
    def phuc_vu(s, k):
        try:
            while True:
                if s.nghe_.is_set(): time.sleep(.01); continue                                     # nhường ổ cắm cho luồng chính
                k.o.settimeout(.2)
                try: k.doc_khung()
                except socket.timeout: continue
                while (r := k.co(SONG)): k.gui(SONG, [1, r[0][1]])
        except (Dong, OSError): pass
def dem_dong(k, h=20):
    """Đọc tới khi nút đóng kết nối -> giây."""
    t = time.monotonic(); k.o.settimeout(h)
    try:
        while True: k.doc_khung()
    except Dong: return time.monotonic() - t
def xin(k, n, ben=None, chieu=None): k.gui(CHIA, [0, n], ben); r = k.nhan(CHIA, chieu); return [x[2] for x in r[1]]
if __name__ == '__main__':
    ms = [May() for _ in range(6)]
    with Nut(sys.argv[1], k=200, epoch=4000, cong=4190, them=None) as m:
        def ch(c):
            C = c['Configuration']; C['Network']['PeerSharing'] = True
            C['HermodTracing']['TraceOptions'].update({'Net.ConnectionManager': {'severity': 'Debug'}, 'Net.ConnectionManager.Remote': {'severity': 'Debug'}, 'Net.InboundGovernor.Remote': {'severity': 'Debug'}})
        m.sua('configuration.yaml', ch)
        m.sua('node-data/node1/topology.json', lambda t: t['localRoots'][0].update(accessPoints=[{'address': '127.0.0.1', 'port': x.cong} for x in ms], hotValency=2, warmValency=6, advertise=True))
        m.chay(); m.cho(lambda t: t.get('block', 0) >= 10)
        ghi('[1] Kết nối do nút mở tới máy 0; máy 0 khởi xướng ChainSync trên cùng ổ cắm (bit chiều 0)')
        x = ms[0]; k = x.k; x.nghe_.set(); time.sleep(.3); k.o.settimeout(10)
        k.gui(CHUOI, [4, [GOC]], 0); r = k.nhan(CHUOI, 1); ghi('   FindIntersect ->', ten(CHUOI, r), 'đỉnh: khối', r[-1][1])
        so = []
        for i in range(4):
            k.gui(CHUOI, [0], 0); r = k.nhan(CHUOI, 1); so.append(ten(CHUOI, r) + (f' {diem_cua(r[1])[1]}' if r[0] == 2 else ''))
        ghi('   RequestNext x 4 ->', ', '.join(so)); ghi('   cổng nguồn của nút trên kết nối này:', 'cổng máy chủ của nút' if x.tu == m.cong else 'cổng tạm')
        k.gui(CHUOI, [7], 0); x.nghe_.clear()
        ghi('[2] PeerSharing trên một kết nối mới, bật cờ chia sẻ')
        c = Noi.toi(m.cong); c.bat_tay({15: [42, True, 1, False]}); thu = {y.cong: i for i, y in enumerate(ms)}
        for n in (10, 3, 10, 1): ghi(f'   ShareRequest {n:>2} ->', 'máy', *[thu.get(a, a) for a in xin(c, n)])
        c.dong(); c = Noi.toi(m.cong); c.bat_tay({15: [42, True, 1, False]}); ghi('   kết nối khác, 10 ->', 'máy', *[thu.get(a, a) for a in xin(c, 10)])
        ghi('[3] Kết thúc có trật tự: gửi Done cho mọi giao thức đã chạy, sau đó im lặng'); c.dong(); qs = []
        for t, ds in (('một chiều (chỉ khởi xướng)', True), ('hai chiều', False)):
            q = Noi.toi(m.cong); q.bat_tay({15: [42, ds, 0, False]}); q.gui(SONG, [0, 7]); q.nhan(SONG); q.gui(CHUOI, [4, [GOC]]); q.nhan(CHUOI); q.gui(CHUOI, [7]); q.gui(SONG, [2]); r = []
            h = threading.Thread(target=lambda q=q, r=r: r.append(dem_dong(q))); h.start(); qs.append((t, q.o.getsockname()[1], h, r))
        for t, cg, h, r in qs: h.join(); ghi(f'   {t:<28} nút đóng sau {r[0]:.2f} s')
        time.sleep(.5)
        ghi('[4] Trạng thái của ba kết nối ở bộ quản lý kết nối (giây kể từ lúc bắt đầu mạng)'); so = {}; tt = {}
        for a, n, y in m.su_kien('Net.ConnectionManager'):
            if n.endswith('Remote.MutableConnStateId'): so.setdefault(int(y['remoteAddress']['port']), y['connStateId'])
            if n.endswith('.Transition') and 'address' in y: tt.setdefault(y['address'], []).append((a, y['from'], y['to']))
        g = lambda s: s['kind'] + ''.join(f' {v}' for z, v in s.items() if z != 'kind')
        tim = lambda s: [i for i, x in tt.items() if any(g(d) == s for *_, d in x)][-1]                 # nhật ký không ghi số hiệu của kết nối vào: tìm theo trạng thái
        for t, i in [('máy 0 (nút mở)', so[ms[0].cong])] + [(q[0], tim('InboundSt ' + s)) for q, s in zip(qs, ('Unidirectional', 'Duplex'))]:
            ghi(f'   {t}: {g(tt[i][0][1])}', *[f'-> {g(d)} ({a:.2f})' for a, _, d in tt[i]])
    ghi.luu()
