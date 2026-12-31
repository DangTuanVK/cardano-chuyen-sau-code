#!/usr/bin/env python3
"""Đổi một tham số của quy tắc và quan sát hệ quả: hai mạng cục bộ chỉ khác maxTxSize, cùng một giao dịch gửi 5 ADA.
Chạy: python3 phuluc/sua_luat.py <tiền tố thư mục chưa tồn tại> [cỡ tối đa, mặc định 220]  -> phuluc/ket-qua/sua_luat.txt   (khoảng 45 giây)"""
import json, os, re, sys
G = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [G + '/../thuvien']
from mang import Loi, Mang
co = int(sys.argv[2]) if len(sys.argv) > 2 else 220; out = []
def ghi(s): print(s, flush=True); out.append(s)
for i, gh in enumerate((None, co)):
    if gh: os.environ['THAMSO'] = json.dumps({'maxTxSize': gh})
    with Mang(f'{sys.argv[1]}{i}') as m:
        ghi(f"== maxTxSize = {m.cli('conway', 'query', 'protocol-parameters', js=True)['maxTxSize']}")
        t = m.d + '/t'; v = m.tien(1); con = m.utxo(v)[v]['value']['lovelace'] - 5_000_000 - 1000
        m.tx('build-raw', '--tx-in', v, '--tx-out', m.vi[2] + '+5000000', '--tx-out', f'{m.vi[1]}+{con}', '--fee', 1000, '--out-file', t); tep, ma = m.ky(t, 1)
        ghi(f"giao dịch dài {len(json.load(open(tep))['cborHex']) // 2} byte, phí 1000 lovelace")
        try: m.gui(tep, ma); ghi('nút nhận, giao dịch vào khối')
        except Loi as e: ghi('nút từ chối: ' + ' '.join(re.sub(r'\x1b\[[0-9;]*m', '', str(e)).split())[:400])
os.makedirs(G + '/ket-qua', exist_ok=True); open(G + '/ket-qua/sua_luat.txt', 'w').write('\n'.join(out) + '\n')
