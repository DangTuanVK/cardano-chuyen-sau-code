#!/usr/bin/env python3
"""Kiểm gộp bằng hai kịch bản (them/tach.ak): đo chi phí với n đơn, tấn công bản chọn đơn theo redeemer, ghép với hợp đồng khác.
Chạy: python3 gom_tach.py <thư mục chưa tồn tại>  -> ket-qua/gom_tach.txt   (khoảng 1 phút; cần them.json do them.py tạo)"""
from nen import *
from gd import kich_thuoc
ghi = Ghi('gom_tach'); NS = (1, 2, 5, 8, 12, 16, 20); TH = {k: (3, bytes.fromhex(v)) for k, v in json.load(open(G7 + '/them.json')).items()}
with Mang(sys.argv[1], epoch=4000) as m:
    b = San(m); DH, DC = TH['duyet_het'], TH['duyet_chon']; KH1, KH2 = (ap_tham_so(TH['khoa'], bam_kb(x)) for x in (DH, DC)); V = 10 * ADA; cu = b.gio(5); N = max(NS)
    ghi('byte: khóa', len(KH1[1]), '| duyệt', len(DH[1]), '| duyệt theo redeemer', len(DC[1]))
    CHO_KB = ap_tham_so(kich_ban('cho.cho.spend'), C(1)); hang = C(0, KH['Bình'], V)
    d = don(DA_GIAO(cu), cu); vs = b.mo([{0: dc_kb(k), 1: V, 2: dt(d)} for k in [KH1] * N + [KH2] * 2] + [{0: dc_kb(CHO_KB), 1: 2 * ADA, 2: dt(hang)}], so_vi=30, moi=20 * ADA)
    C2 = b.pp['stakeAddressDeposit']; vi = b.lay(); e = b.gui(goi({0: tap([vi[0]]), 1: [[b.an, vi[1] - ADA - 2 * C2]], 2: ADA, 4: tap([[0, [1, bam_kb(x)]] for x in (DH, DC)])}, [b.k]), True); assert e is None, e
    s = b.slot(); kh = (s - 5, s + 600); mn = b.pp['maxTxExecutionUnits']
    def lo(v, D, kbs, tr=None, rdm=0, du=None, vi=None, du_r=None, them_vao=(), bu=0):
        v = sorted(v); vi = vi or b.lay(); du = du or [mn['memory'] // (len(v) + 2), mn['steps'] // (len(v) + 2)]
        tr = tr if tr is not None else [{0: VI['Bình'], 1: V, 2: dt(tc(x))} for x in v]
        return b.tx([(x, 0) for x in v] + list(them_vao), tr + [[b.an, vi[1] - ADA + V * (len(v) - len(tr)) + bu]], ADA, kh, [], kbs, {5: {b'\xf0' + bam_kb(D): 0}}, du, {(3, 0): [rdm, du_r or du]}, vi)
    ghi('[1] n | mem, cpu, byte (khóa và duyệt đính kèm giao dịch) | mem của mỗi lần chạy khóa | mem của lần duyệt')
    for n in NS:
        t = lo(vs[:n], DH, [KH1, DH]); r = b.don_vi(t); ms = sorted(x for x, _ in r); ghi(f'{n:>3} | {sum(ms):>9} {sum(y for _, y in r):>11} {kich_thuoc(t):>6} | {sorted(set(ms[:-1]))} | {ms[-1]}')
    xc = sorted((y for _, y in r)); e = b.gui(lo(vs[:N], DH, [KH1, DH], du=[ms[-2], xc[-2]], du_r=[ms[-1], xc[-1]]), True); ghi('gửi thật 20 đơn:', 'nhận' if e is None else ten_loi(e))
    ghi('[2] Bản duyệt theo redeemer: Mai lấy tiền của hai đơn, redeemer chỉ một kịch bản không có mặt trong giao dịch')
    kc = lambda h: C(1, h)
    for chu, h in (('redeemer ghi đúng kịch bản khóa', bam_kb(KH2)), ('redeemer ghi một mã băm khác', bytes(28))):
        e = b.gui(lo(vs[N:N + 2], DC, [KH2, DC], tr=[], rdm=kc(h), du=[1000000, 500000000])); ghi(f'    {chu:<36}{"NHẬN" if e is None else "từ chối, " + ten_loi(e)}')
    ghi('[3] Trả hai đơn và mua một món ở chợ (gắn nhãn) trong cùng giao dịch, đủ ba khoản trả')
    w = vs[-1]
    don3 = b.mo([{0: dc_kb(KH1), 1: V, 2: dt(d)}] * 2, so_vi=10, moi=20 * ADA)
    for chu, them in (('chỉ trả hai đơn', ()), ('thêm món hàng ở chợ', ((w, 0),))):
        tr = [{0: VI['Bình'], 1: V, 2: dt(tc(x))} for x in sorted(don3) + [x for x, _ in them]]
        e = b.gui(lo(don3, DH, [KH1, DH] + [CHO_KB] * len(them), tr=tr, du=[1000000, 500000000], them_vao=them, bu=2 * ADA * len(them)) if them else lo(don3, DH, [KH1, DH], tr=tr, du=[1000000, 500000000]))
        ghi(f'    {chu:<36}{"nhận" if e is None else "từ chối, " + ten_loi(e)}')
        if e is None: don3 = b.mo([{0: dc_kb(KH1), 1: V, 2: dt(d)}] * 2, so_vi=10, moi=20 * ADA)
ghi.luu()
