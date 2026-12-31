#!/usr/bin/env python3
"""Lỗi của pha 1 và lỗi gom ngữ cảnh: mọi trường hợp dưới đây bị từ chối mà không mất thế chấp, kể cả khi cờ = false.
Chạy: python3 loi_pha_1.py <thư mục chưa tồn tại>  -> ket-qua/loi_pha_1.txt   (khoảng 40 giây)"""
import sys
from chung import *
ghi = Ghi('loi_pha_1'); F = ADA
with Mang(sys.argv[1], epoch=4000) as m:
    b = Ban(m); an = b.an
    DUNG = {1: kb('(lam d (lam r (lam c (con unit ()))))', nn=1), 2: kb('(lam d (lam r (lam c (con unit ()))))', nn=2), 3: kb('(lam c (con unit ()))')}
    HD = H(cbor.ma(1764)); trong = [1, cbor.Tag(24, cbor.ma(1764))]
    ds = [[an, 10 * ADA]] + [{0: dc_kb(DUNG[n]), 1: 5 * ADA, 2: [0, HD]} for n in (1, 2, 3)] + [{0: dc_kb(DUNG[n]), 1: 5 * ADA} for n in (1, 2, 3)] \
         + [{0: dc_kb(DUNG[1]), 1: 5 * ADA, 2: trong}, {0: an, 1: 3 * ADA, 3: cbor.Tag(24, cbor.ma([2, DUNG[2][1]]))}, {0: an, 1: 2 * ADA, 2: trong}, {0: dc_kb(DUNG[2]), 1: 5 * ADA, 2: trong}, {0: dc_kb(CBH), 1: 5 * ADA}]
    i = b.chuan_bi(ds); X = lambda *n: tap([vao(f'{i}#{j}') for j in n]); R = {(0, 0): [0, DU]}
    def thu(ten, o, n, rdm=R, dat=None, kbs=None, them={}, ra=4 * ADA, hop_le=True, **k):
        t = goi_kb({0: X(o), 1: [[an, ra]], 2: F, 13: X(0), **them}, [b.k], b.mh, rdm, [DUNG[n]] if kbs is None else kbs, dat=dat, hop_le=hop_le, **k)
        e = b.gui(t); ghi(f'    {ten}\n        ' + (ten_loi(e) if e else 'nhận')); return e
    ghi('[1] Datum'); thu('V2, đầu ra chỉ có mã băm datum, không kèm datum', 2, 2); thu('V3, đầu ra chỉ có mã băm datum, không kèm datum', 3, 3)
    thu('V2, đầu ra không có gì về datum', 5, 2); thu('kèm datum không ai cần', 2, 2, dat=[1764, 7])
    thu('V3, đầu ra không có gì về datum', 6, 3, hop_le=False); ghi('\n[2] Redeemer và kịch bản'); thu('thiếu redeemer', 6, 3, rdm={}, tv=b'\0' * 32); thu('thừa redeemer cho một lần đúc không có', 6, 3, rdm={**R, (1, 0): [0, DU]})
    thu('không kèm kịch bản', 6, 3, kbs=[], nn=[3]); thu('V2, kịch bản đọc từ đầu ra được tham chiếu, datum gắn trực tiếp', 10, 2, kbs=[], nn=[2], them={18: X(8)}, hop_le=False)
    ghi('\n[3] Mã toàn vẹn kịch bản'); sai = {**b.mh, 'PlutusV3': [b.mh['PlutusV3'][0] + 1] + b.mh['PlutusV3'][1:]}
    e = thu('tính với mô hình chi phí V3 lệch một hệ số', 6, 3, tv=toan_ven(R, None, [3], sai)); ghi('        đúng ra phải là', toan_ven(R, None, [3], b.mh).hex()[:16], '| dạng byte nút gửi kèm có trong lỗi:', 'ExpectedScriptIntegrity' in str(e) or 'SJust "' in str(e))
    ghi('\n[4] Ngữ cảnh không dựng được (CollectErrors)')
    thu('V1, đầu vào có datum gắn trực tiếp', 7, 1); thu('V1, tham chiếu một đầu ra có datum gắn trực tiếp', 1, 1, dat=[1764], them={18: X(9)})
    thu('V1, tham chiếu một đầu ra có kịch bản đính kèm', 1, 1, dat=[1764], them={18: X(8)}, hop_le=False)
    thu('V2, giao dịch có khoản đóng góp ngân khố', 2, 2, dat=[1764], them={22: ADA}, ra=3 * ADA); thu('V3, giao dịch có khoản đóng góp ngân khố', 6, 3, them={22: ADA}, ra=3 * ADA, hop_le=False)
    thu('V3, một đầu ra vừa bị tiêu vừa được tham chiếu', 6, 3, them={18: X(6)}); thu('V1, đầu vào có datum gắn trực tiếp, cờ = false', 7, 1, hop_le=False)
    ghi('\n[5] Khoảng hiệu lực'); s = m.cli('query', 'tip', js=True)['slot']; gh = json.load(open(m.d + '/shelley-genesis.json')); cs = 3 * gh['securityParam'] / gh['activeSlotsCoeff']
    ghi(f'    epoch {gh["epochLength"]} slot, 3k/f = {cs:.0f} slot, slot hiện tại nằm trong epoch', s // gh['epochLength'], '| cờ = false để giao dịch qua pha gom ngữ cảnh vẫn không vào khối')
    for x in (2000, 6000, 10 ** 9): thu(f'kịch bản V3, cận trên = slot hiện tại + {x}', 6, 3, them={3: s + x}, hop_le=False)
    e = m.tien(1); A = m.utxo(e)[e]['value']['lovelace']; t = goi({0: tap([vao(e)]), 1: [[an, A - F]], 2: F, 3: s + 10 ** 9}, [b.k]); e = b.gui(t); ghi('    không có kịch bản, cận trên = slot hiện tại + 1000000000\n        ' + (ten_loi(e) if e else 'nhận'))
ghi.luu()
