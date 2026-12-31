#!/usr/bin/env python3
"""Tài khoản trong kỷ nguyên Dijkstra (CIP-0159): gửi thẳng vào tài khoản, rút một phần, khoảng số dư; quy tắc ENTITIES.
Chạy: python3 tai_khoan.py <thư mục chưa tồn tại>  -> ket-qua/tai_khoan.txt   (khoảng 20 giây)"""
from chung import *
AN, BINH = Khoa('an'), Khoa('binh'); ghi = Ghi('tai_khoan')
with Mang14(sys.argv[1]) as m:
    M = m.vi_dau([(BINH.dc, 100 * ADA)] * 20, cc=[[7, AN.cred, 2 * ADA]], khoa=[AN], coc=2 * ADA); dung = [0]
    du = lambda: m.cli('dijkstra', 'query', 'stake-address-info', '--address', bech32.ma('stake_test', AN.tk), js=True)[0]['rewardAccountBalance'] / ADA
    I = lambda k: vao(f'{M}#{k}'); P = 400000; tk = AN.tk; A = lambda q: q * ADA; ab = (BINH, AN)
    def thu(nhan, doan, cons=(), khoa=(BINH,), **k):
        """Giao dịch đỉnh tiêu một đầu ra 100 ADA; k: gui, rut, khoang, khoang_dau (ADA). Cân bằng tính cả phần của các con."""
        t = {VAO: tap([I(1 + dung[0])]), PHI: P}; g, r = k.get('gui', 0), k.get('rut', 0); t[RA] = [[BINH.dc, A(100 - g + r) - P]]
        if r: t[RUT] = {tk: A(r)}
        if g: t[GUI] = {k.get('dich', tk): A(g)}
        for n, so in (('khoang', KHOANG), ('khoang_dau', KHOANG_DAU)):
            if n in k: t[so] = {tk: [x if x is None else A(x) for x in k[n]] if isinstance(k[n], list) else A(k[n])}
        if cons: t[CON] = tap(list(cons))
        r = ghi.thu(m, nhan, doan, goi(t, [x.hat for x in khoa]), cho=doan is None, sau=lambda: f'; số dư {du():g} ADA'); dung[0] += not isinstance(r, Loi)
    def c(k, gui=0, rut=0, **them):
        t = {VAO: tap([I(k)]), RA: [[BINH.dc, A(100 - gui + rut)]]}
        if rut: t[RUT] = {tk: A(rut)}
        if gui: t[GUI] = {tk: A(gui)}
        return con({**t, **{int(n[1:]): v for n, v in them.items()}}, ab if rut else [BINH])
    ghi(f'Tài khoản của An vừa đăng ký, số dư {du():g} ADA')
    VUOT, NGOAI = 'WithdrawalAmountsExceedingOriginalBalance', 'BalancesOutsideAccountBalanceIntervals'
    thu('gửi 5 ADA vào tài khoản chưa đăng ký', 'DirectDepositAccountsMissing', gui=5, dich=BINH.tk)
    thu('gửi 10 ADA', None, gui=10)
    thu('rút 11 ADA', VUOT, rut=11, khoa=ab)
    thu('rút một phần, 4 ADA', None, rut=4, khoa=ab)
    thu('cùng giao dịch: gửi 5, rút 8', VUOT, gui=5, rut=8, khoa=ab)
    thu('cùng giao dịch: gửi 5, rút 5', None, gui=5, rut=5, khoa=ab)
    thu('khoảng số dư [7, 10)', NGOAI, khoang=[7, 10])
    thu('khoảng số dư [6, 6): cận trên không thuộc khoảng', NGOAI, khoang=[6, 6])
    thu('khoảng số dư [6, 7)', None, khoang=[6, 7])
    thu('số dư đúng bằng 6', None, khoang=6)
    thu('hai con cùng rút 4', VUOT, [c(19, rut=4), c(20, rut=4)])
    thu('hai con cùng rút 2', None, [c(19, rut=2), c(20, rut=2)])
    thu('con gửi 5, đỉnh rút 5', VUOT, [c(18, gui=5)], rut=5, khoa=ab)
    thu('con gửi 5; đỉnh khai khoảng số dư [7, 8)', None, [c(18, gui=5)], khoang=[7, 8])
    thu('con gửi 5; đỉnh khai khoảng số dư đầu lô [8, 9)', 'BalancesOutsideStartingAccountBalanceIntervals', [c(17, gui=5, _26={tk: [A(7), A(8)]})], khoang=[12, 13], khoang_dau=[8, 9])
    thu('đầu lô [7, 8), con thấy [7, 8), đỉnh thấy [12, 13)', None, [c(17, gui=5, _26={tk: [A(7), A(8)]})], khoang=[12, 13], khoang_dau=[7, 8])
ghi.het()
