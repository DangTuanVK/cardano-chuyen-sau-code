#!/usr/bin/env python3
"""Các con số của mục Bài toán có lời giải.  Chạy: python3 bai_toan.py  -> ket-qua/bai_toan.txt"""
import os
G = os.path.dirname(os.path.abspath(__file__)); ra = open(G + '/ket-qua/bai_toan.txt', 'w')
def in_(*a): print(*a); print(*a, file=ra)
s, C = 207125112, 21600; r = s % C + 1
in_(f'1. slot {s}: chunk {s // C}, slot tương đối {r}, đọc byte {1 + 4 * r}..{1 + 4 * r + 7} của .primary; tệp .primary đầy {1 + 4 * (C + 2)} byte')
in_(f'   mục phụ thứ i chiếm byte 56i..56i+55; vị trí đọc được 7616 và 7672 -> mục {7616 // 56}; chunk có trung bình {C / 20:.0f} khối, .secondary khoảng {C // 20 * 56} byte')
k, B, D, d = 2160, 1000, 20, 60
in_(f'2. tệp gồm khối n..n+{B - 1} bị xóa khi khối n+{B} bất biến, tức khi đỉnh là n+{B + k}, cộng {d}..{d + 10} s: khối đầu ở lại {(B + k) * D + d} s = {((B + k) * D + d) / 3600:.2f} h, khối cuối {(k + 1) * D + d} s = {((k + 1) * D + d) / 3600:.2f} h')
in_(f'   số khối nhiều nhất trong kho tạm (chuỗi thẳng): {B + k + d // D + 1}, trong {-(-(B + k + 4) // B)} tệp')
a = (10, 20); b = (16, 10); t = 900
for n in (3, 4): g = n * a[0]; in_(f'3. chuyển ở epoch {n}: mốc slot {g}, giây {g * a[1]}; t = {t} -> slot {g + (t - g * a[1]) // b[1]}, epoch {n + (t - g * a[1]) // b[1] // b[0]}, slot thứ {(t - g * a[1]) // b[1] % b[0]} trong epoch')
E, Z, dau, e0 = 432000, 129600, 133660800, 507
cuoi = lambda tip: ((tip + 1 + Z - dau) + E - 1) // E
in_(f'4. đỉnh {s}: cuối đoán được epoch {e0 + cuoi(s)}, slot {dau + cuoi(s) * E}'); x = dau + cuoi(s) * E - Z
in_(f'   mốc cuối nhảy sang epoch sau khi đỉnh đạt slot {x}: {dau + cuoi(x - 1) * E} -> {dau + cuoi(x) * E}')
I = 86400; ds = [172750, 172771, 172803, 172815, 259190, 259201]
chon = [a for a, b in zip(ds, ds[1:]) if a < b // I * I]; in_(f'5. slot bất biến {ds}: ảnh chụp ở {chon}; khoảng cách hai ảnh khoảng {I // 20} khối, cộng trễ tối đa 3600 s: {(I + 3600) // 20} khối phải áp lại')
du_bao = lambda s, S, w1, w2: min(s + 1 + w1, S + w2) if s + 1 < S else S + w2          # crossEraForecastBound
in_('6. cận (không tính vào) của dự báo khi điểm chuyển S* = 100 đã biết, w = w\' = 30:', ', '.join(f'đỉnh {s} -> {du_bao(s, 100, 30, 30)}' for s in (53, 75, 98, 99)), "; nếu w' = 10:", ', '.join(f'đỉnh {s} -> {du_bao(s, 100, 30, 10)}' for s in (53, 75, 85, 98, 99)))
S = 133660800; in_(f'   mạng chính, S* = {S}: đỉnh {S - 1000} -> {du_bao(S - 1000, S, Z, Z)}; đỉnh {S - 1} -> {du_bao(S - 1, S, Z, Z)}')
n, dau_doc, cuoi_doc, tra_truoc = 0, 0, 1200, 400; im = 1003                                # tệp 0..999 bị xóa khi đỉnh bất biến là khối im
in_(f'7. dải {cuoi_doc - dau_doc + 1} khối, đã trả {tra_truoc} khối khi tệp bị xóa, đỉnh bất biến là khối n+{im}: đọc từ kho bất biến {im - tra_truoc + 1} khối, sau đó từ kho tạm {cuoi_doc - im} khối')
q, dem, N = 4, 20000, 8 * 10**7; L = 1
while dem * q ** L < N: L += 1
in_(f'8. LSM {N} mục, vùng đệm {dem}, q = {q}: {L} mức, nhiều nhất {(L - 1) * (q - 1) + 1} dãy đã trộn xong; chặn hệ số ghi {L - 1 + (q + 1) / 2}; mỗi thao tác {(L - 1 + (q + 1) / 2) / 43:.3f} trang 4 KiB; kỳ vọng trang đọc khi có khóa {1 + (L - 1) * (q - 1) * 0.001:.3f}')
