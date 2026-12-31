#!/usr/bin/env python3
"""Hai phép đếm bằng mô hình: số nút mới khi sửa một cây tìm kiếm bền, và lượng ghi của cây LSM với tham số mặc định của gói lsm-tree 1.1.0.0
(vùng đệm 20000 mục, tỷ số cỡ q = 4, chính sách LazyLevelling). Chạy: python3 cay.py -> ket-qua/cay.txt"""
import math, os, random
G = os.path.dirname(os.path.abspath(__file__)); ra = open(G + '/ket-qua/cay.txt', 'w')
def in_(*a): print(*a); print(*a, file=ra, flush=True)
def nut_moi(n, m, r):
    """Cây nhị phân cân bằng lý tưởng trên các khóa 0..n-1; sửa m khóa ngẫu nhiên thì mọi nút trên đường từ gốc tới m nút đó được tạo mới."""
    moi = set()
    for x in r.sample(range(n), m):
        a, b = 0, n
        while True:
            g = (a + b) // 2; moi.add(g)
            if g == x: break
            a, b = (a, g) if x < g else (g + 1, b)
    return len(moi)
r = random.Random(10); in_('1. cây 7 nút, sửa 1 lá:', nut_moi(7, 1, random.Random(3)), 'nút mới nhiều nhất', 3)
in_('   số mục n, số khóa sửa mỗi khối m, nút mới mỗi khối, chặn (2^(j+1) - 1) + m(h - j - 1) với h mức và j = [log2 m], k = 2160 khối: tỷ lệ nút thêm so với n')
for n in (10**6, 10**7):
    for m in (100, 600):
        x = nut_moi(n, m, r); in_(f'   n = {n:>9}  m = {m:4}  {x:6}  {2 ** (m.bit_length()) - 1 + m * (n.bit_length() - m.bit_length()):6}  {2160 * x / n:.3f}')
def lsm(so_ghi, dem=20000, q=4, n0=0):
    """Ghi so_ghi thao tác thêm khóa mới. Mức cuối giữ một dãy; các mức trên gom tối đa q dãy rồi trộn xuống. Trả về (mục đã ghi, các mức)."""
    muc = [[n0]] if n0 else []; ghi = 0
    def day(i, x):
        nonlocal ghi
        if i == len(muc): muc.append([])
        if i == len(muc) - 1:                                   # mức cuối: trộn vào dãy duy nhất
            s = sum(muc[i]) + x; ghi += s; muc[i] = [s]
            if s > dem * q ** (i + 1): muc.append(muc[i]); muc[i] = []
        else:
            muc[i].append(x); ghi += x
            if len(muc[i]) == q: s = sum(muc[i]); muc[i] = []; day(i + 1, s)
    for _ in range(so_ghi // dem): day(0, dem)
    return ghi, muc
in_('\n2. LSM: ghi N mục vào bảng rỗng; hệ số ghi = mục ghi xuống đĩa / N; số dãy còn lại')
for N in (32 * 10**4, 128 * 10**4, 10**7):
    g, m = lsm(N); in_(f'   N = {N:>9}: hệ số ghi {g / N:5.2f}, chặn (L - 1) + (q + 1)/2 = {len(m) - 1 + 2.5}; các mức {[len(x) for x in m]}, mục mỗi mức {[sum(x) for x in m]}')
muc = 34 + 60; trang = 4096 // muc
in_(f'\n3. mục {muc} byte: {trang} mục mỗi trang 4 KiB. Khối có 600 thao tác ghi:')
g = lsm(10**7)[0] / 10**7
in_(f'   cây B+: 600 lần đọc trang và 600 lần ghi trang; LSM: ghi 600 x {g:.2f} / {trang} = {600 * g / trang:.0f} trang, theo lô tuần tự')
in_('\n4. bộ lọc Bloom với tỷ lệ báo nhầm p: bit mỗi khóa = log2(1/p)/ln 2')
for p in (0.02, 0.001): in_(f'   p = {p}: {math.log2(1 / p) / math.log(2):.2f} bit; 10 triệu khóa: {10**7 * math.log2(1 / p) / math.log(2) / 8 / 2**20:.1f} MiB')
for L in (4, 8, 12): in_(f'   {L} dãy, p = 0,001: kỳ vọng số trang đọc cho một khóa có trong bảng <= {1 + (L - 1) * 0.001:.3f}')
in_(f'\n5. vùng đệm 20000 mục đầy sau {20000 / 600:.0f} khối, tức {20000 / 600 * 20 / 60:.0f} phút với 600 thao tác mỗi khối')
