#!/usr/bin/env python3
"""Một giao dịch chạy cùng một kịch bản V3 cho cả sáu mục đích: chỉ số redeemer, thứ tự gom, scriptInfo mà nút dựng, chỉ số sai.
Chạy: python3 muc_dich.py <thư mục chưa tồn tại>  -> ket-qua/muc_dich.txt   (khoảng 40 giây)
Kịch bản báo lỗi khi redeemer là 1; thông báo lỗi chứa ngữ cảnh của từng lần chạy."""
import base64, sys
from chung import *
from ngu_canh import hien
import ed25519 as ed
RD = '[(builtin unIData) [(force (builtin headList)) [(force (builtin tailList)) [(force (force (builtin sndPair))) [(builtin unConstrData) c]]]]]'
S = kb(f'(lam c (force [(force (builtin ifThenElse)) [(builtin equalsInteger) {RD} (con integer 1)] (delay (error)) (delay (con unit ()))]))')
S2 = kb('(lam r (lam c (con unit ())))', nn=2); P, P2 = bam_kb(S), bam_kb(S2)
os.environ['CONWAY'] = json.dumps({'constitution': {'anchor': {'dataHash': '00' * 32, 'url': ''}, 'script': P.hex()}})
LOAI = ['tiêu', 'đúc', 'chứng chỉ', 'rút thưởng', 'bỏ phiếu', 'đề xuất']; NHANH = ['MintingScript', 'SpendingScript', 'RewardingScript', 'CertifyingScript', 'VotingScript', 'ProposingScript']
def moi_ngu_canh(e):
    """Ngữ cảnh V3 của mọi lần chạy hỏng, theo thứ tự trong thông báo của nút."""
    r = []
    for x in dict.fromkeys(re.findall(r'"([A-Za-z0-9+/]{200,}={0,2})"', str(e))):
        b = base64.b64decode(x); i, j = cbor.cat(b)[2]; r.append(uplc.giai_data(b[i:j]))
    return r
if __name__ == '__main__':
    ghi = Ghi('muc_dich')
    with Mang(sys.argv[1], epoch=4000) as m:
        b = Ban(m); an, F = b.an, ADA; k1, k2 = b'\x21' * 32, b'\x22' * 32; K1, K2 = (h224(ed.khoa_cong_khai(k)) for k in (k1, k2)); TK, TS = b'\xe0' + K1, b'\xf0' + P
        gs = m.cli('conway', 'query', 'gov-state', '--output-json', js=True); coc, cd, cg = b.pp['stakeAddressDeposit'], b.pp['dRepDeposit'], b.pp['govActionDeposit']
        NEO = ['https://example.invalid/', b'\0' * 32]; dx = lambda hd: [cg, TK, hd, NEO]; GOC = [0, K1]; PG = h224(b'\0' + cbor.ma(GOC))
        ghi(f'Kịch bản V3 {len(S[1])} byte, mã băm {P.hex()}; hiến pháp khai cùng mã băm:', gs['constitution']['script'] == P.hex())
        # chuẩn bị: tài khoản và DRep của kịch bản và của khóa K1, một đề xuất để bỏ phiếu
        i = b.chuan_bi([[an, 10 * ADA], [an, 3 * cg], {0: dc_kb(S), 1: 5 * ADA, 2: [1, cbor.Tag(24, cbor.ma(1764))]}, {0: dc_kb(S), 1: 5 * ADA}] + [[an, 20 * ADA]] * 6 + [{0: dc_kb(S2), 1: 5 * ADA}]); X = lambda *n: tap([vao(f'{i}#{j}') for j in n])
        e = m.tien(1); A = m.utxo(e)[e]['value']['lovelace']
        cc = [[7, [1, P], coc], [9, [1, P], [2]], [7, [0, K1], coc], [9, [0, K1], [2]], [16, [1, P], cd, None], [16, [0, K1], cd, None]]
        t = goi_kb({0: tap([vao(e)]), 1: [[an, A - F - 2 * coc - 2 * cd - cg]], 2: F, 4: tap(cc), 13: X(0), 20: tap([dx([6])])}, [b.k, k1], b.mh, {(2, j): [0, DU] for j in (0, 1, 4)}, [S]); x = b.gui(t, True)
        if x: raise SystemExit(gon(x))
        HD = (bytes.fromhex(ma_gd(t)), 0)
        # giao dịch sáu mục đích
        DOI = [0, None, {8: 100}, P]
        def tx(rdm, hop_le=True, **k):
            than = {0: X(1, 2, 3), 1: [[an, [3 * cg + 10 * ADA - F - coc - 2 * cg, {P: {b'a': 1}, PG: {b'b': 1}}]]], 2: F, 4: tap([[7, [0, K2], coc], [18, [1, P], None]]), 5: {TK: 0, TS: 0}, 9: {P: {b'a': 1}, PG: {b'b': 1}}, 13: X(0),
                    19: {(2, K1): {HD: [1, None]}, (3, P): {HD: [1, None]}}, 20: tap([dx([6]), dx(DOI)]), **k.pop('them', {})}
            return goi_kb(than, [b.k, k1, k2], b.mh, rdm, [S], hop_le=hop_le, nc={1: tap([GOC])}, **k)
        iD = sorted([P, PG]).index(P); CS = [(0, 1), (0, 2), (1, iD), (2, 1), (3, 0), (4, 0), (5, 1)]
        ghi('Khóa redeemer (loại, chỉ số):', CS, '| kịch bản gốc trong trường đúc có mã băm', PG.hex()[:8])
        ghi('\n[1] Redeemer 1 ở mọi mục đích, cờ = true: mọi lần chạy đều hỏng'); e = b.gui(tx({k: [1, DU] for k in CS})); ds = moi_ngu_canh(e); ghi('   ', ten_loi(e), '| số ngữ cảnh trong thông báo:', len(ds))
        ghi(f'    TxInfo giống nhau ở mọi lần chạy: {all(d[2][0] == ds[0][2][0] for d in ds)}')
        ngan = lambda s: re.sub('#' + P.hex()[:8] + '…', '#S', s)
        for n, d in enumerate(ds): si = d[2][2]; ghi(f'    {n + 1}. {NHANH[si[1]]:<17}{ngan(hien(si))}')
        rd = ds[0][2][0][2][9]; ghi('    khóa của txInfoRedeemers, theo thứ tự:', ' | '.join(ngan(hien(k))[:46] for k, _ in rd[1]))
        ghi('    khóa của txInfoWdrl:', ' | '.join(ngan(hien(k)) for k, _ in ds[0][2][0][2][6][1]), '| byte địa chỉ: tài khoản khóa', TK[:1].hex() + '…, tài khoản kịch bản', TS[:1].hex() + '…')
        ghi('\n[2] Chỉ một mục đích có redeemer 1'); e = b.gui(tx({k: [int(k[0] == 3), DU] for k in CS})); ds = moi_ngu_canh(e); ghi('   ', ten_loi(e), '| số ngữ cảnh:', len(ds), '|', ngan(hien(ds[0][2][2])))
        ghi('\n[3] Đặt sai chỉ số (redeemer 0)')
        def doi(a, c): return {(c if k == a else k): [0, DU] for k in CS}
        for ten, a, c in (('rút thưởng: 1 thay cho 0 (xếp theo byte địa chỉ)', (3, 0), (3, 1)), ('chứng chỉ: 0 thay cho 1', (2, 1), (2, 0)), ('đề xuất: 0 thay cho 1', (5, 1), (5, 0)), ('bỏ phiếu: 1 thay cho 0', (4, 0), (4, 1))): ghi(f'    {ten}\n        ' + ten_loi(b.gui(tx(doi(a, c)))))
        ghi('\n[4] Chỉ số đúng, redeemer 0'); t = tx({k: [0, DU] for k in CS}); e = b.gui(t, True); ghi('   ', ten_loi(e) if e else f'nhận và vào khối; {len(t)} byte, {len(CS)} lần chạy, khai {len(CS) * DU[0]} mem và {len(CS) * DU[1]} cpu')
        ghi('\n[5] Kịch bản V2 ở mục đích đúc, giao dịch có phần mà V2 không mô tả được'); RX = re.compile(r'\b(CertificateNotSupported|VotingProceduresFieldNotSupported|ProposalProceduresFieldNotSupported|PlutusPurposeNotSupported|TreasuryDonationFieldNotSupported)\b')
        k3 = b'\x23' * 32; K3 = h224(ed.khoa_cong_khai(k3))
        for n, (ten, th, tru) in enumerate((('chứng chỉ loại 7, đăng ký tài khoản có ghi tiền cọc', {4: tap([[7, [0, K3], coc]])}, coc), ('chứng chỉ loại 18, cập nhật DRep', {4: tap([[18, [0, K1], None]])}, 0), ('chứng chỉ loại 9, ủy phiếu', {4: tap([[9, [0, K1], [3]]])}, 0), ('một phiếu bầu', {19: {(2, K1): {HD: [0, None]}}}, 0))):
            t = goi_kb({0: X(4 + n), 1: [[an, [20 * ADA - F - tru, {P2: {b'v': 1}}]]], 2: F, 9: {P2: {b'v': 1}}, 13: X(0), **th}, [b.k, k1, k3], b.mh, {(1, 0): [0, DU]}, [S2], hop_le=False); e = b.gui(t)
            ghi(f'    {ten}\n        ' + (' '.join(dict.fromkeys(RX.findall(str(e)))) or ten_loi(e)))
        ghi('\n[6] Giao dịch không có kịch bản nhưng ghi cờ = false')
        ghi('   ', ten_loi(b.gui(goi({0: X(9), 1: [[an, 19 * ADA]], 2: F, 13: X(0)}, [b.k], hop_le=False))))
    ghi.luu()
