#!/usr/bin/env python3
"""Tham số giao thức mạng chính và lịch sử đề xuất hard fork, đọc qua Koios -> ket-qua/tham_so.txt"""
import json, os, urllib.request
os.chdir(os.path.dirname(os.path.abspath(__file__)))
def get(q):
    r = urllib.request.Request('https://api.koios.rest/api/v1/' + q, headers={'accept': 'application/json', 'User-Agent': 'python-example'})
    return json.load(urllib.request.urlopen(r, timeout=30))
p = get('epoch_params?_epoch_no=677')[0]
out = [f'{k} = {p.get(k)}' for k in ('epoch_no', 'protocol_major', 'protocol_minor', 'min_fee_a', 'min_fee_b', 'max_block_size', 'max_tx_size', 'optimal_pool_count')]
for h in get('proposal_list?proposal_type=eq.HardForkInitiation'):
    out.append(' '.join(f'{k}={h.get(k)}' for k in ('proposed_epoch', 'ratified_epoch', 'enacted_epoch', 'dropped_epoch', 'expired_epoch')) + ' ' + json.dumps(h.get('proposal_description'))[:160])
print('\n'.join(out)); open('ket-qua/tham_so.txt', 'w').write('\n'.join(out) + '\n')
