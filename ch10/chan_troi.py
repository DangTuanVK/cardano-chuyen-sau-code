#!/usr/bin/env python3
"""Chân trời dự báo: nút duy nhất của mạng nghỉ quá 3k/f slot sau khối cuối thì không tạo khối tiếp được.
Chạy: python3 chan_troi.py <tiền tố thư mục chưa tồn tại>  -> ket-qua/chan_troi.txt"""
import collections, os, sys, time
from concurrent.futures import ThreadPoolExecutor
from nut import Nut
G = os.path.dirname(os.path.abspath(__file__)); ra = open(G + '/ket-qua/chan_troi.txt', 'w')
def mot(nghi, cong):
    with Nut(f'{sys.argv[1]}{int(nghi * 10)}', cong=cong) as m:
        m.chay(); m.cho(lambda t: t.get('block', 0) >= 15); m.dung(); time.sleep(nghi); m.chay(); time.sleep(8); t = m.dinh(); m.dung()
        a = max(d['slot'] for _, _, d in m.su_kien('Forge.Loop.AdoptedBlock', lan=1)); ev = [e for e in m.su_kien('Forge.Loop') if not e[1].endswith('StartLeadershipCheck')]
        d = collections.Counter(e[1].split('.')[-1] for e in ev); s0 = m.su_kien('Forge.Loop.StartLeadershipCheck')[0][2]
        r = [f'\nnghỉ {nghi} giây: đỉnh lúc dừng slot {a}; slot đầu tiên được xét khi mở lại {s0.get("slot")}, cách đỉnh {s0.get("slot", 0) - a}', f'  sự kiện trong 8 giây: {dict(d)}', f'  đỉnh sau 8 giây: khối {t["block"]}, slot {t["slot"]}']
        v = [e[2]['slot'] for e in ev if e[1].endswith('NoLedgerView')]; u = m.su_kien('BlockchainTime.CurrentSlotUnknown')
        if v: r.append(f'  NoLedgerView ở các slot {v[0]}..{v[-1]}; sau đó CurrentSlotUnknown {len(u)} lần, lần đầu lúc {u[0][0]:.2f} giây kể từ khi mạng bắt đầu')
    return '\n'.join(r)
print('k = 5, f = 0,5: 3k/f = 30 slot', file=ra)
with ThreadPoolExecutor(3) as x:
    for t in x.map(lambda a: mot(*a), [(0, 4021), (1, 4022), (5, 4023)]): print(t); print(t, file=ra, flush=True)
