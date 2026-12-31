#!/usr/bin/env python3
"""Xâu đặc trưng, phân nhánh và phép rút gọn: liệt kê mọi trường hợp nhỏ để kiểm các mệnh đề dùng trong chương.
  1. Hình 5 và Hình 6 của bài báo Praos;  2. công thức truy hồi của tầm với và lề (Kiayias, Quader, Russell 2020, Định lý 5);
  3. bổ đề rút gọn div_D(w) <= div_0(rho_D(w)) với điều kiện D-1 và D slot trống;  4. mệnh đề về slot rào cản.
Ký hiệu xâu: '0' trung thực duy nhất, '1' đối thủ, '.' trống.
Chạy: python3 xau.py  -> ket-qua/xau.txt"""
import itertools, os
from functools import lru_cache
G = os.path.dirname(os.path.abspath(__file__)); out = []
def ghi(*a): s = ' '.join(map(str, a)); print(s, flush=True); out.append(s)

def nhanh_dong(w, D=0):
    """Mọi phân nhánh đóng của w: cha[i] = đỉnh trung thực (hoặc gốc 0) đứng trước đỉnh trung thực i, sau[i] = độ sâu.
    Giữa cha và i là các khối của đối thủ, mỗi slot '1' dùng tối đa một lần trên một nhánh."""
    H = [i + 1 for i, c in enumerate(w) if c == '0']; ds = [({}, {0: 0})]
    for i in H:
        moi = []
        for cha, sau in ds:
            can = max((sau[j] for j in cha if j + D < i), default=0)       # luật chuỗi dài nhất với độ trễ D
            for j in sau:
                for a in range(w[j:i-1].count('1') + 1):
                    if sau[j] + a + 1 > can: moi.append(({**cha, i: j}, {**sau, i: sau[j] + a + 1}))
        ds = moi
    return ds

def to_tien(cha, v):
    r = [v]
    while v: v = cha[v]; r.append(v)
    return r

def phan_ky(w, D):
    """div_D(w): độ phân kỳ lớn nhất giữa hai nhánh D-khả dĩ, trên mọi D-phân nhánh của w."""
    tot = 0; vt1 = [i + 1 for i, c in enumerate(w) if c == '1']
    for cha, sau in nhanh_dong(w, D):
        N = []                                                             # (độ dài, đỉnh trung thực cuối) của nhánh khả dĩ dài nhất từ mỗi đỉnh
        for v in sau:
            s1 = [x for x in vt1 if x > v]
            for a in range(len(s1), -1, -1):
                nhan = s1[a-1] if a else v
                if sau[v] + a >= max((sau[h] for h in cha if h + D <= nhan), default=0): N.append((sau[v] + a, v)); break
        for (l1, u), (l2, v) in itertools.combinations(N, 2):
            A = set(to_tien(cha, u)); chung = next(x for x in to_tien(cha, v) if x in A)
            tot = max(tot, min(l1, l2) - sau[chung])
        for l, v in N:                                                     # hai nhánh cùng tách ra ở v, chỉ gồm khối của đối thủ
            tot = max(tot, l - sau[v])
    return tot
phan_ky = lru_cache(None)(phan_ky)

def rut_gon(w, D, trong):
    """rho_D: bỏ slot trống; '0' giữ nguyên nếu có ít nhất `trong` slot trống ngay sau, ngược lại thành '1'."""
    return ''.join('1' if c == '1' or w[i+1:i+1+trong] != '.' * trong else '0' for i, c in enumerate(w) if c != '.')

def tam_voi(w, m):
    """(rho(w), mu_x(y)) với |x| = m, theo định nghĩa: lớn nhất trên mọi phân nhánh đóng."""
    R, M = 0, -99
    for cha, sau in nhanh_dong(w):
        cao = max(sau.values()); t = {v: w[v:].count('1') - (cao - sau[v]) for v in sau}; R = max(R, max(t.values()))
        for u in sau:
            for v in sau:
                if u > v or (u == v and v > m): continue
                A = set(to_tien(cha, u)); chung = next(x for x in to_tien(cha, v) if x in A)
                if chung > m: continue                                     # chung một đỉnh trung thực thuộc y
                M = max(M, min(t[u], t[v]))
    return R, M

def truy_hoi(w, m):
    r = s = 0
    for i, c in enumerate(w):
        if i == m: s = r
        if c == '1': r, s = r + 1, s + 1
        else: s = 0 if r > s == 0 else s - 1; r = max(r - 1, 0)
        if i < m: s = r
    return r, (r if m == len(w) else s)

ghi('1. Hình 5: w = 010100110, div_0(w) =', phan_ky('010100110', 0))
h6 = '0.1.0100...110'
ghi('   Hình 6, dựng từ các tập chỉ số trong chú thích ({1,5,7,8,14} trung thực, {3,6,12,13} nhiễm):', h6.replace('.', '⊥'))
for D in (2, 3): ghi(f'   rho_{D} (điều kiện D slot trống) =', rut_gon(h6, D, D))
n = sai = 0
for L in range(1, 8):
    for w in map(''.join, itertools.product('01', repeat=L)):
        for m in range(L + 1): n += 1; sai += tam_voi(w, m) != truy_hoi(w, m)
ghi(f'2. Truy hồi so với liệt kê, mọi xâu nhị phân dài 1..7, mọi cách tách: {n} trường hợp, {sai} chỗ khác')
ghi('3. Bổ đề rút gọn, mọi xâu trên {0, 1, ⊥} dài 1..7')
for D in (1, 2, 3):
    for tr in (D - 1, D):
        n = 0; pv = []
        for L in range(1, 8):
            for w in map(''.join, itertools.product('01.', repeat=L)):
                n += 1
                if phan_ky(w, D) > phan_ky(rut_gon(w, D, tr), 0): pv.append(w)
        ghi(f'   D = {D}, giữ 0 khi có {tr} slot trống phía sau: {n} xâu, {len(pv)} phản ví dụ', (f"ngắn nhất {pv[0].replace('.', '⊥')}: div_{D} = {phan_ky(pv[0], D)}, rho = {rut_gon(pv[0], D, tr)}, div_0 = {phan_ky(rut_gon(pv[0], D, tr), 0)}") if pv else '')
def rao_can(w, t):
    """Slot t (đếm từ 1) là rào cản: trung thực duy nhất, và mọi đoạn [i, j] chứa t có nhiều '0' hơn '1'."""
    return w[t-1] == '0' and all(w[i:j].count('0') > w[i:j].count('1') for i in range(t) for j in range(t, len(w) + 1))
n = sai = 0
for L in range(1, 9):
    for w in map(''.join, itertools.product('01', repeat=L)):
        R = [t for t in range(1, L + 1) if rao_can(w, t)]
        if not R: continue
        for cha, sau in nhanh_dong(w):
            for v in sau:
                s1 = [x for x in range(v + 1, L + 1) if w[x-1] == '1']
                for a in range(len(s1) + 1):
                    nhan = s1[a-1] if a else v
                    if sau[v] + a < max((sau[h] for h in cha if h <= nhan), default=0): continue
                    P = to_tien(cha, v)
                    for t in R:
                        if t <= nhan: n += 1; sai += t not in P
ghi(f'4. Slot rào cản, mọi xâu nhị phân dài 1..8: {n} cặp (nhánh khả dĩ, rào cản đã qua), {sai} nhánh không chứa khối rào cản')
os.makedirs(G + '/ket-qua', exist_ok=True); open(G + '/ket-qua/xau.txt', 'w').write('\n'.join(out) + '\n')
