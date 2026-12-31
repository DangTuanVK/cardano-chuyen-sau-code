#!/usr/bin/env python3
"""Mô phỏng luật chuỗi dài nhất khi khối đến trễ.
  1. tăng trưởng khi mọi khối trễ đúng D slot, so với f/(1+fD);  2. tấn công giữ cân bằng hai nhánh chỉ bằng cách trì hoãn
     (phỏng theo Phụ lục D.1 của bài báo Praos), không có cổ phần đối thủ: độ dài lớn nhất của hai nhánh kể từ khối chung.
Chạy: python3 mo_phong.py  -> ket-qua/mo_phong.txt"""
import math, os, random
from collections import deque
from multiprocessing import Pool
G = os.path.dirname(os.path.abspath(__file__))

def tang(x):
    f, D, R, hat = x; r = random.Random(hat); cho = deque(); cao = dem = lon = 0; lam = -math.log(1 - f)
    for j in range(R):
        while cho and cho[0][0] + D < j: cao = max(cao, cho.popleft()[1])      # khối slot i dùng được từ slot i+D+1
        if r.random() < f:
            n = 1
            u = r.random() * f; p = lam * (1 - f)                              # số người trúng ~ Poisson(lam), biết >= 1
            while u > p: u -= p; n += 1; p *= lam / n
            dem += n; cho.append((j, cao + 1)); lon = max(lon, cao + 1)
    return lon / R, dem / R

def can_bang(x):
    """Mỗi slot hoạt động có một người trúng trung thực. Đối thủ chỉ đưa cho người đó nhánh ngắn hơn, miễn là nhánh này
    không ngắn hơn khối nào đã quá hạn trễ; ngược lại hai nhánh nhập làm một ở khối mới."""
    f, D, R, hat = x; r = random.Random(hat); cho = deque(); a = b = qua = goc = lon = 0; lan = 1
    for j in range(R):
        if r.random() >= f: continue
        while cho and cho[0][0] + D < j: qua = max(qua, cho.popleft()[1])
        if a > b: a, b = b, a
        if a >= qua: a += 1; cho.append((j, a)); lon = max(lon, min(a, b) - goc)
        else: b += 1; cho.append((j, b)); goc = a = b; lan += 1
    return lon, lan

def mat_do_rao(x):
    """Tỷ lệ slot rào cản trong một xâu ngẫu nhiên và khoảng cách lớn nhất giữa hai rào cản. x = (Pr[A], Pr[h], độ dài, hạt)."""
    q, h, N, hat = x; r = random.Random(hat); w = [('A' if u < q else 'h' if u < q + h else 'H') for u in (r.random() for _ in range(N))]
    S = [0]
    for c in w: S.append(S[-1] + (-1 if c == 'A' else 1))
    lon, truoc = [], -10 ** 9                          # rào cản tại t: S[i] <= S[t-1] với mọi i < t, và S[j] >= S[t] với mọi j >= t
    for v in S: truoc = max(truoc, v); lon.append(truoc)
    nho, sau = [0] * (N + 1), 10 ** 9
    for i in range(N, -1, -1): sau = min(sau, S[i]); nho[i] = sau
    R = [t for t in range(1, N + 1) if w[t-1] == 'h' and lon[t-1] == S[t-1] and nho[t] == S[t]]
    return len(R) / N, max(b - a for a, b in zip(R, R[1:]))

if __name__ == '__main__':
    out = []
    def ghi(*a): s = ' '.join(map(str, a)); print(s, flush=True); out.append(s)
    R = 1_000_000
    with Pool(24) as P:
        ghi(f'1. Tăng trưởng, {R} slot, f = 0,05, mọi khối trễ đúng D slot: khối mỗi slot (công thức), tỷ lệ khối bị loại, cận dưới f(1-f)^D')
        DS = (0, 1, 2, 5, 10, 20, 40)
        for D, (g, d) in zip(DS, P.map(tang, [(.05, D, R, 80 + D) for D in DS], 1)):
            ghi(f'   D = {D:>2}: {g:.5f} ({.05/(1+.05*D):.5f}), bị loại {100*(1-g/d):5.1f}%, {.05*.95**D:.5f}')
        R2 = 200_000; ghi(f'\n2. Giữ cân bằng hai nhánh, {R2} slot, không có cổ phần đối thủ: độ phân kỳ lớn nhất (số lần nhập nhánh)')
        FS = (1., .5, .2, .05); DS = (1, 2, 5, 10, 20, 40, 80); v = P.map(can_bang, [(f, D, R2, 7) for f in FS for D in DS], 1)
        ghi('   f     ' + ''.join(f'D={D:<14}' for D in DS))
        for i, f in enumerate(FS): ghi(f'   {f:<5} ' + ''.join(f'{str(a) + " (" + str(b - 1) + ")":<16}' for a, b in v[7*i:7*i+7]))
        ghi('\n3. Mật độ slot rào cản, xâu dài 1000000, tham số rút gọn của Cardano (công thức Pr[h](1-b)^2, b = Pr[A]/(1-Pr[A])); khoảng cách lớn nhất')
        TS = ((.1, 0, .1023, .8771), (.3, 0, .3054, .6822), (.1, 2, .1898, .7916), (.3, 2, .3731, .6157), (.3, 5, .4625, .5279))
        for (a, D, q, h), (m, k) in zip(TS, P.map(mat_do_rao, [(q, h, R, 5) for _, _, q, h in TS], 1)):
            ghi(f'   aA = {a}, D = {D}: {m:.4f} ({h*(1-q/(1-q))**2:.4f}), khoảng cách lớn nhất {k}')
    open(G + '/ket-qua/mo_phong.txt', 'w').write('\n'.join(out) + '\n')
