#!/usr/bin/env python3
"""Tính lại phần thưởng của mọi tài khoản trên mạng cục bộ ba nút, bốn pool, và so với bản cập nhật của nút.
Chạy: python3 mang_thuong.py <thư mục chưa tồn tại>  -> ket-qua/mang_thuong.txt   (khoảng 85 giây)
Số khối của từng pool, vì vậy số tiền thưởng, khác nhau giữa các lần chạy; việc khớp từng lovelace thì không."""
import json, os, sys
os.environ['NUT'] = '3'
from chung import *
out = []
def ghi(*a): s = ' '.join(map(str, a)); print(s, flush=True); out.append(s)
E = 120; M = ADA * ADA                                       # M: một triệu ADA
O1, O2, O3, D1, D2, D3, D4 = map(Khoa, range(1, 8)); L4 = Khoa(20)
with Mang12(sys.argv[1], epoch=E) as m:
    P = [m.lanh(n) for n in (1, 2, 3)]; MAX = json.load(open(m.d + '/shelley-genesis.json'))['maxLovelaceSupply']
    ten = {P[0].h.hex(): 'P1', P[1].h.hex(): 'P2', P[2].h.hex(): 'P3', L4.h.hex(): 'P4', **{k.ten: n for k, n in ((O1, 'chủ P1'), (O2, 'chủ P2'), (O3, 'chủ P3'), (D1, 'D1'), (D2, 'D2'), (D3, 'D3'), (D4, 'D4'))}}
    for n in (1, 2, 3): ten[Khoa(tep=f'{m.d}/stake-delegators/delegator{n}/staking.skey').ten] = f'G{n}'; ten[Khoa(tep=f'{m.d}/pools-keys/pool{n}/staking-reward.skey').ten] = f'tài khoản gốc P{n}'
    # Epoch 0: P1 giữ đúng cam kết; P2 cam kết 1 triệu nhưng chủ chỉ có 0,5 triệu; P3 không cam kết; P4 không có nút tạo khối
    m.gd(1, [(O1.dc(), 1 * M), (D1.dc(), 2 * M)], [dk_pool(P[0], m.vrf(1), 1 * M, 340 * ADA, Q(3, 100), O1.tk, [O1]), dk_uy_thac(O1, P[0].h), dk_uy_thac(D1, P[2].h)], [P[0], O1, D1], coc=4 * ADA)
    m.gd(2, [(O2.dc(), M // 2), (D2.dc(), 1 * M), (D3.dc(), 3 * M)], [dk_pool(P[1], m.vrf(2), 1 * M, 170 * ADA, 0, O2.tk, [O2]), dk_uy_thac(O2, P[1].h), dk_uy_thac(D2, P[0].h), dk_uy_thac(D3, P[2].h)], [P[1], O2, D2, D3], coc=6 * ADA)
    m.gd(1, [(D4.dc(), 4 * M)], [dk_pool(P[2], m.vrf(3), 0, 170 * ADA, Q(5, 100), O3.tk, [O3]), dang_ky(O3), dk_pool(L4, H(b'vrf cua P4'), 0, 170 * ADA, 0, O3.tk, []), dk_uy_thac(D4, L4.h)], [P[2], O3, L4, D4], coc=504 * ADA)
    ghi(f'giao dịch đăng ký xong ở epoch {m.dinh()["epoch"]}, slot {m.dinh()["slot"]}; mỗi epoch {E} slot, tính thưởng bắt đầu sau slot thứ 40, buộc xong sau slot thứ 80')
    nho = {'O1': O1.ten, 'D1': D1.ten}; truoc = None; dung = tong = 0; moc = []
    for e in range(6):
        m.den(e, 84); L = m.so_cai()
        if L['lastEpoch'] != e: raise SystemExit('đọc trạng thái trễ sang epoch sau')
        s = L['stateBefore']; ac = s['esChainAccountState']; tk = tai_khoan(L); A = s['esSnapshots']
        g = lambda x, c: x['snapShot']['activeStake'].get(c, {}).get('swdStake', 0)
        moc.append((e, *(g(A[x], D1.ten) for x in ('pstakeMark', 'pstakeSet', 'pstakeGo')), tk.get(D1.ten, {}).get('balance', 0)))
        if truoc:                                               # áp dụng bản cập nhật của epoch trước
            (dt, dr, df, rs), ac0, tk0 = truoc; mat = sum(sum(x.values()) for c, x in rs.items() if c not in da_huy)
            khac = [c for c in tk if c in tk0 and tk[c]['balance'] - tk0[c]['balance'] != sum(rs.get(c, {}).values())]
            ghi(f'  qua ranh giới vào epoch {e}: dự trữ {ac["reserves"] - ac0["reserves"]:+} (deltaR {dr:+}); ngân khố {ac["treasury"] - ac0["treasury"]:+} (deltaT {dt:+} và thưởng của tài khoản không đăng ký {mat}); số dư lệch: {len(khac)}')
        dr1, dt1, R, pool, rs = tinh_lai(L, MAX, E); nut = cua_nut(L); x = (dt1, -dr1 + R - sum(sum(v.values()) for v in rs.values()), -A['feeSS'], rs)
        khop = nut == x; ghi(f'\n== Epoch {e}: thưởng cho epoch {e - 1}. Khối: {sum(L["blocksBefore"].values())}/{E // 2}; phí {A["feeSS"]}; bản cập nhật của nút {"khớp từng lovelace" if khop else "LỆCH"} ({sum(len(v) for v in rs.values())} khoản)')
        tong += 1; dung += khop
        if not khop: ghi(nut, x)
        ghi(f'  dự trữ {so(ac["reserves"])}; rút dr1 {so(dr1)}; ngân khố dt1 {so(dt1)}; R {so(R)}; trả {so(sum(sum(v.values()) for v in rs.values()))}; T {so(MAX - ac["reserves"])}')
        for h, (q, td, f, l) in sorted(pool.items(), key=lambda z: ten[z[0]]):
            ghi(f'  {ten[h]}: cổ phần {so(q["co_phan"])}, cam kết {so(q["cam_ket"])}, chủ giữ {so(q["chu"])}, khối {q["khoi"]}, tối đa {so(td)}, thưởng {so(f)}, người điều hành {so(l)}')
        ghi('  ' + '; '.join(f'{ten[c]} {so(sum(v.values()))}' for c, v in sorted(rs.items(), key=lambda z: ten[z[0]])))
        truoc = nut, ac, tk; da_huy = tk
        if e == 4: m.gd(2, cc=[huy(D3)], khoa=[D3], rut={D3.tk: tk[D3.ten]['balance']}, coc=-2 * ADA); da_huy = {c: v for c, v in tk.items() if c != D3.ten}; tk.pop(D3.ten); ghi(f'  D3 rút hết thưởng và hủy đăng ký ở slot {m.dinh()["slot"]}, sau khi bản cập nhật đã tính xong')
    ghi(f'\n{dung}/{tong} bản cập nhật khớp với nút\n\nĐường đi của ủy thác D1 (đăng ký ở epoch 0): epoch, mark, set, go, số dư tài khoản thưởng')
    for x in moc: ghi('  ', *x)
open(G + '/ket-qua/mang_thuong.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
