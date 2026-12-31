#!/usr/bin/env python3
"""Peras bằng số: trọng số chuỗi (ví dụ trong Weight.hs), quy tắc bầu và đưa chứng chỉ vào khối viết lại từ mã, tham số, xác suất bị vượt.
Chạy: python3 peras.py  -> ket-qua/peras.txt   (vài giây, không cần nút)"""
import math, os
G = os.path.dirname(os.path.abspath(__file__)); ra = open(G + '/ket-qua/peras.txt', 'w')
def ghi(*a): print(*a); print(*a, file=ra)

# ---- Trọng số: totalWeightOfFragment, weightBoostOfFragment, takeVolatileSuffix (Ouroboros/Consensus/Peras/Weight.hs)
def anh_chup(ds):
    s = {}
    for diem, w in ds: s[diem] = s.get(diem, 0) + w
    return s
def cong_them(s, doan): return sum(s.get(b, 0) for b in doan)
def trong_so(s, doan): return len(doan) + cong_them(s, doan)
def phan_bien_dong(s, k, doan):
    """Hậu tố dài nhất có tổng trọng số không quá k: phần chuỗi còn có thể bị quay lui."""
    for i in range(len(doan) + 1):
        if trong_so(s, doan[i:]) <= k: return doan[i:]

# ---- Quy tắc bầu (Voting/Rules.hs); None thay cho Origin
def duoc_bau(r, thay, dung_han, mo_rong, tren_chuoi, R, K):
    """r: vòng hiện tại; thay, tren_chuoi: vòng của chứng chỉ mới nhất đã thấy, trên chuỗi."""
    a1 = r == (0 if thay is None else thay + 1) and dung_han; b1 = thay is None or mo_rong
    a2 = (0 if thay is None else thay) + R <= r; b2 = r % K == K - 1 if tren_chuoi is None else r > tren_chuoi and r % K == tren_chuoi % K
    return 'VR-1' if a1 and b1 else 'VR-2' if a2 and b2 else None
def can_chung_chi(r, thay, tren_chuoi, co, A):
    """needCert (Cert/Inclusion.hs): co là tập vòng có chứng chỉ trong kho."""
    return r >= 2 and r - 2 not in co and r <= A + thay and (tren_chuoi is None or thay > tren_chuoi)

def dien_bien(hong, R, K, A, n):
    """Mọi nút thấy như nhau; vòng trong hong không đủ phiếu. Chứng chỉ của vòng r đến trước vòng r + 1."""
    thay = tren = None; co = set(); dong = []
    for r in range(n):
        dua = thay is not None and can_chung_chi(r, thay, tren, co, A)
        if dua: tren = thay                                      # khối đầu tiên của vòng r chở chứng chỉ mới nhất
        luat = duoc_bau(r, thay, True, True, tren, R, K); duoc = luat and r not in hong
        dong.append((r, luat, bool(duoc), dua, thay, tren))
        if duoc: thay = r; co.add(r)
    return dong

if __name__ == '__main__':
    s = anh_chup([('foo', 2), ('Genesis', 3), ('bar', 2), ('foo', 2)]); f0 = ['foo', 'bar']; f1 = ['bar']; f2 = ['foo', 'baz']
    ghi('Ví dụ trong Weight.hs: phần cộng thêm', [cong_them(s, f) for f in (f0, f1, f2)], '(mã: [6, 2, 4]); tổng trọng số', [trong_so(s, f) for f in (f0, f1, f2)], '(mã: [8, 3, 6])')
    assert [cong_them(s, f) for f in (f0, f1, f2)] == [6, 2, 4] and [trong_so(s, f) for f in (f0, f1, f2)] == [8, 3, 6]
    A = ['a%d' % i for i in range(1, 7)]; B = ['a1', 'a2'] + ['b%d' % i for i in range(3, 13)]; w = anh_chup([('a4', 15)])
    ghi(f'\nHai nhánh tách sau a2, chứng chỉ cộng 15 cho a4: nhánh A dài {len(A)} nặng {trong_so(w, A)}; nhánh B dài {len(B)} nặng {trong_so(w, B)}; B cần dài hơn {trong_so(w, A)} khối mới thắng')
    C = ['c%d' % i for i in range(1, 41)]
    for ten, ww in (('không chứng chỉ', {}), ('chứng chỉ ở c20', {'c20': 15}), ('chứng chỉ ở c20 và c30', {'c20': 15, 'c30': 15})): p = phan_bien_dong(ww, 30, C); ghi(f'  chuỗi 40 khối, k = 30, {ten}: phần biến động {len(p)} khối, từ {p[0]}')

    ghi('\nTham số (slot = giây): U = 90')
    U = 90
    for ten, heal, cq, cp in (('mã nguồn', 600, 43200, 129600), ('CIP-0140', 27000, 0, 43200)):
        if ten == 'mã nguồn': R, K = math.ceil((heal + cq) / U), math.ceil((heal + cq + cp) / U) + 1; ghi(f'  {ten}: T_heal {heal}, T_cq {cq}, T_cp {cp} -> R = A = {R}, K = {K}; một chu kỳ nghỉ K*U = {K * U} s = {K * U / 3600:.1f} giờ')
        else: ghi(f'  {ten}: R = A = 300, K = 780; K*U = {780 * U} s = {780 * U / 3600:.1f} giờ')
    ghi('\nDiễn biến với tham số thu nhỏ R = A = 3, K = 5, vòng 4 không đủ phiếu:'); ghi('  vòng  luật    đủ phiếu  khối chở chứng chỉ  đã thấy  trên chuỗi')
    for r, luat, duoc, dua, thay, tren in dien_bien({4}, 3, 5, 3, 13): ghi(f'  {r:>4}  {luat or "nghỉ":<6}  {"có" if duoc else "không":<8}  {"có" if dua else "không":<18}  {"--" if thay is None else thay:>7}  {"--" if tren is None else tren:>10}')
    for ten, R, K in (('mã nguồn', 487, 1928), ('CIP-0140', 300, 780)):
        d = dien_bien({1000}, R, K, R, 4000); lai = next(r for r, l, *_ in d if r > 1000 and l == 'VR-2'); dua = [x[0] for x in d if x[3]]
        ghi(f'  tham số {ten}: vòng 1000 hỏng; chứng chỉ vòng 999 lên chuỗi ở vòng {dua[0]}; bầu lại ở vòng {lai}, sau {(lai - 1000) * U / 3600:.1f} giờ')

    ghi('\nXác suất nhánh riêng của kẻ tấn công vượt chuỗi trung thực (f = 0,05; chưa tính độ trễ, kẻ tấn công không có phiếu):')
    def nhi_thuc(n, p):
        lg = math.log; return [math.exp(math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(n - i + 1) + i * lg(p) + (n - i) * lg(1 - p)) for i in range(n + 1)]
    def vuot(slot, alpha, boost):
        """Sau slot slot: H khối trung thực (cộng boost) so với Z khối riêng; phần còn lại là bước ngẫu nhiên, xác suất đuổi kịp hiệu d là (alpha/(1-alpha))^d."""
        n = min(slot, 400); h, z = nhi_thuc(slot, 0.05 * (1 - alpha))[:n + 1], nhi_thuc(slot, 0.05 * alpha)[:n + 1]; q = alpha / (1 - alpha)
        return sum(a * b * (1 if j >= i + boost else q ** (i + boost - j)) for i, a in enumerate(h) if a > 1e-18 for j, b in enumerate(z) if b > 1e-18)
    ghi('  cổ phần    120 slot, không boost   120 slot, boost 15   số slot để Praos đạt cùng mức')
    for al in (0.1, 0.2, 0.3, 0.4):
        p0, p1 = vuot(120, al, 0), vuot(120, al, 15); lo, hi = 120, 6000
        while hi - lo > 5:
            mid = (lo + hi) // 2; lo, hi = (lo, mid) if vuot(mid, al, 0) <= p1 else (mid, hi)
        ghi(f'  {al:.1f}        {p0:<22.3g}  {p1:<19.3g}  {hi}')
    ra.close()
