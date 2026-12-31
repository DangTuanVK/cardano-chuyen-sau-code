#!/usr/bin/env python3
"""Các con số tính tay của Chương 7.
Chạy: python3 bai_toan.py  -> ket-qua/bai_toan.txt   (đọc các tệp khác trong ket-qua/)"""
import os, re
O = os.path.dirname(os.path.abspath(__file__)) + '/ket-qua/'
ra = []; ghi = lambda *a: ra.append(' '.join(map(str, a)))
# Phí của kịch bản: giá mạng chính, làm tròn lên một lần
def gia(m, c): return -(-(m * 577 * 1000 + c * 721) // 10**7)
ghi('[1] phí thực thi:', {t: gia(m, c) for t, m, c in (('Giao', 102877, 45096275), ('KhieuNai', 106311, 45476138), ('Nhan', 58126, 23793997))})
ghi('    bớt byte khi dùng kịch bản tham chiếu:', 2181 - 676, 'byte ->', 44 * (2181 - 676), 'lovelace; thêm', 15 * 1538, '; ròng', 44 * (2181 - 676) - 15 * 1538)
# Datum 108 byte
ghi('[2] datum: thẻ 2, đầu mảng 1, ba khóa', 3 * 30, ', han_giao 9, thoi_kiem 3, trạng thái 3 =', 2 + 1 + 90 + 9 + 3 + 3)
# Gộp chi phí
g = [list(map(int, re.findall(r'\d+', l))) for l in open(O + 'gom_chi_phi.txt', encoding='utf8') if re.match(r'\s+\d+ \|', l)]
for n, m1, c1, b1, m2, c2, b2 in g: ghi(f'[3] n={n:<3} mem/đơn {m1/n:9.0f} {m2/n:9.0f} | mem gộp/riêng {m2/m1:.3f} | phí riêng {44*b1+155381+gia(m1,c1)} gộp {44*b2+155381+gia(m2,c2)}')
# Khớp đa thức bậc hai a + b n + c n^2 qua ba điểm đo đầu, đối chiếu với các điểm còn lại
from fractions import Fraction as F
import math
def khop(cot):
    (n1, y1), (n2, y2), (n3, y3) = [(r[0], r[cot]) for r in g[:3]]; d1, d2 = F(y2 - y1, n2 - n1), F(y3 - y2, n3 - n2); c = (d2 - d1) / (n3 - n1); b = d1 - c * (n1 + n2); a = y1 - b * n1 - c * n1 * n1
    return [float(x) for x in (a, b, c)], max(abs(float(a + b * r[0] + c * r[0] ** 2) - r[cot]) for r in g)
for ten, x, y in (('mem', 1, 4), ('cpu', 2, 5)):
    (p, e1), (q, e2) = khop(x), khop(y); a, b, c = (u - v for u, v in zip(p, q)); r = (-b + math.sqrt(b * b - 4 * a * c)) / (2 * c)
    ghi(f'[3] {ten}: riêng {p[0]:.0f} + {p[1]:.1f} n + {p[2]:.1f} n^2 (lệch lớn nhất {e1:.0f}) | gộp {q[0]:.0f} + {q[1]:.1f} n + {q[2]:.1f} n^2 (lệch lớn nhất {e2:.0f}) | bằng nhau ở n = {r:.2f}')
# Kiểm gộp bằng hai kịch bản: tuyến tính theo n
g3 = [list(map(int, re.findall(r'\d+', l.split('| [')[0]))) for l in open(O + 'gom_tach.txt', encoding='utf8') if re.match(r'\s+\d+ \|', l)]
(n1, m1, c1, _), (n2, m2, c2, _) = g3[:2]; bm, bc = (m2 - m1) // (n2 - n1), (c2 - c1) // (n2 - n1); am, ac = m1 - bm * n1, c1 - bc * n1
ghi(f'[8] hai kịch bản: mem {am} + {bm} n (lệch lớn nhất {max(abs(am + bm * r[0] - r[1]) for r in g3)}) | cpu {ac} + {bc} n (lệch lớn nhất {max(abs(ac + bc * r[0] - r[2]) for r in g3)})')
for r1, r3 in zip(g, g3): ghi(f'[8] n={r3[0]:<3} mem/đơn {r3[1]/r3[0]:9.0f} | phí riêng {44*r1[3]+155381+gia(r1[1], r1[2])} gộp {44*r1[6]+155381+gia(r1[4], r1[5])} hai kịch bản {44*r3[3]+155381+gia(r3[1], r3[2])} | mem hai kịch bản/riêng {r3[1]/r1[1]:.3f}, /gộp {r3[1]/r1[4]:.3f}')
r = (-(67226.5 - bm) + math.sqrt((67226.5 - bm) ** 2 + 4 * 4626.5 * am)) / (2 * 4626.5); ghi(f'[8] bằng kiểm riêng ở n = {r:.2f}; số đơn lớn nhất theo bộ nhớ: {(16500000 - am) // bm}, theo byte: {20 + (16384 - g3[-1][3]) * 1 // 136} (mỗi đơn thêm {(g3[-1][3] - g3[-2][3]) / 4:.0f} byte)')
tran = lambda f: next(n for n in range(1, 500) if f(n + 1) > 16500000)
ghi('[7] số đơn lớn nhất theo bộ nhớ: riêng', tran(lambda n: 67226.5 * n + 4626.5 * n * n), 'gộp', tran(lambda n: 30465 + 80061 * n + 1947 * n * n), '| theo byte: riêng', 20 + (16384 - g[-1][3]) // 138, 'gộp', 20 + (16384 - g[-1][6]) // 138)
# Thời gian: slot 1 giây, gốc 0
t0 = 1_000_000; han_giao = t0 + 86400; ttl = 1800; kiem = 3 * 86400; s = t0 + 80000
ghi(f'[4] gửi ở {s}, cận trên {s+ttl}, hạn giao {han_giao}, hạn kiểm {s+ttl+kiem}; slot muộn nhất để Giao với cận trên rộng {ttl}: {han_giao-ttl}; HetKiem sớm nhất: {s+ttl+kiem+1}')
# Xác suất sót một biến thể trong 100 lần chạy: hành động = byte mod 8, chỗ sửa = byte mod 6
def ti_le(hd, sua): return F(sum(x % 8 in hd for x in range(256)), 256) * F(sum(x % 6 in sua for x in range(256)), 256)
for ten, hd, sua in (('nhan-khong-ky', {1}, {0}), ('bo-kich-ban', {0, 4}, {5}), ('khong-nhan', {1, 2, 3, 5, 6, 7}, {3})):
    p = float(ti_le(hd, sua)); ghi(f'[6] {ten}: mỗi lần {100*p:.2f}%, sót cả 100 lần {100*(1-p)**100:.2g}%, cần {math.ceil(math.log(0.001)/math.log(1-p))} lần để sót dưới 0,1%')
for l in open(O + 'mang_chinh.txt', encoding='utf8'):
    if l.startswith('số đầu vào'):
        d = {int(a): int(b) for a, b in re.findall(r'(\d+): (\d+)', l)}; ghi('[5] tổng', sum(d.values()), 'từ 2:', sum(v for k, v in d.items() if k > 1), f'tỷ lệ trên giao dịch có đầu vào kịch bản {100*829/2940:.1f}%, có rút 0 trong nhóm {100*443/829:.1f}%, rút 0 / rút {100*798/801:.1f}%')
def bien(n): return sum(x % 8 == 0 for x in range(256)) / 256 / n                # hành động Giao và u rơi đúng vào H trong n giá trị đều
ghi('[9] ca đúng biên, u đều trong 200 giá trị: mỗi lần', f'{100*bien(200):.4f}%', 'sót 100 lần', f'{100*(1-bien(200))**100:.1f}%', 'cần', math.ceil(math.log(0.001)/math.log(1-bien(200))), 'lần')
# Phần phí thêm của đơn có token chứng nhận khi mọi kịch bản là kịch bản tham chiếu
cn = open(O + 'chung_nhan.txt', encoding='utf8').read(); dv = lambda t: [(int(a), int(b)) for a, b in re.findall(r'(\d+) mem (\d+) cpu', re.search(r'đơn vị thực thi của ' + t + r'.*', cn)[0])]
tong = 0
for t, ten, cu in (('mint', 'Mở', None), ('Giao', 'Giao', (102877, 45096275)), ('Nhan', 'Nhan', (58126, 23793997))):
    d = dv(t); p = gia(sum(x for x, _ in d), sum(y for _, y in d)); pc = gia(*cu) if cu else 0; tk = 15 * (3015 - (1538 if cu else 0)); tong += p - pc + tk
    ghi(f'[10] {ten}: thực thi {sum(x for x, _ in d)} mem {sum(y for _, y in d)} cpu = {p} lovelace, bản không token {pc}; phí tham chiếu thêm {tk}; tổng thêm {p - pc + tk}')
ghi('[10] cả ba bước thêm', tong, 'lovelace')
print('\n'.join(ra)); open(O + 'bai_toan.txt', 'w', encoding='utf8').write('\n'.join(ra) + '\n')
