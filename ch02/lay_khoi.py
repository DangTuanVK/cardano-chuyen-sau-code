#!/usr/bin/env python3
"""Lấy khối gốc và nonce của epoch từ mạng cục bộ đang chạy (code/mang/mang.sh, nên đặt KES=100).
Chạy: python3 lay_khoi.py <thư mục mạng>  -> du-lieu/khoi.json (tối đa một khối cho mỗi chu kỳ KES)
Chỉ giữ các khối đã vào kho bất biến của epoch hiện tại, vì nút trả nonce của epoch hiện tại."""
import glob, json, os, struct, subprocess, sys
D = sys.argv[1]; G = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, G + '/../thuvien')
import cbor
def cli(*a):
    m = dict(os.environ, CARDANO_NODE_SOCKET_PATH=D + '/socket/node1/sock', CARDANO_NODE_NETWORK_ID='42')
    return json.loads(subprocess.run(['cardano-cli', 'conway', 'query', *a], check=True, capture_output=True, text=True, env=m).stdout)
g = json.load(open(D + '/shelley-genesis.json')); dinh = cli('tip'); ps = cli('protocol-state')
dau_epoch = dinh['slot'] - dinh['slotInEpoch']; K = g['slotsPerKESPeriod']; ra = {}
def them(b):                                          # b: [kỷ nguyên, khối]
    e, k = cbor.giai(b)[0]; s = k[0][0][1]
    if dau_epoch <= s <= dinh['slot']: ra.setdefault(s // K, {'slot': s, 'ky_nguyen': e, 'cbor': b.hex()})
for t in sorted(glob.glob(D + '/node-data/node1/db/immutable/*.chunk') + glob.glob(D + '/node-data/node1/db/volatile/*.dat')):
    b = open(t, 'rb').read(); i = 0
    while i < len(b):
        j = cbor.giai(b, i)[1]; them(b[i:j]); i = j
os.makedirs(G + '/du-lieu', exist_ok=True)
json.dump({'epoch': dinh['epoch'], 'nonce': ps['epochNonce'], 'slotsPerKESPeriod': K, 'maxKESEvolutions': g['maxKESEvolutions'],
           'activeSlotsCoeff': g['activeSlotsCoeff'], 'khoi': [ra[k] for k in sorted(ra)]}, open(G + '/du-lieu/khoi.json', 'w'), indent=1)
print('epoch', dinh['epoch'], 'số khối', len(ra), 'chu kỳ KES', sorted(ra))
