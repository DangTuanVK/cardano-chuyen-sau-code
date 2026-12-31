#!/usr/bin/env python3
"""Số lượt truyền để lan một khối: thời điểm header và thân tới máy khách khi mỗi chiều có trễ d. Mọi máy khách nối vào cùng một nút qua bộ chuyển tiếp.
Chạy: python3 tre_khoi.py <thư mục chưa tồn tại> [giây]  -> ket-qua/tre_khoi.txt"""
import threading
from statistics import median
from giao_thuc import *
sys.path += [G + '/../ch08', G + '/../ch10']
from duong_truyen import Lien
from nut import Nut
ghi = Ghi('tre_khoi'); GIAY = int(sys.argv[2]) if len(sys.argv) > 2 else 25; D = (0, .025, .05, .1)
def khach(cong, don, het, kq):
    """don: số RequestNext gửi trước. Ghi (băm -> [giờ nhận header, giờ nhận thân])."""
    k = Noi.toi(cong); k.bat_tay(); k.gui(CHUOI, [4, [GOC]]); dinh = k.nhan(CHUOI)[-1][0]; k.gui(CHUOI, [4, [dinh]]); k.nhan(CHUOI)
    for _ in range(don): k.gui(CHUOI, [0])
    cho = []
    while time.time() < het:
        k.doc_khung()
        while (r := k.co(CHUOI)):
            r = r[0]
            if r[0] == 2: d = diem_cua(r[1])[0]; kq[d[1]] = [time.time()]; cho.append(d[1]); k.gui(KHOI, [0, d, d])
            if r[0] in (2, 3): k.gui(CHUOI, [0])
        while (r := k.co(KHOI)):
            if r[0][0] == 4: kq[cho.pop(0)].append(time.time())
if __name__ == '__main__':
    with Nut(sys.argv[1], k=200, epoch=4000, cong=4130, slot=.5) as m:
        m.chay(); m.cho(lambda t: t.get('block', 0) >= 3); het = time.time() + GIAY; kq, ds = {}, []
        for d in D:
            for don in (1, 2): kq[d, don] = {}; ds.append(threading.Thread(target=khach, args=(Lien(m.cong, d).cong, don, het, kq[d, don]))); ds[-1].start()
        for x in ds: x.join()
        rn = {x[2]['blockHash'] if 'blockHash' in x[2] else x[2].get('block'): x[0] + m.t0 for x in m.su_kien('Forge.Loop.ForgedBlock')}
        open(m.d + '/mau', 'w').write(str(list(rn.items())[:2]))
    ghi(f'khối mỗi slot 0,5 giây, f = 0,5; gốc thời gian: lúc nút ghi ForgedBlock; trung vị, ms'); ghi('  d   yêu cầu chờ sẵn   khối   header    thân   thân trừ header')
    for (d, don), x in kq.items():
        y = [(1000 * (v[0] - rn[h.hex()]), 1000 * (v[1] - rn[h.hex()])) for h, v in x.items() if h.hex() in rn and len(v) == 2]
        ghi(f'{1000*d:>4.0f} {don:>10} {len(y):>12} {median(a for a, _ in y):>8.1f} {median(b for _, b in y):>8.1f} {median(b-a for a, b in y):>10.1f}')
    ghi.luu()
