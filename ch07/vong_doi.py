#!/usr/bin/env python3
"""Vòng đời của đơn ký quỹ: nạp, giao, khiếu nại, phân xử; đo đơn vị thực thi, kích thước, phí của từng bước.
Chạy: python3 vong_doi.py <thư mục chưa tồn tại>  -> ket-qua/vong_doi.txt   (khoảng 1 phút)"""
from nen import *
import re
from gd import kich_thuoc
ghi = Ghi('vong_doi')
with Mang(sys.argv[1], epoch=4000) as m:
    b = San(m); K = BT['goc']; kd = dc_kb(K)
    ghi('độ dài slot', float(b.dai), 'giây; kịch bản', len(K[1]), 'byte, mã băm', bam_kb(K).hex())
    GIA = {'priceMemory': 0.0577, 'priceSteps': 0.0000721}
    s = b.slot(); han = b.gio(s + 1500); d0 = don(CHO, han)
    o0 = [d0] * 4; vs = b.mo([{0: kd, 1: 50 * ADA, 2: dt(x)} for x in o0] + [{0: b.an, 1: 30 * ADA, 3: Tag(24, cbor.ma([K[0], K[1]]))}]); tk = vs[-1]
    ghi('datum của đơn:', len(cbor.ma(d0)), 'byte')
    def buoc(ten, v, hd, ra, khoang, ky, kbs=(K,), ra_do=None):
        """Chạy với đơn vị vừa đủ, phí tối thiểu tính từ đúng giao dịch gửi đi."""
        vi = b.lay()
        def day(phi, du, ra=ra):
            ra = ra + [[b.an, vi[1] - phi]]
            if kbs: return b.tx([(v, hd)], ra, phi, khoang, ky, kbs, du=du, vi=vi)
            # kịch bản nằm ở một đầu ra tham chiếu (khóa 18), không kèm trong nhân chứng
            td = sorted([v, vi[0]]); t = {0: tap(td), 1: ra, 2: phi, 13: tap([b.tc]), 14: tap([KH[n] for n in ky]), 8: khoang[0], 3: khoang[1], 18: tap([tk])}
            return goi_kb(t, [b.k] + [HAT[n] for n in ky], b.mh, {(0, td.index(v)): [hd, list(du)]}, (), nn=[3])
        mem, cpu = b.don_vi(day(2 * ADA, [5000000, 2000000000], ra_do or ra))[0]; n = kich_thuoc(day(300000, [mem, cpu])); tham = 0 if kbs else 15 * len(K[1])
        pk = phi_kb({0: [0, [mem, cpu]]}, GIA); f = 44 * n + 155381 + pk + tham   # tham số phí của mạng chính
        t = day(f, [mem, cpu]); e = b.gui(t, True); ket = 'vào khối' if not e else ten_loi(e) + ' ' + ' '.join(re.findall(r'Caused by.{0,300}|overspending.{0,200}', e)); ghi(f'{ten:<34}{mem:>8}{cpu:>12}{n:>6} byte   phí {f} (kịch bản {pk})   {ket}'); return [bytes.fromhex(ma_gd(t)), 0]
    s = b.slot(); kh = (s - 10, s + 300); hk = b.gio(kh[1]) + 5000; d1 = don(DA_GIAO(hk), han); giao = [{0: kd, 1: 50 * ADA, 2: dt(d1)}]; do = [{0: kd, 1: 50 * ADA, 2: dt(don(DA_GIAO(hk + b.lech), han))}]
    v = buoc('Giao', vs[0], GIAO, giao, kh, ['Bình'], ra_do=do)
    v2 = buoc('Giao, kịch bản tham chiếu', vs[1], GIAO, giao, kh, ['Bình'], ra_do=do, kbs=())
    v3 = buoc('Giao (đơn dùng cho HetKiem)', vs[2], GIAO, giao, kh, ['Bình'], ra_do=do)
    d2 = don(TRANH, han); w = buoc('KhieuNai', v, KHIEU_NAI, [{0: kd, 1: 50 * ADA, 2: dt(d2)}], (kh[0], kh[1] + 40), ['An'])
    buoc('PhanXu, cho bên mua', w, PHAN_XU(False), [{0: VI['An'], 1: 50 * ADA, 2: dt(tc(w))}], (kh[0], kh[1] + 3000), ['Chi'])
    buoc('Nhan', v2, NHAN, [{0: VI['Bình'], 1: 50 * ADA, 2: dt(tc(v2))}], (kh[0], kh[1] + 3000), ['An'])
    buoc('TraLai', vs[3], TRA_LAI, [{0: VI['An'], 1: 50 * ADA, 2: dt(tc(vs[3]))}], (kh[0], kh[1] + 3000), ['Bình'])
    b.cho_slot(int((Q(hk, 1000) - b.t0) / b.dai) + 2); s = b.slot()
    buoc('HetKiem', v3, HET_KIEM, [{0: VI['Bình'], 1: 50 * ADA, 2: dt(tc(v3))}], (s, s + 500), [])
    for n in ('An', 'Bình'): u = m.utxo(dia_chi=bech32.ma('addr_test', VI[n])); ghi(n, 'có', sum(x['value']['lovelace'] for x in u.values()) // ADA, 'ADA trong', len(u), 'đầu ra')
ghi.luu()
