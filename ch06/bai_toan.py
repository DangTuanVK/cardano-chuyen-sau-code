#!/usr/bin/env python3
"""Các con số tính tay của chương 6: mức thế chấp, giá của một giao dịch dùng hết hạn mức, phần 'language views' của mã toàn vẹn.
Chạy: python3 bai_toan.py   -> ket-qua/bai_toan.txt   (không cần nút; tham số mạng chính đọc từ ../ch05/mo_hinh_v3.json)"""
from fractions import Fraction as Q
from math import ceil
from chung import *
from plutus import goc_ngon_ngu
ghi = Ghi('bai_toan'); MH = json.load(open(G + '/../ch05/mo_hinh_v3.json')); PM, PS = Q(str(MH['price_mem'])), Q(str(MH['price_step']))
phi = lambda mem, cpu: ceil(PM * mem + PS * cpu)
def can(f, tl=150): return -(-f * tl // 100)                                    # mức nhỏ nhất thỏa 100 * thế chấp >= tl * phí
ghi('[1] Giá thực thi ở hạn mức (mạng chính, epoch', str(MH['epoch']) + ')'); M, S, BM, BS = (MH[k] for k in ('max_tx_ex_mem', 'max_tx_ex_steps', 'max_block_ex_mem', 'max_block_ex_steps'))
for ten, a, b in (('giao dịch', M, S), ('khối', BM, BS)): ghi(f'    một {ten}: mem {a}, cpu {b}: {phi(a, b)} lovelace; thế chấp tương ứng ít nhất {can(phi(a, b))}')
ghi('    số giao dịch dùng hết hạn mức mà một khối chứa được:', min(BM // M, BS // S))
ghi('\n[2] Thế chấp cho phí 287613'); f = 287613; c = can(f); ghi(f'    150 * {f} = {150 * f}; mức nhỏ nhất {c}: 100 * {c} = {100 * c}; với {c - 1}: {100 * (c - 1)}, đạt: {100 * (c - 1) >= 150 * f}')
A = 5 * ADA; ghi(f'    đầu vào thế chấp {A}, đầu ra hoàn {A - c}; mất khi hỏng {c}, trả khi đạt {f}, chênh {c - f}')
ghi('\n[3] Phần language views với mô hình chi phí rút gọn [100, 1]'); mh = {f'PlutusV{n}': [100, 1] for n in (1, 2, 3)}
for ds in ([1], [2], [3], [1, 3]): ghi('    ' + ' và '.join(f'V{n}' for n in ds) + ':', goc_ngon_ngu(ds, mh).hex())
th = {n: goc_ngon_ngu([n], {f'PlutusV{n}': MH['tham_so'][f'PlutusV{n}']}) for n in (1, 2, 3)}
for n, b in th.items(): ghi(f'    mạng chính, V{n}: {len(b)} byte, bắt đầu bằng {b[:8].hex()}')
rdm = {(0, 0): [42, DU]}; ghi('    redeemer 42 với đơn vị', DU, ':', cbor.ma(rdm).hex()); ghi('    mã toàn vẹn với mô hình V3 rút gọn:', toan_ven(rdm, None, [3], mh).hex())
ghi('\n[4] Kỳ vọng khi kẻ tấn công gửi giao dịch hỏng dùng hết hạn mức'); gio = 86400 // 20
ghi(f'    trung bình {gio} khối mỗi ngày, mỗi khối 2 giao dịch: {gio * 2 * can(phi(M, S)) / 1e6:.0f} ADA mỗi ngày, chưa kể phí theo kích thước')
ghi('\n[5] Kịch bản tham chiếu hay kịch bản trong nhân chứng (44 lovelace mỗi byte giao dịch, 15 mỗi byte kịch bản tham chiếu)')
VAO = [bytes(32), 1]; dau_kb = lambda s: len(cbor.dau(2, s))
def nhan_chung(s): return len(cbor.ma({7: tap([bytes(s)])})) - 1                 # phần thêm vào ánh xạ nhân chứng
def tham_chieu(): return len(cbor.ma({18: tap([VAO])})) - 1                        # phần thêm vào thân giao dịch
def loi(s): return 44 * (nhan_chung(s) - tham_chieu()) - 15 * s
ghi(f'    trường 18 với một đầu vào: {tham_chieu()} byte; kịch bản 166 byte trong nhân chứng: {nhan_chung(166)} byte, 3025 byte: {nhan_chung(3025)} byte')
for s in (51, 52, 166, 3025, 16000): ghi(f'    s = {s}: phí giảm {loi(s)}')
ghi('    s nhỏ nhất có lợi:', next(s for s in range(1, 999) if all(loi(x) > 0 for x in range(s, 999))))
an = bytes(29); s = 3025; tren = lambda v: {0: an, 1: v, 3: cbor.Tag(24, cbor.ma([3, bytes(s)]))}; v = 10 ** 7
for _ in range(3): v = 4310 * (160 + len(cbor.ma(tren(v))))
ghi(f'    đầu ra giữ kịch bản {s} byte: {len(cbor.ma(tren(v)))} byte, khóa ít nhất {v} lovelace; phí đưa lên chuỗi {44 * len(cbor.ma(tren(v)))}, bù lại sau {-(-44 * len(cbor.ma(tren(v))) // loi(s))} lần dùng')
ghi('\n[6] Chân trời và thời gian trên mạng chính'); W, E, S0, T0 = 3 * 2160 * 20, 432000, 4492800, 1596059091; dinh = 207125112
ct = lambda s: S0 + E * -(-(s + 1 + W - S0) // E)
ghi(f'    vùng an toàn {W} slot; đỉnh {dinh}, chân trời {ct(dinh)}, cách {ct(dinh) - dinh} slot; slot đỉnh ứng với {T0 + dinh - S0} giây')
kc = [ct(s) - s for s in range(ct(dinh), ct(dinh) + E)]; ghi(f'    khoảng cách từ đỉnh tới chân trời trong một epoch: {min(kc)} đến {max(kc)} slot, tức {min(kc) / 3600:.1f} đến {max(kc) / 3600:.1f} giờ')
ghi.luu()
