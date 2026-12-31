#!/usr/bin/env python3
"""Ba pool thật, f = 0,5, slot 0,1 giây; mọi gói giữa hai nút bị giữ thêm d giây. Đếm khối bị loại và tốc độ tăng trưởng.
Chạy: python3 tre.py <thư mục gốc> ["0 0.03 0.05 0.1"] -> ket-qua/tre.txt; mỗi độ trễ một mạng, chạy cùng lúc."""
import os, sys, time
from multiprocessing import Pool
G = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [G, G + '/../thuvien']
os.environ.update(NUT='3', HESO='0.5', K='100')
from mang import Mang
from cay import Cay
from duong_truyen import DuongTruyen
def do(x):
    goc, d, giay = x; time.sleep(d * 20)
    dt = DuongTruyen.truoc(f'{goc}-{int(d*1000)}')                      # nút không có đường vòng qua cổng thật của nhau
    with Mang(f'{goc}-{int(d*1000)}', epoch=2000) as m:
        c = Cay(m.d, 3)                                                  # chưa có trễ, chờ ba nút chung chuỗi
        for _ in range(40):
            time.sleep(.5); c.doc(); a, *b = c.dinh_cuoi()
            if _ > 12 and max(max(c.tach(a, x)[:2]) for x in b) <= 1: break
        for l in dt.lien.values(): l.tre = d
        time.sleep(3); c.doc(); s0 = max(map(max, c.kiem)); time.sleep(giay); c.doc()
    a, *b = c.dinh_cuoi(); xa = max(max(c.tach(a, x)[:2]) for x in b)   # kiểm rằng ba nút vẫn chung một chuỗi
    s1 = min(map(max, c.kiem)) - 30; ds = [h for h, k in c.khoi.items() if s0 < k[1] <= s1]
    C = set(c.chuoi(max(c.dinh_cuoi(), key=lambda h: c.khoi.get(h, (0,))[0]))); tren = [h for h in ds if h in C]
    return d, s1 - s0, len(ds), len(tren), len({c.khoi[h][1] for h in ds}), xa
if __name__ == '__main__':
    DS = [float(x) for x in (sys.argv[2] if len(sys.argv) > 2 else '0 0.03 0.05 0.1').split()]
    out = ['d (giây)  slot  slot hoạt động  khối tạo  trên chuỗi  bị loại  khối/slot hoạt động  đỉnh lệch lúc cuối']
    with Pool(len(DS)) as P:
        for d, n, t, c, h, xa in P.map(do, [(sys.argv[1], d, 50) for d in DS], 1): out.append(f'{d:<9} {n:<5} {h:<15} {t:<9} {c:<11} {100*(1-c/t):4.1f}%    {c/h:.3f}                {xa}')
    print('\n'.join(out)); open(G + '/ket-qua/tre.txt', 'w').write('\n'.join(out) + '\n')
