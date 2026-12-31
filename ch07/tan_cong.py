#!/usr/bin/env python3
"""Tấn công các biến thể có lỗ hổng của hợp đồng ký quỹ; cùng một giao dịch được thử với bản gốc.
Chạy: python3 tan_cong.py <thư mục chưa tồn tại>  -> ket-qua/tan_cong.txt   (khoảng 40 giây)"""
from nen import *
ghi = Ghi('tan_cong')
CAC = ('khong-nhan', 'nhieu-vao', 'huy-can-tren', 'giao-can-duoi', 'uy-thac', 'bo-datum', 'khieu-nai-can-duoi')
with Mang(sys.argv[1], epoch=4000) as m:
    b = San(m); s = b.slot(); xa, cu = b.gio(s + 3000), b.gio(5); V = 50 * ADA
    def o(k, d, v=V): return {0: dc_kb(k), 1: v, 2: dt(d)}
    ds = {}; ra = []
    def dat(ten, *x): ds[ten] = (len(ra), len(x)); ra.extend(x)
    for t in CAC:
        for n in ('goc', t):
            K = BT[n]; han = cu if t == 'khong-nhan' else xa
            if t == 'khieu-nai-can-duoi': x = [o(K, don(DA_GIAO(b.gio(s + 60)), xa))]
            else: x = [o(K, don(CHO, han))] * (2 if t in ('khong-nhan', 'nhieu-vao') else 1)
            dat((t, n), *x)
    CHO_KB = {g: ap_tham_so(kich_ban('cho.cho.spend'), C(int(g))) for g in (False, True)}; hang = C(0, KH['Bình'], V)
    for g in (False, True):
        for n in ('mot-vao', 'goc'):
            for hai in (False, True): dat(('cho', g, n, hai), o(BT[n], don(CHO, xa)), o(CHO_KB[g], hang, 2 * ADA))
    vs = b.mo(ra, so_vi=40); lay = lambda k: vs[ds[k][0]:sum(ds[k])]
    def thu(t, n, hd, tra, khoang, ky, chu=''):
        v = lay((t, n)); e = b.gui(tx := b.tx([(x, hd) for x in v], tra(BT[n], v), ADA, khoang, ky, [BT[n]]))
        ghi(f'    {"bản gốc" if n == "goc" else "bản hở ":<9}: {"NHẬN" + chu if e is None else "từ chối, " + ten_loi(e)}'); return e is None, bytes.fromhex(ma_gd(tx))
    def cap(t, dau, *a, **k):
        ghi(dau); return [thu(t, n, *a, **k) for n in ('goc', t)]
    mai = lambda x: [b.an, x]
    b.cho_slot(s + 80); s = b.slot(); kh = (s - 5, s + 400)
    cap('khong-nhan', '[1] Hai đơn 50 ADA quá hạn của An; Mai hủy cả hai, chỉ trả An một lần, lấy 50 ADA', HUY, lambda K, v: [{0: VI['An'], 1: V, 2: dt(tc(v[0]))}, mai(V + 59 * ADA)], kh, [])
    d1 = don(DA_GIAO(b.gio(kh[1]) + 5000), xa)
    cap('nhieu-vao', '[2] Bình báo giao hai đơn giống nhau, chỉ tạo lại một đầu ra, lấy 50 ADA', GIAO, lambda K, v: [o(K, d1), [VI['Bình'], V], mai(59 * ADA)], kh, ['Bình'])
    xa_hon = (s - 5, s + 3100)
    cap('huy-can-tren', '[3] An hủy trước hạn giao bằng cận trên đặt xa', HUY, lambda K, v: [{0: VI['An'], 1: V, 2: dt(tc(v[0]))}, mai(59 * ADA)], xa_hon, [])
    lui = (s - 60, s + 400); d2 = don(DA_GIAO(b.gio(lui[0]) + 5000), xa)
    r = cap('giao-can-duoi', '[4] Bình báo giao với cận dưới lùi về quá khứ, hạn kiểm 5 giây đã hết ngay khi vào khối', GIAO, lambda K, v: [o(K, d2), mai(59 * ADA)], lui, ['Bình'])
    if r[1][0]:
        K = BT['giao-can-duoi']; w = [r[1][1], 0]; e = b.gui(b.tx([(w, HET_KIEM)], [{0: VI['Bình'], 1: V, 2: dt(tc(w))}, mai(59 * ADA)], ADA, (s - 5, s + 400), [], [K])); ghi('    bước sau, HetKiem ngay lập tức:', 'NHẬN' if e is None else ten_loi(e))
    d3 = don(DA_GIAO(b.gio(kh[1]) + 5000), xa); SK = lambda K: b'\x10' + bam_kb(K) + KH['Bình']   # địa chỉ có phần thanh toán là kịch bản, phần ủy thác là khóa của Bình
    cap('uy-thac', '[5] Bình báo giao và gắn khóa ủy thác của mình vào đầu ra tiếp nối', GIAO, lambda K, v: [{0: SK(K), 1: V, 2: dt(d3)}, mai(59 * ADA)], kh, ['Bình'])
    d4 = don(DA_GIAO(b.gio(5)), xa, mua='Bình')
    cap('bo-datum', '[6] Bình báo giao và thay bên mua bằng chính mình, hạn kiểm trong quá khứ', GIAO, lambda K, v: [o(K, d4), mai(59 * ADA)], kh, ['Bình'])
    cap('khieu-nai-can-duoi', '[7] An khiếu nại sau hạn kiểm bằng cận dưới lùi về quá khứ', KHIEU_NAI, lambda K, v: [o(K, don(TRANH, xa)), mai(59 * ADA)], (s - 60, s + 400), ['An'])
    ghi('[8] Một giao dịch vừa Nhan đơn ký quỹ của Bình, vừa mua món hàng 50 ADA của Bình ở chợ')
    for n in ('mot-vao', 'goc'):
        for g in (False, True):
            for hai in (False, True):
                k = ('cho', g, n, hai); a, c = lay(k); ra = lambda x: {0: VI['Bình'], 1: V, 2: dt(tc(x))}
                tr = [ra(a), ra(c)] if hai else [ra(c if n == 'mot-vao' else a)]      # một khoản: mang nhãn của bên có đòi nhãn
                e = b.gui(b.tx([(a, NHAN), (c, 0)], tr + [mai(V + 2 * ADA + 59 * ADA - V * len(tr))], ADA, kh, ['An'], [BT[n], CHO_KB[g]]))
                ghi(f'    ký quỹ {"đếm đầu vào" if n == "mot-vao" else "gắn nhãn":<12} chợ {"gắn nhãn" if g else "không nhãn":<11} trả Bình {len(tr)} lần: {"NHẬN" if e is None else "từ chối, " + ten_loi(e)}')
ghi.luu()
