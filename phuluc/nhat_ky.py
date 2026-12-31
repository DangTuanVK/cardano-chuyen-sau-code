#!/usr/bin/env python3
"""Bật nhật ký mức Debug cho vài nhánh sự kiện của nút, gửi một giao dịch 5 ADA và in các sự kiện quanh lúc gửi.
Chạy: python3 phuluc/nhat_ky.py <thư mục chưa tồn tại> [nhánh ...]   (mặc định: Mempool)  -> phuluc/ket-qua/nhat_ky.txt
Mỗi dòng: thời gian từ lúc gửi (ms), số luồng Haskell, tên sự kiện, phần đầu của dữ liệu."""
import json, os, re, sys, time
from collections import Counter
from datetime import datetime, timezone
G = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [G + '/../ch10']
from nut import Nut
ns = sys.argv[2:] or ['Mempool']; out = []
def ghi(s): print(s, flush=True); out.append(s)
def bat(c):
    T = c['Configuration']['HermodTracing']['TraceOptions']
    for x in list(T):
        if x.startswith(tuple(ns)): del T[x]                       # tên cụ thể hơn được ưu tiên, nên phải bỏ
    for x in ns: T[x] = {'severity': 'Debug', 'detail': 'DNormal'}
with Nut(sys.argv[1], epoch=1000, slot=.5, cong=4211) as m:
    m.sua('configuration.yaml', bat); m.chay(); m.cho(lambda t: t.get('block', 0) >= 2)
    k = lambda n: f'{m.d}/utxo-keys/utxo{n}/utxo.'; a, b = (m.cli('address', 'build', '--payment-verification-key-file', k(n) + 'vkey') for n in (1, 2)); t = m.d + '/t'
    u = m.cli('query', 'utxo', '--address', a, '--output-json', js=True); v = max(u, key=lambda x: u[x]['value']['lovelace'])
    m.cli('conway', 'transaction', 'build', '--tx-in', v, '--tx-out', b + '+5000000', '--change-address', a, '--out-file', t)
    m.cli('conway', 'transaction', 'sign', '--tx-body-file', t, '--signing-key-file', k(1) + 'skey', '--out-file', t + '.ky')
    t0 = time.time(); m.cli('conway', 'transaction', 'submit', '--tx-file', t + '.ky'); d = m.dinh()['block']; m.cho(lambda x: x['block'] >= d + 2); time.sleep(.5); sk = []
    for l in open(m.nk):
        if l.startswith('{'):
            x = json.loads(l); g = datetime.strptime(x['at'][:26].rstrip('Z'), '%Y-%m-%dT%H:%M:%S.%f').replace(tzinfo=timezone.utc).timestamp()
            if g >= t0 and x['ns'].startswith(tuple(ns)): sk.append((1000 * (g - t0), x['sev'], x['thread'], x['ns'], re.sub(r'[0-9a-f]{40,}', lambda y: y[0][:8] + '..', json.dumps(x['data']))))
    ghi(f'nhánh {", ".join(ns)}: {len(sk)} sự kiện sau khi gửi')
    for g, se, lu, n, dl in sk[:40]: ghi(f'{g:8.1f} ms {se:<7} luồng {lu:>4}  {n:<34} {dl[:110]}')
    for n, c in Counter(x[3] for x in sk).most_common(): ghi(f'{c:4} {n}')
os.makedirs(G + '/ket-qua', exist_ok=True); open(G + '/ket-qua/nhat_ky.txt', 'w').write('\n'.join(out) + '\n')
