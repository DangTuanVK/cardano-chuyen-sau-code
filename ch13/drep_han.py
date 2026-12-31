#!/usr/bin/env python3
"""Hạn hoạt động của DRep, bộ đếm epoch ngủ, và một đề xuất được duyệt vì một DRep hết hạn.
Chạy: python3 drep_han.py <thư mục chưa tồn tại>  -> ket-qua/drep_han.txt   (khoảng 65 giây, mỗi epoch 6 giây)"""
from chung import *
import phe_chuan as pc
dat_conway(dRepActivity=2, govActionLifetime=4); os.environ['K'] = '3'; ghi = Ghi('drep_han'); A1, A2, A3, R = (Khoa(x) for x in ('a1', 'a2', 'a3', 'hoan coc')); goc = {}
with Mang13(sys.argv[1], epoch=60) as m:
    m.gd(1, cc=[cho_nong(l, n) for l, n in zip(LANH, NONG)] + [dk_drep(D1), dk_drep(D2)] + [[7, R.cred, 2 * ADA]], khoa=LANH + [D1, D2, R], coc=1002 * ADA)
    m.gd(1, ra=[(A1.dc(), 300 * NGHIN), (A2.dc(), 250 * NGHIN)], cc=[dk_uy_phieu(A1, D1), dk_uy_phieu(A2, D2)], khoa=[A1, A2], coc=4 * ADA)
    for e in range(0, 9):
        m.den(e); L = m.so_cai(); v = pc.Vao(L, goc); kq = pc.phe_chuan(v); goc = kq['goc']; vs = L['stateBefore']['esLState']['delegationState']['vstate']; n = L['stateBefore']['esLState']['utxoState']['ppups']['nextRatifyState']
        assert e == 0 or kq['duyet'] == [ma_hd(x) for x in n['enactedGovActions']]
        dong = f"epoch {e}: bộ đếm epoch ngủ {vs['numDormantEpochs']}; hạn ghi trong sổ cái: " + ', '.join(f'{t} {v.han[k.ten]}' for t, k in (('D1', D1), ('D2', D2), ('D3', D3)) if k.ten in v.han)
        for i, (d, g, vi) in kq['bang'].items(): dong += f'; phiếu DRep {so(d[1][0] // NGHIN)}/{so(d[1][1] // NGHIN)} = {pt(pc.ty_le(*d[1]))} -> ' + ('DUYỆT' if not vi else '; '.join(vi))
        ghi(dong)
        if e == 3: m.gd(1, ra=[(A3.dc(), 100 * NGHIN)], cc=[dk_drep(D3), dk_uy_phieu(A3, KHONG_PHIEU)], khoa=[D3, A3], coc=502 * ADA); ghi(f'  epoch 3: D3 đăng ký')
        if e == 4:
            t = m.gd(1, dx=[de_xuat(doi_tham_so(None, nOpt=20), R)]); h = {k: x['expiry'] for k, x in m.so_cai()['stateBefore']['esLState']['delegationState']['vstate']['dreps'].items()}; ghi(f'  epoch 4: có đề xuất đầu tiên; bộ đếm về 0, hạn mới: D1 {h[D1.ten]}, D2 {h[D2.ten]}, D3 {h[D3.ten]}')
            m.gd(1, ph=phieu(('drep', D2, (t, 0), CO), *[('uyban', x, (t, 0), CO) for x in NONG]), khoa=[D2] + NONG); ghi('  epoch 4: ủy ban và D2 bỏ phiếu thuận; D1 không bỏ phiếu')
        if e in (5, 6): m.gd(1, cc=[cap_nhat_drep(D2)], khoa=[D2]); ghi(f'  epoch {e}: D2 gửi chứng chỉ cập nhật')
ghi.luu()
