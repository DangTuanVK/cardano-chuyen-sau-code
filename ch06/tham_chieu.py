#!/usr/bin/env python3
"""Tham chiếu: kích thước và phí của bốn cách đưa kịch bản và datum; đọc chung một đầu ra so với tiêu; datum kèm thêm nào được phép.
Chạy: python3 tham_chieu.py <thư mục chưa tồn tại>  -> ket-qua/tham_chieu.txt   (khoảng 50 giây)"""
import sys
from chung import *
from gd import bu_phi, kich_thuoc
from plutus import phi_kb
os.environ['THAMSO'] = json.dumps({'minFeeA': 44, 'minFeeB': 155381})                            # giá theo byte như mạng chính
if __name__ == '__main__':
    ghi = Ghi('tham_chieu')
    with Mang(sys.argv[1], epoch=4000) as m:
        b = Ban(m); an = b.an; HD = H(cbor.ma(1764)); TT = [1, cbor.Tag(24, cbor.ma(1764))]; kbt = lambda k: cbor.Tag(24, cbor.ma(list(k))); a_, b_, rf = (b.pp[k] for k in ('txFeePerByte', 'txFeeFixed', 'minFeeRefScriptCostPerByte'))
        LON = kb('[(lam x (lam c (con unit ()))) (con bytestring #' + '5a' * 3000 + ')]')                      # kịch bản luôn đạt, chứa 3000 byte
        KBS = [CBH, LON]; RD = [42, 0]
        ds = [[an, 10 * ADA]] + [{0: dc_kb(k), 1: 5 * ADA, 2: d} for k in KBS for d in ([0, HD], TT)] + [{0: an, 1: 20 * ADA, 3: kbt(k)} for k in KBS] + [{0: an, 1: 2 * ADA, 2: TT}] + [[an, 5 * ADA]] * 8 + [{0: an, 1: 2 * ADA, 2: [0, H(cbor.ma(7))]}, {0: dc_kb(CBH), 1: 5 * ADA, 2: TT}]
        i = b.chuan_bi(ds); X = lambda *n: tap([vao(f'{i}#{j}') for j in n]); r = lambda x: {(0, 0): [x, DU]}; tx_phi = phi_kb(r(0), b.pp['executionUnitPrices'])
        ghi(f'[1] Phí nhỏ nhất của cùng một lần tiêu; đơn vị khai {DU} tốn {tx_phi} lovelace; {a_} lovelace mỗi byte giao dịch, {rf} mỗi byte kịch bản tham chiếu')
        for n, k in enumerate(KBS):
            s = len(k[1]); ghi(f'    kịch bản dài {s} byte')
            for ten, tc, tt in (('kịch bản và datum trong nhân chứng', 0, 0), ('kịch bản trong nhân chứng, datum gắn trực tiếp', 0, 1), ('kịch bản tham chiếu, datum trong nhân chứng', 1, 0), ('kịch bản tham chiếu, datum gắn trực tiếp', 1, 1)):
                def dung(f, hl=False): return goi_kb({0: X(1 + 2 * n + tt), 1: [[an, 5 * ADA - f]], 2: f, 13: X(0), **({18: X(5 + n)} if tc else {})}, [b.k], b.mh, r(RD[n]), [] if tc else [k], dat=None if tt else [1764], nn=[3], hop_le=hl)
                f, _ = bu_phi(dung, a_, b_, tx_phi + tc * rf * s)
                def ung(f): e = b.gui(dung(f)); return ten_loi(e)
                ghi(f'        {ten:<48}{kich_thuoc(dung(f)):6} byte  phí {f:7}   nút: phí này -> {"đủ" if ung(f) == "ValidationTagMismatch PassedUnexpectedly" else ung(f)}; bớt 1 -> {ung(f - 1)}')
        ghi('\n[2] Bốn giao dịch cùng đọc một đầu ra, sau đó bốn giao dịch cùng tiêu đầu ra đó'); O = 7
        def doc(n, ra=0): return goi({0: X(8 + n), 1: [[an, 4 * ADA - ra]], 2: ADA, 18: X(O)}, [b.k])
        def tieu(n): return goi({0: X(O), 1: [[an, ADA + n]], 2: ADA - n}, [b.k])
        kq = lambda e: ten_loi(e) or gon(e)[:90] if e else 'nhận'
        ghi('    đọc:', ' | '.join(kq(b.gui(doc(n))) for n in range(4))); ghi('    tiêu:', ' | '.join(kq(b.gui(tieu(n))) for n in range(4)))
        ghi('    đọc, gửi sau khi giao dịch tiêu đã vào bộ nhớ chờ:', kq(b.gui(doc(4))))
        import time
        for _ in range(200):
            if m.utxo(ma_gd(tieu(0)) + '#0'): break
            time.sleep(.25)
        ghi('    sau khi vào khối, đầu ra của bốn giao dịch đọc:', sum(bool(m.utxo(ma_gd(doc(n)) + '#0')) for n in range(4)), '| của giao dịch tiêu thứ nhất:', len(m.utxo(ma_gd(tieu(0)) + '#0')))
        ghi('\n[3] Datum kèm thêm trong nhân chứng, giao dịch tiêu một đầu ra có datum gắn trực tiếp'); D7 = [0, H(cbor.ma(7))]; Q = 17
        def thu(ten, them=None, ra=None, vao_=(Q,), dat=(7,)):
            v = sorted(vao_); t = goi_kb({0: X(*v), 1: [ra or [an, 5 * ADA * len(v) - ADA]], 2: ADA, 13: X(0), **(them or {})}, [b.k], b.mh, {(0, v.index(Q)): [42, DU]}, [CBH], dat=list(dat), hop_le=False); ghi(f'    {ten}\n        ' + ten_loi(b.gui(t)))
        thu('không đầu ra nào nhắc tới datum 7'); thu('một đầu ra mới ghi mã băm của 7', ra={0: an, 1: 4 * ADA, 2: D7}); thu('một đầu ra được tham chiếu ghi mã băm của 7', {18: X(16)})
        thu('kèm datum 1764, đã gắn trực tiếp ở đầu ra bị tiêu', dat=(1764,)); thu('đầu vào khóa bằng khóa ghi mã băm của 7', vao_=(16, Q), ra=[an, 6 * ADA])
    ghi.luu()
