#!/usr/bin/env python3
"""Giao dịch lồng (CIP-0118) trên mạng Dijkstra: chuyển token mà không có ADA trả phí, cân bằng theo lô, các lỗi của SUBLEDGERS, UTXOW, UTXO.
Chạy: python3 long.py <thư mục chưa tồn tại>  -> ket-qua/long.txt   (khoảng 20 giây)"""
from chung import *
from collections import Counter
AN, BINH, CUONG = map(Khoa, ('an', 'binh', 'cuong')); CS = AN.chinh_sach; FOO = b'FOO'; ghi = Ghi('long')

def gia_tri(x):
    """Giá trị trong đầu ra (số nguyên hoặc [ADA, {chính sách: {tên: lượng}}]) -> Counter."""
    if isinstance(x, int): return Counter({'ADA': x})
    return Counter({'ADA': x[0], **{t.decode(): q for ts in x[1].values() for t, q in ts.items()}})
def muc(than, utxo):
    """(tiêu, tạo) của một mức: đầu vào, rút thưởng bên trái; đầu ra, phí, gửi thẳng bên phải."""
    tieu, tao = Counter(), Counter()
    for h, i in than[VAO].gt: tieu += gia_tri(utxo[h.hex(), i])
    for _, x in than[RA]: tao += gia_tri(x)
    tao += Counter({'ADA': than.get(PHI, 0) + sum(than.get(GUI, {}).values())}); tieu += Counter({'ADA': sum(than.get(RUT, {}).values())})
    return tieu, tao
def hieu(t): return ', '.join(f'{t[0][k] - t[1][k]:+d} {k}' for k in ('ADA', 'FOO') if t[0][k] != t[1][k]) or '0'

with Mang14(sys.argv[1]) as m:
    dau_ra = [(AN.dc, [3 * ADA, {CS: {FOO: 100}}])] + [(BINH.dc, 100 * ADA)] * 12
    M = m.vi_dau(dau_ra, khoa=[AN], duc={CS: {FOO: 100}}, nc={1: tap([AN.chinh])}); UTXO = {(M, i + 1): x for i, (_, x) in enumerate(dau_ra)}
    I = lambda k: vao(f'{M}#{k}'); P = 400000; ra = [[BINH.dc, 100 * ADA - P]]
    c_an = con({VAO: tap([I(1)]), RA: [[CUONG.dc, [1500000, {CS: {FOO: 60}}]], [AN.dc, [1500000, {CS: {FOO: 30}}]]]}, [AN])
    dinh = {VAO: tap([I(2)]), RA: [[BINH.dc, [100 * ADA - P, {CS: {FOO: 10}}]]], PHI: P, CON: tap([c_an])}
    a, b = muc(c_an[0], UTXO), muc(dinh, UTXO); tong = a[0] + b[0], a[1] + b[1]
    ghi('An có 3 ADA và 100 FOO, muốn chuyển 60 FOO cho Cường và trả công 10 FOO; Bình có 100 ADA, trả phí.')
    ghi(f'  tiêu - tạo của giao dịch con: {hieu(a)}; của giao dịch đỉnh: {hieu(b)}; của cả lô: {hieu(tong)}')
    dau = lambda k, **them: {VAO: tap([I(k)]), RA: ra, PHI: P, **them}; ca = lambda *c: tap(list(c)); G_ = lambda t, *k: goi(t, [x.hat for x in k or (BINH,)])
    tra = lambda k, **kk: con({VAO: tap([I(k)]), RA: [[BINH.dc, 100 * ADA]], **{int(n[1:]): v for n, v in kk.items()}}, [BINH]); T = lambda c: {**dau(2), CON: c}
    ghi('\nCác lỗi (mỗi dòng: phép thử, phản ứng của nút):'); c3 = tra(3); r3 = vao(ma_con(c3) + '#0')
    ghi.thu(m, 'lô không cân bằng (thiếu 10 FOO)', 'ValueNotConservedUTxO', G_(T(ca(c_an))), cho=False)
    ghi.thu(m, 'giao dịch con không có chữ ký', 'SubMissingVKeyWitnessesUTXOW', G_({**dinh, CON: ca([c_an[0], {}, None])}), cho=False)
    ghi.thu(m, 'hai giao dịch con cùng tiêu một đầu ra', ('SubBadInputsUTxO', 'ValueNotConservedUTxO'), G_({**dinh, CON: ca(c_an, con({VAO: tap([I(1)]), RA: [[AN.dc, 3 * ADA]]}, [AN]))}), cho=False)
    ghi.thu(m, 'giao dịch đỉnh và con cùng tiêu một đầu ra', 'BadInputsUTxO', G_(T(ca(tra(2)))), cho=False)
    ghi.thu(m, 'con thứ hai tiêu đầu ra của con thứ nhất', ('BadInputsUTxO', 'ValueNotConservedUTxO'), G_(T(ca(c3, con({VAO: tap([r3]), RA: [[BINH.dc, 100 * ADA]]}, [BINH])))), cho=False)
    ghi.thu(m, 'giao dịch đỉnh tiêu đầu ra của con', ('BadInputsUTxO', 'ValueNotConservedUTxO'), G_({VAO: tap([I(2), r3]), RA: [[BINH.dc, 200 * ADA - P]], PHI: P, CON: ca(c3)}), cho=False)
    ghi.thu(m, 'giao dịch con có trường phí (khóa 2)', 'DeserialiseFailure: Unknown field key 2', G_(T(ca(tra(3, _2=0)))), cho=False)
    ghi.thu(m, 'giao dịch con có thế chấp (khóa 13)', 'DeserialiseFailure: Unknown field key 13', G_(T(ca(tra(3, _13=tap([I(4)]))))), cho=False)
    ghi.thu(m, 'lồng hai mức (khóa 23 trong con)', 'DeserialiseFailure: Unknown field key 23', G_(T(ca(tra(3, _23=ca(tra(4)))))), cho=False)
    ghi.thu(m, 'giao dịch con không có đầu vào', 'SubInputSetEmptyUTxO', G_(T(ca(con({VAO: tap([]), RA: []})))), cho=False)
    ghi.thu(m, 'giao dịch con hết hạn', 'SubOutsideValidityIntervalUTxO', G_(T(ca(tra(3, _3=1)))), cho=False)
    can = {tuple(CUONG.cred): None}
    ghi.thu(m, 'con đòi khóa của Cường làm guard, đỉnh không khai', 'MissingRequiredGuards', G_(T(ca(tra(3, _24=can)))), cho=False)
    ghi.thu(m, 'đỉnh khai guard, thiếu chữ ký của Cường', 'MissingVKeyWitnessesUTXOW', G_({**T(ca(tra(3, _24=can))), GUARD: tap([CUONG.cred])}), cho=False)
    ghi.thu(m, 'như trên, có datum cho guard là khóa', 'BearerClosed', G_({**T(ca(tra(3, _24={tuple(CUONG.cred): 5}))), GUARD: tap([CUONG.cred])}, BINH, CUONG), cho=False)
    ghi('\nCác lô được nhận:')
    ghi.thu(m, 'đỉnh khai guard và có chữ ký của Cường', None, G_({**T(ca(tra(3, _24=can))), GUARD: tap([CUONG.cred])}, BINH, CUONG))
    x = G_({**dinh, VAO: tap([I(5)])}); N = ghi.thu(m, 'chuyển token, Bình trả phí thay An', None, x)
    for ten, r in (('đỉnh #0 (Bình)', N + '#0'), ('con #0 (Cường)', ma_con(c_an) + '#0'), ('con #1 (An)', ma_con(c_an) + '#1')):
        v = m.utxo(r)[r]['value']; ghi(f'  {ten}: {v["lovelace"] / ADA:g} ADA, {v[CS.hex()]["464f4f"]} FOO; mã giao dịch {r[:8]}…')
    ghi(f'  giao dịch con {len(cbor.ma(c_an))} byte trong lô {len(x)} byte; phí tối thiểu cho cả lô 44*{len(x) - 1} + 155381 = {44 * (len(x) - 1) + 155381} lovelace, đã trả {P}')
    lo = {VAO: tap([I(6)]), RA: ra, PHI: P}
    n1 = len(G_(lo)); n2 = len(G_({**lo, CON: ca(tra(7))})); n3 = len(G_({**lo, CON: ca(tra(7), tra(8))}))
    ghi(f'  giao dịch một đầu vào, một đầu ra: {n1} byte; thêm một con như thế: {n2}; thêm hai con: {n3}')
    ghi.thu(m, 'phí một lovelace dưới mức tối thiểu', 'FeeTooSmallUTxO', G_({VAO: tap([I(6)]), RA: [[BINH.dc, 100 * ADA - 44 * (n2 - 1) - 155380]], PHI: 44 * (n2 - 1) + 155380, CON: ca(tra(7))}), cho=False)
    ghi.thu(m, 'phí đúng bằng mức tối thiểu', None, G_({VAO: tap([I(6)]), RA: [[BINH.dc, 100 * ADA - 44 * (n2 - 1) - 155381]], PHI: 44 * (n2 - 1) + 155381, CON: ca(tra(7))}))
ghi.het()
