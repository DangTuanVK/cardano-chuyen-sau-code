#!/usr/bin/env python3
"""Cổ phần tối thiểu để một người chiếm quá nửa số pool (Mục 5.10.2 của đặc tả thiết kế ủy thác), kiểm với bảng của đặc tả và thử với số liệu mạng chính.
Chạy: python3 tach_pool.py  -> ket-qua/tach_pool.txt   (dùng du-lieu/mang_chinh.json)"""
import json, os
from thuong import Q
G = os.path.dirname(os.path.abspath(__file__)); out = []
def ghi(*a): s = ' '.join(map(str, a)); print(s); out.append(s)
def S(n, lam, c, r, a0, R=1): return max(0., n / 2 * (lam - c / R * (1 - r) * (1 + 1 / a0)))
ghi('Kiểm với bảng của đặc tả (n_opt = 100, R = 1): lambda, c, r, a0 -> S')
bang = [(.01, .001, .9, .02, .2450), (.01, .001, .9, .1, .4450), (.01, .005, .9, .3, .3917), (.005, .01, .9, .5, .1), (.001, .001, .9, .5, .035), (.01, .003, .5, .5, .2750), (.005, .001, .5, .3, .1417)]
for l, c, r, a, dt in bang: v = S(100, l, c, r, a); ghi(f'  {l} {c} {r} {a}: {v:.4f}, đặc tả {dt:.4f}', 'ĐẠT' if abs(v - dt) < 6e-5 else 'LỆCH')
D = json.load(open(G + '/du-lieu/mang_chinh.json')); R, T, n, a0 = 14.2e6, 38.5e9, 500, .3; z0 = 1 / n
P = lambda lam, c: (z0 + a0 * min(lam, z0)) * R / (1 + a0) - c
ds = sorted(((P(int(p['pledge'] or 0) / 1e6 / T, int(p['fixed_cost'] or 0) / 1e6), int(p['pledge'] or 0) / 1e6, int(p['fixed_cost'] or 0) / 1e6) for p in D['pool']), reverse=True)
ghi(f'\nMạng chính, số tròn R = 14,2 triệu, T = 38,5 tỷ, n_opt = 500, a0 = 0,3; {len(ds)} pool, dùng cam kết và phí khai báo')
for h in (1, 100, 250, 500, 1000): ghi(f'  hạng {h}: lợi nhuận tiềm năng {ds[h-1][0]:.1f} ADA, cam kết {ds[h-1][1]:.0f}, phí {ds[h-1][2]:.0f}')
_, ck, c = ds[249]; ghi(f'Đối thủ cần 250 pool vượt pool hạng 250 (cam kết {ck:.0f}, phí {c:.0f}):')
for ten, cc in (('khai phí 0', 0.), ('khai phí 170, mức tối thiểu', 170.)): v = 250 * max(0., ck / T - (c - cc) / R * (1 + 1 / a0)); ghi(f'  {ten}: tổng cam kết {v*T/1e6:.2f} triệu ADA = {v*100:.4f}% của T')
ghi(f'Một ADA phí khai thấp bù được {(1+1/a0)/R*T:.0f} ADA cam kết mỗi pool; bớt 170 ADA phí bù {170*(1+1/a0)/R*T/1e6:.2f} triệu ADA')
ghi('Cam kết của 250 pool khi pool hạng 250 cam kết 1, 5, 20, 77 triệu ADA, cùng phí: ' + '; '.join(f'{x*250/1000:.2f} tỷ ({x*250e6/T*100:.2f}% của T)' for x in (1, 5, 20, 77)))
open(G + '/ket-qua/tach_pool.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
