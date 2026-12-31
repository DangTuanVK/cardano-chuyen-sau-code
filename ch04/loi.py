#!/usr/bin/env python3
"""Mỗi giao dịch dưới đây khác giao dịch đúng ở một chỗ; nút từ chối và nêu tên lỗi của quy tắc tương ứng.
Chạy: python3 loi.py <thư mục chưa tồn tại>  -> ket-qua/loi.txt, ket-qua/dung_tay.txt
Mã băm, số slot khác nhau giữa các lần chạy; tên lỗi thì không."""
import glob, json, os, sys
G = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [G, G + '/../thuvien']
import bech32, cbor
from gd import H, h224, hat, tap, vao, goi, ma_gd, kich_thuoc, ghi_tep, bu_phi, gon
from mang import Mang, Loi
import ed25519 as ed
out = []
def ghi(*a): s = ' '.join(map(str, a)); print(s, flush=True); out.append(s)
def dc(s): r = bech32.giai(s); return next(bytes(x) for x in (r if isinstance(r, tuple) else (r,)) if not isinstance(x, str))

with Mang(sys.argv[1]) as m:
    d = m.d; an, binh = dc(m.vi[1]), dc(m.vi[2]); k1, k2 = hat(m.khoa(1)), hat(m.khoa(2))
    pp = m.cli('conway', 'query', 'protocol-parameters', js=True); a, b = pp['txFeePerByte'], pp['txFeeFixed']
    e = m.tien(1); A = m.utxo(e)[e]['value']['lovelace']

    # 1. Dựng bằng tay một giao dịch trả 5 ADA, phí nhỏ nhất
    ghi('tham số: a =', a, ', b =', b); ghi('đầu vào', e[:8] + '…#' + e.split('#')[1], ':', A, 'lovelace')
    dung = lambda f: goi({0: tap([vao(e)]), 1: [[binh, 5000000], [an, A - 5000000 - f]], 2: f}, [k1])
    f, buoc = bu_phi(dung, a, b)
    for x in buoc: ghi('  thử phí %6d -> %d byte -> cần %d' % x)
    tx = dung(f); ghi('giao dịch:', len(tx), 'byte; kích thước tính phí:', kich_thuoc(tx)); ghi('thân:', tx[1:cbor.cat(tx)[0][1]].hex())
    t = ghi_tep(tx, d + '/dau'); ma = m.tx('txid', '--tx-file', t, '--output-text'); ghi('mã giao dịch tự tính khớp cardano-cli:', ma == ma_gd(tx))
    t0 = ghi_tep(goi({0: tap([vao(e)]), 1: [[binh, 5000000], [an, A - 5000000 - f + 1]], 2: f - 1}, [k1]), d + '/thieu')
    try: m.tx('submit', '--tx-file', t0); ghi('phí', f - 1, ': ĐƯỢC NHẬN')
    except Loi as x: ghi('phí', f - 1, ':', gon(x))
    m.gui(t, ma); ghi('phí', f, ': vào khối')
    open(G + '/ket-qua/dung_tay.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); out.clear()

    # Đăng ký một tài khoản thưởng, chưa ủy quyền cho DRep (chứng chỉ số 7)
    e = m.tien(1); A = m.utxo(e)[e]['value']['lovelace']; C = pp['stakeAddressDeposit']; moi, kh = b'\x07' * 32, b'\x08' * 32
    tk = b'\xe0' + h224(ed.khoa_cong_khai(moi)); tm = tk
    t = goi({0: tap([vao(e)]), 1: [[an, A - 400000 - C]], 2: 400000, 4: tap([[7, [0, tk[1:]], C]])}, [k1, moi]); m.gui(ghi_tep(t, d + '/dk'), ma_gd(t))
    # 2. Giao dịch chuẩn và các biến thể sai
    e = m.tien(1); A = m.utxo(e)[e]['value']['lovelace']; F = 400000; cu = vao(ma + '#0'); cu_tieu = tx and cbor.giai(tx)[0][0][0].gt[0]
    slot = lambda: m.cli('query', 'tip', js=True)['slot']
    chuan = {0: tap([vao(e)]), 1: [[binh, 5000000], [an, A - 5000000 - F]], 2: F}
    ns = [chr(48 + i % 10) * 28 for i in range(3)]
    dem = 0
    def thu(ten, sua=None, khoa=(k1,), tx=None, **k):
        global dem; dem += 1
        t = {x: y for x, y in {**chuan, **(sua or {})}.items() if y is not None}
        tx = tx or goi(t, khoa, **k)
        try: m.tx('submit', '--tx-file', ghi_tep(tx, f'{d}/s{dem}')); ghi(f'{ten} [{len(tx)} byte]\n    ĐƯỢC NHẬN'); return ma_gd(tx)
        except Loi as x: ghi(f'{ten} [{len(tx)} byte]\n   ', gon(x)[:900])
    ghi('== MEMPOOL và phép đo'); 
    thu('m1 mọi đầu vào đã tiêu', {0: tap([cu_tieu])})
    thu('m2 giao dịch quá 16384 byte, phí 0, chữ ký thiếu', {2: 0}, khoa=(), phu=cbor.ma({1: ['x' * 60] * 270}))
    ghi('== LEDGER')
    thu('l1 khai sai số dư ngân khố', {21: 1})
    la = h224(b'tai khoan la'); thu('l2 rút thưởng từ tài khoản chưa đăng ký', {5: {b'\xe0' + la: 0}})
    sk = next(iter(sorted(glob.glob(d + '/stake-delegators/delegator1/staking.skey')))); ks = hat(sk); tk = b'\xe0' + h224(ed.khoa_cong_khai(ks))
    thu('l3 rút thưởng 7 lovelace, khác số dư', {5: {tk: 7}, 1: [[binh, 5000000], [an, A - 5000000 - F + 7]]}, khoa=(k1, ks))
    thu('l4 rút thưởng khi chưa ủy quyền cho DRep', {5: {tm: 0}}, khoa=(k1, moi))
    thu('l5 đăng ký tài khoản, khai sai tiền đặt cọc', {4: tap([[7, [0, h224(ed.khoa_cong_khai(kh))], C + 1]]), 1: [[an, A - F - C - 1]]}, khoa=(k1, kh))
    ghi('== UTXOW')
    thu('w1 thiếu chữ ký của An', khoa=(k2,))
    x = bytearray(goi(chuan, (k1,))); i = cbor.cat(bytes(x))[1][1] - 1; x[i] ^= 1; thu('w2 chữ ký bị lật một bit', tx=bytes(x))
    thu('w3 yêu cầu thêm người ký 14, thiếu chữ ký', {14: tap([h224(ed.khoa_cong_khai(k2))])})
    mt = cbor.ma({674: {'msg': ['xin chào']}})
    thu('w4 có dữ liệu phụ, thân không có mã băm', phu=mt)
    thu('w5 thân có mã băm, thiếu dữ liệu phụ', {7: H(mt)})
    thu('w6 mã băm dữ liệu phụ sai', {7: H(b'')}, phu=mt)
    kb = [0, h224(ed.khoa_cong_khai(k1))]; ik = h224(b'\x00' + cbor.ma(kb))
    thu('w7 đúc bằng kịch bản không đính kèm', {9: {ik: {b'X': 1}}, 1: [[binh, 5000000], [an, [A - 5000000 - F, {ik: {b'X': 1}}]]]})
    thu('w8 kịch bản thừa', nc={1: tap([kb])})
    thu('w9 có mã băm toàn vẹn kịch bản nhưng không có kịch bản', {11: H(b'x')})
    ghi('== UTXO')
    thu('u1 phí nhỏ hơn mức tối thiểu', {2: 100, 1: [[binh, 5000000], [an, A - 5000000 - 100]]})
    s = slot(); thu('u2 hết hạn (khóa 3)', {3: s - 5}); thu('u3 chưa tới hạn (khóa 8)', {8: s + 5000})
    thu('u4 tập đầu vào rỗng', {0: tap([])})
    thu('u5 đầu vào không tồn tại cạnh đầu vào còn', {0: tap([vao(e), [H(b'la'), 0]])})
    thu('u6 đầu ra mang địa chỉ mạng chính', {1: [[bytes([binh[0] | 1]) + binh[1:], 5000000], [an, A - 5000000 - F]]})
    thu('u7 khóa 15 ghi mạng chính', {15: 1})
    thu('u8 hai vế lệch 1 lovelace', {1: [[binh, 5000001], [an, A - 5000000 - F]]})
    thu('u9 đầu ra 800000 lovelace', {1: [[binh, 800000], [an, A - 800000 - F]]})
    lon = {ik: {b'%032d' % j: 1 for j in range(150)}}
    thu('u10 giá trị của đầu ra quá 5000 byte', {9: lon, 1: [[an, [A - F * 30, lon]]], 2: F * 30}, nc={1: tap([kb])})
    thu('u11 cờ hợp lệ = false, không có kịch bản Plutus', hop_le=False)
    ghi('== Nhiều lỗi trong một giao dịch')
    thu('n1 phí 0, thừa 1 lovelace, đầu ra 1 lovelace, hết hạn, chữ ký của Bình', {2: 0, 1: [[binh, 1], [an, A]], 3: s - 5}, khoa=(k2,))
    thu('n2 sai ngân khố, tài khoản lạ, thiếu chữ ký', {21: 1, 5: {b'\xe0' + la: 0}}, khoa=(k2,))
    ghi('== Được nhận')
    thu('d1 rút 0 lovelace từ tài khoản đã ủy quyền cho DRep', {5: {tk: 0}}, khoa=(k1, ks)); e = m.tien(2); A = m.utxo(e)[e]['value']['lovelace']
    thu('d2 thừa chữ ký của An', {0: tap([vao(e)]), 1: [[binh, A - F]]}, khoa=(k1, k2))
open(G + '/ket-qua/loi.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
