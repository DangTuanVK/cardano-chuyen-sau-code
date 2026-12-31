#!/usr/bin/env python3
"""Các trường hợp biên của phí: thuật toán tìm phí trả giá trị chưa nhỏ nhất, làm tròn phí thực thi, tách giao dịch để giảm phí theo bậc,
chi phí làm đầy một khối theo từng loại tài nguyên. Chạy: python3 bien_phi.py  -> ket-qua/bien_phi.txt"""
import json, os, sys
from fractions import Fraction as Q
from math import ceil
G = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [G, G + '/../thuvien']
from gd import tap, goi, kich_thuoc, bu_phi, H
from phi import phi_bac
from sts import kA, AN, BINH
out = []
def ghi(*a): s = ' '.join(map(str, a)); print(s); out.append(s)
a, b, r = 44, 155381, 15; pm, ps = Q(577, 10000), Q(721, 10**7)

ghi('1. Tiền thừa sát ngưỡng 2^32')
S = 3000000 + 2**32 + 165865; dung = lambda f: goi({0: tap([[H(b'goc'), 0]]), 1: [[BINH, 3000000], [AN, S - 3000000 - f]], 2: f, 3: 120}, [kA])
f, buoc = bu_phi(dung, a, b)
for x in buoc: ghi(f'  thử {x[0]:>6}: tiền thừa 2^32 {S - 3000000 - x[0] - 2**32:+}, {x[1]} byte, cần {x[2]}')
g = lambda f: a * kich_thuoc(dung(f)) + b; nho = next(x for x in range(165000, f + 1) if x >= g(x)); ghi('  trả về', f, '; phí nhỏ nhất hợp lệ (dò từng giá trị từ 165000):', nho, '; thừa', f - nho)

ghi('2. Phí thực thi: cộng trước, làm tròn một lần'); ds = [(2000, 1000000)] * 2
le = [pm * m + ps * s for m, s in ds]; ghi('  mỗi redeemer:', float(le[0]), '-> tổng', float(sum(le)), '-> làm tròn lên', ceil(sum(le)), '; nếu làm tròn từng redeemer:', sum(map(ceil, le)))

ghi('3. Tách một giao dịch làm hai, mỗi nửa một nửa số byte kịch bản'); nen = a * 300 + b
for x in (25600, 51200, 76800, 102400, 204800): ghi(f'  {x:>6} byte: R = {phi_bac(x, r)}, 2 R(nửa) = {2 * phi_bac(x // 2, r)}, chênh {phi_bac(x, r) - 2 * phi_bac(x // 2, r)}; phần cố định thêm {nen}')
ghi('  số byte chẵn nhỏ nhất mà tách có lợi:', next(x for x in range(0, 204801, 2) if phi_bac(x, r) - 2 * phi_bac(x // 2, r) > nen))

ghi('4. Phí của một khối đầy theo từng loại tài nguyên (tham số mạng chính)')
pp = json.load(open(G + '/../phuluc/ket-qua/tham_so.json'))
SUC, GD = pp['max_block_size'] - 1024, pp['max_tx_size']; M, E = pp['max_block_ex_mem'], pp['max_block_ex_steps']; day, le_ = divmod(SUC, GD + 4)
T = [('kích thước, giao dịch 16384 byte', day * (a * GD + b) + a * (le_ - 4) + b, day + 1), ('kích thước, giao dịch 300 byte', SUC // 304 * (a * 300 + b), SUC // 304)]
KB = 200 * 1024; k = 1024 * 1024 // KB; T.append(('kịch bản tham chiếu, giao dịch 700 byte', k * (a * 700 + b + phi_bac(KB, r)), k)); T.append(('  như trên, nếu giá không đổi 15', k * (a * 700 + b + KB * r), k))
for x, y in zip(('max_tx_ex_mem', 'max_tx_ex_steps'), (M, E)): ghi(f'  {x} = {pp[x]}, của khối {y}, tỷ số {y / pp[x]:.2f}')
k = 4; T.append((f'đơn vị thực thi, {k + 1} giao dịch 700 byte', (k + 1) * (a * 700 + b) + ceil(pm * M + ps * E), k + 1))
for ten, p, n in T: ghi(f'  {ten:<44}{n:>4} giao dịch, tổng phí {p:>9}, mỗi ngày {p * 4320 / 10**6:>9.0f} ADA')
ghi('  số giao dịch 300 byte mỗi giây:', round(SUC // 304 / 20, 2))
open(G + '/ket-qua/bien_phi.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
