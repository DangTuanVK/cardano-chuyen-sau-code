#!/usr/bin/env python3
"""Mô phỏng trò chơi chia thưởng: người ủy thác chuyển pool theo thưởng nhận được, và kiểm bằng số chiến lược hoàn hảo của bài báo chia thưởng.
Chạy: python3 can_bang.py  -> ket-qua/can_bang.txt   (hạt giống cố định, vài giây)"""
import os, random, sys
G = os.path.dirname(os.path.abspath(__file__)); out = []
def ghi(*a): s = ' '.join(map(str, a)); print(s); out.append(s)
R, K = 1000., 10; Z = 1 / K                                     # quỹ thưởng, số pool mục tiêu
def f(x, s, a):
    x, s = min(x, Z), min(s, Z); return R / (1 + a) * (x + s * a * (x - s * (Z - x) / Z) / Z)
def deu(x, s, a): return R * x                                  # chia đúng theo cổ phần, không trần
def thuong_tren_don_vi(luat, x, s, c, m, a): v = luat(x, s, a); return 0 if v <= c else (1 - m) * (v - c) / x
random.seed(12); n = 40; pool = [(random.uniform(.0005, .004), random.uniform(1, 3)) for _ in range(n)]     # (cam kết, chi phí)
def chay(luat, a, xa=False, N=1000, vong=60):
    """N người ủy thác bằng nhau; mỗi lượt một người chuyển sang pool cho nhiều thưởng nhất sau khi chuyển.
    xa=True: đánh giá không thiển cận, coi pool chưa đầy như đã đạt mức bão hòa."""
    rnd = random.Random(5); w = (1 - sum(s for s, _ in pool)) / N; o = [rnd.randrange(n) for _ in range(N)]; x = [s for s, _ in pool]
    for i in o: x[i] += w
    for v in range(vong):
        doi = 0
        for i in rnd.sample(range(N), N):
            cu = o[i]; x[cu] -= w; gia = lambda j: thuong_tren_don_vi(luat, max(x[j] + w, Z if xa else 0), pool[j][0], pool[j][1], .02, a)
            moi = max(range(n), key=gia)
            if gia(moi) <= gia(cu) * (1 + 1e-9): moi = cu
            doi += moi != cu; o[i] = moi; x[moi] += w
        if not doi: break
    uy = [o.count(j) for j in range(n)]; co = sorted((j for j in range(n) if uy[j]), key=lambda j: -x[j]); return v, x, co
ghi(f'{n} pool, 1000 người ủy thác, R = {R:.0f}, n_opt = {K}, bão hòa {Z}; biên 2%; chi phí từ 1 tới 3, cam kết từ 0,05% tới 0,4% tổng cổ phần')
for ten, luat, a, xa in (('chia đúng theo cổ phần', deu, 0, 0), ('có trần, a0 = 0, thiển cận', f, 0, 0), ('có trần, a0 = 0,3, thiển cận', f, .3, 0), ('có trần, a0 = 0, không thiển cận', f, 0, 1), ('có trần, a0 = 0,3, không thiển cận', f, .3, 1), ('có trần, a0 = 5, không thiển cận', f, 5, 1)):
    v, x, co = chay(luat, a, xa); ghi(f'{ten}: dừng sau {v} vòng; {len(co)} pool có người ủy thác; cổ phần lớn nhất {x[co[0]]:.4f}, nhỏ nhất trong số đó {x[co[-1]]:.4f}; chi phí trung bình {sum(pool[j][1] for j in co)/len(co):.2f}, cam kết trung bình {sum(pool[j][0] for j in co)/len(co)*100:.3f}%')
ghi(f'  trung bình của cả {n} pool: chi phí {sum(c for _, c in pool)/n:.2f}, cam kết {sum(s for s, _ in pool)/n*100:.3f}%')
A = .3; P = [f(Z, s, A) - c for s, c in pool]; thu = sorted(range(n), key=lambda j: -P[j]); chuan = P[thu[K]]; bien = {j: 1 - chuan / P[j] for j in thu[:K]}
ghi(f'\nChiến lược hoàn hảo, a0 = 0,3: lợi nhuận tiềm năng thứ {K+1} là {chuan:.4f}\n  hạng, cam kết, chi phí, P(s, c), biên m*, lợi ích, lợi ích tốt nhất khi đổi biên (1000 mức)')
def loi_ich(j, m):                                              # Định nghĩa 8: xếp hạng theo (1 - m) P; ngoài top K thì pool chỉ còn cam kết
    s, c = pool[j]; D = (1 - m) * P[j]
    if D >= chuan - 1e-12: return (m + (1 - m) * s / Z) * P[j]
    v = f(s, s, A) - c; return max(v, chuan * s / Z)            # tự chạy pool riêng, hoặc đóng pool và ủy thác
dat = True
for i, j in enumerate(thu[:K]):
    u = loi_ich(j, bien[j]); tot = max(loi_ich(j, q / 1000) for q in range(1000)); dat &= tot <= u + 1e-9
    ghi(f'  {i+1:>2} {pool[j][0]*100:.3f}% {pool[j][1]:.3f} {P[j]:.4f} {bien[j]*100:.3f}% {u:.4f} {tot:.4f}')
ghi('không pool nào trong nhóm được lợi khi đổi biên:', 'ĐẠT' if dat else 'KHÔNG ĐẠT')
ghi('\nTách một lượng cam kết thành nhiều pool bão hòa: tổng thưởng tối đa (R = 1000, n_opt = 10), cam kết tổng 0,05')
for a in (0, .3, 1): ghi(f'  a0 = {a}: ' + '; '.join(f'{q} pool: {q*f(Z, .05/q, a):.3f} ({f(Z, .05/q, a):.3f} mỗi pool)' for q in (1, 2, 5)))
open(G + '/ket-qua/can_bang.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
