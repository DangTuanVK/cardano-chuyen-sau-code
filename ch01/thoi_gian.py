#!/usr/bin/env python3
"""Đổi slot sang epoch và giờ UTC trên mạng chính; xác suất khoảng trống giữa hai khối. -> ket-qua/thoi_gian.txt"""
import datetime as dt, os
S0, E0, T0 = 4492800, 208, 1596059091     # slot, epoch và giờ Unix mở đầu Shelley
def doi(s):
    if s < S0:                             # Byron: slot 20 giây, epoch 21600 slot
        return s // 21600, s % 21600, T0 - (S0 - s) * 20
    return E0 + (s - S0) // 432000, (s - S0) % 432000, T0 + (s - S0)
out = []
for s in (0, S0, 39916975, 192845302, 207104389):
    e, r, t = doi(s); out.append(f"slot {s:>10}: epoch {e:>3}, slot trong epoch {r:>6}, {dt.datetime.fromtimestamp(t, dt.timezone.utc):%d/%m/%Y %H:%M:%S} UTC")
for e in (290, 644): out.append(f'slot đầu tiên của epoch {e}: {S0 + (e - E0) * 432000}')
f = .05
for n in (20, 60, 120, 184): out.append(f'xác suất {n} slot liền không có khối: {(1 - f) ** n:.6f}')
out.append(f'số khối kỳ vọng mỗi epoch: {432000 * f:.0f}; 3k/f = {3 * 2160 / f:.0f} slot = {3 * 2160 / f / 3600:.0f} giờ; k/f = {2160 / f / 3600:.0f} giờ')
for sigma in (.001, .01, .5, 1): out.append(f'phi({sigma}) = {1 - (1 - f) ** sigma:.8f}; số slot kỳ vọng mỗi epoch {432000 * (1 - (1 - f) ** sigma):.2f}')
out.append(f'1-(1-phi(0.5))^2 = {1 - (1 - (1 - (1 - f) ** .5)) ** 2:.6f}')
print('\n'.join(out)); os.makedirs('ket-qua', exist_ok=True); open('ket-qua/thoi_gian.txt', 'w').write('\n'.join(out) + '\n')
