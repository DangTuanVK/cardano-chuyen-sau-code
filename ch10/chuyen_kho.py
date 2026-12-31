#!/usr/bin/env python3
"""Theo dõi khối đi từ kho tạm sang kho bất biến và việc dọn kho tạm, trên một nút tạo 25 khối mỗi giây.
Chạy: python3 chuyen_kho.py <thư mục chưa tồn tại>  -> ket-qua/chuyen_kho.txt   (khoảng 4 phút)"""
import collections, os, statistics as st, sys, time
from nut import Nut
G = os.path.dirname(os.path.abspath(__file__)); ra = open(G + '/ket-qua/chuyen_kho.txt', 'w')
def in_(*a): print(*a); print(*a, file=ra, flush=True)
K = 5
with Nut(sys.argv[1], k=K, slot=0.02) as m:
    m.chay(); tep = {}; V = m.db + '/volatile/'; nhieu = 0
    while time.time() < m.t0 + 200:
        t = time.time() - m.t0; co = set(os.listdir(V)); nhieu = max(nhieu, len(co))
        for x in co: tep.setdefault(x, [t, None, 0]); tep[x][2] = max(tep[x][2], os.path.getsize(V + x) if os.path.exists(V + x) else 0)
        for x in tep:
            if x not in co and tep[x][1] is None: tep[x][1] = t
        time.sleep(.1)
    con = sorted(os.listdir(V)); chunk = len([x for x in os.listdir(m.db + '/immutable') if x.endswith('.chunk')]); m.dung()
E = 'ChainDB.'
them = m.su_kien(E + 'AddBlockEvent.AddedBlockToVolatileDB'); them = [(t, d) for t, _, d in them if d.get('blockNo') is not None and 'block' in d and not d.get('risingEdge')] or [(t, d) for t, _, d in them if 'block' in d]
so = {d['block']['slot']: int(d['blockNo']) for t, d in them if 'slot' in d['block']}
luc_them = {d['block']['slot']: t for t, d in reversed(them) if 'slot' in d['block']}
chep = [(t, d['slot']['slot']) for t, _, d in m.su_kien(E + 'CopyToImmutableDBEvent.CopiedBlockToImmutableDB')]
hen = [(t, d['slot']['slot']) for t, _, d in m.su_kien(E + 'GCEvent.ScheduledGC')]
don = [(t, d['slot']['slot']) for t, _, d in m.su_kien(E + 'GCEvent.PerformedGC')]
in_(f'k = {K}, slot 0,02 giây, f = 0,5; nút chạy {200} giây')
in_(f'khối tạo ra: {len(so)}; khối chép sang kho bất biến: {len(chep)}; số chunk: {chunk} (mỗi chunk {10 * K} slot)')
in_('\n5 lần chép đầu (giây, khối chép, slot, đỉnh chuỗi lúc chép, khoảng cách):')
dinh = sorted((luc_them[s], so[s]) for s in so); lech = collections.Counter(); i = 0; tre = []
for n, (t, s) in enumerate(chep):
    while i < len(dinh) and dinh[i][0] <= t: i += 1
    lech[dinh[i - 1][1] - so[s]] += 1
    tre.append(t - luc_them[next(x for x in [s])])
    if n < 5: in_(f'  {t:7.3f}  khối {so[s]:3}  slot {s:3}  đỉnh {dinh[i - 1][1]:3}  cách {dinh[i - 1][1] - so[s]}')
in_('khoảng cách đỉnh - khối được chép, trên mọi lần chép:', dict(sorted(lech.items())))
in_(f'số lần hẹn dọn: {len(hen)}; số lần dọn thật: {len(don)}')
in_('\nCác lần dọn (giây, slot s, lần hẹn cho s lúc, trễ):')
hd = dict((s, t) for t, s in hen); d_ = [t - hd[s] for t, s in don]
for n, (t, s) in enumerate(don): in_(f'  {t:7.2f}  s = {s:5}  hẹn {hd[s]:7.2f}  trễ {t - hd[s]:6.2f}')
in_(f'trễ từ lúc hẹn khối mới nhất trong lô: {min(d_):.2f} .. {max(d_):.2f} giây; hai lần dọn cách nhau {min(b[0] - a[0] for a, b in zip(don, don[1:])):.2f} .. {max(b[0] - a[0] for a, b in zip(don, don[1:])):.2f} giây')
in_('\nTệp của kho tạm (tạo lúc, xóa lúc, byte lớn nhất):')
for x in sorted(tep, key=lambda x: int(x[7:-4])): a, b, c = tep[x]; in_(f'  {x:14} {a:7.1f}  {"còn" if b is None else f"{b:.1f}":>7}  {c}')
in_(f'nhiều nhất {nhieu} tệp cùng lúc; khi dừng còn {con}')
