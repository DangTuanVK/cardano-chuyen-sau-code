#!/usr/bin/env python3
"""Mười lăm đề xuất qua chín epoch: so kết quả RATIFY tự tính (phe_chuan.py) với nút ở từng epoch.
Chạy: python3 phan_quyet.py <thư mục chưa tồn tại>  -> ket-qua/phan_quyet.txt   (khoảng 65 giây, mỗi epoch 6 giây)"""
from chung import *
os.environ['K'] = '3'                          # epoch 60 slot = 10k/f
import phe_chuan as pc
ghi = Ghi('phan_quyet'); ten = {}; V = [Khoa(f'v{i}') for i in range(1, 8)]; U = [Khoa(f'u{i}') for i in range(1, 4)]; T = [Khoa(f't{i}') for i in range(1, 4)]; QQ = [Khoa(f'q{i}') for i in range(1, 4)]; R = Khoa('hoan coc')
MOI = [Khoa('lanh moi 1'), Khoa('lanh moi 2')]; NMOI = [Khoa('nong moi 1'), Khoa('nong moi 2')]
CP = [300, 250, 150, 100, 200, 500, 400]; NGUOI = [D1, D2, D3, D4, BAT_TIN, KHONG_PHIEU, None]                # nghìn ADA và DRep được chọn
DU = [('drep', D1, CO), ('drep', D2, CO), ('drep', D3, CO)]; UB = [('uyban', n, CO) for n in NONG[:3]]
def dem(x): return f'{so(x[0] // NGHIN)}/{so(x[1] // NGHIN)}' if x[1] > 100 else f'{x[0]}/{x[1]}'
def ng(x): return '--' if x == 0 else 'không thể' if x is None else f'{float(x):.2f}'
with Mang13(sys.argv[1], epoch=60) as m:
    P1 = m.lanh(); GD = [Khoa(tep=f'{m.d}/stake-delegators/delegator{i}/staking.skey') for i in (1, 2, 3)]
    def bo(vi, dxs, *phs, cc=(), khoa=(), coc=0):
        """Gửi các đề xuất dxs = [(tên, hành động)], sau đó phiếu phs = [(danh sách cử tri, các tên)]."""
        if dxs:
            t = m.gd(vi, dx=[de_xuat(h, R) for _, h in dxs], cc=cc, khoa=khoa, coc=coc)
            for i, (n, _) in enumerate(dxs): ten[t, i] = n; ID[n] = (t, i)
        if phs: m.gd(vi, ph=phieu(*[(v, k, ID[n], p) for ds, tn in phs for v, k, p in ds for n in tn]), khoa={k.h: k for ds, _ in phs for _, k, _ in ds}.values())
    ID = {}; POOL = [('pool', P1, CO)]
    # epoch 0: rút bớt cổ phần sẵn có của P1 về 15 triệu ADA, lập ủy ban, DRep, tài khoản và ba pool phụ
    for i, g in enumerate(GD):
        e, x = next(iter(m.utxo(dia_chi=m.cli('address', 'build', '--payment-verification-key-file', f'{m.d}/stake-delegators/delegator{i+1}/payment.vkey', '--stake-verification-key-file', f'{m.d}/stake-delegators/delegator{i+1}/staking.vkey')).items()))
        A = x['value']['lovelace']; giu = [[bech32.giai(x['address'])[1], 15 * 10**12]] if i == 0 else []
        b = goi({0: tap([vao(e)]), 1: giu + [[bech32.giai(m.vi[2])[1], A - 200000 - sum(o[1] for o in giu)]], 2: 200000}, [hat(f'{m.d}/stake-delegators/delegator{i+1}/payment.skey')]); m.tx('submit', '--tx-file', ghi_tep(b, f'{m.d}/gg{i}'))
    m.gd(1, cc=[cho_nong(l, n) for l, n in zip(LANH, NONG)] + [dk_drep(d) for d in DREP], khoa=LANH + DREP, coc=2000 * ADA, them={22: 10 * NGHIN})
    DK = lambda k: [7, k.cred, 2 * ADA]
    m.gd(1, ra=[(v.dc(), c * NGHIN) for v, c in zip(V, CP)], cc=[dk_uy_phieu(v, d) if d else DK(v) for v, d in zip(V, NGUOI)] + [DK(R)], khoa=V + [R], coc=16 * ADA)
    m.gd(1, ra=[(u.dc(), c * 1000 * NGHIN) for u, c in zip(U, (5, 3, 2))], cc=[dk_uy_phieu(T[0], KHONG_PHIEU), DK(T[1]), dk_uy_phieu(T[2], BAT_TIN)] + [dk_pool(q, t) for q, t in zip(QQ, T)] + [[11, u.cred, q.h, 2 * ADA] for u, q in zip(U, QQ)], khoa=U + T + QQ, coc=1512 * ADA)
    ghi(f'Thiết lập xong ở epoch {m.dinh()["epoch"]}. Cổ phần DRep (nghìn ADA): D1 300, D2 250, D3 150, D4 100, luôn bất tín nhiệm 200, luôn trắng 500, chưa chọn 400. Pool (triệu ADA): P1 15, Q1 5 (mặc định trắng), Q2 3 (không chọn), Q3 2 (bất tín nhiệm)')
    def viec(e):
        if e == 1:
            bo(1, [('a: nOpt=20', doi_tham_so(None, nOpt=20)), ('b: nOpt=30', doi_tham_so(None, nOpt=30)), ('e: chi 6000', rut_ngan_kho({R: 6 * NGHIN})), ('f: chi 5000', rut_ngan_kho({R: 5 * NGHIN})), ('g: thông tin', THONG_TIN), ('h: thời hạn 5', doi_tham_so(None, govActionLifetime=5))])
            bo(1, [('c: khối 80000, sau a', doi_tham_so(ID['a: nOpt=20'], maxBlockBodySize=80000)), ('d: cọc 3 ADA, sau b', doi_tham_so(ID['b: nOpt=30'], keyDeposit=3 * ADA))], (DU + UB, list(ID) + ['c: khối 80000, sau a', 'd: cọc 3 ADA, sau b']), (POOL, ['c: khối 80000, sau a']))
        if e == 2:
            bo(1, [('i: giao thức 11.1', hard_fork(None, 11, 1)), ('j: hiến pháp mới', hien_phap(None, 'hien phap moi')), ('k: phí pool 100, sau c', doi_tham_so(ID['c: khối 80000, sau a'], minPoolCost=100 * ADA))],
               (DU[:2] + [('drep', D3, KHONG)] + UB + POOL, ['i: giao thức 11.1']), (DU + [('drep', D4, CO)] + UB, ['j: hiến pháp mới', 'k: phí pool 100, sau c']))
        if e == 3: bo(1, [], ([('drep', D4, TRANG)], ['i: giao thức 11.1']))
        if e == 4: bo(1, [('l: bất tín nhiệm', bat_tin_nhiem(None)), ('m: ủy ban, cạnh tranh l', doi_uy_ban(None, LANH[:1], {MOI[0]: 60}, '1/2'))], (DU + [('drep', D4, TRANG)] + POOL, ['l: bất tín nhiệm', 'm: ủy ban, cạnh tranh l']))
        if e == 5:
            bo(1, [('n: ủy ban mới, sau l', doi_uy_ban(ID['l: bất tín nhiệm'], [], {MOI[0]: 60, MOI[1]: 60}, '1/2')), ('o: nOpt=40, sau c', doi_tham_so(ID['c: khối 80000, sau a'], nOpt=40))], (DU + POOL, ['n: ủy ban mới, sau l']), (DU, ['o: nOpt=40, sau c']))
            m.gd(1, cc=[cho_nong(MOI[0], NMOI[0])], khoa=MOI[:1])
        if e == 6: m.gd(1, cc=[cho_nong(MOI[1], NMOI[1])], khoa=MOI[1:])
        if e == 7:
            nong = L['stateBefore']['esLState']['delegationState']['vstate']['committeeState']['csCommitteeCreds']; ghi('  khóa nóng còn ghi nhận ở epoch 7: thành viên mới 1 (đăng ký ở epoch 5): ' + ('có' if MOI[0].ten in nong else 'không') + '; thành viên mới 2 (đăng ký ở epoch 6): ' + ('có' if MOI[1].ten in nong else 'không'))
            m.gd(1, cc=[cho_nong(MOI[0], NMOI[0])], khoa=MOI[:1]); bo(1, [], ([('uyban', NMOI[0], CO), ('uyban', NMOI[1], CO)], ['o: nOpt=40, sau c']))
    goc, khop, truoc = {}, 0, None
    for e in range(1, 10):
        m.den(e); L = m.so_cai(); assert L['lastEpoch'] == e; v = pc.Vao(L, goc)
        if truoc:
            con, roi = pc.sau_ranh_gioi(truoc[0], truoc[1]); assert sorted(con) == sorted(a['id'] for a in v.hd), 'tập đề xuất sau ranh giới lệch'
            if roi: ghi('  qua ranh giới, rời danh sách: ' + '; '.join(f'{ten[i]} ({l})' for i, l in roi.items()))
        kq = pc.phe_chuan(v); n = L['stateBefore']['esLState']['utxoState']['ppups']['nextRatifyState']; E = n['nextEnactState']
        lech = [t for t, x, y in (('duyệt', kq['duyet'], [ma_hd(x) for x in n['enactedGovActions']]), ('hết hạn', kq['het_han'], {(x['txId'], x['govActionIx']) for x in n['expiredGovActions']}), ('hoãn', kq['hoan'], n['ratificationDelayed']),
            ('ủy ban', kq['uy_ban'], E['committee']), ('tham số', kq['pp'], E['curPParams'])) if x != y]
        khop += not lech; ghi(f'\nEpoch {e}: ngân khố {so(v.ngan_kho)} lovelace; tự tính so với nút: {"khớp" if not lech else "LỆCH " + ", ".join(lech)}; hoãn: {"có" if kq["hoan"] else "không"}')
        for i, (d, g, vi) in kq['bang'].items(): ghi(f'  {ten[i]:<26} ủy ban {dem(d[0]):>4} [{ng(g[0])}], DRep {dem(d[1]):>9} [{ng(g[1])}], pool {dem(d[2]):>13} [{ng(g[2])}] -> ' + ('DUYỆT' if not vi else '; '.join(vi)) + (', HẾT HẠN' if i in kq['het_han'] else ''))
        truoc = [None, kq]; goc = kq['goc']; viec(e); assert m.dinh()['epoch'] == e, 'giao dịch tràn sang epoch sau'
        L = m.so_cai(); truoc[0] = pc.Vao(L, {}).hd
    ghi(f'\n{khop}/9 epoch khớp cả năm phần (duyệt, hết hạn, hoãn, ủy ban, tham số)')
ghi.luu()
