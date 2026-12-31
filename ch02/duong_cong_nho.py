#!/usr/bin/env python3
"""Ví dụ tính tay của chương 2: đường cong -x^2 + y^2 = 1 + 5x^2y^2 trên F_73, 88 điểm, nhóm con cấp q = 11.
Chạy: python3 duong_cong_nho.py  -> ket-qua/duong_cong_nho.txt"""
import os
p, d, q = 73, 5, 11; out = []
def ghi(*a): s = ' '.join(map(str, a)); print(s); out.append(s)
diem = [(x, y) for x in range(p) for y in range(p) if (-x * x + y * y - 1 - d * x * x * y * y) % p == 0]
def cong(a, b):
    (x1, y1), (x2, y2) = a, b; t = d * x1 * x2 * y1 * y2
    return (x1 * y2 + x2 * y1) * pow(1 + t, -1, p) % p, (y1 * y2 + x1 * x2) * pow(1 - t, -1, p) % p
def nhan(k, a):
    r = (0, 1)
    for _ in range(k % 88): r = cong(r, a)
    return r
def tru(a): return -a[0] % p, a[1]
B = (1, 6); ghi('số điểm:', len(diem), '; d không là bình phương:', all(x * x % p != d for x in range(p)))
for i in range(q + 1): ghi(f'  {i:>2}B = {nhan(i, B)}')
a, r, h = 3, 7, 4; S = (r + h * a) % q; A, R = nhan(a, B), nhan(r, B)
ghi(f'chữ ký: a={a} A={A} r={r} R={R} h={h} S={S}; SB={nhan(S, B)} R+hA={cong(R, nhan(h, A))}')
x, H, k, c = 3, nhan(5, B), 6, 2; Y, G = nhan(x, B), nhan(x, H); s = (k + c * x) % q
ghi(f'VRF: x={x} Y={Y} H={H} Gamma={G} kB={nhan(k, B)} kH={nhan(k, H)} c={c} s={s}')
def UV(G): return cong(nhan(s, B), tru(nhan(c, Y))), cong(nhan(s, H), tru(nhan(c, G)))
ghi('  U, V =', *UV(G), '; 8Gamma =', nhan(8, G)); ghi('  thay Gamma bằng 7B: U, V =', *UV(nhan(7, B)))
u = [a for a in diem if nhan(8, a) == (0, 1)]; ghi('điểm có cấp là ước của 8:', len(u), u)
os.makedirs(os.path.dirname(os.path.abspath(__file__)) + '/ket-qua', exist_ok=True)
open(os.path.dirname(os.path.abspath(__file__)) + '/ket-qua/duong_cong_nho.txt', 'w').write('\n'.join(out) + '\n')
