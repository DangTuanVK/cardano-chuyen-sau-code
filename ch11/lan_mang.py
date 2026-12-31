#!/usr/bin/env python3
"""Lan một khối trên đồ thị ngẫu nhiên: N nút, mỗi nút chọn k nút thượng nguồn đều và độc lập; một cạnh tốn 3d + L/B.
So số nút nhận được sau h chặng với công thức 1 - x' = (1 - x)^k, và tính phân bố thời gian nhận khi trễ khác nhau giữa các cặp nút.
Chạy: python3 lan_mang.py  -> ket-qua/lan_mang.txt"""
import heapq, random
from giao_thuc import Ghi
ghi = Ghi('lan_mang'); N, LAN, PHAT = 3000, 60, 90112 * 8 / 50e6
def do_thi(k, r):
    ra = [[] for _ in range(N)]                                    # ra[u]: các nút lấy khối từ u
    for v in range(N):
        for u in r.sample(range(N - 1), k): ra[u + (u >= v)].append(v)
    return ra
def lan(ra, goc, gia):
    """Dijkstra: thời điểm sớm nhất mỗi nút có khối, đã xếp tăng; gia() rút giá của một cạnh (mỗi cạnh được xét một lần)."""
    t = [float('inf')] * N; t[goc] = 0.; h = [(0., goc)]
    while h:
        a, u = heapq.heappop(h)
        if t[u] < a: continue
        for v in ra[u]:
            b = a + gia()
            if b < t[v]: t[v] = b; heapq.heappush(h, (b, v))
    return sorted(t)
def mau(k, r, gia):
    """Một lần lan tới được mọi nút (bỏ các đồ thị mà nguồn không có đường tới một nút nào đó)."""
    while True:
        t = lan(do_thi(k, r), r.randrange(N), gia)
        if t[-1] < 1e9: return t
if __name__ == '__main__':
    ghi(f'N = {N} nút, {LAN} đồ thị mỗi dòng'); ghi('A. phần trăm nút có khối sau h chặng: đo (công thức)')
    for k in (5, 10, 20):
        r = random.Random(k); dem = [0] * 9
        for _ in range(LAN):
            for t in mau(k, r, lambda: 1):
                for h in range(9): dem[h] += t <= h
        x = 1 / N; o = []
        for h in range(1, 8): x = 1 - (1 - x) ** k; o.append(f'{100 * dem[h] / N / LAN:.2f} ({100 * x:.2f})')
        ghi(f'  k = {k:>2}:', '  '.join(o))
    ghi('B. thời gian (giây) để p phần trăm nút có khối; trễ một chiều của mỗi cạnh phân bố đều trên 5..145 ms, thân 90112 byte, 50 Mbit/s'); ghi('  k   cách lan        p=50    p=95    p=99   p=100')
    P = {}
    for k in (5, 20):
        for ten_, he in (('header, thân', 3), ('đẩy cả khối', 1)):
            r = random.Random(100 + k); T = []
            for i in range(LAN): T.append(mau(k, r, lambda: he * (.005 + .14 * r.random()) + PHAT))
            m = [sum(t[i] for t in T) / LAN for i in range(N)]; P[k, he] = m
            ghi(f'  {k:<3} {ten_:<14}', *[f'{m[min(N - 1, int(p * N / 100))]:>6.2f} ' for p in (50, 95, 99, 100)])
    ghi('C. điểm vẽ hình (giây, phần trăm)')
    for (k, he), m in P.items(): ghi(f'  k={k} he={he}:', *[f'({m[max(0, int(p * N / 100) - 1)]:.3f},{p})' for p in (0.1, 1, 5, 10, 20, 35, 50, 65, 80, 90, 95, 98, 99.5, 100)])
    ghi.luu()
