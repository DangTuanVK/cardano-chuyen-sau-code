#!/usr/bin/env python3
"""Các con số của chương: lịch epoch và khóa KES trên mạng chính, thử nhiều nonce, thiên lệch của luật phân xử.
Chạy: python3 bai_toan.py  -> ket-qua/bai_toan.txt"""
import math, os, random
G = os.path.dirname(os.path.abspath(__file__)); out = []
def ghi(*a): s = ' '.join(map(str, a)); print(s); out.append(s)
k, f, E, CK, MAX = 2160, .05, 432000, 129600, 62; W = round(4 * k / f); phi = lambda a: 1 - (1 - f) ** a
ghi(f'mạng chính: 4k/f = {W}; ứng viên ngừng cập nhật từ slot thứ {E-W} ({(E-W)/86400:.1f} ngày), cửa sổ dài {W/86400:.1f} ngày')
ghi(f'số khối kỳ vọng: trước cửa sổ {(E-W)*f:.0f}, trong cửa sổ {W*f:.0f}; 3k/f = {3*k/f:.0f} slot = {3*k/f/3600:.0f} giờ')
ghi(f'chứng chỉ: {MAX} chu kỳ × {CK/3600:.0f} giờ = {MAX*CK/86400:.0f} ngày = {MAX*CK/E:.1f} epoch')
ghi('\nThử nhiều nonce: đối thủ có tỷ lệ stake a giữ r khối liên tiếp cuối cùng trước lúc đóng băng, chọn trong 2^r nonce')
for a in (.1, .25, .4):
    q = phi(a) / f / (phi(a) / f + phi(1 - a) / f)                 # xấp xỉ: mỗi khối thuộc đối thủ với xác suất q
    ghi(f'  a = {a}: P(r >= 1) = {q:.4f}, P(r >= 5) = {q**5:.2e}, P(r >= 10) = {q**10:.2e}, E[r] = {q/(1-q):.4f}')
def lon_nhat(n, p, N):
    """Kỳ vọng của giá trị lớn nhất trong N biến nhị thức B(n, p) độc lập."""
    mu, sd = n * p, (n * p * (1 - p)) ** .5; x = max(0, int(mu - 12 * sd)); lg = lambda i: math.lgamma(n+1) - math.lgamma(i+1) - math.lgamma(n-i+1) + i*math.log(p) + (n-i)*math.log1p(-p)
    F = 0; e = x
    while x < mu + 14 * sd: F += math.exp(lg(x)); e += 1 - min(F, 1) ** N; x += 1
    return e
n, p = E, phi(.25)
for r in (0, 1, 3, 5, 10, 20): e = lon_nhat(n, p, 2 ** r); ghi(f'  a = 0.25, r = {r:>2}: số slot trúng kỳ vọng của epoch tốt nhất {e:8.1f}, tăng {abs(100*(e/(n*p)-1)):.2f}%')
ghi('\nXác suất pool nhỏ thắng khi hai pool cùng trúng một slot (đầu ra VRF gốc: 0,5)')
rd = random.Random(1)
for s, l in ((.001, .01), (.0001, .001), (.01, .01), (.005, .2)):
    a, b = phi(s), phi(l); lt = 1 - a / (2 * b); mp = sum(rd.random() * a < rd.random() * b for _ in range(200000)) / 200000
    ghi(f'  sigma {s} gặp {l}: nếu so giá trị bốc thăm băm "L" thì {lt:.4f} (mô phỏng {mp:.4f})')
open(G + '/ket-qua/bai_toan.txt', 'w').write('\n'.join(out) + '\n')
