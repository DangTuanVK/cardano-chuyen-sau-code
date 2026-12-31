#!/usr/bin/env python3
"""Kịch bản PlutusV4 trong lô: ngữ cảnh của guard ở giao dịch đỉnh và của kịch bản trong giao dịch con; chế độ cũ (legacy mode).
Chạy: python3 kich_ban.py <thư mục chưa tồn tại>  -> ket-qua/kich_ban.txt   (khoảng 25 giây)"""
from chung import *
AN, BINH = Khoa('an'), Khoa('binh'); ghi = Ghi('kich_ban')
HONG, DUNG, DUNG3 = kb('(lam c (error))', nn=4), kb('(lam c (con unit ()))', nn=4), kb('(lam c (con unit ()))', nn=3)
# Guard chỉ chấp nhận lô có đúng một giao dịch con: đọc topTxInfoSubTransactions từ ScriptInfo của ngữ cảnh.
dau_ds = lambda x: f'[(force (builtin headList)) {x}]'; duoi = lambda x: f'[(force (builtin tailList)) {x}]'
truong = lambda x: f'[(force (force (builtin sndPair))) [(builtin unConstrData) {x}]]'; ds = lambda x: f'[(builtin unListData) {x}]'
THONG_TIN = dau_ds(duoi(duoi(ds('c')))); DINH = dau_ds(truong(dau_ds(duoi(truong(THONG_TIN))))); CAC_CON = ds(dau_ds(ds(DINH)))
MOT_CON = kb(f'(lam c (force [(force (builtin ifThenElse)) [(force (builtin nullList)) {duoi(CAC_CON)}] (delay (con unit ())) (delay (error))]))', nn=4)
EX = [1000000, 500000000]; P = 1000000; TEN = ['txInfoId', 'txInfoSubTxIx', 'txInfoInputs', 'txInfoReferenceInputs', 'txInfoOutputs', 'txInfoMint', 'txInfoTxCerts', 'txInfoWithdrawals', 'txInfoDirectDeposits', 'txInfoAccountBalanceIntervals', 'txInfoValidRange', 'txInfoGuards', 'txInfoRequiredTopLevelGuards', 'txInfoRedeemers']
with Mang14(sys.argv[1]) as m:
    MH = m.mo_hinh(); ghi('số hệ số chi phí: ' + ', '.join(f'{k} {len(v)}' for k, v in sorted(MH.items())))
    ra = [(BINH.dc, 100 * ADA)] * 16 + [(dc_kb(HONG), 100 * ADA), (dc_kb(DUNG), 100 * ADA), (dc_kb(DUNG3), 100 * ADA), (dc_kb(DUNG3), 100 * ADA)]
    M = m.vi_dau(ra, cc=[[7, AN.cred, 2 * ADA]], khoa=[AN], coc=2 * ADA)
    I = lambda k: vao(f'{M}#{k}'); C = {13: tap([I(16)])}; R = lambda q=100: [[BINH.dc, q * ADA]]; G_ = lambda t, nc=None, hl=True, k=(BINH,): goi(t, [x.hat for x in k], nc, hop_le=hl); gu = lambda k: tap([[1, bam_kb(k)]])
    dinh = lambda k, q=100, **them: {VAO: tap([I(k)]), RA: [[BINH.dc, q * ADA - P]], PHI: P, **C, **{int(n[1:]): v for n, v in them.items()}}; tra = lambda k, q=100: con({VAO: tap([I(k)]), RA: R(q)}, [BINH])
    def ck(k, s): w, tv = nc_kb({(0, 0): [7, EX]}, MH, [s]); return con({VAO: tap([I(k)]), RA: R(), 11: tv}, [], w)
    def gd_guard(k, s, cons): w, tv = nc_kb({(6, 0): [7, EX]}, MH, [s]); return G_(dinh(k, _11=tv, _14=gu(s), _23=tap(cons)), w)
    ghi('\nGuard PlutusV4 ở giao dịch đỉnh:')
    e = ghi.thu(m, 'guard luôn hỏng, lô có hai con', 'ValidationTagMismatch', gd_guard(1, HONG, [tra(2), tra(3)]), cho=False); d = ngu_canh(e)
    ghi(f'  ngữ cảnh là {d[0]} {len(d[1])} phần tử: TxInfo, redeemer, ScriptInfo, mã băm kịch bản')
    for n, x in zip(TEN, d[1][0][1]): ghi(f'    {n:<30} {in_data(x)}')
    top = d[1][2][2][1][2][0][1]; ghi(f'  ScriptInfo: Constr {d[1][2][1]} (GuardingScript), chỉ số {in_data(d[1][2][2][0])}, kèm TopTxInfo:')
    ghi(f'    topTxInfoSubTransactions: {len(top[0][1])} TxInfo, chỉ số con ' + ', '.join(in_data(x[1][1]) for x in top[0][1]) + ', đầu vào ' + ', '.join(in_data(x[1][2][1][0][1][0]) for x in top[0][1]))
    ghi(f'    topTxInfoSimplified: {len(top[3][1])} trường; ttisIds {in_data(top[3][1][0])}; ttisInputs {len(top[3][1][1][1])}, ttisOutputs {len(top[3][1][3][1])}')
    ghi.thu(m, 'guard "đúng một con", lô có hai con', 'ValidationTagMismatch', gd_guard(1, MOT_CON, [tra(2), tra(3)]), cho=False)
    ghi.thu(m, 'guard "đúng một con", lô có một con', None, gd_guard(1, MOT_CON, [tra(2)]))
    x = tra(3); w, tv = nc_kb({(6, 0): [7, EX]}, MH, [MOT_CON]); cg = lambda dt: con({VAO: tap([I(3)]), RA: R(), GUARD_CAN: {(1, bam_kb(MOT_CON)): dt}}, [BINH])
    ghi.thu(m, 'con đòi guard là kịch bản, không kèm datum', 'SubMalformedGuardDatums', G_(dinh(4, _11=tv, _14=gu(MOT_CON), _23=tap([cg(None)])), w), cho=False)
    ghi.thu(m, 'con đòi guard là kịch bản, có datum', 'BearerClosed', G_(dinh(4, _11=tv, _14=gu(MOT_CON), _23=tap([cg(1)])), w), cho=False)
    ghi('\nKịch bản trong giao dịch con:')
    e = ghi.thu(m, 'con tiêu đầu ra khóa bằng V4 luôn hỏng', 'ValidationTagMismatch', G_(dinh(4, _23=tap([ck(17, HONG)]))), cho=False); d = ngu_canh(e)
    ghi(f'  ngữ cảnh: txInfoSubTxIx {in_data(d[1][0][1][1])}, ScriptInfo {in_data(d[1][2])}')
    ghi.thu(m, 'con tiêu đầu ra khóa bằng V3', 'UnsupportedScriptInSubTx', G_(dinh(4, _23=tap([ck(19, DUNG3)]))), cho=False)
    t = dinh(4, _23=tap([ck(18, DUNG)])); del t[13]; ghi.thu(m, 'con chạy V4, đỉnh không có thế chấp', ('InsufficientCollateral', 'NoCollateralInputs'), G_(t), cho=False)
    ghi.thu(m, 'như trên, cờ hợp lệ đặt false', 'DeserialiseFailure: Value `false` not allowed for `isPhase2Valid`', G_({**t, **C}, hl=False), cho=False)
    ghi.thu(m, 'con chạy V4 và lệch 10 ADA, đỉnh bù', None, G_(dinh(4, 110, _23=tap([ck(18, DUNG), tra(5, 90)]))))
    ghi('\nChế độ cũ: giao dịch đỉnh tiêu một đầu ra khóa bằng V3')
    w3, t3 = nc_kb({(0, 0): [7, EX]}, MH, [DUNG3])
    ghi.thu(m, 'con lệch 10 ADA, đỉnh bù', 'ValueNotConservedInLegacyMode', G_(dinh(19, 110, _11=t3, _23=tap([tra(6, 90)])), w3), cho=False)
    ghi.thu(m, 'từng mức tự cân bằng', None, G_(dinh(19, _11=t3, _23=tap([tra(6)])), w3))
    ghi.thu(m, 'gửi thẳng 10 ADA vào tài khoản (V3)', 'DirectDepositsNotSupported', G_(dinh(20, 90, _11=t3, _25={AN.tk: 10 * ADA}), w3), cho=False)
    ghi.thu(m, 'gửi thẳng 10 ADA, không có kịch bản', None, G_(dinh(7, 90, _25={AN.tk: 10 * ADA})))
    t = dinh(20, 104, _11=t3, _5={AN.tk: 4 * ADA}); ghi.thu(m, 'rút một phần, 4 trong 10 ADA', 'WithdrawalAmountsInexactInLegacyMode', G_(t, w3, k=(BINH, AN)), cho=False)
    ghi.thu(m, 'rút hết 10 ADA', None, G_(dinh(20, 110, _11=t3, _5={AN.tk: 10 * ADA}), w3, k=(BINH, AN)))
ghi.het()
