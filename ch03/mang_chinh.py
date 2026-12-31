#!/usr/bin/env python3
"""Đầu ra, tài sản và datum trong giao dịch thật của mạng chính, đọc từ byte gốc.
Chạy: python3 mang_chinh.py          đúng các khối trong sách; lần đầu tải về du-lieu/giao_dich.json qua Koios (chỉ đọc)
-> ket-qua/mang_chinh.txt"""
import json, os, sys, time, urllib.request
from collections import Counter
G = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [G, G + '/../thuvien']
import cbor
from gia_tri import min_utxo
U = 'https://api.koios.rest/api/v1/'; F = G + '/du-lieu/giao_dich.json'; CUOI, SO = 14398093, 30; out = []
def ghi(*a): s = ' '.join(map(str, a)); print(s); out.append(s)
def goi(p, d=None):
    r = urllib.request.Request(U + p, json.dumps(d).encode() if d else None, {'accept': 'application/json', 'content-type': 'application/json', 'user-agent': 'python'})
    for lan in range(6):                       # Koios đôi lúc trả 504; thử lại với khoảng chờ tăng dần
        try: return json.load(urllib.request.urlopen(r, timeout=40))
        except OSError:
            if lan == 5: raise
            time.sleep(2 ** lan)
if not os.path.exists(F):
    k = goi(f'blocks?block_height=lte.{CUOI}&order=block_height.desc&limit={SO}&select=hash,block_height,block_time')
    ma = [x['tx_hash'] for x in goi('block_txs', {'_block_hashes': [x['hash'] for x in k]})]; c = []
    for i in range(0, len(ma), 10): c += goi('tx_cbor', {'_tx_hashes': ma[i:i + 10]}); time.sleep(.2)
    os.makedirs(G + '/du-lieu', exist_ok=True)
    json.dump({'khoi': [k[-1]['block_height'], k[0]['block_height']], 'gio': [k[-1]['block_time'], k[0]['block_time']], 'tx': [x['cbor'] for x in c]}, open(F, 'w'))
d = json.load(open(F)); T = lambda s: time.strftime('%d/%m/%Y %H:%M:%S', time.gmtime(s))
ghi('khối', *d['khoi'], '|', T(d['gio'][0]), 'đến', T(d['gio'][1]), 'UTC | giao dịch:', len(d['tx']))
C, dang, dt = Counter(), Counter(), Counter(); du, tk, sat, kich = [], [], 0, []
for h in d['tx']:
    b = bytes.fromhex(h); i, j = cbor.cat(b)[0]; than = b[i:j]; t = cbor.giai(than)[0]
    C['có trường đúc'] += 9 in t; C['có đầu vào tham chiếu'] += 18 in t; C['có thế chấp'] += 13 in t
    if 9 in t: C['có đốt'] += any(n < 0 for m in t[9].values() for n in m.values()); C['có đúc'] += any(n > 0 for m in t[9].values() for n in m.values())
    # cắt đúng byte gốc của từng đầu ra: tìm khóa 1 của ánh xạ thân
    p = 1 if than[0] & 31 < 24 else 2
    while True:
        a, q = cbor.giai(than, p); e = cbor.giai(than, q)[1]
        if a == 1: break
        p = e
    for x, y in cbor.cat(than, q):
        o = than[x:y]; r = cbor.giai(o)[0]; moi = isinstance(r, dict); v = r[1]
        dang['ánh xạ' if moi else 'mảng'] += 1; ada = v if isinstance(v, int) else v[0]
        n = 0 if isinstance(v, int) else sum(len(m) for m in v[1].values()); tk.append(n); kich.append(len(o))
        z = r.get(2) if moi else (r[2] if len(r) > 2 else None)
        dt['không' if z is None else 'băm' if not moi or z[0] == 0 else 'trực tiếp'] += 1
        C['kịch bản tham chiếu'] += moi and 3 in r; m = min_utxo(o); du.append(ada - m); sat += ada == m
N = len(tk); ghi('đầu ra:', N, '| dạng mã hóa:', dict(dang)); ghi('datum:', dict(dt), '| đầu ra có kịch bản tham chiếu:', C.pop('kịch bản tham chiếu'))
ghi('giao dịch:', {k: C[k] for k in sorted(C)})
co = sorted(x for x in tk if x); ghi('đầu ra có token:', len(co), f'({len(co) / N:.1%})', '| số loại token: trung vị', co[len(co) // 2], ', lớn nhất', co[-1], '| đúng một loại:', co.count(1))
ghi('kích thước đầu ra (byte): trung vị', sorted(kich)[N // 2], ', lớn nhất', max(kich))
ghi('ADA trong đầu ra trừ min-UTXO: âm', sum(x < 0 for x in du), '| đúng bằng 0:', sat, '| dưới 1 ADA:', sum(0 <= x < 10**6 for x in du))
open(G + '/ket-qua/mang_chinh.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
