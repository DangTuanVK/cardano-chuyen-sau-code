#!/usr/bin/env python3
"""Tiến hóa khóa KES dạng tổng: ví dụ nhỏ 4 chu kỳ (d = 2) và cỡ dùng trên Cardano (d = 6).
Chạy: python3 tien_hoa_kes.py  -> ket-qua/tien_hoa_kes.txt (cardano-cli phải có trên PATH)"""
import json, os, subprocess, sys, tempfile, time
G = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, G + '/../thuvien')
import cbor, ed25519 as ed, kes
out = []
def ghi(*a): s = ' '.join(map(str, a)); print(s); out.append(s)
def n(b): return b.hex()[:8] if any(b) else '(đã xóa)'
hat = bytes(range(32)); sk, vk = kes.sinh(hat, 2); goc = sk
ghi('d = 2, hạt 000102...1f, khóa kiểm tra', n(vk)); r1 = goc[1]
la = {}
for t in range(4):
    con = sk[0]; la[t] = con[0]
    ghi(f'chu kỳ {t}: lá {n(con[0])}  r1 tầng 1 {n(con[1])}  r1 tầng 2 {n(sk[1])}  | vk lá {n(con[2])} {n(con[3])} | vk nhánh {n(sk[2])} {n(sk[3])}')
    s = kes.ky(sk, t, b'khoi', 2)
    ghi('   chữ ký', len(s), 'byte; kiểm ở chu kỳ 0..3:', [kes.kiem(vk, u, b'khoi', s, 2) for u in range(4)])
    sk = kes.cap_nhat(sk, t, 2)
ghi('cập nhật sau chu kỳ 3:', sk)
sk2 = kes.cap_nhat(kes.cap_nhat(goc, 0, 2), 1, 2); lo = kes.xuat(sk2)
ghi('hạt của lá 0, 1 còn trong khóa ở chu kỳ 2?', la[0] in lo, la[1] in lo)
ghi('\nkích thước theo d: số chu kỳ, khóa bí mật, khóa kiểm tra, chữ ký (byte)')
for d in range(8): ghi(f'  d = {d}: {2 ** d:>4} {32 + 96 * d:>5} {32:>4} {64 + 64 * d:>5}')
sk, vk = kes.sinh(hat, 6); s = kes.ky(sk, 0, b'khoi', 6)
ghi('d = 6 đo được:', len(kes.xuat(sk)), len(vk), len(s))
with tempfile.TemporaryDirectory() as D:
    subprocess.run(['cardano-cli', 'conway', 'node', 'key-gen-KES', '--verification-key-file', D + '/v', '--signing-key-file', D + '/s'], check=True, capture_output=True)
    a, v = (cbor.giai(bytes.fromhex(json.load(open(D + x))['cborHex']))[0] for x in ('/s', '/v'))
# bố cục: hạt của lá, sau đó (r1, vk0, vk1) từ tầng 1 tới tầng 6
def doc(b, d): return b if d == 0 else (doc(b[:-96], d - 1), b[-96:-64], b[-64:-32], b[-32:])
x = doc(a, 6); ok = kes.H(x[2] + x[3]) == v
y, w = x, v
for d in range(6, 0, -1): ok &= kes.H(y[2] + y[3]) == w and kes.sinh(y[1], d - 1)[1] == y[3]; w = y[2]; y = y[0]
ok &= ed.khoa_cong_khai(y) == w
ghi('khóa do cardano-cli sinh:', len(a), 'byte; khớp cấu trúc cây ở cả 6 tầng:', ok)
sk = x; tot = 0
for t in range(64):
    if t in (0, 1, 31, 32, 63): tot += kes.kiem(v, t, b'khoi', kes.ky(sk, t, b'khoi', 6), 6)
    sk = kes.cap_nhat(sk, t, 6)
ghi('tiến hóa khóa đó qua 64 chu kỳ, chữ ký đúng ở t = 0, 1, 31, 32, 63:', tot, '/ 5; sau chu kỳ 63:', sk)
os.makedirs(G + '/ket-qua', exist_ok=True); open(G + '/ket-qua/tien_hoa_kes.txt', 'w').write('\n'.join(out) + '\n')
