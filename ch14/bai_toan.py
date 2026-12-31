#!/usr/bin/env python3
"""Các con số tính tay của chương 14; phần tài khoản được đối chiếu với nút.
Chạy: python3 bai_toan.py <thư mục chưa tồn tại>  -> ket-qua/bai_toan.txt   (khoảng 20 giây)"""
from chung import *
import math
import leios, mithril
AN, BINH = Khoa('an'), Khoa('binh'); ghi = Ghi('bai_toan')

ghi('1. Tài khoản 6 ADA; con #0 rút 2, con #1 gửi 5, đỉnh rút r')
def lo(so_du, muc):
    """muc: [(rút, gửi)] theo thứ tự con, con, ..., đỉnh. Trả số dư mỗi mức thấy, số dư cuối, tổng rút có vượt số dư gốc không."""
    thay, s = [], so_du
    for r, g in muc: thay.append(s); s += g - r
    return thay, s, sum(r for r, _ in muc) > so_du
for r in (3, 5): t, s, v = lo(6, [(2, 0), (0, 5), (r, 0)]); ghi(f'  r = {r}: các mức thấy {t}; số dư cuối {s}; tổng rút {2 + r}, ' + ('vượt số dư gốc 6' if v else 'không vượt'))
with Mang14(sys.argv[1]) as m:
    A = lambda q: q * ADA; P = 400000; tk = AN.tk; ab = (BINH, AN)
    M = m.vi_dau([(BINH.dc, 100 * ADA)] * 8, cc=[[7, AN.cred, 2 * ADA]], khoa=[AN], coc=2 * ADA); I = lambda k: tap([vao(f'{M}#{k}')])
    du = lambda: m.cli('dijkstra', 'query', 'stake-address-info', '--address', bech32.ma('stake_test', tk), js=True)[0]['rewardAccountBalance'] / ADA
    ghi.thu(m, 'gửi 6 ADA', None, goi({VAO: I(1), PHI: P, RA: [[BINH.dc, A(94) - P]], GUI: {tk: A(6)}}, [BINH.hat]), sau=lambda: f'; số dư {du():g} ADA')
    c0 = con({VAO: I(2), RA: [[BINH.dc, A(102)]], RUT: {tk: A(2)}, KHOANG: {tk: [A(6), A(7)]}}, ab)
    c1 = con({VAO: I(3), RA: [[BINH.dc, A(95)]], GUI: {tk: A(5)}, KHOANG: {tk: [A(4), A(5)]}}, [BINH])
    dinh = lambda r: goi({VAO: I(4), PHI: P, RA: [[BINH.dc, A(100 + r) - P]], RUT: {tk: A(r)}, CON: tap([c0, c1]), KHOANG: {tk: [A(9), A(10)]}, KHOANG_DAU: {tk: [A(6), A(7)]}}, [k.hat for k in ab])
    ghi.thu(m, 'lô với r = 5', 'WithdrawalAmountsExceedingOriginalBalance', dinh(5), cho=False)
    ghi.thu(m, 'lô với r = 3, mỗi mức khai khoảng một ADA quanh giá trị trên', None, dinh(3), sau=lambda: f'; số dư {du():g} ADA')

ghi('\n2. Leios với L_hdr = 1 s, L_vote = 4 s, Delta_reapply = 1 s, Delta_RB = 5 s: L_diff >= Delta_EB^W + 1 - 5 - 3 - 4')
gs = leios.gs
for dw in (15, 20, 25):
    d = max(0, dw + 1 - 5 - 3 - 4); g = leios.cach(1000, 4000, d * 1000); p = 0.95 ** (g - 1)
    ghi(f'  Delta_EB^W = {dw} s: L_diff >= {d} s, khoảng cách {g} slot, xác suất chứng nhận {p:.4f}, trần {0.05 * (p * gs["txs"] + (1 - p) * leios.KHOI) / 1000:.1f} kB/s')

ghi('\n3. Mithril, phi_f = 0,2, m = 16948, k = 1944')
for w in (0.001, 0.01, 0.05): q = 1 - 0.8 ** w; ghi(f'  cổ phần {w:g}: phi = {q:.6f}, kỳ vọng {16948 * q:.2f} chỉ số thắng, P(không thắng chỉ số nào) = {(1 - q) ** 16948:.3g}')

ghi('\n4. Peras, trọng số B = 15 mỗi chứng chỉ, k = 2160, f = 0,05, U = 90')
v = 90 * 0.05; n = 2160 / (v + 15)
ghi(f'  mỗi vòng thêm {v:g} khối và 15 trọng số; phần biến động dài khoảng {n:.1f} vòng = {n * v:.0f} khối = {n * 90 / 3600:.2f} giờ; không chứng chỉ: 2160 khối = {2160 / 0.05 / 3600:.0f} giờ')
ghi.het()
