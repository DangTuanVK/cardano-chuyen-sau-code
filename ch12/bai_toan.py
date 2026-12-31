#!/usr/bin/env python3
"""Mọi con số tính tay của chương 12: ví dụ bốn pool, đồ thị f(sigma, s), bài toán có lời giải, bài tập.
Chạy: python3 bai_toan.py  -> ket-qua/bai_toan.txt"""
import os
from fractions import Fraction as Q
from math import floor, log
from thuong import *
G = os.path.dirname(os.path.abspath(__file__)); out = []
def ghi(*a): s = ' '.join(map(str, a)); print(s); out.append(s)
TOI_DA, DU = 1_500_000, 500_000; T = TOI_DA - DU; rho, tau, a0, n = Q(1, 50), Q(1, 5), Q(1, 4), 4
ghi('Ví dụ bốn pool: T_inf = 1 500 000, dự trữ 500 000, T = 1 000 000, rho = 0,02, tau = 0,2, a0 = 0,25, n_opt = 4, phí 1000, 90/100 khối')
d1, t1, R = cap_phat(DU, 1000, 90, 100, rho, tau); ghi(f'dr1 = {d1}, quỹ {1000+d1}, dt1 = {t1}, R = {R}, R/(1+a0) = {R/(1+a0)}')
P = {'A': dict(co_phan=300_000, cam_ket=50_000, chu=50_000, khoi=36, phi=100, bien=Q(1, 20)), 'B': dict(co_phan=200_000, cam_ket=100_000, chu=100_000, khoi=18, phi=100, bien=Q(1, 20)),
     'C': dict(co_phan=200_000, cam_ket=20_000, chu=10_000, khoi=27, phi=100, bien=Q(1, 20)), 'D': dict(co_phan=100_000, cam_ket=0, chu=0, khoi=9, phi=100, bien=Q(1, 20))}
Ta = sum(p['co_phan'] for p in P.values()); S = 0; Stv = 0
for k, p in P.items():
    td, f, l = mot_pool(p, R, T, Ta, 90, a0, n); x = p['co_phan'] - p['chu']; v = thanh_vien(f, p['phi'], p['bien'], Q(x, T), Q(p['co_phan'], T)); S += l + v
    ghi(f"  {k}: sigma {float(Q(p['co_phan'], T))}, s {float(Q(p['cam_ket'], T))}, sigma_a {Q(p['co_phan'], Ta)}, beta {p['khoi']}/90, hiệu suất {float(Q(p['khoi'], 90)/Q(p['co_phan'], Ta)):.4f}, tối đa {td}, thưởng {f}, điều hành {l}, các thành viên {v}, trên 1000 cổ phần {float(Q(v*1000, x)):.3f}")
ghi(f'tổng trả {S}; trả lại dự trữ {R-S}; deltaR = {-d1+R-S}; deltaT = {t1}; phí -1000; tổng {-d1+R-S+t1-1000+S}; dự trữ mới {DU-d1+R-S}; T mới {T+d1-R+S}')
ghi('cận: R·Ta/T =', R * Ta // T)
ghi('\nHàm f(sigma, s) với z0 = 0,25, a0 = 0,25, R = 8000: ' + '; '.join(f's={s}: ' + ' '.join(f'({float(Q(x,100))},{max_pool(a0, n, R, Q(x,100), Q(str(s)))})' for x in range(int(s*100), 36, 5)) for s in (0, .05, .1, .25)))
ghi('\nLợi suất thành viên sau phí 100 và biên 5%, cam kết 0,05, trên mỗi 1% cổ phần: ' + ' '.join(f'({x},{float((max_pool(a0, n, R, Q(x,100), Q(5,100))-100)*Q(95,100)/x):.2f})' for x in (5, 7, 10, 15, 20, 25, 30, 40, 50)))
ghi('\nMột pool mạng chính (số tròn): R = 14 200 000 ADA, T = 38 500 000 000, n_opt = 500, a0 = 0,3, hiệu suất 1')
RR, TT = 14_200_000 * 10**6, 38_500_000_000 * 10**6; ck = 10**12
for cp in (1_000_000, 3_000_000, 10_000_000, 77_000_000):
    f = max_pool(Q(3, 10), 500, RR, Q(cp * 10**6, TT), Q(100_000 * 10**6, TT)); c = 170 * 10**6; tv = Q(floor((f - c) * Q(98, 100)), cp * 10**6)
    ghi(f'  cổ phần {cp} ADA: thưởng {f/1e6:.2f} ADA, lợi suất thành viên mỗi epoch {float(tv)*100:.5f}%, một năm (73 epoch, có ghép) {((1+float(tv))**73-1)*100:.3f}%')
f0, f1, f2 = (max_pool(Q(3, 10), 500, RR, Q(1, 500), Q(x * 10**6, TT)) for x in (0, 1_000_000, 77_000_000)); ghi(f'  pool bão hòa: cam kết 0: {f0/1e6:.2f}; 1 triệu: {f1/1e6:.2f} (+{(f1/f0-1)*100:.3f}%); 77 triệu: {f2/1e6:.2f} (+{(f2/f0-1)*100:.2f}%)')
ghi('\nTrả lời bài tập'); ghi(f'  dự trữ giảm nửa: đủ rho 0,003 {log(2)/-log(.997):.1f} epoch; phần trả lại 57% của R: giảm mỗi epoch {0.3*(1-.8*.57):.4f}%, {log(2)/-log(1-.003*(1-.8*.57)):.0f} epoch')
ghi('  chuyển 50 000 cổ phần từ A sang D, hiệu suất coi như bằng 1:')
for k, cp, s in (('A', 300, 50), ('A', 250, 50), ('D', 100, 0), ('D', 150, 0)): f = max_pool(a0, n, R, Q(cp, 1000), Q(s, 1000)); ghi(f'  {k} {cp}000: tối đa {f}, thành viên trên 1000 cổ phần {float((f-100)*Q(95,100)/cp):.3f}')
open(G + '/ket-qua/bai_toan.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
