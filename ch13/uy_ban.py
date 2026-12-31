#!/usr/bin/env python3
"""Thành viên ủy ban qua tám epoch: hai khóa lạnh chung một khóa nóng, đổi khóa nóng sau khi bỏ phiếu và khai lại khóa cũ, hết nhiệm kỳ, từ chức, xuống dưới mức tối thiểu.
Mỗi tình huống là một đề xuất chi vài ADA đã đủ phiếu DRep, nên phiếu của ủy ban quyết định kết quả. So với RATIFY của nút ở từng epoch.
Chạy: python3 uy_ban.py <thư mục chưa tồn tại>  -> ket-qua/uy_ban.txt   (khoảng 60 giây)"""
from chung import *
import phe_chuan as pc
dat_conway(govActionLifetime=8, han_uy_ban=(50, 50, 50, 4)); os.environ['K'] = '3'; ghi = Ghi('uy_ban'); A1, R = Khoa('a1'), Khoa('hoan coc')
C1, C2, C3, C4 = LANH; N1, N2, N3, N4 = NONG; N3B = Khoa('nong3 moi'); ten, ID = {}, {}
with Mang13(sys.argv[1], epoch=60) as m:
    m.gd(1, cc=[cho_nong(C1, N1), cho_nong(C2, N1), cho_nong(C3, N3), cho_nong(C4, N4), dk_drep(D1), [7, R.cred, 2 * ADA]], khoa=LANH + [D1, R], coc=502 * ADA, them={22: 10 * NGHIN})
    m.gd(1, ra=[(A1.dc(), 300 * NGHIN)], cc=[dk_uy_phieu(A1, D1)], khoa=[A1], coc=2 * ADA)
    def dx(**ph):
        """Mỗi đề xuất: tên -> [(khóa nóng, phiếu)]"""
        t = m.gd(1, dx=[de_xuat(rut_ngan_kho({R: int(n[1:]) * ADA}), R) for n in ph])
        for i, n in enumerate(ph): ten[t, i] = n; ID[n] = (t, i)
        ds = [('drep', D1, ID[n], CO) for n in ph] + [('uyban', k, ID[n], p) for n, v in ph.items() for k, p in v]; m.gd(1, ph=phieu(*ds), khoa={k.h: k for _, k, _, _ in ds}.values())
    def viec(e):
        if e == 1:
            dx(w1=[(N1, CO)], w2=[(N1, CO), (N3, CO)], w3=[(N1, TRANG), (N3, CO), (N4, CO)], w4=[(N1, CO), (N3, TRANG)], w5=[(N1, KHONG), (N3, CO)])
            m.gd(1, cc=[cho_nong(C3, N3B)], khoa=[C3]); ghi('  c1 và c2 khai chung khóa n1; c3 bỏ phiếu bằng n3, sau đó khai khóa n3b')
            try: m.gd(2, ph=phieu(('uyban', N3, ID['w1'], CO)), khoa=[N3]); ghi('  n3 bỏ phiếu sau khi bị thay: CHẤP NHẬN')
            except Loi as x: ghi('  n3 bỏ phiếu sau khi bị thay: ' + ' + '.join(dict.fromkeys(re.findall(r'(VotersDoNotExist|UnelectedCommitteeVoters)', gon(x)))))
        if e == 2: m.gd(1, cc=[cho_nong(C3, N3)], khoa=[C3]); ghi('  c3 khai lại n3')
        if e == 3: m.gd(1, cc=[cho_nong(C2, N2)], khoa=[C2]); ghi('  c2 khai khóa riêng n2')
        if e == 5: m.gd(1, cc=[tu_chuc(C3)], ph=phieu(('uyban', N2, ID['w1'], CO)), khoa=[C3, N2]); ghi('  c3 từ chức; n2 thuận w1')
        if e == 6: dx(w6=[(N1, CO)]); m.gd(1, cc=[tu_chuc(C2)], khoa=[C2]); ghi('  c2 từ chức; đề xuất w6, n1 thuận')
    goc = {}
    for e in range(1, 9):
        m.den(e); L = m.so_cai(); assert L['lastEpoch'] == e; v = pc.Vao(L, goc); kq = pc.phe_chuan(v); goc = kq['goc']; n = L['stateBefore']['esLState']['utxoState']['ppups']['nextRatifyState']
        khop = kq['duyet'] == [ma_hd(x) for x in n['enactedGovActions']] and kq['het_han'] == {(x['txId'], x['govActionIx']) for x in n['expiredGovActions']}
        ghi(f'epoch {e}: {pc.hoat_dong(v, v.uy_ban)} người hoạt động; so với nút: {"khớp" if khop else "LỆCH"}; ' + ', '.join(f'{ten[i]} {d[0][0]}/{d[0][1]} ' + ('DUYỆT' if not vi else 'chưa' + (' (không đủ người)' if g[0] is None else '')) for i, (d, g, vi) in kq['bang'].items())); viec(e); assert m.dinh()['epoch'] == e
ghi.luu()
