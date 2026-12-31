#!/usr/bin/env python3
"""Nút thứ hai đồng bộ từ nút thứ nhất: mỗi dải khối nút thứ nhất phục vụ được đọc từ kho nào (sự kiện của bộ đọc khối trong ChainDB).
Chạy: python3 doc_dai.py <tiền tố thư mục chưa tồn tại>  -> ket-qua/doc_dai.txt (bốn cặp nút độc lập song song)"""
import collections, concurrent.futures as F, json, os, re, subprocess, sys, time
from nut import Nut
G = os.path.dirname(os.path.abspath(__file__))
sl = lambda s: int(re.search(r'SlotNo (\d+)', s)[1])
so = lambda x: x['slot'] if isinstance(x, dict) else x
def mot(i):
    c = 4071 + 2 * i
    with Nut(f'{sys.argv[1]}{i}', cong=c) as m:
        m.chay(); t = m.cho(lambda t: t.get('block', 0) >= 80 + 3 * i)
        json.dump({'bootstrapPeers': None, 'localRoots': [{'accessPoints': [{'address': '127.0.0.1', 'port': c}], 'advertise': False, 'hotValency': 1, 'trustable': True, 'valency': 1}], 'publicRoots': [], 'useLedgerAfterSlot': -1}, open(m.d + '/tp2.json', 'w'))
        p = subprocess.Popen(['cardano-node', 'run', '--config', m.d + '/configuration.yaml', '--topology', m.d + '/tp2.json', '--database-path', m.d + '/db2', '--socket-path', m.d + '/sock2', '--port', str(c + 1), '--host-addr', '127.0.0.1'], stdout=open(m.d + '/nhat-ky.n2', 'w'), stderr=subprocess.STDOUT, start_new_session=True)
        try: time.sleep(9)
        finally: p.send_signal(2); p.wait(60)
        m.dung(); ev = m.su_kien('ChainDB.IteratorEvent'); chep = m.su_kien('ChainDB.CopyToImmutableDBEvent.CopiedBlockToImmutableDB'); khoi = [e[2]['slot'] for e in m.su_kien('Forge.Loop.AdoptedBlock')]
        r = []
        for e in ev:
            a, b = sl(e[2]['from']), sl(e[2]['to']); im = max([so(x[2]['slot']) for x in chep if x[0] <= e[0]] or [-1])
            r.append((e[0], e[1].split('.')[-1], a, b, sum(a <= s <= b for s in khoi), im))
    return t, r
if __name__ == '__main__':
    with F.ThreadPoolExecutor(4) as x: kq = list(x.map(mot, range(4)))
    ra = open(G + '/ket-qua/doc_dai.txt', 'w')
    def in_(*a): print(*a); print(*a, file=ra, flush=True)
    for n, (t, r) in enumerate(kq):
        in_(f'cặp {n}: nút 1 ở khối {t["block"]}, slot {t["slot"]} khi mở nút 2 với kho rỗng;', dict(collections.Counter(x[1] for x in r)))
        bat = next((j for j, x in enumerate(r) if x[4] == 1 and x[1] == 'StreamFromVolatileDB'), len(r))
        for x in r[:bat + 2]: in_(f'   {x[0]:7.3f} s  {x[1]:22} slot {x[2]:4} tới {x[3]:4}, {x[4]:3} khối; đỉnh bất biến lúc đó: slot {x[5]}')
