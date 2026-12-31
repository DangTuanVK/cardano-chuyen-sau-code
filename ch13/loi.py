#!/usr/bin/env python3
"""Gây từng lỗi của quy tắc GOV và GOVCERT trên nút, theo thứ tự trong Gov.hs và GovCert.hs.
Chạy: python3 loi.py <thư mục chưa tồn tại>  -> ket-qua/loi.txt   (khoảng 40 giây)"""
from chung import *
dat_conway(govActionLifetime=1, han_uy_ban=(50, 50, 1, 50)); os.environ['K'] = '3'; ghi = Ghi('loi'); TEN = set('''GovActionsDoNotExist MalformedProposal ProposalProcedureNetworkIdMismatch TreasuryWithdrawalsNetworkIdMismatch ProposalDepositIncorrect DisallowedVoters ConflictingCommitteeUpdate ExpirationEpochTooSmall InvalidPrevGovActionId
VotingOnExpiredGovAction ProposalCantFollow InvalidGuardrailsScriptHash VotersDoNotExist ZeroTreasuryWithdrawals ProposalReturnAccountDoesNotExist TreasuryWithdrawalReturnAccountsDoNotExist UnelectedCommitteeVoters
ConwayDRepAlreadyRegistered ConwayDRepNotRegistered ConwayDRepIncorrectDeposit ConwayCommitteeHasPreviouslyResigned ConwayDRepIncorrectRefund ConwayCommitteeIsUnknown DelegateeDRepNotRegisteredDELEG
ValueNotConservedUTxO MissingScriptWitnessesUTXOW MissingVKeyWitnessesUTXOW'''.split())
R, X, Y, C5 = Khoa('hoan coc'), Khoa('x'), Khoa('y'), Khoa('la'); H28 = b'\xaa' * 28
with Mang13(sys.argv[1], epoch=60) as m:
    P1 = m.lanh()
    def thu(nhan, **k):
        try: m.gd(2, **k); kq = 'CHẤP NHẬN'
        except Loi as e:
            t = gon(e); ds = list(dict.fromkeys(x for x in re.findall(r'\((\w+)', t.replace(':| [', '(')) + re.findall(r'\[(\w+)', t) if x in TEN)); mm = re.search(r'supplied: (.{0,60}?), expected: (.{0,60}?)\}+\)', t)
            kq = ' + '.join(ds) or re.sub(r'.*DeserialiseFailure', 'DeserialiseFailure', t)[:110]
            if mm and 'MaryValue' not in mm[0]: kq += f' [{mm[1]} so với {mm[2]}]'.replace('ProtVer {pvMajor = Version ', '').replace(', pvMinor = ', '.').replace('}', '').replace('Coin ', '')
        ghi(f'  {nhan}: {kq}')
    m.gd(1, cc=[cho_nong(l, n) for l, n in zip(LANH[:3], NONG)] + [dk_drep(D1), dk_drep(D2), [7, R.cred, 2 * ADA], dk_pool(Khoa('q'), R)], khoa=LANH[:3] + [D1, D2, R, Khoa('q')], coc=1502 * ADA)
    A = m.gd(1, dx=[de_xuat(h, R) for h in (doi_tham_so(None, nOpt=20), THONG_TIN, rut_ngan_kho({R: 5}), hard_fork(None, 11, 1))]); ps, tt, rn, hf = [(A, i) for i in range(4)]; e0 = m.dinh()['epoch']
    ghi(f'Đề xuất ở epoch {e0}: 0 đổi tham số, 1 thông tin, 2 rút ngân khố, 3 lên giao thức 11.1; govActionLifetime = 1')
    D = lambda h, coc=1000 * ADA, tk=R: dict(dx=[de_xuat(h, tk, coc)])
    ghi('\nĐề xuất')
    thu('nâng thẳng lên giao thức 13', **D(hard_fork(None, 13, 0)))
    thu('giao thức 12.1, số phụ khác 0', **D(hard_fork(None, 12, 1)))
    thu('giao thức 11.3 nối sau đề xuất 11.1', **D(hard_fork(hf, 11, 3)))
    thu('tham số nOpt = 0', **D(doi_tham_so(None, nOpt=0)))
    thu('bản cập nhật tham số rỗng', **D(doi_tham_so(None)))
    thu('tài khoản hoàn cọc chưa đăng ký', **D(THONG_TIN, tk=X))
    thu('chi ngân khố cho tài khoản chưa đăng ký', **D(rut_ngan_kho({X: 5})))
    thu('cọc 999 ADA, quy định 1000', **D(THONG_TIN, 999 * ADA))
    thu('tài khoản hoàn cọc thuộc mạng chính', dx=[[1000 * ADA, b'\xe1' + R.h, THONG_TIN, neo('x')]])
    thu('chi ngân khố cho tài khoản mạng chính', dx=[[1000 * ADA, R.tk, [2, {b'\xe1' + R.h: 5}, None], neo('x')]])
    thu('kèm kịch bản hàng rào khi hiến pháp không khai', dx=[de_xuat(doi_tham_so(None, H28, nOpt=20), R)])
    thu('chi 0 lovelace', **D(rut_ngan_kho({R: 0})))
    thu('vừa thêm vừa bớt cùng một thành viên', **D(doi_uy_ban(None, LANH[:1], {LANH[0]: 60}, '1/2')))
    thu('thêm thành viên có nhiệm kỳ đã hết', **D(doi_uy_ban(None, [], {X: e0}, '1/2')))
    thu('nhiệm kỳ 500 epoch, tối đa 146', **D(doi_uy_ban(None, [], {X: 500}, '1/2')))
    thu('đổi tham số nối sau một đề xuất khác mục đích', **D(doi_tham_so(hf, nOpt=20)))
    ghi('\nPhiếu')
    thu('DRep chưa đăng ký', ph=phieu(('drep', X, ps, CO)), khoa=[X])
    thu('khóa nóng không thuộc ủy ban', ph=phieu(('uyban', X, ps, CO)), khoa=[X])
    thu('hành động không tồn tại', ph=phieu(('drep', D1, ('00' * 32, 0), CO)), khoa=[D1])
    thu('pool bỏ phiếu cho việc rút ngân khố', ph=phieu(('pool', P1, rn, CO)), khoa=[P1])
    thu('pool bỏ phiếu cho tham số không thuộc nhóm an ninh', ph=phieu(('pool', P1, ps, CO)), khoa=[P1])
    thu('thiếu chữ ký của DRep', ph=phieu(('drep', D1, ps, CO)))
    thu('một phiếu sai kéo theo cả giao dịch', ph=phieu(('drep', D1, ps, CO), ('drep', X, ps, CO)), khoa=[D1, X])
    ghi('\nChứng chỉ')
    thu('đăng ký DRep hai lần', cc=[dk_drep(D1)], khoa=[D1], coc=500 * ADA)
    thu('cọc DRep 499 ADA', cc=[dk_drep(X, 499 * ADA)], khoa=[X], coc=499 * ADA)
    thu('hủy DRep chưa đăng ký', cc=[huy_drep(X)], khoa=[X], coc=-500 * ADA)
    thu('hoàn cọc DRep sai số', cc=[huy_drep(D2, 501 * ADA)], khoa=[D2], coc=-501 * ADA)
    thu('chọn một DRep chưa đăng ký', cc=[uy_phieu(R, X)], khoa=[R])
    thu('khóa nóng của người ngoài ủy ban', cc=[cho_nong(C5, X)], khoa=[C5])
    m.gd(1, cc=[tu_chuc(LANH[1])], khoa=[LANH[1]])
    thu('ủy quyền lại sau khi từ chức', cc=[cho_nong(LANH[1], NONG[1])], khoa=[LANH[1]])
    thu('thành viên đã từ chức bỏ phiếu', ph=phieu(('uyban', NONG[1], ps, CO)), khoa=[NONG[1]])
    m.gd(1, ph=phieu(('drep', D1, ps, CO)), khoa=[D1]); m.gd(1, ph=phieu(('drep', D1, ps, KHONG)), khoa=[D1]); v = lambda: m.quan_tri()['proposals'][0]['dRepVotes']
    ghi(f'\nD1 bỏ phiếu thuận, sau đó chống; phiếu được giữ: {list(v().values())}')
    m.gd(1, ph=phieu(('drep', D2, ps, CO)), khoa=[D2]); a = len(v()); m.gd(1, cc=[huy_drep(D2)], khoa=[D2], coc=-500 * ADA); ghi(f'Số phiếu DRep của đề xuất trước và sau khi D2 hủy đăng ký: {a}, {len(v())}')
    m.den(e0 + 2); ghi(f'\nEpoch {e0 + 2}, đề xuất có hạn cuối ở epoch {e0 + 1}')
    thu('phiếu cho hành động quá hạn', ph=phieu(('drep', D1, ps, CO)), khoa=[D1])
    thu('khóa nóng của thành viên hết nhiệm kỳ (epoch 1)', ph=phieu(('uyban', NONG[2], ps, CO)), khoa=[NONG[2]])
    m.gd(1, dx=[de_xuat(THONG_TIN, R)]); B = max(ma_hd(x) for x in m.quan_tri()['proposals'] if x['proposedIn'] == e0 + 2)
    thu('thành viên hết nhiệm kỳ bỏ phiếu cho hành động còn hạn', ph=phieu(('uyban', NONG[2], B, CO)), khoa=[NONG[2]])
ghi.luu()
