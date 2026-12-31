#!/usr/bin/env python3
"""Ghép mô hình chi phí PlutusV3 của mạng chính: hình dạng hàm lấy ở kho plutus (biến thể E), thứ tự tham số ở V3/ParamName.hs, giá trị ở Koios.
Chạy: python3 mo_hinh.py  -> mo_hinh_v3.json, ket-qua/mo_hinh.txt (lần đầu tải tham số epoch hiện tại; các lần sau dùng lại mo_hinh_v3.json)"""
import copy, json, os, re, sys, urllib.request
from collections import Counter
G = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [G, G + '/../phuluc']
K = os.environ.get('KHO_PLUTUS', G + '/../../code-cardano/plutus'); F = G + '/mo_hinh_v3.json'; out = []
def ghi(*a): s = ' '.join(map(str, a)); print(s); out.append(s)
if os.path.exists(F): mh = json.load(open(F))
else:
    def goi(p): return json.load(urllib.request.urlopen(urllib.request.Request('https://api.koios.rest/api/v1/' + p, headers={'accept': 'application/json', 'user-agent': 'python'}), timeout=60))
    e = goi('tip')[0]['epoch_no']; d = goi(f'epoch_params?_epoch_no={e}')[0]; c = d['cost_models']; c = json.loads(c) if isinstance(c, str) else c
    mh = {'epoch': e, **{k: d[k] for k in ('protocol_major', 'max_tx_ex_mem', 'max_tx_ex_steps', 'max_block_ex_mem', 'max_block_ex_steps', 'price_mem', 'price_step')}, 'tham_so': c}
dung = {}
for t in ('builtinCostModelE', 'cekMachineCostsE'): dung.update(json.load(open(f'{K}/plutus-core/cost-model/data/{t}.json')))
ten = re.findall(r"^  (?:[=|] |  )(\w[\w']*'\w[\w']*)$", open(K + '/plutus-ledger-api/src/PlutusLedgerApi/V3/ParamName.hs').read(), re.M)
moi, khac = copy.deepcopy(dung), []
for t, v in zip(ten, mh['tham_so']['PlutusV3']):
    p = t[0].lower() + t[1:]; p = p.split("'"); x = moi
    for k in p[:-1]: x = x[k]
    if x[p[-1]] != v: khac.append((t, x[p[-1]], v))
    x[p[-1]] = v
co = {t[0].lower() + t.split("'")[0][1:] for t in ten[:len(mh['tham_so']['PlutusV3'])]}
mh['ham'] = {k: v for k, v in moi.items() if k in co}
json.dump(mh, open(F, 'w'), indent=0)
ghi('epoch', mh['epoch'], '| giao thức', mh['protocol_major'], '| số tham số:', {k: len(v) for k, v in mh['tham_so'].items()}, '| tên trong V3/ParamName.hs:', len(ten))
ghi('giới hạn giao dịch:', mh['max_tx_ex_mem'], 'mem,', mh['max_tx_ex_steps'], 'cpu | khối:', mh['max_block_ex_mem'], 'mem,', mh['max_block_ex_steps'], 'cpu | giá:', mh['price_mem'], 'lovelace/mem,', mh['price_step'], 'lovelace/cpu')
ghi('tham số mạng chính khác giá trị trong kho mã (biến thể E):', len(khac))
for t, a, b in khac: ghi('  ', t, a, '->', b)
ghi('hàm dựng sẵn có chi phí:', sum(not k.startswith('cek') for k in mh['ham']), '; trong kho nhưng chưa có trên mạng:', sorted(set(moi) - co))
m = [v for k, v in mh['ham'].items() if not k.startswith('cek')]
for t in ('cpu', 'memory'): ghi(f'dạng hàm {t}:', dict(Counter(x[t]['type'] for x in m).most_common()))
ghi('chi phí máy:', {k: (v['exBudgetCPU'], v['exBudgetMemory']) for k, v in mh['ham'].items() if k.startswith('cek')})
def gon(v): return v['type'] + ' ' + json.dumps(v['arguments']).replace('"', '')
for h in 'addInteger multiplyInteger equalsInteger lessThanEqualsInteger divideInteger ifThenElse appendByteString equalsByteString sha2_256 blake2b_256 verifyEd25519Signature equalsData serialiseData unIData headList mkCons'.split():
    ghi(f'{h}: cpu {gon(mh["ham"][h]["cpu"])} | mem {gon(mh["ham"][h]["memory"])}')
open(G + '/ket-qua/mo_hinh.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
