#!/usr/bin/env python3
"""Kịch bản Plutus thật trong 246 giao dịch mạng chính của ch03/du-lieu/giao_dich.json: kích thước, loại nút, hàm dựng sẵn, đơn vị thực thi.
Chạy: python3 mang_chinh.py   (lần đầu tải các giao dịch chứa kịch bản tham chiếu về du-lieu/tham_chieu.json qua Koios, chỉ đọc)
-> ket-qua/mang_chinh.txt"""
import hashlib, json, os, sys, time, urllib.request
from collections import Counter
from statistics import median
G = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [G, G + '/../thuvien']
import cbor, uplc
F = G + '/du-lieu/tham_chieu.json'; out = []
MH = json.load(open(G + '/mo_hinh_v3.json')); PM, PC, MM, MC = (MH[k] for k in ('price_mem', 'price_step', 'max_tx_ex_mem', 'max_tx_ex_steps'))
def ghi(*a): s = ' '.join(map(str, a)); print(s); out.append(s)
def tap(x): return getattr(x, 'gt', x) or []
def goi(p, d):
    r = urllib.request.Request('https://api.koios.rest/api/v1/' + p, json.dumps(d).encode(), {'accept': 'application/json', 'content-type': 'application/json', 'user-agent': 'python'})
    for lan in range(6):
        try: return json.load(urllib.request.urlopen(r, timeout=40))
        except OSError:
            if lan == 5: raise
            time.sleep(2 ** lan)
d = json.load(open(G + '/../ch03/du-lieu/giao_dich.json')); txs = [cbor.giai(bytes.fromhex(x))[0] for x in d['tx']]
tc = [(i.hex(), n) for t in txs for i, n in tap(t[0].get(18)) + ([list(x) for x in tap(t[0][0])] if 5 in t[1] else [])]
if not os.path.exists(F):
    ma, c = sorted({i for i, _ in tc}), {}
    for i in range(0, len(ma), 10): c.update((x['tx_hash'], x['cbor']) for x in goi('tx_cbor', {'_tx_hashes': ma[i:i + 10]})); time.sleep(.2)
    os.makedirs(G + '/du-lieu', exist_ok=True); json.dump(c, open(F, 'w'))
nguon = {k: cbor.giai(bytes.fromhex(v))[0][0][1] for k, v in json.load(open(F)).items()}
kb = {}                                                                 # băm -> (ngôn ngữ, byte)
def them(nn, b): kb[hashlib.blake2b(bytes([nn]) + b, digest_size=28).hexdigest()] = (nn, b)
for t in txs:
    for k, nn in ((3, 1), (6, 2), (7, 3)):
        for b in tap(t[1].get(k)): them(nn, b)
for i, n in set(tc):
    o = nguon.get(i, []); o = o[n] if n < len(o) else None
    if isinstance(o, dict) and 3 in o:
        nn, b = cbor.giai(o[3].gt)[0]
        if nn: them(nn, b)
ghi('khối', *d['khoi'], '| giao dịch:', len(txs), '| có redeemer:', sum(5 in t[1] for t in txs), '| giao dịch chứa đầu vào hoặc đầu vào tham chiếu đã tải:', len(nguon))
ghi('kịch bản Plutus khác nhau:', len(kb), Counter(f'V{nn}' for nn, _ in kb.values()))
nut, ham, pb, cuoi, hs = Counter(), Counter(), Counter(), [], Counter(); co = Counter()
for h, (nn, b) in sorted(kb.items()):
    f = cbor.giai(b)[0]
    try: v, m = uplc.giai(f)
    except uplc.ChuaHoTro as e: ghi('  ', h[:12], f'V{nn}', len(b), 'byte: bỏ qua,', e); continue
    n, ds, hh = 0, [m], set()
    while ds:
        x = ds.pop(); nut[x[0]] += 1; n += 1; ds += uplc.con_truc_tiep(x)
        if x[0] == 'builtin': ham[x[1]] += 1; hh.add(x[1])
        if x[0] == 'con': hs[uplc.in_kieu(x[1])] += 1
    for x in hh: co[x] += 1
    pb[(f'V{nn}', '.'.join(map(str, v)))] += 1; cuoi.append((len(b), n, h[:12], f'V{nn}', uplc.ma(v, m) == f, uplc.dong(m)))
ghi('phiên bản Plutus Core:', dict(pb)); L = [x[0] for x in cuoi]
ghi('giải mã được:', len(cuoi), '| mã hóa lại trùng byte gốc:', sum(x[4] for x in cuoi), '| hạng đóng:', sum(x[5] for x in cuoi))
ghi('kích thước byte: nhỏ nhất', min(L), ', trung vị', median(L), ', lớn nhất', max(L), '| số nút: trung vị', median(x[1] for x in cuoi), ', lớn nhất', max(x[1] for x in cuoi), '| tổng byte / tổng nút:', round(sum(L) / sum(nut.values()), 3))
N = sum(nut.values()); ghi('loại nút:', ', '.join(f'{k} {v} ({100 * v / N:.1f}%)' for k, v in nut.most_common())); ghi('kiểu hằng:', dict(hs.most_common()))
ghi('hàm dựng sẵn (số lần xuất hiện trong mã / số kịch bản có dùng):', ', '.join(f'{k} {v}/{co[k]}' for k, v in ham.most_common(20))); ghi('số hàm khác nhau:', len(ham))
ex = [[v[-1] for v in (r.values() if isinstance(r, dict) else r)] for t in txs if (r := t[1].get(5))]
mem, cpu = [sum(x[0] for x in e) for e in ex], [sum(x[1] for x in e) for e in ex]
ghi('đơn vị thực thi khai trong', len(ex), 'giao dịch,', sum(map(len, ex)), 'redeemer')
for ten, a, h in (('mem', mem, MM), ('cpu', cpu, MC)): ghi(f'  {ten} mỗi giao dịch: trung vị {median(a)}, lớn nhất {max(a)} ({100 * max(a) / h:.1f}% hạn mức)')
ty = [c / m for m, c in zip(mem, cpu)]; ghi('  cpu/mem: nhỏ nhất', round(min(ty)), ', trung vị', round(median(ty)), ', lớn nhất', round(max(ty)), '; tỷ lệ hai hạn mức', round(MC / MM), '; tỷ lệ của một bước máy', 160)
ghi('  giao dịch dùng tỷ lệ hạn mức mem cao hơn cpu:', sum(m / MM > c / MC for m, c in zip(mem, cpu)), 'trên', len(ex))
p = sorted(PM * m + PC * c for m, c in zip(mem, cpu)); ghi('  phí thực thi (lovelace): trung vị', round(median(p)), ', lớn nhất', round(p[-1]))
open(G + '/ket-qua/mang_chinh.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
