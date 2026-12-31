#!/usr/bin/env python3
"""Đơn ký quỹ có token chứng nhận (them/chung_nhan.ak): mở đơn đúng và sai, đơn giả, vòng đời, và biến thể không đòi đốt token.
Chạy: python3 chung_nhan.py <thư mục chưa tồn tại>  -> ket-qua/chung_nhan.txt   (khoảng 1 phút; cần them.json do them.py tạo)"""
from nen import *
from gd import kich_thuoc
ghi = Ghi('chung_nhan'); TH = {k: (3, bytes.fromhex(v)) for k, v in json.load(open(G7 + '/them.json')).items()}
def ten(v): return H(b'\xd8\x79\x9f' + cbor.ma(v[0]) + cbor.ma(v[1]) + b'\xff')    # tên token: băm của tham chiếu hạt giống; hàm serialiseData ghi trường của Constr bằng mảng không xác định độ dài
def MO(v): return C(0, tc(v))
DONG = C(1); V = 50 * ADA
with Mang(sys.argv[1], epoch=4000) as m:
    b = San(m); K, KD = TH['chung_nhan'], TH['khong_dot']; vs = b.mo([[b.an, 60 * ADA]] * 30 + [{0: dc_kb(K), 1: V, 2: dt(don(DA_GIAO(b.gio(5)), b.gio(5)))}], so_vi=40)
    gia, hat = vs[-1], vs[:-1]; s = b.slot(); xa, cu = b.gio(s + 3000), b.gio(5); kh = (s - 5, s + 600)
    lech = b.lech                                                              # cardano-cli đổi slot ra thời gian lệch so với nút vài trăm mili giây
    def o(k, d, tk, v=V): return {0: dc_kb(k), 1: [v, {bam_kb(k): tk}] if tk else v, 2: dt(d)}
    def bao(chu, e, tx=None):
        ghi(f'    {chu:<58}{"nhận" if e is None else "từ chối, " + ten_loi(e)}' + (f' | {kich_thuoc(tx)} byte' if tx else ''))
    def dv(chu, t): ghi(f'      đơn vị thực thi của {chu}:', *(f'{x} mem {y} cpu;' for x, y in b.don_vi(t)), kich_thuoc(t), 'byte')
    def mo(d, k=K, chu=None, tk=None, hat_khai=None, v=V, do=False, them={}):
        """Mở một đơn; vi là hạt giống, trả phí luôn."""
        h = hat.pop(); hk = hat_khai or h; tk = tk or {ten(hk): 1}; ra = [{**o(k, d, tk, v), **them}, [b.an, 60 * ADA - v - ADA]]
        t = b.tx([], ra, ADA, kbs=[k], them={9: {bam_kb(k): tk}}, rdm_them={(1, 0): [MO(hk), [5000000, 2000000000]]}, vi=(h, 60 * ADA))
        if do: dv('mint', t)
        e = b.gui(t, True) if chu is None else b.gui(t)
        if chu: bao(chu, e)
        assert chu or e is None, e; return [bytes.fromhex(ma_gd(t)), 0], ten(hk)
    ghi('[1] Mở đơn'); d0 = don(CHO, xa)
    don1 = mo(d0, do=True); don2 = mo(don(CHO, cu)); ghi('    hai đơn đúng: nhận')
    def D(i, x): r = list(d0.gt); r[i] = x; return Tag(121, r)
    mo(don(DA_GIAO(cu), xa), chu='trạng thái đầu là DaGiao, hạn kiểm đã qua'); mo(D(4, -1), chu='thoi_kiem âm'); mo(D(2, b'12345'), chu='khóa trọng tài dài 5 byte')
    mo(D(2, KH['An']), chu='trọng tài trùng bên mua'); mo(D(3, b'abc'), chu='han_giao là chuỗi byte'); mo(d0, chu='tên token lấy từ một hạt giống không bị tiêu', hat_khai=hat[0])
    mo(d0, chu='tên token băm từ bản mã hóa ghi trước số trường', tk={H(cbor.ma(tc(hat[-1]))): 1}); mo(d0, chu='đúc hai token', tk={ten(hat[-1]): 2}); mo(d0, chu='đính kèm kịch bản vào đơn', them={3: Tag(24, cbor.ma([3, TH['khoa'][1]]))})
    def buoc(chu, k, v, hd, ra, khoang=kh, ky=(), dot=None, do=False, ra_do=None):
        """Một bước tiêu đơn; dot: tên token bị đốt."""
        P = bam_kb(k); vi = b.lay(); r = {(1, 0): [DONG, [3000000, 1000000000]]} if dot else None
        bu = sum(x[1][0] if isinstance(x, list) else 2 * ADA for x in ra if isinstance(x, list) or isinstance(x[1], list) and x[1][0] == 2 * ADA)   # ADA đi kèm token bị chuyển ra ngoài
        lam = lambda ra: b.tx([(v, hd)], ra + [[b.an, vi[1] - ADA - bu]], ADA, khoang, ky, [k], {9: {P: {dot: -1}}} if dot else None, rdm_them=r, vi=vi)
        if do: dv(chu.lstrip('*'), lam(ra_do or ra))
        t = lam(ra); e = b.gui(t, chu.startswith('*')); bao(chu.lstrip('*'), e); return [bytes.fromhex(ma_gd(t)), 0]
    ghi('[2] Đơn giả ở đúng địa chỉ, trạng thái DaGiao đã quá hạn kiểm, không có token: tạo được (không chạy kịch bản)')
    buoc('HetKiem trên đơn giả', K, gia, HET_KIEM, [{0: VI['Bình'], 1: V, 2: dt(tc(gia))}])
    ghi('[3] Vòng đời của một đơn thật'); v, n = don1; hk = b.gio(kh[1]) + 5000
    dg = lambda x, tk={n: 1}: o(K, don(DA_GIAO(x), xa), tk)
    tra = lambda a, v: {0: VI[a], 1: V, 2: dt(tc(v))}
    buoc('Giao, token bị chuyển sang ví của Mai', K, v, GIAO, [dg(hk, None), [b.an, [2 * ADA, {bam_kb(K): {n: 1}}]]], ky=['Bình'])
    v1 = buoc('*Giao, token ở lại đơn', K, v, GIAO, [dg(hk)], ky=['Bình'], do=True, ra_do=[dg(hk + lech)])
    buoc('Nhan, token chuyển sang ví của Bình, không đốt', K, v1, NHAN, [tra('Bình', v1), [b.an, [2 * ADA, {bam_kb(K): {n: 1}}]]], ky=['An'])
    buoc('*Nhan, đốt token', K, v1, NHAN, [tra('Bình', v1)], ky=['An'], dot=n, do=True)
    v, n2 = don2; buoc('*Huy, đốt token', K, v, HUY, [tra('An', v)], dot=n2, do=True)
    ghi('[4] Biến thể không đòi đốt token: An lấy token thật và gắn vào một đơn giả'); v, n = mo(d0, KD); P = bam_kb(KD)
    w = buoc('*Nhan, token về ví của An', KD, v, NHAN, [{0: VI['An'], 1: [2 * ADA, {P: {n: 1}}]}, tra('Bình', v)], ky=['An'])
    vi = b.lay(); gd = goi({0: tap(sorted([w, vi[0]])), 1: [o(KD, don(DA_GIAO(cu), xa, mua='Bình', ban='An'), {n: 1}, 10 * ADA), [b.an, vi[1] + 2 * ADA - 10 * ADA - ADA]], 2: ADA}, [b.k, HAT['An']])
    bao('đơn giả DaGiao quá hạn, mang token thật', b.gui(gd, True)); g = [bytes.fromhex(ma_gd(gd)), 0]
    buoc('*HetKiem trên đơn giả', KD, g, HET_KIEM, [{0: VI['An'], 1: 10 * ADA, 2: dt(tc(g))}], dot=n)
ghi.luu()
