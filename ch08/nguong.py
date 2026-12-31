#!/usr/bin/env python3
"""Phép bốc thăm: hàm phi_f, ví dụ bốn bên của chương, và phép so p < 1-(1-f)^sigma bằng số dấu phẩy tĩnh 34 chữ số
như checkLeaderNatValue và taylorExpCmp của cardano-ledger.
Chạy: python3 nguong.py  -> ket-qua/nguong.txt   (đọc du-lieu/mang_chinh.json nếu có, do mang_chinh.py tải)"""
import json, math, os, random
from collections import Counter
from decimal import Decimal, getcontext
from fractions import Fraction as Q
from itertools import product
G = os.path.dirname(os.path.abspath(__file__)); getcontext().prec = 120; E = 10 ** 34; out = []
def ghi(*a): s = ' '.join(map(str, a)); print(s); out.append(s)
nhan = lambda a, b: a * b // E          # phép nhân, chia của kiểu Fixed E34: làm tròn xuống
chia = lambda a, b: a * E // b
def taylor_so(bien, so, x):
    """taylorExpCmp: so `so` với e^x, trả về (kết quả, số vòng)."""
    n = 0
    # go maxN n err acc divisor, bắt đầu từ go 1000 0 x 1 1
    err, acc, div = x, E, E
    while n < 1000:
        div2 = div + E; err2 = chia(nhan(err, x), div2); acc2 = acc + err; bd = abs(nhan(err2, bien))
        if so >= acc2 + bd: return 'ABOVE', n + 1
        if so < acc2 - bd: return 'BELOW', n + 1
        n, err, acc, div = n + 1, err2, acc2, div2
    return 'MaxReached', n
def trung(so, lon, sigma, f):
    """checkLeaderNatValue: so / lon < 1 - (1-f)^sigma ?"""
    c = int((Decimal(E) * (1 - Decimal(f.numerator) / f.denominator).ln()).to_integral_value('ROUND_FLOOR'))
    q = Q(lon, lon - so); rq = q.numerator * E // q.denominator; sg = sigma.numerator * E // sigma.denominator
    r, n = taylor_so(3 * E, rq, nhan(-sg, c)); return r == 'BELOW', n

phi = lambda f, a: 1 - (1 - f) ** a
ghi('1. Ví dụ bốn bên: f = 1/2; An 0,4, Bình 0,2, Chi 0,15, đối thủ 0,25')
ten, al = ('An', 'Bình', 'Chi', 'đối thủ'), (.4, .2, .15, .25); p = [phi(.5, a) for a in al]
for t, a, x in zip(ten, al, p): ghi(f'   {t:<8} alpha = {a:<5} phi = {x:.4f}   f*alpha = {.5*a:.4f}')
pr = Counter()
for b in product((0, 1), repeat=4):
    x = 1.
    for i in range(4): x *= p[i] if b[i] else 1 - p[i]
    pr['⊥' if not any(b) else '1' if b[3] else 'h' if sum(b) == 1 else 'H'] += x
ghi('   ' + ', '.join(f'p_{k} = {pr[k]:.4f}' for k in '⊥hH1'), f'; phi(0.4)+phi(0.2)+phi(0.15) = {sum(p[:3]):.4f}, phi(0.75) = {phi(.5, .75):.4f}')
ghi('   chia An thành hai nửa: 1-(1-phi(0,2))^2 =', f'{1-(1-phi(.5,.2))**2:.4f}')
f = Q(1, 20); M = 2 ** 256
ghi('\n2. Phép so ngưỡng, f = 1/20, L = 2^256')
for sg in (Q(1, 1000), Q(1, 100), Q(1, 2)):
    T = int((Decimal(M) * (1 - ((1 - Decimal(1) / 20).ln() * Decimal(sg.numerator) / sg.denominator).exp())).to_integral_value('ROUND_FLOOR'))
    ghi(f'   sigma = {str(sg):<7} T/L = {T/M:.10f}')
    for ta, d in (('T/2', -T // 2), ('T(1-1e-6)', -(T // 10**6)), ('T(1-1e-30)', -(T // 10**30)), ('T(1+1e-30)', T // 10**30), ('2T', T)):
        ghi(f'      giá trị {ta:<11}: trúng = {trung(T + d, M, sg, f)[0]!s:<5} sau {trung(T + d, M, sg, f)[1]} vòng')
t = G + '/du-lieu/mang_chinh.json'
if os.path.exists(t):
    D = json.load(open(t)); s = [x for x in D['pool'] if x]; S = sum(s); r = random.Random(8); d, v, lech = 0, Counter(), 0
    N = 40000
    for x in r.choices(s, s, k=N):
        y = r.getrandbits(256); a, n = trung(y, M, Q(x, S), f); v[n] += 1; d += a; lech += a != (y / M < -math.expm1(x / S * math.log(.95)))
    ghi(f'\n3. {N} giá trị ngẫu nhiên, sigma lấy theo cổ phần pool mạng chính (epoch {D["epoch"]}): số vòng', dict(sorted(v.items())), f'; trúng {d}; khác với phép tính số thực 64 bit: {lech}')
open(G + '/ket-qua/nguong.txt', 'w').write('\n'.join(out) + '\n')
