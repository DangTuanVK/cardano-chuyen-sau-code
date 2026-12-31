#!/usr/bin/env python3
"""Trả n đơn quá hạn trong một giao dịch: mỗi đơn tự kiểm (ky_quy, HetKiem) so với kiểm gộp bằng nhánh rút thưởng (gom).
Chạy: python3 gom_chi_phi.py <thư mục chưa tồn tại>  -> ket-qua/gom_chi_phi.txt   (khoảng 40 giây)"""
from nen import *
from gd import kich_thuoc
ghi = Ghi('gom_chi_phi'); NS = (1, 2, 5, 8, 12, 16, 20)
with Mang(sys.argv[1], epoch=4000) as m:
    b = San(m); K, Q2 = BT['goc'], kich_ban('gom.gom.spend'); V = 10 * ADA; xa, cu = b.gio(20000), b.gio(5); N = max(NS); TT = b'\xf0' + bam_kb(Q2)
    d = don(DA_GIAO(cu), cu); vs = b.mo([{0: dc_kb(k), 1: V, 2: dt(d)} for k in (K, Q2) for _ in range(N)], so_vi=30, moi=20 * ADA)
    C2 = b.pp['stakeAddressDeposit']; vi = b.lay()
    e = b.gui(goi({0: tap([vi[0]]), 1: [[b.an, vi[1] - ADA - C2]], 2: ADA, 4: tap([[0, [1, bam_kb(Q2)]]])}, [b.k]), True); ghi('đăng ký tài khoản của kịch bản gom, chứng chỉ loại 0, không cần nhân chứng của kịch bản:', 'nhận' if not e else gon(e)[:200])
    s = b.slot(); kh = (s - 5, s + 600)
    ghi('n | từng đơn tự kiểm: mem, cpu, byte | kiểm gộp: mem, cpu, byte')
    def chay(k, n, vs, gui=False):
        gom = k is Q2; v = sorted(vs[:n]); vi = b.lay(); tr = [{0: VI['Bình'], 1: V, 2: dt(tc(x))} for x in v]; hd = 0 if gom else HET_KIEM; mn = b.pp['maxTxExecutionUnits']
        du = [mn['memory'] // (n + 1), mn['steps'] // (n + 1)]
        t = b.tx([(x, hd) for x in v], tr + [[b.an, vi[1] - ADA]], ADA, kh, [], [k], {5: {TT: 0}} if gom else None, du, {(3, 0): [0, du]} if gom else None, vi)
        r = b.don_vi(t); e = None
        if gui:  # khai vừa đủ: tổng đơn vị khai báo vượt trần khối thì mempool không nhận và lệnh gửi chờ mãi
            xm, xc = (sorted(x, reverse=True) for x in zip(*r)); mx = [xm[1], xc[1]] if gom else [xm[0], xc[0]]; mr = [xm[0], xc[0]]; vi = b.lay(); e = b.gui(b.tx([(x, hd) for x in v], tr + [[b.an, vi[1] - ADA]], ADA, kh, [], [k], {5: {TT: 0}} if gom else None, mx, {(3, 0): [0, mr]} if gom else None, vi))
        return sum(x for x, _ in r), sum(x for _, x in r), kich_thuoc(t), e
    for n in NS:
        a, c = chay(K, n, vs[:N]), chay(Q2, n, vs[N:]); ghi(f'{n:>3} | {a[0]:>9} {a[1]:>11} {a[2]:>6} | {c[0]:>9} {c[1]:>11} {c[2]:>6}')
    ghi('gửi thật 20 đơn:', *(f'{t} {"nhận" if e is None else ten_loi(e)};' for t, e in (('từng đơn', chay(K, N, vs[:N], True)[3]), ('gộp', chay(Q2, N, vs[N:], True)[3]))))
    ghi('trần giao dịch của mạng chính: 16500000 mem, 10000000000 cpu, 16384 byte')
ghi.luu()
