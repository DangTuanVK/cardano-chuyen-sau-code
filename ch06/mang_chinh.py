#!/usr/bin/env python3
"""Thế chấp và cờ hợp lệ trong giao dịch thật của mạng chính.
Chạy: python3 mang_chinh.py [số khối, mặc định 1000]   -> ket-qua/mang_chinh.txt
Lần đầu đọc các khối kết thúc ở 14398093 qua Koios (chỉ đọc, mỗi yêu cầu 10 khối), ghi tóm tắt vào du-lieu/tom_tat.json; các lần sau dùng lại tệp này."""
import json, os, sys, time, urllib.request
from collections import Counter
from statistics import median
G = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [G, G + '/../thuvien']
import cbor
from gd import ma_gd
F = G + '/du-lieu/tom_tat.json'; CUOI = 14398093; SO = int(sys.argv[1]) if len(sys.argv) > 1 else 1000; out = []
def ghi(*a): s = ' '.join(map(str, a)); print(s, flush=True); out.append(s)
def goi(p, d=None):
    r = urllib.request.Request('https://api.koios.rest/api/v1/' + p, json.dumps(d).encode() if d else None, {'accept': 'application/json', 'content-type': 'application/json', 'user-agent': 'python'})
    for lan in range(6):
        try: return json.load(urllib.request.urlopen(r, timeout=60))
        except OSError:
            if lan == 5: raise
            time.sleep(2 ** lan)
ds = lambda x: list(getattr(x, 'gt', x) or [])
def tom_tat(h):
    b = bytes.fromhex(h); t, w, co, _ = cbor.giai(b)[0]; r = w.get(5) or {}; g = t.get(16); g = g if g is None else g[1]; tk = isinstance(g, list); g = g[0] if tk else g
    return dict(ma=ma_gd(b), co=co, phi=t[2], tc=len(ds(t.get(13))), hoan=g, hoan_token=tk, tong=t.get(17), rdm=len(r), nn=[n for k, n in ((3, 1), (6, 2), (7, 3)) if w.get(k)], tham_chieu=len(ds(t.get(18))), so_ra=len(t[1]))
if not os.path.exists(F):
    k = goi(f'blocks?block_height=lte.{CUOI}&order=block_height.desc&limit={SO}&select=hash,block_height,block_time'); k += [] if len(k) >= SO else goi(f'blocks?block_height=lt.{k[-1]["block_height"]}&order=block_height.desc&limit={SO - len(k)}&select=hash,block_height,block_time')
    r = []
    for i in range(0, len(k), 10): r += [{'khoi': x.get('block_height'), **tom_tat(x['cbor'])} for x in goi('block_tx_cbor', {'_block_hashes': [x['hash'] for x in k[i:i + 10]]})]; time.sleep(.2)
    os.makedirs(G + '/du-lieu', exist_ok=True); json.dump({'khoi': [k[-1]['block_height'], k[0]['block_height']], 'gio': [k[-1]['block_time'], k[0]['block_time']], 'tx': r}, open(F, 'w'))
d = json.load(open(F)); T = lambda s: time.strftime('%d/%m/%Y %H:%M:%S', time.gmtime(s)); X = d['tx']; K = [x for x in X if x['rdm']]
ghi('khối', *d['khoi'], '|', T(d['gio'][0]), 'đến', T(d['gio'][1]), 'UTC'); ghi('giao dịch:', len(X), '| có redeemer:', len(K), '| cờ hợp lệ = false:', sum(not x['co'] for x in X))
ghi('số đầu vào thế chấp của giao dịch có redeemer:', dict(sorted(Counter(x['tc'] for x in K).items())), '| có thế chấp mà không có redeemer:', sum(x['tc'] > 0 and not x['rdm'] for x in X))
ghi('có đầu ra hoàn (khóa 16):', sum(x['hoan'] is not None for x in K), '| trong đó mang token:', sum(x['hoan_token'] for x in K), '| có tổng thế chấp (khóa 17):', sum(x['tong'] is not None for x in K), '| có cả hai:', sum(x['hoan'] is not None and x['tong'] is not None for x in K))
q = sorted(x['tong'] / x['phi'] for x in K if x['tong']); ghi(f'tổng thế chấp / phí: nhỏ nhất {q[0]:.4f}, trung vị {median(q):.4f}, lớn nhất {q[-1]:.2f}; dưới 1,51: {sum(y < 1.51 for y in q)}')
Z = [x for x in K if x['tong']]; ghi('tổng thế chấp đúng bằng mức nhỏ nhất ⌈1,5 · phí⌉:', sum(x['tong'] == -(-3 * x['phi'] // 2) for x in Z), '| hơn mức đó 1 lovelace:', sum(x['tong'] == 1 - (-3 * x['phi'] // 2) for x in Z), '| giá trị hay gặp nhất:', Counter(x['tong'] for x in Z).most_common(3))
MOC = [1.5, 1.6, 2, 3, 4, 6, 8, 10, 15, 30]; ghi('phân bố tổng thế chấp / phí:', ', '.join(f'[{a}; {b}): {sum(a <= y < b for y in q)}' for a, b in zip(MOC, MOC[1:])))
ghi('giao dịch kèm kịch bản trong nhân chứng:', sum(bool(x['nn']) for x in K), '| không kèm, chỉ dựa vào đầu ra tham chiếu hoặc bị tiêu:', sum(not x['nn'] for x in K)); ghi('số redeemer mỗi giao dịch: trung vị', median(x['rdm'] for x in K), ', lớn nhất', max(x['rdm'] for x in K))
for x in X:
    if not x['co']: ghi('  cờ = false: khối', x['khoi'], x['ma'], '| phí', x['phi'], '| tổng thế chấp', x['tong'], '| đầu ra hoàn', x['hoan'], '| redeemer', x['rdm'], '| đầu ra thường', x['so_ra'])
open(G + '/ket-qua/mang_chinh.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
