#!/usr/bin/env python3
"""Xác suất một slot chưa được chốt sau k ký hiệu hoạt động, theo công thức truy hồi của lề tương đối (Định lý 5 của
Kiayias, Quader, Russell 2020); đối chiếu Bảng 1 của bài báo, sau đó áp dụng cho tham số của Cardano.
Chạy: python3 chot.py [nhanh]  -> ket-qua/chot.txt"""
import os, sys, math
from multiprocessing import Pool
G = os.path.dirname(os.path.abspath(__file__))

def sai_so(k, a, h):
    """Pr[lề mu_x(y) >= 0] với |y| = k, |x| -> vô hạn; a = Pr[A], h = Pr[h], còn lại là Pr[H]."""
    H, b = 1 - a - h, a / (1 - a)                    # tầm với ban đầu có phân bố hình học tỷ số b
    # Trạng thái (r, s): r = rho, s = mu. Còn n bước mà s >= n thì chắc chắn s >= 0 lúc cuối; r > n thì r không về 0 nữa.
    xong, M = 0., {}
    for r in range(k + 1):
        if r >= k: xong += b ** r
        else: M[r, r] = (1 - b) * b ** r
    for n in range(k - 1, -1, -1):                   # n = số bước còn lại sau bước này
        T = {}
        for (r, s), p in M.items():
            for q, r2, s2 in ((a, r + 1, s + 1), (h, max(r - 1, 0), 0 if r > s == 0 else s - 1), (H, max(r - 1, 0), 0 if s == 0 else s - 1)):
                if not q or s2 < -n: continue
                if s2 >= n: xong += p * q; continue
                v = (min(r2, n + 1), s2); T[v] = T.get(v, 0.) + p * q
        M = T
    return xong

def viec(x): return sai_so(*x)
BANG = {(1., 100): (5.10e-18, 2.28e-8, 8.00e-4, 1.37e-1, 9.05e-1), (.8, 100): (4.13e-17, 5.10e-8, 1.11e-3, 1.53e-1, 9.11e-1),
        (.5, 100): (6.53e-14, 6.21e-7, 2.80e-3, 1.99e-1, 9.26e-1), (.25, 100): (3.13e-8, 8.94e-5, 1.65e-2, 3.17e-1, 9.48e-1)}
AL = (.1, .2, .3, .4, .49)

if __name__ == '__main__':
    out = []
    def ghi(*a): s = ' '.join(map(str, a)); print(s, flush=True); out.append(s)
    with Pool(24) as P:
        ghi('Đối chiếu Bảng 1 của bài báo, k = 100: giá trị tính lại (giá trị in trong bài)')
        kq = P.map(viec, [(k, a, h * (1 - a)) for (h, k) in BANG for a in AL], 1)
        for i, ((h, k), v) in enumerate(BANG.items()):
            ghi(f'  Pr[h]/(1-a) = {h:<4}', '  '.join(f'{x:.2E} ({y:.2E})' for x, y in zip(kq[5*i:5*i+5], v)))
        IN = {200: (9.82e-35, 1.61e-15, 1.60e-6, 3.36e-2, 8.73e-1), 300: (1.89e-51, 1.14e-22, 3.25e-9, 8.52e-3, 8.50e-1),
              400: (3.64e-68, 8.02e-30, 6.59e-12, 2.18e-3, 8.29e-1), 500: (3.90e-85, 4.00e-37, 1.10e-14, 5.16e-4, 8.05e-1)}
        kq = P.map(viec, [(k, a, 1 - a) for k in IN for a in AL], 1); ghi('\nHàng Pr[h]/(1-a) = 1 với k lớn hơn')
        for i, (k, v) in enumerate(IN.items()): ghi(f'  k = {k}  ', '  '.join(f'{x:.2E} ({y:.2E})' for x, y in zip(kq[5*i:5*i+5], v)))
        # Cardano: f = 0,05; slot nhiều pool trúng tính là H; ánh xạ rút gọn với độ trễ D
        f = .05
        ghi('\nCardano, f = 0,05: đối thủ giữ aA cổ phần, độ trễ D slot; q_A sau rút gọn; Pr chưa chốt sau k khối')
        KS = (10, 20, 40, 80, 160); ca = [(aA, D) for D in (0, 1, 2, 5) for aA in (.1, .2, .3, .4)]; viecs = []
        for aA, D in ca:
            pA = 1 - (1 - f) ** aA; aH = 1 - aA                   # phần trung thực chia rất nhỏ
            ph = -math.log(1 - f) * aH * (1 - f); g = (1 - f) ** D
            qA = 1 - (f - pA) / f * g; qh = ph / f * g
            for k in KS: viecs.append((k, qA, min(qh, 1 - qA)))
        kq = P.map(viec, viecs, 1)
        ghi('  aA    D   q_A     q_h     ' + ''.join(f'k={k:<9}' for k in KS) + 'giảm 10 lần mỗi')
        for i, (aA, D) in enumerate(ca):
            r = kq[5*i:5*i+5]; _, qA, qh = viecs[5*i]; m = 80 / math.log10(r[3] / r[4]) if qA < .5 else 0
            ghi(f'  {aA:.2f}  {D}   {qA:.4f}  {qh:.4f}  ' + (''.join(f'{x:<11.2E}' for x in r) + f'{m:.0f} khối' if m else 'q_A >= 1/2: định lý không áp dụng'))
    os.makedirs(G + '/ket-qua', exist_ok=True); open(G + '/ket-qua/chot.txt', 'w').write('\n'.join(out) + '\n')
