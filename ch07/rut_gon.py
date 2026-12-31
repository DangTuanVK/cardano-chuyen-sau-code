#!/usr/bin/env python3
"""Sinh ngẫu nhiên và rút gọn phản ví dụ, viết lại theo aiken-lang/src/test_framework.rs, đối chiếu với kết quả của aiken check.
Chạy: python3 rut_gon.py  -> ket-qua/rut_gon.txt   (dưới 1 giây; đọc ket-qua/kiem_thu.txt)"""
import hashlib, os, re
O = os.path.dirname(os.path.abspath(__file__)) + '/ket-qua/'
HD = ('Giao', 'Nhan', 'TraLai', 'Huy', 'KhieuNai', 'HetKiem', 'PhanXu', 'PhanXu')
SUA = ('BoChuKy', 'GiaTri', 'DiaChi', 'DoiNhan', 'UyThac', 'KemKichBan')

def doc(c):
    """Dãy lựa chọn -> giá trị của bộ sinh; None nếu dãy quá ngắn."""
    if len(c) < 3: return None
    h, s, k = c[0] % 8, c[1] % 6, c[2] % 50
    return h, HD[h], SUA[s], k + 1 if s == 3 else k

NOI = ('Giao', 'KhieuNai')
# Biến thể nhận nhầm giao dịch đã sửa khi nào.
HO = {
    'khong-nhan': lambda h, s: h not in NOI and s == 'DoiNhan',
    'bo-dia-chi-tra': lambda h, s: h not in NOI and s in ('DiaChi', 'UyThac'),
    'bo-gia-tri-tra': lambda h, s: h not in NOI and s == 'GiaTri',
    'bo-gia-tri-noi': lambda h, s: h in NOI and s == 'GiaTri',
    'bo-datum': lambda h, s: h in NOI and s == 'DoiNhan',
    'bo-kich-ban': lambda h, s: h in NOI and s == 'KemKichBan',
    'nhan-khong-ky': lambda h, s: h == 'Nhan' and s == 'BoChuKy',
}

class RutGon:
    def __init__(self, c, hong): self.c, self.hong, self.buoc, self.vet = list(c), hong, 0, []
    def xet(self, c):
        if c == self.c: return True
        if not self.hong(c) or not (len(c) <= len(self.c) or c < self.c): return False
        self.c = c; self.vet.append(list(c)); return True
    def thay(self, iv):
        c = list(self.c)
        for i, v in iv:
            if i >= len(c): return False
            c[i] = v
        return self.xet(c)
    def nhi_phan(self, lo, hi, f):
        if self.thay(f(lo)): return
        while lo + 1 < hi:
            g = lo + (hi - lo) // 2
            if self.thay(f(g)): hi = g
            else: lo = g
    def chay(self):
        while True:
            truoc = list(self.c)
            for k in (8, 4, 2, 1):                        # xóa từng đoạn, từ cuối lên
                i = len(self.c) - k; het = i < 0
                while not het:
                    if i < len(self.c):
                        c = self.c[:i] + self.c[i + k:]
                        if not self.xet(c):
                            if i > 0 and c[i - 1] > 0:
                                c = list(c); c[i - 1] -= 1
                                if self.xet(c): i += 1
                            i -= 1
                    else: i -= 1
                    self.buoc += 1; het = i < 0
            if self.c:
                for k in (8, 4, 2):                       # thay đoạn bằng 0
                    i = len(self.c)
                    while i >= k:
                        self.buoc += 1; i -= k if self.thay([(j, 0) for j in range(i - k, i)]) else 1
                for i in reversed(range(len(self.c))):    # tìm nhị phân từng lựa chọn
                    self.buoc += 1; self.nhi_phan(0, self.c[i], lambda v: [(i, v)])
                for k in (8, 4, 2):                       # sắp xếp từng đoạn
                    i = len(self.c) - 1
                    while i >= k:
                        self.buoc += 1; self.thay(list(zip(range(i - k, i), sorted(self.c[i - k:i])))); i -= 1
                for k in (2, 1):                          # hoán đổi và phân phối lại từng cặp
                    j = len(self.c) - 1
                    while j >= k:
                        i = j - k; c = self.c
                        if c[i] > c[j]: self.thay([(i, c[j]), (j, c[i])])
                        a, b = self.c[i], self.c[j]
                        if a > 0 and b <= 255 - a: self.nhi_phan(0, a, lambda v: [(i, v), (j, b + a - v)])
                        self.buoc += 1; j -= 1
            if truoc == self.c: return

def tim(hong, hat=1, n=100):
    """Dãy lựa chọn đầu tiên làm tính chất sai, kèm số thứ tự của lần thử."""
    s = hashlib.blake2b(hat.to_bytes(4, 'big'), digest_size=32).digest()
    for lan in range(1, n + 1):
        c = []
        for _ in range(3): c.append(s[0]); s = hashlib.blake2b(s, digest_size=32).digest()
        if hong(c): return lan, c

if __name__ == '__main__':
    ra = []; that = {}
    for l in open(O + 'kiem_thu.txt', encoding='utf8'):
        m = re.match(r'\s+(\S+)\s+lần\s+(\d+): (.*?)\s+\| rút gọn từ (\d+) lựa chọn, (\d+) bước', l)
        if m: that[m[1]] = (int(m[2]), m[3], int(m[5]))
    for t, ho in HO.items():
        hong = lambda c: (d := doc(c)) is not None and ho(d[1], d[2])
        lan, c = tim(hong); r = RutGon(c, hong); r.chay(); _, h, s, k = doc(r.c)
        gt = f"({h}, {s}{f'({k})' if s not in ('BoChuKy', 'KemKichBan') else ''})"
        ra.append(f"{t:<16} lần {lan:>2}, lựa chọn {c} = {doc(c)[1:]} -> {r.c} = {gt}, {r.buoc} bước | aiken: {'trùng' if that[t] == (lan, gt, r.buoc) else that[t]}")
        ra.append('    các dãy được giữ: ' + ' '.join(map(str, r.vet)))
    print('\n'.join(ra)); open(O + 'rut_gon.txt', 'w', encoding='utf8').write('\n'.join(ra) + '\n')
