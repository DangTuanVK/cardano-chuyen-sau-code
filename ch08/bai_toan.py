#!/usr/bin/env python3
"""Các con số tính tay của chương: ví dụ mười slot, cửa sổ ổn định, vùng an toàn, bài toán chọn hệ số slot hoạt động.
Chạy: python3 bai_toan.py  -> ket-qua/bai_toan.txt"""
import math, os
from multiprocessing import Pool
from chot import sai_so
G = os.path.dirname(os.path.abspath(__file__)); L = math.log

def lgbin(n, p, k):
    """log10 Pr[Bin(n, p) < k]"""
    t = [math.lgamma(n+1) - math.lgamma(i+1) - math.lgamma(n-i+1) + i*L(p) + (n-i)*L(1-p) for i in range(k)]; m = max(t)
    return (m + L(sum(math.exp(x - m) for x in t))) / L(10)
def rut(f, aA, D):
    pA = 1 - (1-f)**aA; b = (1-f)**D; return 1 - (f - pA)/f*b, -L(1-f)*(1-aA)*(1-f)/f*b, b
def can_k(x):
    """Số slot hoạt động k nhỏ nhất để xác suất chưa chốt <= eps: tính tới k = 160, lớn hơn thì ngoại suy theo cấp số nhân (đuôi hình học)."""
    f, aA, D, eps = x; qA, qh, _ = rut(f, aA, D)
    if qA >= .5: return None
    p = lambda k: sai_so(k, qA, min(qh, 1-qA)); u, v = p(120), p(160)
    if v > eps: return math.ceil(160 + 40 * L(v/eps) / L(u/v)), True
    lo, hi = 1, 160
    while hi - lo > 1:
        m = (lo + hi)//2; lo, hi = (lo, m) if p(m) <= eps else (m, hi)
    return hi, False

if __name__ == '__main__':
    out = []
    def ghi(*a): s = ' '.join(map(str, a)); print(s, flush=True); out.append(s)
    w = 'h.HA.hAA.h'; ghi('1. Ví dụ mười slot:', w.replace('.', '⊥')); r = m = 0; ghi('   slot  ký hiệu  rho  mu_e'); ghi('   0     -        0    0')
    for i, c in enumerate(w, 1):
        if c == 'A': r, m = r+1, m+1
        elif c in 'hH': m = 0 if (r > 0 and m == 0) or (r == m == 0 and c == 'H') else m-1; r = max(r-1, 0)
        ghi(f'   {i:<5} {c.replace(".", "⊥"):<8} {r:<4} {m}')
    for D in (1, 2): ghi(f'   rút gọn với D = {D} (sau slot 10 toàn slot trống):', ''.join('A' if c == 'A' or w[i+1:i+1+D].strip('.') else c for i, c in enumerate(w) if c != '.'))
    f, k = .05, 2160; ghi(f'\n2. f = {f}, k = {k}: k/f = {k/f:.0f}, 3k/f = {3*k/f:.0f}, 4k/f = {4*k/f:.0f}, 10k/f = {10*k/f:.0f} slot')
    n = round(3*k/f)
    for tl in (1., .6, .5, .4):
        p = 1-(1-f)**tl; ghi(f'   {tl:.0%} cổ phần tạo khối: kỳ vọng {n*p:.0f} slot hoạt động trong 3k/f slot, log10 Pr[ít hơn k] = {lgbin(n, p, k):.1f}')
    ghi(f'   trễ hiệu dụng suy từ mật độ 0,04924: 1/0,04924 - 1/0,05 = {1/.04924-20:.2f} slot')
    ghi('\n3. Phần cổ phần đối thủ lớn nhất: Praos 2017 1-1/(2b); 2020 q_A<1/2; tấn công chuỗi riêng thắng khi phi(a) > phi(1-a)/(1+D phi(1-a))')
    def riêng(f, D):
        lo, hi = 0., .5
        for _ in range(60):
            a = (lo+hi)/2; h = 1-(1-f)**(1-a); lo, hi = (lo, a) if 1-(1-f)**a > h/(1+D*h) else (a, hi)
        return lo
    for f in (.05, .5):
        for D in (0, 1, 2, 3, 5, 8, 10, 13, 20):
            b = (1-f)**D; x = 1 - f*(1-1/(2*b)); a1, a2 = max(0, 1-1/(2*b)), max(0, L(x)/L(1-f)) if b > .5 else 0
            ghi(f'   f = {f:<4} D = {D:>2}: {a1:.4f}  {a2:.4f}  {riêng(f, D):.4f}')
    aA, D, eps = .25, 2, 1e-6; ghi(f'\n4. Chọn f: đối thủ {aA}, D = {D}, xác suất chưa chốt <= {eps}'); FS = (.02, .03, .05, .08, .1, .12, .15, .2, .25, .3)
    qa, qh, b = rut(.5, aA, 1); ghi(f'   f = 0,5, D = 1: b = {b:.4f}, q_A = {qa:.4f};  D = 0: q_A = {rut(.5, aA, 0)[0]:.4f}')
    with Pool(10) as P: K = P.map(can_k, [(f, aA, D, eps) for f in FS], 1)
    for f, k in zip(FS, K):
        qa, qh, b = rut(f, aA, D); ghi(f'   f = {f:<4}: b = {b:.4f}, q_A = {qa:.4f}, q_h = {min(qh, 1-qa):.4f}, ' + ('không áp dụng' if k is None else f'k = {k[0]}{" (ngoại suy)" if k[1] else ""}, k/f = {k[0]/f:.0f} slot'))
    lo, hi = .01, .4
    for _ in range(60): f = (lo + hi)/2; lo, hi = (f, hi) if rut(f, aA, D)[0] < .5 else (lo, f)
    ghi(f'   f lớn nhất để q_A < 1/2: {lo:.4f}')
    ghi('\n5. Mạng chính bị cắt làm hai, f = 0,05, k = 2160: thời gian để phần giữ cổ phần a tạo hơn k khối'); f = .05
    for t, a in (('1/2', .5), ('1/3', 1/3), ('1/5', .2)): x = 1-(1-f)**a; ghi(f'   a = {t}: phi = {x:.6f}, {2161/x:.0f} slot = {2161/x/3600:.1f} giờ')
    f = .2; ghi(f'   mạng cục bộ f = 0,2, 98 slot: phi(2/3) = {1-(1-f)**(2/3):.4f} -> {98*(1-(1-f)**(2/3)):.1f} khối, phi(1/3) = {1-(1-f)**(1/3):.4f} -> {98*(1-(1-f)**(1/3)):.1f} khối')
    open(G + '/ket-qua/bai_toan.txt', 'w').write('\n'.join(out) + '\n')
