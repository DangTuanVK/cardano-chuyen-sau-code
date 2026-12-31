#!/usr/bin/env python3
"""Một đề xuất đổi ngưỡng được duyệt làm thay đổi ngưỡng của các đề xuất xét sau trong cùng lượt.
Chạy: python3 nguong_luot.py <thư mục chưa tồn tại>  -> ket-qua/nguong_luot.txt   (khoảng 40 giây)"""
from chung import *
import phe_chuan as pc
dat_conway(govActionLifetime=5); os.environ['K'] = '3'; ghi = Ghi('nguong_luot'); R = Khoa('hoan coc'); ID, ten = {}, {}; V = [Khoa(f'v{i}') for i in range(1, 6)]
THU_TU = 'motionNoConfidence committeeNormal committeeNoConfidence updateToConstitution hardForkInitiation ppNetworkGroup ppEconomicGroup ppTechnicalGroup ppGovGroup treasuryWithdrawal'.split()
def doi_nguong(truoc, **k): return [0, ts(truoc), {26: [tl({**NGUONG_DREP, **k}[t]) for t in THU_TU]}, None]
with Mang13(sys.argv[1], epoch=60) as m:
    m.gd(1, cc=[cho_nong(l, n) for l, n in zip(LANH, NONG)] + [dk_drep(d) for d in DREP] + [[7, R.cred, 2 * ADA]], khoa=LANH + DREP + [R], coc=2002 * ADA, them={22: 10 * NGHIN})
    m.gd(1, ra=[(v.dc(), c * NGHIN) for v, c in zip(V, (300, 250, 150, 100, 200))], cc=[dk_uy_phieu(v, d) for v, d in zip(V, DREP + [BAT_TIN])], khoa=V, coc=10 * ADA)
    def gui(ds):
        """ds: [(tên, hành động, số DRep thuận tính từ D1)]"""
        t = m.gd(1, dx=[de_xuat(h, R) for _, h, _ in ds])
        for i, (n, _, _) in enumerate(ds): ten[t, i] = n; ID[n[0]] = (t, i)
        p = [(vai, k, (t, i), CO) for i, (_, _, c) in enumerate(ds) for vai, k in [('drep', d) for d in DREP[:c]] + [('uyban', x) for x in NONG]]; m.gd(1, ph=phieu(*p), khoa=DREP[:max(c for *_, c in ds)] + NONG)
    goc = {}
    for e in range(1, 6):
        m.den(e); L = m.so_cai(); assert L['lastEpoch'] == e; v = pc.Vao(L, goc); kq = pc.phe_chuan(v); goc = kq['goc']; n = L['stateBefore']['esLState']['utxoState']['ppups']['nextRatifyState']; E = n['nextEnactState']; d = v.pp['dRepVotingThresholds']
        khop = kq['duyet'] == [ma_hd(x) for x in n['enactedGovActions']] and kq['pp'] == E['curPParams']
        ghi(f'epoch {e}: ngưỡng hiện hành kỹ thuật {float(d["ppTechnicalGroup"]):.2f}, chi ngân khố {float(d["treasuryWithdrawal"]):.2f}; nOpt {v.pp["stakePoolTargetNum"]}; so với nút: {"khớp" if khop else "LỆCH"}')
        for i, (dm, g, vi) in kq['bang'].items(): ghi(f'  {ten[i]:<34} DRep {so(dm[1][0] // NGHIN)}/{so(dm[1][1] // NGHIN)}, ngưỡng khi xét {float(g[1]):.2f} -> ' + ('DUYỆT' if not vi else '; '.join(vi)))
        if e == 1:
            gui([('A: hai ngưỡng lên 0,80', doi_nguong(None, ppTechnicalGroup=0.8, treasuryWithdrawal=0.8), 4), ('C: chi 1000', rut_ngan_kho({R: NGHIN}), 3), ('D: chi 2000', rut_ngan_kho({R: 2 * NGHIN}), 4)])
            gui([('B: nOpt = 20, con của A', doi_tham_so(ID['A'], nOpt=20), 3)])
        if e == 3:
            gui([('E: hai ngưỡng xuống 0,55, con của A', doi_nguong(ID['A'], ppTechnicalGroup=0.55, treasuryWithdrawal=0.55), 4)]); gui([('F: nOpt = 30, con của E', doi_tham_so(ID['E'], nOpt=30), 2)])
        assert m.dinh()['epoch'] == e
ghi.luu()
