#!/usr/bin/env python3
"""Kịch bản hỏng và mất thế chấp: so sổ cái trước và sau, sau đó thử từng điều kiện của phần thế chấp.
Chạy: python3 the_chap.py <thư mục chưa tồn tại>  -> ket-qua/the_chap.txt   (khoảng 40 giây)"""
import re, sys, time
from chung import *
ghi = Ghi('the_chap'); F = ADA; TEN = b'can'
def chup(m, ds):
    u = m.cli('query', 'utxo', '--whole-utxo', '--output-json', js=True); s = m.cli('conway', 'query', 'ledger-state', '--output-json', js=True)['stateBefore']['esLState']['utxoState']
    return {k: (u[k]['value']['lovelace'] if k in u else '--') for k in ds} | {'phí': s['fees']}
with Mang(sys.argv[1], epoch=4000) as m:
    b = Ban(m); an, kbd, P = b.an, dc_kb(CBH), bam_kb(CBH); D = [1, cbor.Tag(24, cbor.ma(1764))]
    kr = [kbd, 5 * ADA]; DO = {0: kbd, 1: 5 * ADA, 2: D}
    i = b.chuan_bi([DO] * 3 + [[an, 10 * ADA]] * 2 + [[an, 1499999], [an, 1500000], kr, [an, ADA], [an, ADA], [an, ADA], [an, ADA], [an, 10 * ADA]])
    X = lambda *n: tap([vao(f'{i}#{j}') for j in n])
    def tx(r, hop_le=True, o=0, tc=(3,), them=(), don_vi=DU, ra=None):
        t = {0: X(o), 1: ra or [[an, 4 * ADA]], 2: F, 13: X(*tc), **dict(them)}
        if not tc: del t[13]
        return goi_kb(t, [b.k], b.mh, {(0, 0): [r, don_vi]}, [CBH], hop_le=hop_le)
    ghi(f'Kịch bản: {len(CBH[1])} byte, mã băm {P.hex()}; collateralPercentage = {b.pp["collateralPercentage"]}, maxCollateralInputs = {b.pp["maxCollateralInputs"]}')
    ghi('\n[1] Redeemer 41 với datum 1764, cờ hợp lệ = true')
    e = b.gui(tx(41)); ghi('   ', ten_loi(e)); a = tai_dung(e); ghi('    kèm theo: phiên bản giao thức', a[0], '| ngôn ngữ', a[1][0], '| đơn vị khai báo', a[3], '| số đối số', len(doi_so(e)))
    ghi('\n[2] Giao dịch đầy đủ, cờ = false, có đầu ra hoàn thế chấp (khóa 16) và tổng thế chấp (khóa 17), kèm đúc 1 token')
    F = ADA; than = {0: X(0), 1: [[an, 2 * ADA], [an, [2 * ADA, {P: {TEN: 1}}]]], 2: F, 9: {P: {TEN: 1}}, 13: X(3), 16: [an, 8500000], 17: 1500000}
    t = goi_kb(than, [b.k], b.mh, {(0, 0): [41, DU], (1, 0): [1, DU]}, [CBH], hop_le=False); j = ma_gd(t)
    ds = [f'{i}#0', f'{i}#3', f'{j}#0', f'{j}#1', f'{j}#2']; tr = chup(m, ds); e = b.gui(t); ghi('    trả lời khi gửi:', e or 'nhận')
    for _ in range(100):
        if m.utxo(j + '#2'): break
        time.sleep(.3)
    s = chup(m, ds); ten = ['đầu vào kịch bản', 'đầu vào thế chấp', 'đầu ra thường #0', 'đầu ra thường #1', 'đầu ra hoàn #2', 'quỹ phí']
    for n, k in zip(ten, [*ds, 'phí']): ghi(f'    {n:<18}{tr[k]:>10} -> {s[k]:>10}')
    e = b.gui(t); ghi('    gửi lại đúng giao dịch này:', ten_loi(e))
    ghi('\n[3] Cờ khai sai theo chiều ngược lại: redeemer 42, cờ = false'); ghi('   ', ten_loi(b.gui(tx(42, False, o=1, tc=(12,)))))
    ghi('\n[4] Điều kiện của phần thế chấp; redeemer 42, cờ = true, phí', F, '=> cần ít nhất', 150 * F // 100)
    # một đầu ra có token để dùng làm thế chấp
    tk = goi_kb({0: X(4), 1: [[an, [3 * ADA, {P: {TEN: 5}}]], [an, 10 * ADA - 3 * ADA - F]], 2: F, 9: {P: {TEN: 5}}, 13: X(6)}, [b.k], b.mh, {(1, 0): [1, DU]}, [CBH]); b.gui(tk, True); T = [vao(ma_gd(tk) + '#0')]
    def in_ra(ten, e):
        x = ten_loi(e) if e else 'nhận'
        for t in ('InsufficientCollateral', 'IncorrectTotalCollateralField', 'TooManyCollateralInputs'): x = x.replace(t, f'{t} ({so_lieu(e, t)})') if e else x
        if e and 'BabbageOutputTooSmallUTxO' in e: can = re.findall(r'Coin (\d+)', e.split('BabbageOutputTooSmallUTxO', 1)[1]); x += f' (đầu ra có {can[0]}, cần {can[1]})'
        ghi(f'    {ten}\n        {x}')
        if e and 'overspending' in e: ghi('        còn lại khi máy dừng:', re.sub(r'\\n[|]?', '', re.search(r'\{cpu.*?\}', e)[0]))
    def thu(ten, **k):
        k.setdefault('tc', (12,))
        x = {13: tap(T), **k.pop('phu', {})} if k.pop('token', 0) else k.pop('phu', {}); e = b.gui(tx(42, o=1, them=x.items(), **k))
        in_ra(ten, e)
    thu('thế chấp 1 499 999 (thiếu 1 lovelace)', tc=(5,))
    thu('không có trường thế chấp', tc=())
    thu('bốn đầu vào thế chấp', tc=(12, 8, 9, 10))
    thu('thế chấp là đầu ra khóa bằng kịch bản', tc=(7,))
    thu('có token, không có đầu ra hoàn', token=1)
    thu('có token, đầu ra hoàn thiếu token', token=1, phu={16: [an, 1500000]})
    thu('khóa 17 ghi 1 500 001, số dư thật 1 500 000', tc=(6,), phu={17: 1500001})
    thu('đầu ra hoàn 500 000, dưới mức tối thiểu', phu={16: [an, 500000]})
    thu('đơn vị thực thi khai báo vượt trần giao dịch', don_vi=[140000001, 1])
    thu('đơn vị thực thi khai báo quá ít cho kịch bản', don_vi=[1000, 1000000])
    thu('thế chấp 10 000 000, có đầu ra hoàn 8 500 001 (ròng thiếu 1 lovelace)', phu={16: [an, 8500001]})
    e = b.gui(tx(42, o=1, them={13: tap(T), 16: [an, [1500000, {P: {TEN: 5}}]]}.items())); in_ra('có token, đầu ra hoàn trả đủ token; thế chấp ròng 1 500 000', e)
    # đầu vào vừa là đầu vào thường vừa là thế chấp
    t = {0: X(2, 11), 1: [[an, 5 * ADA]], 2: F, 13: X(11, 12)}; r = sorted([vao(f'{i}#2'), vao(f'{i}#11')]).index(vao(f'{i}#2'))
    e = b.gui(goi_kb(t, [b.k], b.mh, {(0, r): [42, DU]}, [CBH])); in_ra('một đầu vào có mặt ở cả khóa 0 và khóa 13', e)
ghi.luu()
