#!/usr/bin/env python3
"""Dao động của thưởng theo số khối: phân bố số khối của một pool, phí cố định trả theo epoch có khối, và lịch sử thật của một pool trên mạng chính.
Chạy: python3 dao_dong.py  -> ket-qua/dao_dong.txt   (lịch sử lưu ở du-lieu/lich_su_pool.json, xóa tệp đó để tải lại)"""
import json, os, sys
from math import exp, log, sqrt
G = os.path.dirname(os.path.abspath(__file__)); F = G + '/du-lieu/lich_su_pool.json'; out = []
from thuong import Q, max_pool
def ghi(*a): s = ' '.join(map(str, a)); print(s); out.append(s)
if not os.path.exists(F):
    import contextlib, io
    with contextlib.redirect_stdout(io.StringIO()): from mang_chinh import get, POOL
    h = get(f'pool_history?_pool_bech32={POOL}&select=epoch_no,active_stake,block_cnt,delegator_cnt,pool_fees,deleg_rewards&order=epoch_no.asc'); e0 = h[0]['epoch_no']
    ei = get(f'epoch_info?select=epoch_no,blk_count,active_stake&epoch_no=gte.{e0}&order=epoch_no.asc'); d3 = get('epoch_params?_epoch_no=300&select=decentralisation')[0]['decentralisation']; json.dump({'pool': POOL, 'his': h, 'ei': ei, 'd300': d3}, open(F, 'w'))
D = json.load(open(F)); L, f = 432000, .05
def nhi_thuc(p, n=L):                                            # P(X = 0), P(X = 1), ... của phân bố nhị thức, tính dần
    v = (1 - p) ** n; o = []; s = 0; j = 0
    while s < 1 - 1e-12 and j < 3000: o.append(v); s += v; v *= (n - j) / (j + 1) * p / (1 - p); j += 1
    return o
def phan_vi(o, q):
    s = 0
    for j, v in enumerate(o):
        s += v
        if s >= q: return j
R, T, a0, n = 14_200_000 * 10**6, 38_500_000_000 * 10**6, Q(3, 10), 500; Ta = Q(55, 100) * T
ghi('Mạng chính, số tròn: R = 14,2 triệu ADA, T = 38,5 tỷ, T_a = 0,55 T; phí 170 ADA, biên 2%, cam kết 100 000 ADA; N = 21600 khối')
ghi('cổ phần (triệu) | khối kỳ vọng | P(0 khối) | khoảng 5%..95% | độ lệch chuẩn tương đối | thưởng một khối | tỷ lệ epoch có thưởng thành viên | lợi suất năm: hiệu suất 1; trung bình theo số khối; tăng')
for cp in (1, 3, 10, 30, 77):
    S = cp * 10**12; sa = float(Q(S) / Ta); o = nhi_thuc(f * sa); lam = sum(j * v for j, v in enumerate(o)); sd = sqrt(sum((j - lam) ** 2 * v for j, v in enumerate(o)))
    fm = max_pool(a0, n, R, Q(S, T), Q(10**11, T)); mot = fm / sa / 21600; c = 170e6; tv = lambda x: max(x - c, 0) * .98 / S
    tb = sum(v * tv(j * mot) for j, v in enumerate(o)); co = sum(v for j, v in enumerate(o) if j * mot > c); nam = lambda r: ((1 + r) ** 73 - 1) * 100
    ghi(f'  {cp:>2} | {lam:.2f} | {o[0]:.4f} | {phan_vi(o,.05)}..{phan_vi(o,.95)} | {sd/lam*100:.1f}% | {mot/1e6:.2f} ADA | {co*100:.1f}% | {nam(tv(fm)):.3f}%; {nam(tb):.3f}%; phí trung bình {sum(v*min(j*mot, c) for j, v in enumerate(o))/1e6:.1f} ADA')
o = nhi_thuc(f * float(Q(10**13) / Ta)); ghi('  phân bố số khối của pool 10 triệu: ' + ' '.join(f'({j},{v*100:.2f})' for j, v in enumerate(o[:24])))
ghi('  số epoch để sai số tương đối của trung bình dưới 10% với độ tin cậy 95%: ' + '; '.join(f'{x} khối mỗi epoch: {(1.96/.1)**2/x:.0f}' for x in (1, 3, 10, 30, 77)))
ghi('\nMở pool hay ủy thác: người có 100 000 ADA, phí khai 170 ADA, biên 2%, chi phí thật 100 ADA mỗi epoch; ủy thác vào pool bão hòa cho 0,0276% mỗi epoch')
def dieu_hanh(S):                                                # thưởng điều hành trung bình (ADA) theo phân bố số khối
    sa = float(Q(S) / Ta); fm = max_pool(a0, n, R, Q(S, T), Q(10**11, T)); mot = fm / sa / 21600; o = nhi_thuc(f * sa); x = .02 + .98 * 10**11 / S
    return sum(v * (min(j * mot, 170e6) + x * max(j * mot - 170e6, 0)) for j, v in enumerate(o)) / 1e6
uy = 100_000 * .000276; ghi(f'  ủy thác được {uy:.1f} ADA mỗi epoch; thưởng điều hành trung bình: ' + '; '.join(f'{x/1e6:g} triệu: {dieu_hanh(int(x*1e6)):.1f}' for x in (1e5, 5e5, 1e6, 3e6, 1e7, 7.7e7)))
lo, hi = 10**11, 10**13
while hi - lo > 10**9:
    g = (lo + hi) // 2
    if dieu_hanh(g) - 100 >= uy: hi = g
    else: lo = g
ghi(f'  mở pool có lợi khi cổ phần từ {hi/1e12:.2f} triệu ADA; khi đó số khối kỳ vọng mỗi epoch {21600*float(Q(hi)/Ta):.2f}')
ghi('Đánh giá một pool kỳ vọng 3,06 khối mỗi epoch: xác suất không có khối trong 1, 2, 3 epoch liền: ' + ', '.join(f'{exp(-3.06*j):.5f}' for j in (1, 2, 3)) + '; trong 2661 pool cùng cỡ, số pool gặp 2 epoch trống chỉ do may rủi: ' + f'{2661*exp(-6.12):.1f}')
h = [x for x in D['his'] if x['block_cnt'] is not None and x['active_stake']]; ei = {x['epoch_no']: x for x in D['ei']}; h = [x for x in h if 300 <= x['epoch_no'] <= 675 and ei[x['epoch_no']]['active_stake']]
ghi(f"\nLịch sử của pool {D['pool']}: epoch {h[0]['epoch_no']} tới {h[-1]['epoch_no']}, {len(h)} epoch có cổ phần; tham số phi tập trung d ở epoch 300: {D['d300']}")
d = [(x['epoch_no'], x['block_cnt'], ei[x['epoch_no']]['blk_count'] * int(x['active_stake']) / int(ei[x['epoch_no']]['active_stake'])) for x in h]
sn, sl = sum(a for _, a, _ in d), sum(l for _, _, l in d); ghi(f'  tổng số khối {sn}, kỳ vọng {sl:.1f}, hiệu suất cả đời {sn/sl:.4f}; độ lệch {(sn-sl)/sqrt(sl):+.2f} lần độ lệch chuẩn Poisson')
w = [x for x in d if x[2] >= 1]; chi = sum((a - l) ** 2 / l for _, a, l in w); ghi(f'  {len(w)} epoch có kỳ vọng từ 1 khối: trung bình của (n - kỳ vọng)^2/kỳ vọng = {chi/len(w):.3f} (Poisson: 1); số epoch không có khối: {sum(a == 0 for _, a, _ in w)}, kỳ vọng {sum(exp(-l) for *_, l in w):.1f}')
trong = sum(abs(a - l) <= sqrt(l) for _, a, l in w); ghi(f'  epoch nằm trong một độ lệch chuẩn: {trong}/{len(w)} = {trong/len(w)*100:.1f}%; hiệu suất nhỏ nhất {min(a/l for _, a, l in w):.2f}, lớn nhất {max(a/l for _, a, l in w):.2f}')
g = w[-100:]; ghi(f'  100 epoch cuối ({g[0][0]}..{g[-1][0]}): kỳ vọng từ {min(l for *_, l in g):.2f} tới {max(l for *_, l in g):.2f}'); ghi('  hiệu suất: ' + ''.join(f'({e},{a/l:.3f})' for e, a, l in g))
s = t = 0; tl = []
for e, a, l in g: s += a; t += l; tl.append((e, s / t, 1 / sqrt(t)))
ghi('  hiệu suất cộng dồn: ' + ''.join(f'({e},{x:.3f})' for e, x, _ in tl[::3])); ghi('  một độ lệch chuẩn quanh 1: ' + ''.join(f'({e},{x:.3f})' for e, _, x in tl[::3]))
open(G + '/ket-qua/dao_dong.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
