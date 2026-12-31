#!/usr/bin/env python3
"""Kiểm giao dịch thật của mạng chính: mã giao dịch và mọi chữ ký khóa, tính lại từ byte gốc.
Chạy: python3 mang_chinh.py          đúng các khối trong sách; lần đầu tải về du-lieu/giao_dich.json
      python3 mang_chinh.py tai      tải lại các giao dịch của những khối gần nhất qua Koios (chỉ đọc)
-> ket-qua/mang_chinh.txt"""
import hashlib, json, os, sys, urllib.request
from collections import Counter
G = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [G, G + '/../thuvien']
import cbor, ed25519 as ed
from dia_chi import giai_ma
U = 'https://api.koios.rest/api/v1/'; F = G + '/du-lieu/giao_dich.json'; out = []
def ghi(*a): s = ' '.join(map(str, a)); print(s); out.append(s)
def goi(p, d=None):
    r = urllib.request.Request(U + p, json.dumps(d).encode() if d else None, {'accept': 'application/json', 'content-type': 'application/json', 'user-agent': 'python'})
    return json.load(urllib.request.urlopen(r, timeout=40))
def H(b): return hashlib.blake2b(b, digest_size=32).digest()
if 'tai' in sys.argv or not os.path.exists(F):
    k = goi('blocks?' + ('offset=20' if 'tai' in sys.argv else 'block_height=lte.14398093') + '&order=block_height.desc&limit=20&select=hash,block_height,block_time'); tx = goi('block_txs', {'_block_hashes': [x['hash'] for x in k]})
    ma = [x['tx_hash'] for x in tx][:100]; c = [x for i in range(0, len(ma), 10) for x in goi('tx_cbor', {'_tx_hashes': ma[i:i + 10]})]
    os.makedirs(G + '/du-lieu', exist_ok=True); json.dump({'khoi': [k[-1]['block_height'], k[0]['block_height']], 'lay_luc': k[0]['block_time'],
               'tx': [[x['tx_hash'], x['cbor']] for x in c]}, open(F, 'w'))
d = json.load(open(F)); ghi('khối', *d['khoi'], '| số giao dịch:', len(d['tx']))
dung = sum_ky = ok_ky = the = dai = nho = chuan = 0; kieu = Counter()
for ma, h in d['tx']:
    b = bytes.fromhex(h); (i, j), (k, l) = cbor.cat(b)[:2]; than = b[i:j]; gt, wit = cbor.giai(than)[0], cbor.giai(b, k)[0]
    dung += H(than).hex() == ma; dai += H(cbor.ma(gt)).hex() != ma; the += isinstance(gt[0], cbor.Tag)
    ds = wit.get(0, []); ds = ds.gt if isinstance(ds, cbor.Tag) else ds
    for vk, sg in ds: sum_ky += 1; ok_ky += ed.kiem(vk, H(than), sg)
    for r in gt[1]: a = r[0]; kieu[giai_ma(a)[0]] += 1
ghi('H(byte gốc của thân) khớp mã giao dịch:', dung)
ghi('mã hóa lại bằng cbor.ma cho mã khác:', dai); ghi('tập đầu vào có thẻ 258:', the)
ghi('chữ ký khóa: ', ok_ky, 'đúng /', sum_ky)
ghi('kiểu địa chỉ của đầu ra:', dict(sorted(kieu.items(), key=lambda x: str(x[0]))), 'tổng', sum(kieu.values()))
open(G + '/ket-qua/mang_chinh.txt', 'w').write('\n'.join(out) + '\n')
