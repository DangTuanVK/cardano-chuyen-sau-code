#!/usr/bin/env python3
"""Các con số tính tay của chương 13: ví dụ nhỏ, thứ tự phê chuẩn, ba cách đưa một đề xuất qua ngưỡng, số phiếu ủy ban.
Chạy: python3 bai_toan.py  -> ket-qua/bai_toan.txt"""
import itertools, json, os
from fractions import Fraction as Q
from math import ceil
G = os.path.dirname(os.path.abspath(__file__)); out = []
def ghi(*a): s = ' '.join(map(str, a)); print(s); out.append(s)
ghi('Ba cách thêm cổ phần để đạt ngưỡng: Y thuận, M mẫu, D = θM - Y; chống hoặc im lặng sang thuận D, sang trắng D/θ, trắng sang thuận D/(1-θ)')
def ba_cach(ten, Y, M, t):
    D = t * M - Y; a, b, c = D, D / t, D / (1 - t); ghi(f'  {ten}: Y {Y}, M {M}, θ {float(t):.2f}, D {float(D):.3f}; sang thuận {float(a):.3f}; sang trắng {float(b):.3f}; trắng sang thuận {float(c):.3f}')
    assert Q(Y + a) / M == t and Q(Y) / (M - b) == t and Q(Y + c) / (M + c) == t
ba_cach('hành động i ở epoch 3 (nghìn ADA)', 550, 1000, Q('0.6')); ba_cach('hiến pháp, ngưỡng 0,75, Y 700', 700, 1000, Q('0.75')); ba_cach('tham số, ngưỡng 0,67, Y 550', 550, 1000, Q('0.67'))
ghi(f'  D4 chuyển 100 sang trắng: 550/900 = {550/900:.4f}')
ghi('\nỦy ban n người đang hoạt động, a phiếu trắng, ngưỡng 2/3: số phiếu thuận ít nhất')
for n in (4, 5, 7): ghi(f'  n = {n}: ' + ', '.join(f'a={a}: {ceil(Q(2, 3) * (n - a))}' for a in range(n)) + f'; số người ít nhất chặn được bằng phiếu chống hoặc im lặng: {next(c for c in range(n + 1) if Q(n - c, n) < Q(2, 3))}')
ghi(f'  bảy phiếu trắng: tỷ lệ 0/0 quy ước 0, không đạt')
ghi('\nThứ tự epoch của một đề xuất với thời hạn L = 6, gửi ở epoch 637: hạn nhận phiếu 643, lần xét cuối trong epoch 644, rời danh sách ở đầu epoch 645')
ghi('\nHai hành động gây hoãn, cả hai đủ phiếu ngay từ epoch xét đầu tiên e+1: thứ j được duyệt ở e+j; với L = 6 số hành động gây hoãn tối đa được duyệt', 6 + 1)
ghi('\nNhịp của bộ tính phân bố DRep, k = 2160')
for n in (300_000, 1_000_000, 1_500_000): p = max(1, n // 8640); ghi(f'  {n} tài khoản: mỗi khối {p}, số khối cần {-(-n // p)}')
ghi('\nSố khối cần khi cỡ nhịp là phần nguyên dưới của n/4k, 4k = 8640; n = 4kq + r cần 4k + ⌈r/q⌉ khối')
for n in (5000, 8640, 17279, 17280, 25919): q = max(1, n // 8640); ghi(f'  n = {n}: nhịp {q}, số khối {-(-n // q)}')
assert max((-(-n // max(1, n // 8640)), n) for n in range(1, 300000)) == (17279, 17279)
ghi('\nHạn hiệu lực h + n của DRep, T = 20: hoạt động ở epoch 100, ba epoch ngủ 104, 105, 106; bỏ phiếu lại ở 110')
h, n, S = 120, 0, []
for e in range(101, 111):
    n += e in (104, 105, 106)
    if e == 107: h, n = h + n, 0
    S.append(h + n)
ghi('  epoch 101..110:', S)
os.makedirs(G + '/ket-qua', exist_ok=True); open(G + '/ket-qua/bai_toan.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
