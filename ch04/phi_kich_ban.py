#!/usr/bin/env python3
"""Phí theo bậc của kịch bản tham chiếu, đo bằng thông báo FeeTooSmallUTxO của nút.
Chạy: python3 phi_kich_ban.py <thư mục chưa tồn tại>  -> ket-qua/phi_kich_ban.txt"""
import os, re, sys, time
G = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [G, G + '/../thuvien']
import bech32, cbor
from gd import hat, tap, vao, goi, ma_gd, ghi_tep, kich_thuoc, gon, h224
from phi import phi_bac
from mang import Mang, Loi
out = []
def ghi(*a): s = ' '.join(map(str, a)); print(s, flush=True); out.append(s)
with Mang(sys.argv[1]) as m:
    an, k1 = bech32.giai(m.vi[1])[1], hat(m.khoa(1)); e = m.tien(1); v, s = vao(e), m.utxo(e)[e]['value']['lovelace']
    pp = m.cli('conway', 'query', 'protocol-parameters', js=True); a, b, r = pp['txFeePerByte'], pp['txFeeFixed'], pp['minFeeRefScriptCostPerByte']; ghi('a =', a, ', b =', b, ', giá mỗi byte kịch bản tham chiếu =', r)
    kb = [2, [[0, h224(bytes([i % 256, i // 256]))] for i in range(480)]]; K = cbor.ma(kb); n = len(K); ghi('kịch bản "một trong 480 khóa":', n, 'byte; cùng một kịch bản nằm trong 14 đầu ra'); ds = []
    ra = {0: an, 1: 80000000, 3: cbor.Tag(24, cbor.ma([0, kb]))}
    for i in range(14):
        F = 30000; t = goi({0: tap([v]), 1: [[an, s - F - 80000000], ra], 2: F}, [k1]); s -= F + 80000000; v = [bytes.fromhex(ma_gd(t)), 0]; ds.append([v[0], 1])
        m.tx('submit', '--tx-file', ghi_tep(t, m.d + '/t'))

    while not m.utxo(ma_gd(t) + '#0'): time.sleep(.2)
    ghi('  số  byte kịch bản  kích thước   phí nút đòi  phí tính tay  khớp')
    for j in range(15):
        t = goi({0: tap([v]), 1: [[an, s]], 2: 0, **({18: tap(ds[:j])} if j else {})}, [k1])
        try: m.tx('submit', '--tx-file', ghi_tep(t, m.d + '/t')); ghi(j, 'ĐƯỢC NHẬN')
        except Loi as x:
            x = gon(x); q = re.search(r'FeeTooSmallUTxO.*?supplied: Coin 0, expected: Coin (\d+)', x); g = a * kich_thuoc(t) + b + phi_bac(j * n, r)
            ghi(f'{j:>5}{j * n:>15}{kich_thuoc(t):>12}{q[1]:>14}{g:>14}  {int(q[1]) == g}' if q else f'{j:>5}{j * n:>15}{kich_thuoc(t):>12}  {x}')
    t = goi({0: tap([v, ds[1]]), 1: [[an, s + 80000000]], 2: 0, 18: tap(ds[:1])}, [k1])
    try: m.tx('submit', '--tx-file', ghi_tep(t, m.d + '/t'))
    except Loi as x: q = int(re.search(r'expected: Coin (\d+)', str(x))[1]); ghi('một đầu ra bị tiêu, một đầu ra được tham chiếu: nút đòi', q, ', trừ phần kích thước còn', q - a * kich_thuoc(t) - b, '= phí của', 2 * n, 'byte:', phi_bac(2 * n, r))
open(G + '/ket-qua/phi_kich_ban.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
