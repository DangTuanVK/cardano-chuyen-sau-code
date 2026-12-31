#!/usr/bin/env python3
"""Nút cắt phần đầu của mempool để tạo khối: giao dịch lớn theo số byte kịch bản tham chiếu, giao dịch nhỏ trả phí cao đứng sau.
Chạy: python3 cat_khoi.py <thư mục chưa tồn tại>  -> ket-qua/cat_khoi.txt   (khoảng 40 giây)
Số slot khác nhau giữa các lần chạy."""
import glob, os, sys, time
G = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [G, G + '/../thuvien']
import bech32, cbor
from gd import hat, tap, vao, goi, ma_gd, ghi_tep, kich_thuoc, gon, h224, H
from phi import phi_bac
from mang import Mang, Loi
out = []
def ghi(*a): s = ' '.join(map(str, a)); print(s, flush=True); out.append(s)
KHOI = 1024 * 1024

def khoi_cua(d):
    """Mọi khối của nút: slot -> (mã giao dịch theo thứ tự trong khối, số byte thân khối khai trong header)."""
    r = {}; D = d + '/node-data/node1/db'
    for t in glob.glob(D + '/immutable/*.chunk') + glob.glob(D + '/volatile/*.dat'):
        b = open(t, 'rb').read(); i = 0
        while i < len(b):
            try: x, j = cbor.giai(b, i)
            except (IndexError, ValueError): break
            k = cbor.cat(b, cbor.cat(b, i)[1][0]); r[x[1][0][0][1]] = [H(b[p:q]).hex() for p, q in cbor.cat(b, k[1][0])], x[1][0][0][6]; i = j
    return r

with Mang(sys.argv[1]) as m:
    d = m.d; an, k1 = bech32.giai(m.vi[1])[1], hat(m.khoa(1)); pp = m.cli('conway', 'query', 'protocol-parameters', js=True); a, b, r = pp['txFeePerByte'], pp['txFeeFixed'], pp['minFeeRefScriptCostPerByte']
    def nop(tx): m.tx('submit', '--tx-file', ghi_tep(tx, d + '/t'))
    def cho(tx):
        for _ in range(400):
            if m.utxo(ma_gd(tx) + '#0'): return
            time.sleep(.1)
        raise Loi('không vào khối')
    # 13 đầu ra mang kịch bản 15365 byte, và 13 đầu ra 40 ADA làm nguồn tiền độc lập
    kb = [2, [[0, h224(bytes([i % 256, i // 256]))] for i in range(480)]]; n = len(cbor.ma(kb)); e = m.tien(1); v, s = vao(e), m.utxo(e)[e]['value']['lovelace']; ds = []
    for i in range(13):
        s -= 30000 + 80000000; t = goi({0: tap([v]), 1: [[an, s], {0: an, 1: 80000000, 3: cbor.Tag(24, cbor.ma([0, kb]))}], 2: 30000}, [k1]); nop(t); v = [bytes.fromhex(ma_gd(t)), 0]; ds.append([v[0], 1])
    t = goi({0: tap([v]), 1: [[an, 40000000]] * 13 + [[an, s - 13 * 40000000 - 30000]], 2: 30000}, [k1]); nop(t); cho(t); nguon = [[bytes.fromhex(ma_gd(t)), i] for i in range(13)]
    ghi('kịch bản:', n, 'byte; mỗi giao dịch L tham chiếu 13 đầu ra:', 13 * n, 'byte kịch bản; giới hạn của khối:', KHOI, '->', KHOI // (13 * n), 'giao dịch L mỗi khối')

    def dung(i, lon, them):
        ro = {18: tap(ds)} if lon else {}; R = phi_bac(13 * n, r) if lon else 0
        t = goi({0: tap([nguon[i]]), 1: [[an, 30000000]], 2: 10000000, **ro}, [k1]); f = a * kich_thuoc(t) + b + R + them
        t = goi({0: tap([nguon[i]]), 1: [[an, 40000000 - f]], 2: f, **ro}, [k1]); return t, f
    # thứ tự gửi: L1..L6, N1, L7..L11, N2; phần phí thêm tăng dần theo thứ tự đến
    ds_gd = []; j = l = 0
    for ten in ['L'] * 6 + ['N'] + ['L'] * 5 + ['N']:
        l += ten == 'L'; t, f = dung(j, ten == 'L', 100000 * j if ten == 'L' else 9000000); ds_gd.append((f'{ten}{l if ten == "L" else 1 + (j > 6)}', t, f)); j += 1
    x = m.cli('query', 'tip', js=True)['block']
    while m.cli('query', 'tip', js=True)['block'] == x: time.sleep(.02)
    t0 = time.time(); ghi('\nthứ tự gửi (tên, byte tính vào mempool, phí, thời gian chờ của lệnh gửi)')
    for ten, t, f in ds_gd:
        t1 = time.time(); nop(t); i = m.cli('conway', 'query', 'tx-mempool', 'info', js=True); ghi(f'  {ten:<4}{kich_thuoc(t) + 4:>5}{f:>10}{time.time() - t1:7.2f} s; đang chứa {i["numberOfTxs"]} giao dịch, {i["sizeInBytes"]} byte, lúc {time.time() - t0:.2f} s')
    for _, t, _ in ds_gd: cho(t)
    time.sleep(.5); ten = {ma_gd(t): (x, f) for x, t, f in ds_gd}; ghi('\ncác khối chứa những giao dịch này')
    for sl, (g, kt) in sorted(khoi_cua(d).items()):
        g = [ten[x] for x in g if x in ten]
        if g: L = sum(x[0][0] == 'L' for x in g); ghi(f'  slot {sl}: {" ".join(x[0] for x in g)}; thân khối {kt} byte; kịch bản tham chiếu {L * 13 * n} byte, còn trống {KHOI - L * 13 * n}; tổng phí {sum(x[1] for x in g)}')
open(G + '/ket-qua/cat_khoi.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
