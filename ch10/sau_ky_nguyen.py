#!/usr/bin/env python3
"""Một mạng đi qua sáu kỷ nguyên Shelley ... Conway, mỗi kỷ nguyên một epoch (khóa Test...HardForkAtEpoch): thẻ khối, mốc, tóm tắt lịch sử.
Chạy: python3 sau_ky_nguyen.py <thư mục chưa tồn tại>  -> ket-qua/sau_ky_nguyen.txt"""
import collections, glob, os, sys, time
from nut import Nut
from ky_nguyen import TEN, tom_tat, cbor
G = os.path.dirname(os.path.abspath(__file__)); ra = open(G + '/ket-qua/sau_ky_nguyen.txt', 'w')
def in_(*a): print(*a); print(*a, file=ra, flush=True)
T = {'ExperimentalHardForksEnabled': False, **{f'Test{x}HardForkAtEpoch': n for n, x in enumerate(Nut.KY)}}
with Nut(sys.argv[1], ky_nguyen='Conway', pv=2, cong=4051, them={'Testing': T}) as m:
    m.chay(); cu = None; in_('đỉnh slot, khối, kỷ nguyên của đỉnh; các mốc cuối (slot) mà nút trả lời')
    while True:
        t = m.dinh(); r = tom_tat(m)
        if m.dinh() != t: continue
        x = [b and b[1] for a, b, _ in r]
        if x != cu and 'slot' in t: in_(f'  {t["slot"]:4} {t["block"]:4}  {t["era"]:8} ' + ', '.join(f'{TEN[n]} {b[1] if b else "?"}' for n, (a, b, _) in enumerate(r) if b != a)); cu = x
        if t.get('slot', 0) >= 545: break
        time.sleep(.03)
    m.dung(); the = []
    for t in sorted(glob.glob(m.db + '/immutable/*.chunk')):
        b = open(t, 'rb').read(); i = 0
        while i < len(b): x, j = cbor.giai(b, i); h = x[1][0][0]; the.append((h[1], x[0], len(x[1]), len(h), j - i)); i = j
    in_('\nthẻ  kỷ nguyên  khối  slot đầu..cuối  phần tử của khối  trường của header  byte khối nhỏ nhất..lớn nhất')
    for n in sorted({x[1] for x in the}):
        k = [x for x in the if x[1] == n]; in_(f'  {n}  {TEN[n - 1]:8} {len(k):4}  {k[0][0]:4}..{k[-1][0]:<4} {sorted({x[2] for x in k})} {sorted({x[3] for x in k})} {min(x[4] for x in k)}..{max(x[4] for x in k)}')
