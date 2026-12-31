#!/usr/bin/env python3
"""Dấu hiệu của các mẫu thiết kế trong giao dịch thật của mạng chính: rút thưởng 0 bằng kịch bản, nhiều đầu vào kịch bản, khoản trả mang nhãn.
Chạy: python3 mang_chinh.py   -> ket-qua/mang_chinh.txt
Lần đầu đọc 1000 khối kết thúc ở 14398093 qua Koios (chỉ đọc, mỗi yêu cầu 10 khối), ghi tóm tắt vào du-lieu/tom_tat.json; các lần sau dùng lại tệp này."""
import json, os, sys, time, urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
G = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [G + '/../thuvien']
import cbor
F = G + '/du-lieu/tom_tat.json'; CUOI = 14398093; SO = 1000; out = []
def ghi(*a): s = ' '.join(map(str, a)); print(s, flush=True); out.append(s)
def goi(p, d=None):
    r = urllib.request.Request('https://api.koios.rest/api/v1/' + p, json.dumps(d).encode() if d else None, {'accept': 'application/json', 'content-type': 'application/json', 'user-agent': 'python'})
    for lan in range(6):
        try: return json.load(urllib.request.urlopen(r, timeout=60))
        except OSError:
            if lan == 5: raise
            time.sleep(2 ** lan)
ds = lambda x: list(getattr(x, 'gt', x) or [])
def rdm(r): return [tuple(k) for k in r] if isinstance(r, dict) else [(x[0], x[1]) for x in r or []]
def ra(o):
    """(đầu ra trả cho khóa?, datum gắn trực tiếp hoặc None)"""
    a, d = (o[0], o.get(2)) if isinstance(o, dict) else (o[0], None); return a[0] >> 4 in (0, 2, 4, 6), d[1].gt if d and d[0] == 1 else None
def tom_tat(h):
    t, w, co, _ = cbor.giai(bytes.fromhex(h))[0]; k = rdm(w.get(5)); vao = [bytes(x[0]) for x in ds(t[0])]; rt = [(a[0] >> 4 == 15, v) for a, v in (t.get(5) or {}).items()]
    nhan = [bytes(d) for kh, d in map(ra, t[1]) if kh and d]
    return dict(muc=dict(Counter(x[0] for x in k)), rut0=sum(kb and v == 0 for kb, v in rt), rut_kb=sum(kb for kb, _ in rt), khoa_datum=len(nhan), nhan=sum(any(v in d for v in vao) for d in nhan))
if not os.path.exists(F):
    k = goi(f'blocks?block_height=lte.{CUOI}&order=block_height.desc&limit={SO}&select=hash,block_height,block_time')
    def lo(i): return [tom_tat(x['cbor']) for x in goi('block_tx_cbor', {'_block_hashes': [x['hash'] for x in k[i:i + 10]]})]
    with ThreadPoolExecutor(3) as p: r = [x for y in p.map(lo, range(0, len(k), 10)) for x in y]
    os.makedirs(G + '/du-lieu', exist_ok=True); json.dump({'khoi': [k[-1]['block_height'], k[0]['block_height']], 'gio': [k[-1]['block_time'], k[0]['block_time']], 'tx': r}, open(F, 'w'))
d = json.load(open(F)); T = lambda s: time.strftime('%d/%m/%Y %H:%M:%S', time.gmtime(s)); X = d['tx']; K = [x for x in X if x['muc']]
TEN = {'0': 'tiêu', '1': 'đúc', '2': 'chứng chỉ', '3': 'rút thưởng', '4': 'bỏ phiếu', '5': 'đề xuất'}
ghi('khối', *d['khoi'], '|', T(d['gio'][0]), 'đến', T(d['gio'][1]), 'UTC'); ghi('giao dịch:', len(X), '| có redeemer:', len(K))
ghi('giao dịch có ít nhất một redeemer thuộc mục đích:', ', '.join(f'{t} {sum(m in x["muc"] for x in K)}' for m, t in TEN.items()))
n = Counter(x['muc'].get('0', 0) for x in K); ghi('số đầu vào khóa bằng kịch bản Plutus mỗi giao dịch:', ', '.join(f'{a}: {n[a]}' for a in sorted(n)))
ghi('từ 2 đầu vào kịch bản trở lên:', sum(x['muc'].get('0', 0) > 1 for x in K), '| trong đó có rút thưởng 0 bằng kịch bản:', sum(x['muc'].get('0', 0) > 1 and x['rut0'] > 0 for x in K))
ghi('rút thưởng bằng tài khoản kịch bản:', sum(x['rut_kb'] > 0 for x in K), '| trong đó có lượng rút bằng 0:', sum(x['rut0'] > 0 for x in K))
ghi('có đầu ra trả cho khóa mang datum gắn trực tiếp:', sum(x['khoa_datum'] > 0 for x in K), '| datum chứa mã giao dịch của một đầu vào:', sum(x['nhan'] > 0 for x in K))
open(G + '/ket-qua/mang_chinh.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
