#!/usr/bin/env python3
"""Bốc thăm thật của ba pool ngang nhau trên mạng cục bộ, f = 0,5: đếm slot theo số người trúng, đếm khối bị loại.
Chạy: python3 ba_pool.py <thư mục chưa tồn tại> [giây]  -> ket-qua/ba_pool.txt"""
import os, sys, time
G = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [G, G + '/../thuvien']
os.environ.update(NUT='3', HESO='0.5', K='40')
from mang import Mang
from cay import Cay
from math import comb
out = []
def ghi(*a): s = ' '.join(map(str, a)); print(s, flush=True); out.append(s)
giay = int(sys.argv[2]) if len(sys.argv) > 2 else 60
with Mang(sys.argv[1], epoch=1000) as m:
    c = Cay(m.d, 3); time.sleep(giay); c.doc()
chung = sorted(set.intersection(*c.kiem)); f, N = .5, len(chung); ph = 1 - (1 - f) ** (1 / 3)
ghi(f'{N} slot được cả ba nút kiểm quyền ({chung[0]}..{chung[-1]}); f = {f}, phi(1/3) = {ph:.4f}')
for r in range(4):
    p = comb(3, r) * ph ** r * (1 - ph) ** (3 - r); d = sum(len(c.trung.get(s, ())) == r for s in chung)
    ghi(f'  {r} pool trúng: {d:>4} slot, lý thuyết {N*p:6.1f} ± {(N*p*(1-p))**.5:.1f}')
for i in range(3): ghi(f'  pool {i+1}: trúng {sum(i in c.trung.get(s, ()) for s in chung)} slot, lý thuyết {N*ph:.1f}')
cuoi = c.dinh_cuoi(); moi = max(cuoi, key=lambda h: c.khoi.get(h, (0,))[0]); C = c.chuoi(moi)
hd = {x[1] for x in c.khoi.values()}
ghi(f'\nKhối đã tạo: {len(c.khoi)}; trên chuỗi dài nhất: {len(C)}; bị loại: {len(c.khoi)-len(C)}; slot có khối: {len(hd)}')
ghi(f'Slot có khối nhưng chuỗi không mang khối nào của slot đó: {len(hd - {c.khoi[h][1] for h in C})}')
ghi('Khoảng cách từ đỉnh của từng nút tới khối chung với chuỗi dài nhất:', [c.tach(h, moi)[:2] for h in cuoi if h in c.khoi])
sau = []; nut = {a: c.khoi[h][2] for h, a in c.ai.items() if a and h in c.khoi}; cu = {(*c.khoi[h][:2], a): h for h in c.khoi for a in nut if nut[a] == c.khoi[h][2]}
for i in range(3):
    for h, k, ly, v in c.dinh[i]:
        if k == 'SwitchedToAFork': sau.append((c.tach(cu[v], h)[0] if v in cu and h in c.khoi else '?', ly))
ghi('Số lần đổi nhánh theo (số khối phải quay lui, lý do):', {str(k): sau.count(k) for k in sorted(set(sau), key=str)})
open(G + '/ket-qua/ba_pool.txt', 'w').write('\n'.join(out) + '\n')
