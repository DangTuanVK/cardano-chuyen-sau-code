#!/usr/bin/env python3
"""Đối thủ tối ưu A* (Kiayias, Quader, Russell 2020, Hình 4): dựng phân nhánh đóng theo từng ký hiệu.
  1. chạy từng bước trên ví dụ mười slot;  2. mọi xâu trên {h, H, A} dài 1..8, mọi cách tách w = xy: tầm với và lề của
     phân nhánh dựng được so với công thức truy hồi, và so với việc có rào cản trong y hay không.
Chạy: python3 toi_uu.py  -> ket-qua/toi_uu.txt"""
import itertools, os
from multiprocessing import Pool
from rao_can import rao_can
G = os.path.dirname(os.path.abspath(__file__)); out = []
def ghi(*a): s = ' '.join(map(str, a)); print(s, flush=True); out.append(s)

class PhanNhanh:
    """Chỉ giữ đỉnh trung thực: nhan[v] là slot, sau[v] là độ sâu, cha[v] là đỉnh trung thực đứng trước; đỉnh 0 là gốc.
    Khối của đối thủ giữa cha và v suy ra được từ hiệu độ sâu."""
    def __init__(s, sua=True): s.sua = sua; s.w = ''; s.trong = 0; s.nhan, s.sau, s.cha = [0], [0], [None]
    def tam(s, v): return s.w[s.nhan[v]:].count('A') - (max(s.sau) - s.sau[v])       # dự trữ - khoảng hụt
    def to(s, v):
        r = [v]
        while v: v = s.cha[v]; r.append(v)
        return r
    def chung(s, u, v): A = set(s.to(u)); return next(x for x in s.to(v) if x in A)
    def them(s, c):
        """Một bước của A*; trả về các đỉnh được nối thêm. sua=False giữ đúng Hình 4 của bài báo: khi chỉ có một nhánh tầm với 0,
        slot H chỉ nối một khối; sua=True cho nối hai khối vào cùng nhánh đó."""
        V = range(len(s.sau)); S = []
        if c != 'A':
            t = [s.tam(v) for v in V]; rho = max(t); Z = [v for v in V if t[v] == 0]; R = [v for v in V if t[v] == rho]
            if not Z: Z = R; s.trong += 1                                              # Hình 4 không nêu trường hợp này; theo chú thích 4 của bài báo
            r1, z1 = min(itertools.product(R, Z), key=lambda x: s.nhan[s.chung(*x)] if x[0] != x[1] else s.nhan[x[0]])
            S = [z1, r1] if c == 'H' and rho == 0 and (s.sua or len(Z) > 1) else [z1]
            cao = max(s.sau) + 1
            for v in S: s.nhan.append(len(s.w) + 1); s.sau.append(cao); s.cha.append(v)      # cao - sau[v] - 1 khối của đối thủ
        s.w += c; return S
    def le(s, m):
        """mu_x(F) với |x| = m: hai nhánh không chung đỉnh nào có slot > m."""
        t = [s.tam(v) for v in range(len(s.sau))]; tot = -99
        for u in range(len(t)):
            for v in range(u, len(t)):
                if s.nhan[u if u == v else s.chung(u, v)] <= m: tot = max(tot, min(t[u], t[v]))
        return max(t), tot

def truy_hoi(w, m):
    r = s = 0
    for i, c in enumerate(w):
        if i <= m: s = r
        if c == 'A': r, s = r + 1, s + 1
        else: s = 0 if s == 0 and (r > 0 or c == 'H') else s - 1; r = max(r - 1, 0)
    return r, (r if m == len(w) else s)

def kiem(w):
    F, F0 = PhanNhanh(), PhanNhanh(False)
    for c in w: F.them(c); F0.them(c)
    R = rao_can(w)[1]; x = [truy_hoi(w, m) for m in range(len(w) + 1)]
    return len(x), sum(F.le(m) != x[m] for m in range(len(x))), sum((x[m][1] < 0) != any(t > m for t in R) for m in range(len(x))), F.trong > 0, sum(F0.le(m) != x[m] for m in range(len(x)))

if __name__ == '__main__':
    F = PhanNhanh(); ghi('1. A* trên hHAhAAh (bảy slot hoạt động của ví dụ mười slot); mỗi đỉnh trung thực: slot(độ sâu, cha, tầm với)')
    for c in 'hHAhAAh':
        S = F.them(c); ghi(f'   sau {F.w:<8} nối vào {[F.nhan[v] for v in S]!s:<8}', ' '.join(f'{F.nhan[v]}({F.sau[v]}, {F.nhan[F.cha[v]] if v else "-"}, {F.tam(v)})' for v in range(len(F.sau))), ' rho, mu =', F.le(0))
    with Pool(24) as P: k = P.map(kiem, [''.join(x) for L in range(1, 9) for x in itertools.product('hHA', repeat=L)], 50)
    n, a, b, z, c = map(sum, zip(*k))
    ghi(f'2. {len(k)} xâu, {n} cách tách: {a} chỗ A* khác công thức truy hồi; {b} chỗ (lề < 0) khác (có rào cản trong y)')
    ghi(f'   giữ nguyên Hình 4 (một nhánh tầm với 0 thì slot H chỉ nối một khối): {c} chỗ khác, ngắn nhất H: truy hồi {truy_hoi("H", 0)}')
    ghi(f'   {z} xâu có bước không nhánh nào có tầm với 0, ngắn nhất Ah: khi đó nối vào nhánh có tầm với lớn nhất')
    open(G + '/ket-qua/toi_uu.txt', 'w').write('\n'.join(out) + '\n')
