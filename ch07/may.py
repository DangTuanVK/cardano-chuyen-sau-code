#!/usr/bin/env python3
"""Máy trạng thái của đơn ký quỹ viết độc lập bằng Python: liệt kê các bước, xét khả năng thoát, và đối chiếu với kịch bản Aiken trên nút.
Chạy: python3 may.py <thư mục chưa tồn tại>  -> ket-qua/may.txt   (khoảng 30 giây)"""
from itertools import combinations
TT = ('ChoGiao', 'DaGiao', 'TranhChap')
HD = ('Giao', 'Nhan', 'TraLai', 'Huy', 'KhieuNai', 'HetKiem', 'PhanXu bán', 'PhanXu mua')
def buoc(tt, hd, qua_han):
    """(trạng thái, hành động, đã quá hạn của trạng thái chưa) -> (bên phải ký, kết quả); None nếu không có bước chuyển.
    Kết quả là trạng thái mới hoặc ('trả', bên nhận)."""
    if hd == 'Nhan': return 'An', ('trả', 'Bình')
    if hd == 'TraLai': return 'Bình', ('trả', 'An')
    if tt == 'ChoGiao':
        if hd == 'Giao' and not qua_han: return 'Bình', 'DaGiao'
        if hd == 'Huy' and qua_han: return None, ('trả', 'An')
    if tt == 'DaGiao':
        if hd == 'KhieuNai' and not qua_han: return 'An', 'TranhChap'
        if hd == 'HetKiem' and qua_han: return None, ('trả', 'Bình')
    if tt == 'TranhChap' and hd.startswith('PhanXu'): return 'Chi', ('trả', 'Bình' if hd.endswith('bán') else 'An')
def ket_cuc(tt, nhom):
    """Các bên nhận tiền có thể đạt được từ tt khi chỉ những bên trong nhom hành động (và bất kỳ ai gửi các bước không cần ký)."""
    ra, xet = set(), [tt]
    for t in xet:
        for h in HD:
            for q in (False, True):
                b = buoc(t, h, q)
                if b and (b[0] is None or b[0] in nhom):
                    if isinstance(b[1], tuple): ra.add(b[1][1])
                    elif b[1] not in xet: xet.append(b[1])
    return ra
if __name__ == '__main__':
    from nen import *
    ghi = Ghi('may'); ghi('[1] Bước chuyển: trạng thái, hành động, quá hạn -> bên ký, kết quả')
    for t in TT:
        for h in HD:
            for q in (False, True):
                b = buoc(t, h, q)
                if b: ghi(f'    {t:<10}{h:<12}{"sau hạn" if q else "trước hạn":<10} ký: {b[0] or "không ai":<9}-> {b[1] if isinstance(b[1], str) else "trả " + b[1][1]}')
    ghi('\n[2] Tiền có thể về ai, theo nhóm các bên chịu hành động')
    for t in TT:
        for n in range(4):
            for c in combinations(('An', 'Bình', 'Chi'), n): ghi(f'    {t:<10}{{{", ".join(c)}}}: {", ".join(sorted(ket_cuc(t, c))) or "kẹt"}')
    ghi('\n[3] Đối chiếu với nút: mỗi tổ hợp một giao dịch, đủ chữ ký và đầu ra của hành động đó')
    with Mang(sys.argv[1], epoch=4000) as m:
        b = San(m); K = BT['goc']; kd = dc_kb(K); s = b.slot(); xa, cu = b.gio(s + 3000), b.gio(5)
        th = [(t, h, q) for t in TT for h in HD for q in (False, True)]
        def tt(t, han): return {'ChoGiao': CHO, 'DaGiao': DA_GIAO(han), 'TranhChap': TRANH}[t]
        def don0(t, q): han = cu if q else xa; return don(tt(t, han), han)
        vs = b.mo([{0: kd, 1: 10 * ADA, 2: dt(don0(t, q))} for t, _, q in th], so_vi=len(th), moi=5 * ADA); s = b.slot(); kh = (s - 5, s + 600); hop = 0; nhan = 0
        MH = dict(zip(HD, (GIAO, NHAN, TRA_LAI, HUY, KHIEU_NAI, HET_KIEM, PHAN_XU(True), PHAN_XU(False))))
        KY = {'Giao': ['Bình'], 'Nhan': ['An'], 'TraLai': ['Bình'], 'Huy': [], 'KhieuNai': ['An'], 'HetKiem': [], 'PhanXu bán': ['Chi'], 'PhanXu mua': ['Chi']}
        VE = {'Nhan': 'Bình', 'TraLai': 'An', 'Huy': 'An', 'HetKiem': 'Bình', 'PhanXu bán': 'Bình', 'PhanXu mua': 'An'}
        for (t, h, q), v in zip(th, vs):
            d = don0(t, q)
            if h in VE: ra = {0: VI[VE[h]], 1: 10 * ADA, 2: dt(tc(v))}
            else: ra = {0: kd, 1: 10 * ADA, 2: dt(don(DA_GIAO(b.gio(kh[1]) + 5000) if h == 'Giao' else TRANH, cu if q else xa))}
            e = b.gui(b.tx([(v, MH[h])], [ra, [b.an, 4 * ADA]], ADA, kh, KY[h], [K], du=(200000, 100000000)))
            mh = buoc(t, h, q) is not None; assert e is None or 'FailedUnexpectedly' in e, e; nhan += e is None; hop += (e is None) == mh
            if (e is None) != mh: ghi('    LỆCH', t, h, q, 'mô hình', mh, '| nút', ten_loi(e) if e else 'nhận')
        ghi(f'    {len(th)} tổ hợp, nút nhận {nhan}, trùng mô hình {hop}')
    ghi.luu()
