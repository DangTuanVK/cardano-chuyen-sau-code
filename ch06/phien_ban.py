#!/usr/bin/env python3
"""Cùng một dạng giao dịch trên ba mạng ở phiên bản giao thức 9, 10 và 11: phần ngữ cảnh V3 về tiền cọc, và đầu ra vừa bị tiêu vừa được tham chiếu.
Chạy: python3 phien_ban.py <tiền tố thư mục chưa tồn tại>  -> ket-qua/phien_ban.txt   (khoảng 30 giây; ba mạng cùng lúc)"""
import sys
from concurrent.futures import ThreadPoolExecutor
from chung import *
from muc_dich import moi_ngu_canh
from ngu_canh import hien
import ed25519 as ed
HONG = kb('(lam c (error))'); DUNG = {2: kb('(lam d (lam r (lam c (con unit ()))))', nn=2), 3: kb('(lam c (con unit ()))')}
def chay(m):
    with m:
        b = Ban(m); an, F = b.an, ADA; pv = b.pp['protocolVersion']['major']; coc = b.pp['stakeAddressDeposit']; r = [f'giao thức {pv}']; D = [1, cbor.Tag(24, cbor.ma(1764))]
        i = b.chuan_bi([[an, 10 * ADA]] * 2 + [{0: dc_kb(HONG), 1: 5 * ADA, 2: D}] + [{0: dc_kb(DUNG[n]), 1: 5 * ADA, 2: D} for n in (2, 3)]); X = lambda *n: tap([vao(f'{i}#{j}') for j in n]); k = b'\x31' * 32; K = h224(ed.khoa_cong_khai(k))
        for ten, cc, them in (('đăng ký, loại 7', [7, [0, K], coc], -coc), ('đăng ký kèm ủy phiếu, loại 12', [12, [0, K], [2], coc], -coc)):
            t = goi_kb({0: X(2), 1: [[an, 4 * ADA + them]], 2: F, 4: tap([cc]), 13: X(0)}, [b.k, k], b.mh, {(0, 0): [0, DU]}, [HONG]); e = b.gui(t); d = moi_ngu_canh(e)
            r.append((ten, hien(d[0][2][0][2][5]) if d else ten_loi(e) or gon(e)[:200]))
        for n in (2, 3):
            t = goi_kb({0: X(n + 1), 1: [[an, 4 * ADA]], 2: F, 13: X(0), 18: X(n + 1)}, [b.k], b.mh, {(0, 0): [0, DU]}, [DUNG[n]], hop_le=False); e = b.gui(t)
            r.append((f'V{n}, đầu ra vừa tiêu vừa tham chiếu', ten_loi(e) + ('BabbageNonDisjointRefInputs' if 'NonDisjointRefInputs' in str(e) else '')))
        t = goi({0: X(1), 1: [[an, 9 * ADA]], 2: F, 18: X(1)}, [b.k]); e = b.gui(t); r.append(('không có kịch bản, đầu ra vừa tiêu vừa tham chiếu', 'BabbageNonDisjointRefInputs' if 'NonDisjointRefInputs' in str(e) else ten_loi(e) if e else 'nhận'))
        return r
if __name__ == '__main__':
    ghi = Ghi('phien_ban'); import time   # biến môi trường được đọc lúc mở mạng, nên ba mạng mở cách nhau 3 giây
    def mo(pv): time.sleep((pv - 9) * 3); os.environ['THAMSO'] = json.dumps({'protocolVersion': {'major': pv, 'minor': 0}}); return chay(Mang(f'{sys.argv[1]}{pv}', epoch=4000))
    with ThreadPoolExecutor(3) as ex: kq = list(ex.map(mo, (9, 10, 11)))
    for r in kq: ghi(r[0]); [ghi(f'    {a}: {c}') for a, c in r[1:]]
    ghi.luu()
