#!/usr/bin/env python3
"""Đầu ra khóa ở địa chỉ kịch bản với datum sai khuôn dạng: bên bán thử TraLai để trả tiền cho bên mua. So bản khai datum Option<Don> với bản ép kiểu tường minh.
Chạy: python3 datum_hong.py <thư mục chưa tồn tại>  -> ket-qua/datum_hong.txt   (khoảng 30 giây)"""
from nen import *
ghi = Ghi('datum_hong')
with Mang(sys.argv[1], epoch=4000) as m:
    b = San(m); han = b.gio(3000); g = don(CHO, han); f = g.gt
    def sua(i, x): y = list(f); y[i] = x; return C(0, *y)
    CA = [('đúng khuôn dạng', g), ('không có datum', None), ('han_giao là chuỗi byte', sua(3, b'\x01')), ('thiếu trường cuối', C(0, *f[:-1])), ('thừa một trường', C(0, *f, 7)),
          ('trang_thai có thẻ 5', sua(5, C(5))), ('thẻ ngoài cùng là 1', C(1, *f)), ('khóa trọng tài dài 5 byte', sua(2, b'chi-5')), ('khóa trọng tài là số', sua(2, 7)), ('thoi_kiem âm', sua(4, -1))]
    KB = ('goc', 'ep-kieu'); th = [(d, n) for _, d in CA for n in KB]; RD = [('TraLai', TRA_LAI), ('TraLai thừa một trường', C(2, 1)), ('thẻ 7, không có hành động nào', Tag(1280, [])), ('số nguyên 2', 2)]
    vs = b.mo([{0: dc_kb(BT[n]), 1: 10 * ADA, **({2: dt(d)} if d is not None else {})} for d, n in th + [(g, 'goc')] * len(RD)], so_vi=30, moi=20 * ADA); s = b.slot(); kq = []
    def thu(v, n, rd):
        t = b.tx([(v, rd)], [{0: VI['An'], 1: 10 * ADA, 2: dt(tc(v))}, [b.an, 19 * ADA]], ADA, (s - 5, s + 500), ['Bình'], [BT[n]]); e = b.gui(t); return 'nhận' if e is None else 'từ chối, ' + ten_loi(e)
    for (_, n), v in zip(th, vs): kq.append(thu(v, n, TRA_LAI))
    ghi(f'[1] Hành động TraLai, datum khác nhau. Bản ép kiểu dài {len(BT["ep-kieu"][1])} byte, bản gốc {len(BT["goc"][1])} byte')
    for i, (ten, _) in enumerate(CA): ghi(f'    {ten:<28}Option<Don>: {kq[2 * i]:<52} ép kiểu: {kq[2 * i + 1]}')
    ghi('[2] Datum đúng, redeemer khác nhau, bản gốc')
    for (ten, r), v in zip(RD, vs[len(th):]): ghi(f'    {ten:<32}{thu(v, "goc", r)}')
ghi.luu()
