#!/usr/bin/env python3
"""Gửi một giao dịch có kịch bản hỏng, cờ = true, qua hai lối: ổ cắm cục bộ (như cardano-cli) và giao thức nút--nút (như một nút lân cận).
Chạy: python3 tu_xa.py <thư mục chưa tồn tại>  -> ket-qua/tu_xa.txt   (khoảng 100 giây: nút đợi 60 giây sau khi kết nối mới hỏi giao dịch)
Phần khách nút--nút viết bằng ổ cắm TCP: bắt tay (giao thức số 0) và TxSubmission2 (giao thức số 4), chạy với nút của mạng cục bộ."""
import re, socket, struct, sys, time
from concurrent.futures import ThreadPoolExecutor
from chung import *
ghi = Ghi('tu_xa')
class Khach:
    """Một kết nối nút--nút chỉ khởi xướng; khung tin: 4 byte giờ, 2 byte số giao thức (bit cao = chiều trả lời), 2 byte độ dài."""
    def __init__(s, cong): s.o = socket.create_connection(('127.0.0.1', cong), 100); s.dem = {}
    def gui(s, so, b): s.o.sendall(struct.pack('>IHH', int(time.monotonic() * 1e6) & 0xffffffff, so, len(b)) + b)
    def doc(s, n):
        b = b''
        while len(b) < n:
            x = s.o.recv(n - len(b))
            if not x: raise EOFError('nút đóng kết nối')
            b += x
        return b
    def nhan(s, so):
        """Bản tin CBOR kế tiếp của giao thức so."""
        while True:
            b = s.dem.get(so, b'')
            if b:
                try: v, n = cbor.giai(b); s.dem[so] = b[n:]; return v
                except (IndexError, ValueError): pass
            _, p, n = struct.unpack('>IHH', s.doc(8)); p &= 0x7fff; s.dem[p] = s.dem.get(p, b'') + s.doc(n)
def nop(cong, tx):
    """Báo mã giao dịch, chờ nút hỏi, nộp thân; trả về nhật ký."""
    k, nk = Khach(cong), []
    # phiên bản 14, mạng 42, chỉ khởi xướng
    k.gui(0, cbor.ma([0, {14: [42, True, 0, False]}])); r = k.nhan(0)
    nk.append(f'bắt tay: nút chọn phiên bản {r[1]}' if r[0] == 1 else f'bắt tay bị từ chối {r}')
    # 6: số thứ tự của Conway
    ma, bao = [6, bytes.fromhex(ma_gd(tx))], False
    k.gui(4, b'\x81\x06') # MsgInit
    while True:
        r = k.nhan(4)
        if r[0] == 0: # MsgRequestTxIds
            nk.append(f'nút hỏi mã: chờ={r[1]}, đã nhận {r[2]}, xin {r[3]}')
            if r[1] and bao: return nk, k # nút đã xử lý xong
            ds = b'' if bao else cbor.ma([ma, len(tx) + 5])
            k.gui(4, b'\x82\x01\x9f' + ds + b'\xff'); bao = True # MsgReplyTxIds
        elif r[0] == 2: # MsgRequestTxs
            nk.append(f'nút xin {len(r[1])} thân')
            k.gui(4, b'\x82\x03\x9f' + cbor.ma([6, cbor.Tag(24, tx)]) + b'\xff')
if __name__ == '__main__':
    with Mang(sys.argv[1], epoch=4000) as m:
        b = Ban(m); D = [1, cbor.Tag(24, cbor.ma(1764))]; KD = {0: dc_kb(CBH), 1: 5 * ADA, 2: D}; i = b.chuan_bi([[b.an, 10 * ADA], [b.an, 10 * ADA], KD, KD])
        X = lambda n: tap([vao(f'{i}#{n}')]); cong = int(re.search(r'--port[ =]+(\d+)', open(f'/proc/{pid_nut(m)}/cmdline').read().replace('\0', ' '))[1])
        tx = lambda n, r, co: goi_kb({0: X(n + 2), 1: [[b.an, 4 * ADA]], 2: ADA, 13: X(n), 16: [b.an, 8500000], 17: 1500000}, [b.k], b.mh, {(0, 0): [r, DU]}, [CBH], hop_le=co)
        def trang_thai(n, j):
            u = m.utxo(f'{i}#{n}', f'{i}#{n + 2}', f'{j}#0', f'{j}#1'); co = lambda k: 'có' if k in u else 'không'
            ghi('    trong tập UTXO: thế chấp', co(f'{i}#{n}'), '| đầu vào kịch bản', co(f'{i}#{n + 2}'), '| đầu ra thường', co(f'{j}#0'), '| đầu ra hoàn', co(f'{j}#1'))
        A, B = tx(0, 41, True), tx(1, 42, False)
        ghi('[1] Ổ cắm cục bộ')
        for t, ten in ((A, 'redeemer 41, cờ = true'), (B, 'redeemer 42, cờ = false')): ghi(f'    {ten}:', ten_loi(b.gui(t)))
        with ThreadPoolExecutor(2) as ex: kq = list(ex.map(lambda t: nop(cong, t), (A, B)))         # hai kết nối cùng lúc
        for _ in range(60):
            if all(m.utxo(ma_gd(t) + f'#{o}') for t, o in ((A, 1), (B, 0))): break
            time.sleep(.5)
        for n, (t, ten) in enumerate(((A, 'redeemer 41, cờ = true'), (B, 'redeemer 42, cờ = false'))):
            ghi(f'\n[{n + 2}] Giao thức nút--nút: {ten}, {len(t)} byte'); [ghi('   ', x) for x in kq[n][0]]; trang_thai(n, ma_gd(t))
    ghi.luu()
