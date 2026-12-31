#!/usr/bin/env python3
"""Tính lại các con số suy ra từ hằng số trong mã nguồn. Chạy: python3 bai_toan.py  -> ket-qua/bai_toan.txt"""
from math import ceil, log
from giao_thuc import *
ghi = Ghi('bai_toan'); MAU = 12288; NHO, GDMAX = 0xffff, 65540
khung = lambda n: n + ceil(n / MAU) * 8                      # framedSize
bien = lambda n: n + n // 10                                 # ingressLimitWithMargin
len_tran = lambda n, d: -(-n // d)
lo = lambda n: khung(2) + khung(n) + khung(2)
ghi('A. giới hạn hàng đợi vào (byte): bên khởi xướng / bên trả lời')
cs = bien(300 * khung(1400)), bien(khung(NHO))
bf = bien(max(10 * lo(2097154), 100 * lo(90112))), bien(max(len_tran(NHO, 90), 100) * khung(90))
yc = [4 + 44, 5, 5]; gd = bien(max(len_tran(NHO, sum(yc)), 10) * sum(map(khung, yc))), bien(10 * (khung(48) + khung(GDMAX)))
for t, x in (('ChainSync', cs), ('BlockFetch', bf), ('TxSubmission', gd), ('KeepAlive', (bien(khung(1280)),) * 2), ('PeerSharing', (4 * 1440, bien(1440)))): ghi(f'   {t:<13}{x[0]:>12,}{x[1]:>12,}'.replace(',', ' '))
ghi('   số RequestNext 10 byte lọt vào hàng đợi ChainSync của bên trả lời:', cs[1] // 10)
ghi('B. các khoảng lùi khi tìm điểm giao')
def fib(k):
    r, a, b = [0], 1, 2
    while a < k: r.append(a); a, b = b, a + b
    return r + [k]
def mu(k):
    r, a = [0], 1
    while a < k: r.append(a); a *= 2
    return r + [k]
for t, f in (('Fibonacci', fib), ('lũy thừa 2', mu)): x = f(2160); ghi(f'   {t}, k = 2160: {len(x)} điểm:', *x); ghi('      tải lại thừa nhiều nhất:', max(b - a - 1 for a, b in zip(x, x[1:])), 'header; tỷ số khoảng lùi thử / độ sâu thật lớn nhất', f'{max(b / (a + 1) for a, b in zip(x, x[1:]) if a):.2f}')
ghi(f'   cỡ FindIntersect với {len(fib(2160))} điểm trên mạng chính (slot 4 byte):', len(cbor.ma([4, [[2 * 10**8, bytes(32)]] * len(fib(2160))])), 'byte')
ghi('C. xác suất chuỗi trung thực không có khối trong t giây, f = 0,05')
for t in (10, 120, 601, 911): ghi(f'   t = {t:>3}: {.95 ** t:.3g}')
ghi(f'   số lần báo nhầm mỗi năm của một kết nối nếu hạn cố định: 601 s: {365 * 86400 * .05 * .95 ** 601:.2g}; 911 s: {365 * 86400 * .05 * .95 ** 911:.2g}')
ghi('D. tải tuần tự và gửi dồn, trễ một chiều d = 75 ms, 1 triệu header')
d, n = .075, 10**6
for w in (1, 200, 300): ghi(f'   w = {w:>3}: {n * 2 * d / w / 3600:8.3f} giờ, {w / (2 * d):8.0f} header/giây')
ghi(f'   băng thông cần cho w = 300, header 850 byte: {300 / (2 * d) * 858 * 8 / 1e6:.1f} Mbit/s')
ghi('E. lan một khối 90 kB qua h chặng: 3d mỗi chặng cộng thời gian phát thân, d = 75 ms, 50 Mbit/s')
for h in (1, 3, 5, 6): ghi(f'   h = {h}: {h * (3 * d + 90112 * 8 / 50e6):.2f} s; một pha (header và thân cùng lúc): {h * (d + 90112 * 8 / 50e6):.2f} s')
ghi('   dữ liệu nhận với 20 nút hot: hai pha', 20 * 850 + 90112, 'byte; đẩy cả thân từ mọi nút', 20 * (850 + 90112), 'byte')
ghi('F. xác suất cả 20 nút nóng đều thuộc đối thủ, tỷ lệ đối thủ p trong nguồn chọn: ', *[f'p={p}: {p ** 20:.2g}' for p in (.2, .5, .9)])
b = bytes.fromhex('00003039800200028101'); t, m, l = struct.unpack('>IHH', b[:8]); ghi('G. khung 00003039 8002 0002 8101: giờ', t, 'micro giây, chiều', m >> 15, ', giao thức', m & 0x7fff, ', độ dài', l, ', bản tin', ten(CHUOI, cbor.giai(b[8:])[0]))
ghi('H. RequestNext cắt thành hai khung một byte: hàng đợi chịu được', cs[1] // 18, 'yêu cầu; cửa sổ 300 dùng', 300 * 10, 'tới', 300 * 18, 'byte')
ghi('I. thân khối lớn nhất để 5 chặng không quá 5 giây (75 ms, 50 Mbit/s):', round((1 - 3 * d) * 50e6 / 8), 'byte')
goc = lambda x: sum(a ** .5 for a in x); tt = [.009] * 100
for m in (1, 100): x = [.1 / m] * m; ghi(f'J. đối thủ giữ 10% stake chia thành {m:>3} pool: xác suất được chọn theo căn bậc hai {100 * goc(x) / (goc(x) + goc(tt)):.2f}%, theo stake 10%')
ghi('K. churn: 20% hoặc ít nhất 1 (hoặc ít nhất u)'); giam = lambda v, u=1: max(0, v - max(u, 1, v // 5))
for t, kb, kn, kh in (('nút thường', 150, 30, 20), ('nút sổ cái lớn', 15, 10, 5)):
    h = giam(kh); e = giam(kn - kh, kh - h) + kh; b = giam(kb - kn, kn - e) + kn; ghi(f'   {t}: nóng {kh} -> {h}, đã nối {kn} -> {e}, đã biết {kb} -> {b}')
ghi('   20 nút nóng đều xấu; mỗi chu kỳ thay 4, nút mới xấu với xác suất p: xác suất còn bị che khuất sau t chu kỳ là p^4t, số chu kỳ trung bình 1/(1 - p^4)')
for p in (.2, .5, .9): ghi(f'   p = {p}: sau 1, 5, 24 chu kỳ:', *[f'{p ** (4 * t):.2g}' for t in (1, 5, 24)], f'; trung bình {1 / (1 - p ** 4):.2f} chu kỳ')
ghi('L. ước lượng thời gian tải: 2G + (100 + byte đang chờ + byte xin) x 2 micro giây; hạn 2 giây'); S = 2e-6
for g, cho, xin in ((.075, 0, 90112), (.075, 10 * 90112, 90112), (.9, 0, 90112), (.92, 0, 90112)): ghi(f'   G = {1000 * g:.0f} ms, đang chờ {cho}, xin {xin}: {2 * g + (100 + cho + xin) * S:.4f} s')
ghi(f'   G lớn nhất để một thân 90112 byte kịp hạn: {(2 - 90212 * S) / 2:.4f} s; số thân dồn tối đa kịp hạn khi G = 75 ms: {int(((2 - .15) / S - 100) // 90112)}')
for g in (.01, .075, .3): ghi(f'   mức thấp, mức cao khi G = {1000 * g:.0f} ms: {(x := max(196608, ceil(round((2 * g + .02) / S, 6))))}, {2 * x} byte')
ghi(f'   G bắt đầu nâng mức thấp: {(196608 * S - .02) / 2 * 1000:.1f} ms')
ghi('M. trễ một chiều tăng từ 20,4 lên 500 ms, mẫu mỗi 11 giây: số mẫu để G vượt 41,4 ms, vượt 250 ms'); g, n, m = 20.4, 0, {}
while len(m) < 2:
    n += 1; g += .011 * (500 - g)
    if g > 41.4 and 1 not in m: m[1] = n
    if g > 250: m[2] = n
ghi('  ', *[f'{x} mẫu ({11 * x} s)' for x in m.values()])
ghi('N. xô rò: C = 100000, 500 mỗi giây'); C, R = 10**5, 500
for r in (0, 1, 250, 499): ghi(f'   nhận {r} header mới mỗi giây: cạn sau {C / (R - r):.1f} s, nhận {r * C / (R - r):.0f} header')
ghi('   thời gian tối đa để đưa n header mà không cạn: n = 2160:', (C + 2160) / R, 's; n = 10^7:', f'{(C + 10**7) / R / 3600:.2f} giờ'); ghi(f'   RTT lớn nhất để cửa sổ 200, 300 đạt 500 header mỗi giây: {200 / R} s, {300 / R} s')
ghi('O. trễ nhận kết nối vào: 0 tới 384, tuyến tính tới 5 s ở 512:', *[f'{x}: {5 * max(0, x - 384) / 128:.2f} s' for x in (384, 400, 448, 511)])
ghi('P. nút nóng có trễ một chiều (ms) nhỏ hơn 3 lần trễ nhỏ nhất: còn kịp được yêu cầu thân khối')
for ds in ((30, 50, 85, 100, 200), (50, 85, 100, 200)): ghi(f'   {ds}: ngưỡng {3 * min(ds)}, kịp', [d for d in ds if d < 3 * min(ds)])
ghi.luu()
