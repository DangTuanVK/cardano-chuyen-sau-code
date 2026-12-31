#!/usr/bin/env python3
"""Mithril bằng số: hàm bốc thăm phi(w) = 1 - (1 - phi_f)^w, xác suất đủ k chỉ số, chuỗi chứng chỉ thu nhỏ.
Chạy: python3 mithril.py  -> ket-qua/mithril.txt   (dưới một giây, không cần nút)"""
import hashlib, math, os
G = os.path.dirname(os.path.abspath(__file__)); ra = open(G + '/ket-qua/mithril.txt', 'w') if __name__ == '__main__' else None
def ghi(*a): print(*a); print(*a, file=ra)
def phi(w, f): return 1 - (1 - f) ** w
def log2_duoi(n, p, k):
    """log2 P(X >= k) với X ~ nhị thức(n, p), cộng trong miền logarit."""
    lg = lambda i: math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(n - i + 1) + i * math.log(p) + (n - i) * math.log1p(-p)
    ds = [lg(i) for i in range(k, n + 1)]; m = max(ds); return (m + math.log(sum(math.exp(x - m) for x in ds))) / math.log(2)
def nguong_tham_gia(m, k, f): return math.log(1 - k / m) / math.log(1 - f)       # w sao cho kỳ vọng m*phi(w) = k

if __name__ == '__main__':
    f = 0.2; ghi('phi(w) với phi_f = 0,2: ' + ', '.join(f'phi({w}) = {phi(w, f):.4f}' for w in (1, 0.5, 0.25, 0.01)))
    ghi(f'Chia nhỏ cổ phần không đổi xác suất: hai phần 0,25: 1 - (1 - phi(0,25))^2 = {1 - (1 - phi(.25, f)) ** 2:.4f} = phi(0,5)')
    for ten, m, k in (('trước epoch 619', 20973, 2422), ('từ epoch 619', 16948, 1944)):
        ghi(f'\nTham số {ten}: m = {m}, k = {k}; k/m = {k / m:.4f}; cổ phần cho kỳ vọng đúng k chỉ số: {nguong_tham_gia(m, k, f):.4f}')
        for w in (0.4, 0.45, 0.5, 0.55, 0.6, 0.7, 1.0):
            p = phi(w, f); l = log2_duoi(m, p, k); ghi(f'  cổ phần ký {w:<4}  kỳ vọng {m * p:7.0f} chỉ số thắng   P(đủ k) = ' + (f'2^{l:.0f}' if l < -10 else f'{2 ** l:.6f}'))
    # Chuỗi chứng chỉ thu nhỏ: mỗi chứng chỉ ký khóa tổng hợp của epoch sau (chỉ mô phỏng liên kết băm, không mô phỏng chữ ký)
    H = lambda *a: hashlib.sha256('|'.join(map(str, a)).encode()).hexdigest(); avk = {e: H('AVK', e) for e in range(100, 106)}
    def cc(e, truoc): c = dict(epoch=e, avk=avk[e], avk_sau=avk[e + 1], truoc=truoc and truoc['bam']); c['bam'] = H(*[c[x] for x in ('epoch', 'avk', 'avk_sau', 'truoc')]); return c
    chuoi = [cc(100, None)]
    for e in range(101, 105): chuoi.append(cc(e, chuoi[-1]))
    def kiem(chuoi):
        for i in range(len(chuoi) - 1, -1, -1):
            c = chuoi[i]
            if c['bam'] != H(*[c[x] for x in ('epoch', 'avk', 'avk_sau', 'truoc')]): return f'mã băm sai ở epoch {c["epoch"]}'
            if i == 0: return 'hợp lệ' if c['bam'] == GOC else 'không về tới chứng chỉ gốc'
            t = chuoi[i - 1]
            if c['truoc'] != t['bam']: return f'đứt liên kết ở epoch {c["epoch"]}'
            if c['avk'] != t['avk_sau']: return f'khóa tổng hợp của epoch {c["epoch"]} chưa được epoch trước ký'
    GOC = chuoi[0]['bam']; ghi('\nChuỗi năm chứng chỉ:', kiem(chuoi)); gia = [dict(x) for x in chuoi]; gia[3]['avk'] = H('gia'); ghi('đổi khóa tổng hợp ở epoch 103:', kiem(gia))
    gia[3]['bam'] = H(*[gia[3][x] for x in ('epoch', 'avk', 'avk_sau', 'truoc')]); gia[4] = cc(104, gia[3]); ghi('đổi khóa và tính lại mọi mã băm:', kiem(gia)); ra.close()
