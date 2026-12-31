#!/usr/bin/env python3
"""Tiền qua ranh giới epoch: chi ngân khố theo thứ tự gửi, tài khoản nhận hủy đăng ký trong lúc chờ, cọc của tài khoản không còn.
Mỗi epoch, số dư ngân khố của nút được so với: số cũ + phí của ảnh chụp + cọc không người nhận - khoản chi thành công.
Chạy: python3 ngan_kho.py <thư mục chưa tồn tại>  -> ket-qua/ngan_kho.txt   (khoảng 40 giây)"""
from chung import *
import phe_chuan as pc
dat_conway(govActionLifetime=1); os.environ['K'] = '3'; ghi = Ghi('ngan_kho'); A1, R, X, Y = (Khoa(x) for x in ('a1', 'hoan coc', 'x', 'y')); ten = {}; ada = lambda x: f'{x / ADA:,.2f}'.replace(',', ' ')
with Mang13(sys.argv[1], epoch=60) as m:
    m.gd(1, cc=[cho_nong(l, n) for l, n in zip(LANH, NONG)] + [dk_drep(D1)] + [[7, k.cred, 2 * ADA] for k in (R, X, Y)], khoa=LANH + [D1, R, X, Y], coc=506 * ADA, them={22: 10 * NGHIN})
    m.gd(1, ra=[(A1.dc(), 300 * NGHIN)], cc=[dk_uy_phieu(A1, D1)], khoa=[A1], coc=2 * ADA)
    def so_du(L):
        t = L['stateBefore']; ls = t['esLState']; tk = ls['delegationState']['dstate']['accounts']; return dict(T=int(t['esChainAccountState']['treasury']), phi=int(t['esSnapshots']['feeSS']), coc=int(ls['utxoState']['deposited']), **{n: int(tk[k.ten]['balance']) if k.ten in tk else None for n, k in (('R', R), ('X', X), ('Y', Y))})
    truoc, goc, dem = None, {}, 0
    for e in range(1, 6):
        m.den(e); L = m.so_cai(); assert L['lastEpoch'] == e
        s = so_du(L); v = pc.Vao(L, goc); kq = pc.phe_chuan(v); goc = kq['goc']; n = L['stateBefore']['esLState']['utxoState']['ppups']['nextRatifyState']; assert kq['duyet'] == [ma_hd(x) for x in n['enactedGovActions']]
        dong = f'epoch {e}: ngân khố {ada(s["T"])}; cọc của sổ cái {ada(s["coc"])}; số dư ' + ', '.join(f'{k} ' + ('đã hủy' if s[k] is None else ada(s[k])) for k in 'RXY')
        if truoc:
            du = truoc['T'] + truoc['phi'] + truoc['mat'] - truoc['chi']; dem += du == s['T']; dong += f'\n  dự tính ngân khố: {ada(truoc["T"])} + phí {ada(truoc["phi"])} + cọc không người nhận {ada(truoc["mat"])} - chi {ada(truoc["chi"])} = {ada(du)}: {"khớp" if du == s["T"] else "LỆCH"}'
        ghi(dong)
        for i, (d, g, vi) in kq['bang'].items(): ghi(f'  {ten[i]}: ' + ('DUYỆT' if not vi else '; '.join(vi)) + (', HẾT HẠN' if i in kq['het_han'] else ''))
        if e == 1:
            HD = [('p: chi R 3000, X 2000', rut_ngan_kho({R: 3 * NGHIN, X: 2 * NGHIN}), R), ('q: chi R 6000', rut_ngan_kho({R: 6 * NGHIN}), R), ('r: chi R 4000', rut_ngan_kho({R: 4 * NGHIN}), R), ('t: thăm dò, hoàn cọc về Y', THONG_TIN, Y)]
            t = m.gd(1, dx=[de_xuat(h, k) for _, h, k in HD]); ten = {(t, i): x[0] for i, x in enumerate(HD)}; ds = [(vai, k, (t, i), CO) for i in range(3) for vai, k in [('drep', D1)] + [('uyban', x) for x in NONG]]; m.gd(1, ph=phieu(*ds), khoa=[D1] + NONG)
        if e == 2: m.gd(1, cc=[[8, X.cred, 2 * ADA], [8, Y.cred, 2 * ADA]], khoa=[X, Y], coc=-4 * ADA); ghi('  X và Y hủy đăng ký tài khoản')
        L = m.so_cai(); truoc = so_du(L); hd = {a['id']: a for a in pc.Vao(L, {}).hd}; con, roi = pc.sau_ranh_gioi(list(hd.values()), kq)
        ten_tk = {R.ten: 'R', X.ten: 'X', Y.ten: 'Y'}; truoc['mat'] = sum(hd[i]['coc'] for i in roi if truoc[ten_tk[hd[i]['tra']]] is None)
        chi = [(c['credential'], n) for i in kq['duyet'] for c, n in hd[i]['nd'][0]]; truoc['chi'] = sum(n for c, n in chi if truoc[ten_tk['keyHash-' + c['keyHash']]] is not None)
    ghi(f'{dem}/4 ranh giới khớp')
ghi.luu()
