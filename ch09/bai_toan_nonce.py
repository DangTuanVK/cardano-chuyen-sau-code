#!/usr/bin/env python3
"""Số nonce mà đối thủ chọn được khi chỉ giữ lại khối cuối, và khi còn thay được khối trung thực bằng nhánh riêng.
Chạy: python3 bai_toan_nonce.py  -> ket-qua/bai_toan_nonce.txt"""
import math, os, random
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations
G = os.path.dirname(os.path.abspath(__file__))
def lon_nhat(n, p, N):
    """Kỳ vọng của giá trị lớn nhất trong N biến nhị thức B(n, p) độc lập."""
    F = 0; e = 0
    for x in range(n + 1): F += math.comb(n, x) * p ** x * (1 - p) ** (n - x); e += 1 - min(F, 1) ** N
    return e
def bang(xau):
    """Các hàng (j, a_j, số cách chọn) của xâu 'h', 'a' kết thúc ở lúc đóng băng: thay j khối trung thực cuối bằng nhánh riêng có ít nhất j+1 khối."""
    r = []; a = j = 0; i = len(xau)
    while True:
        while i and xau[i - 1] == 'a': a += 1; i -= 1
        r.append((j, a, 2 ** a if j == 0 else sum(math.comb(a, t) for t in range(j + 1, a + 1))))
        if not i: return r
        i -= 1; j += 1
def dem_tay(xau):
    """Liệt kê mọi chuỗi và đếm số dãy đóng góp khác nhau, để đối chiếu."""
    S = set(); n = len(xau); diem = [i + 1 for i in range(n) if xau[i] == 'h'] + [0]
    for d in diem:
        giu = tuple(i for i in range(d) if xau[i] == 'h'); h = sum(xau[i] == 'h' for i in range(d, n)); A = [i for i in range(d, n) if xau[i] == 'a']
        for t in range(h + 1 if h else 0, len(A) + 1): S |= {giu + c for c in combinations(A, t)}
    return len(S)
def mau(x):
    q, n, hat = x; rd = random.Random(hat); r = []
    for _ in range(n):
        a = j = r0 = N = 0
        while True:
            while rd.random() < q: a += 1
            if j == 0: r0 = a; N = 2 ** a
            elif a > j: N += sum(math.comb(a, t) for t in range(j + 1, a + 1))
            j += 1
            if j - a > 40 or j > 400: break                       # khả năng đuổi kịp lại không đáng kể với q <= 0,4
        r.append((r0, math.log2(N)))
    return r
if __name__ == '__main__':
    out = []
    def ghi(*a): s = ' '.join(map(str, a)); print(s, flush=True); out.append(s)
    for x in ('hhhhhaahaaa', 'hha', 'haha'):
        b = bang(x); ghi(f'{x} | đóng băng'); ghi('  j, a_j, số cách:', b, 'tổng', sum(z[2] for z in b), '| liệt kê:', dem_tay(x))
    NG = (1, 2, 3, 5, 10, 20)
    with ProcessPoolExecutor(32) as ex:
        for al in (.1, .2, .25, .3, .4):
            v = [z for r in ex.map(mau, [(al, 25000, i) for i in range(32)]) for z in r]; n = len(v)
            ghi(f'q = {al}, {n} epoch mô phỏng'); ghi('  chỉ giữ lại khối  P(số nonce >= 2^d):', '  '.join(f'd={d}: {sum(a >= d for a, _ in v)/n:.2e} (q^d = {al**d:.2e})' for d in NG))
            ghi('  thêm nhánh riêng  P(số nonce >= 2^d):', '  '.join(f'd={d}: {sum(b >= d for _, b in v)/n:.2e}' for d in NG))
    open(G + '/ket-qua/bai_toan_nonce.txt', 'w').write('\n'.join(out) + '\n')
