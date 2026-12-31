#!/usr/bin/env python3
"""TxSubmission nhìn từ bên có giao dịch: nút xin mã, xin thân, xác nhận ra sao; sau đó chuyển một giao dịch thật bằng chính giao thức này.
Chạy: python3 giao_dich.py <thư mục chưa tồn tại>  -> ket-qua/giao_dich.txt"""
import json
from giao_thuc import *
sys.path += [G + '/../ch10']
from nut import Nut
ghi = Ghi('giao_dich')
def ds(dau, x): return bytes([0x82, dau, 0x9f]) + b''.join(cbor.ma(a) for a in x) + b'\xff'       # danh sách độ dài không xác định như CDDL
def mo(m):
    k = Noi.toi(m.cong); k.bat_tay(); k.gui(GD, [6]); return k
def phuc_vu(k, ma, than, cho, in_ra=True):
    """Trả lời các yêu cầu của nút với hàng đợi ma = [(mã, cỡ)]; than: mã -> byte giao dịch. Dừng khi không còn yêu cầu trong cho giây."""
    fifo, sau, t0, xin = [], 0, time.monotonic(), []; k.o.settimeout(cho)
    while True:
        try: r = k.nhan(GD)
        except socket.timeout: return xin
        t = f'{1000 * (time.monotonic() - t0):7.1f} ms'
        if r[0] == 0:
            _, chan, ack, req = r; fifo = fifo[ack:]; gui = ma[sau:sau + req]; sau += len(gui); fifo += [x[0] for x in gui]
            if in_ra: ghi(f'{t}  RequestTxIds({"chặn" if chan else "không chặn"}, xác nhận {ack}, xin {req})'.ljust(62) + (f'ReplyTxIds: {len(gui)} mã' if gui or not chan else 'chưa có mã: giữ lượt, chờ') + f'; chưa xác nhận {len(fifo)}')
            if gui or not chan: k.gui(GD, ds(1, [[[6, a], n] for a, n in gui]))
        else:
            xin += [x[1] for x in r[1]]; co = [than[x[1]] for x in r[1] if x[1] in than]
            if in_ra: ghi(f'{t}  RequestTxs({len(r[1])} mã)'.ljust(62) + f'ReplyTxs: {len(co)} thân')
            k.gui(GD, ds(3, [[6, cbor.Tag(24, x)] for x in co]))
if __name__ == '__main__':
    with Nut(sys.argv[1], k=200, epoch=4000, cong=4140) as m:
        m.sua('configuration.yaml', lambda c: c['Configuration']['Network'].update(TxSubmissionInitDelay=0))
        m.chay(); m.cho(lambda t: t.get('block', 0) >= 2)
        ghi('A. 24 mã không có thật, thân luôn trả thiếu'); k = mo(m); phuc_vu(k, [(H(b'%d' % i), 300) for i in range(24)], {}, 3); k.dong()
        K = m.d + '/utxo-keys/utxo1/utxo'; vi = m.cli('address', 'build', '--payment-verification-key-file', K + '.vkey'); T = ('conway', 'transaction')
        u = m.cli('query', 'utxo', '--address', vi, '--output-json', js=True); v, tien = max(((a, b['value']['lovelace']) for a, b in u.items()), key=lambda x: x[1])
        m.cli(*T, 'build-raw', '--tx-in', v, '--tx-out', f'{vi}+{tien - 10**6}', '--fee', 10**6, '--out-file', m.d + '/t'); m.cli(*T, 'sign', '--tx-body-file', m.d + '/t', '--signing-key-file', K + '.skey', '--out-file', m.d + '/tk')
        b = bytes.fromhex(json.load(open(m.d + '/tk'))['cborHex']); ma = m.cli(*T, 'txid', '--tx-file', m.d + '/tk', '--output-text')
        ghi(f'B. một giao dịch thật, {len(b)} byte, mã {ma[:16]}...'); k, a, c = mo(m), mo(m), mo(m); k2 = [(bytes.fromhex(ma), len(b))]
        x = phuc_vu(k, k2, {k2[0][0]: b}, .02)
        ghi('   kết nối thứ hai công bố cùng mã khi giao dịch còn trong mempool'); y = phuc_vu(a, k2, {k2[0][0]: b}, .02)
        for _ in range(100):
            if m.cli('query', 'utxo', '--tx-in', ma + '#0', '--output-json', js=True): ghi('   giao dịch đã vào khối: UTXO', ma[:16] + '...#0 tồn tại'); break
            time.sleep(.1)
        else: ghi('   giao dịch KHÔNG vào khối')
        ghi('   kết nối thứ ba công bố cùng mã sau khi giao dịch đã vào khối'); z = phuc_vu(c, k2, {k2[0][0]: b}, .3)
        ghi('   số lần nút xin thân, ba kết nối:', len(x), len(y), len(z))
    ghi.luu()
