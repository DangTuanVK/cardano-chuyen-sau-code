#!/usr/bin/env python3
"""Danh sách truy cập ngẫu nhiên nhị phân lệch (SkewBinary.hs) dùng làm môi trường của máy CEK: đếm số nút phải đi qua khi tra biến.
Chạy: python3 moi_truong.py  -> ket-qua/moi_truong.txt (cần ch03/du-lieu và du-lieu/tham_chieu.json do mang_chinh.py tải)"""
import contextlib, io, os, sys
from collections import Counter
G = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [G, G + '/../thuvien']
import uplc
out = []
def ghi(*a): s = ' '.join(map(str, a)); print(s); out.append(s)
# danh sách: None hoặc (w, cây, phần sau); cây: (x,) hoặc (x, trái, phải)
def them(x, ds):
    if ds and ds[2] and ds[0] == ds[2][0]: return (2 * ds[0] + 1, (x, ds[1], ds[2][1]), ds[2][2])
    return (1, (x,), ds)
def tra(ds, i):
    """Phần tử thứ i (từ 1) và số nút đã đi qua: số cây xét ở danh sách ngoài cộng số lần đi xuống trong cây."""
    i -= 1; b = 1
    while i >= ds[0]: i -= ds[0]; ds = ds[2]; b += 1
    w, t = ds[0], ds[1]
    while i:
        w >>= 1; b += 1
        if i <= w: i, t = i - 1, t[1]
        else: i, t = i - 1 - w, t[2]
    return t[0], b
def cay(ds): return [] if ds is None else [ds[0]] + cay(ds[2])
def dung(n):
    ds = None
    for k in range(1, n + 1): ds = them(k, ds)
    return ds
if __name__ == '__main__':
    ghi('n: kích thước các cây'); [ghi(f'  {n}: {cay(dung(n))}') for n in (*range(1, 11), 20, 100)]
    ghi('kiểm: phần tử thứ i của danh sách n phần tử là n - i + 1, mọi n <= 300:', all(tra(ds, i)[0] == n - i + 1 for n in range(1, 301) for ds in [dung(n)] for i in range(1, n + 1)))
    for n in (9, 10, 100, 1000): d = dung(n); b = [tra(d, i)[1] for i in range(1, n + 1)]; ghi(f'n = {n}: nhiều nhất {max(b)} nút, trung bình {sum(b) / n:.2f}; danh sách liên kết: nhiều nhất {n}, trung bình {(n + 1) / 2}')
    d = dung(10); ghi('n = 10, số nút theo chỉ số 1..10:', [tra(d, i)[1] for i in range(1, 11)])
    ghi('cận 2 log2(n+1): vi phạm với n <= 2000:', sum(2 ** max(tra(d, i)[1] for i in range(1, n + 1)) > (n + 1) ** 2 for n in range(1, 2001) for d in [dung(n)]))
    with contextlib.redirect_stdout(io.StringIO()): import mang_chinh as mc                        # đọc lại 32 kịch bản mạng chính (chạy lại cả chương trình, kết quả không đổi)
    kho, dem, ls, lr, sau = {}, Counter(), 0, 0, []
    for h, (nn, b) in mc.kb.items():
        nga = [(uplc.giai(mc.cbor.giai(b)[0])[1], 0)]; lon = 0
        while nga:
            m, n = nga.pop(); lon = max(lon, n)
            if m[0] == 'var':
                if n not in kho: kho[n] = dung(n)
                dem[m[1]] += 1; ls += m[1]; lr += tra(kho[n], m[1])[1]
            nga += [(x, n + (m[0] == 'lam')) for x in uplc.con_truc_tiep(m)]
        sau.append(lon)
    N = sum(dem.values()); sau.sort(); f = lambda k: 100 * sum(v for i, v in dem.items() if i <= k) / N
    ghi(f'32 kịch bản: {N} biến; độ lồng lambda lớn nhất: nhỏ nhất {sau[0]}, trung vị {(sau[15] + sau[16]) / 2}, lớn nhất {sau[-1]} | chỉ số lớn nhất {max(dem)}')
    ghi(f'chỉ số bằng 1: {f(1):.1f}%, <= 4: {f(4):.1f}%, <= 16: {f(16):.1f}%, > 16: {100 - f(16):.1f}%')
    ghi(f'số nút trung bình mỗi lần tra (đếm tĩnh, mỗi biến một lần): danh sách liên kết {ls / N:.2f}, nhị phân lệch {lr / N:.2f}')
    open(G + '/ket-qua/moi_truong.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
