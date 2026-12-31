#!/usr/bin/env python3
"""Mô hình ChainDB thu nhỏ: thêm từng khối, dựng ứng viên, sắp xếp, kiểm, cắt ngọn sai, đổi chuỗi.
Theo chainSelSync, chainSelectionForBlock, constructPreferableCandidates, chainSelection của ouroboros-consensus.
Chạy: python3 chon_chuoi.py  -> ket-qua/chon_chuoi.txt"""
import functools, itertools, os, random
from collections import Counter, namedtuple
from so_chuoi import Dinh, nen_doi
G = os.path.dirname(os.path.abspath(__file__)); out = []
def ghi(*a): s = ' '.join(map(str, a)); print(s); out.append(s)
Khoi = namedtuple('Khoi', 'ten cha so slot vrf dung', defaults=(True,))
dinh = lambda b: Dinh(b.so, b.slot, b.ten, 0, b.vrf)

class ChainDB:
    def __init__(s, k, cua_so=5): s.k, s.cs, s.tam, s.sai, s.chuoi, s.bat_bien = k, cua_so, {}, set(), [], None    # chuoi: tối đa k khối sau đỉnh bất biến
    def ten(s): return ' '.join(b.ten for b in s.chuoi)
    def them(s, b):
        """Trả về mô tả ngắn của việc xảy ra."""
        if b.so <= (s.bat_bien.so if s.bat_bien else -1): return 'bỏ qua: không mới hơn đỉnh bất biến'
        if b.ten in s.tam: return 'bỏ qua: đã có'
        if b.ten in s.sai: return 'bỏ qua: đã biết là sai'
        s.tam[b.ten] = b; ung = s.ung_vien(b)
        while ung:                                                  # chainSelection
            ung.sort(key=functools.cmp_to_key(lambda x, y: s.tot_hon(y[-1], x[-1])))
            c = ung.pop(0); n = next((i for i, x in enumerate(c) if not x.dung), len(c))
            if n == len(c): return s.doi(c)
            s.sai |= {x.ten for x in c[n:]}; ung = [d for d in (s.cat(x) for x in [c] + ung) if d and s.thich(d)]
        return 'lưu, giữ nguyên chuỗi' if b.ten not in s.sai else 'khối sai, giữ nguyên chuỗi'
    def cat(s, c):
        n = next((i for i, x in enumerate(c) if x.ten in s.sai), len(c)); return c[:n]
    def tot_hon(s, x, y): return 1 if nen_doi(dinh(y), dinh(x), None)[0] else -1 if nen_doi(dinh(x), dinh(y), None)[0] else 0
    def thich(s, c): return not s.chuoi or nen_doi(dinh(s.chuoi[-1]), dinh(c[-1]), s.cs)[0]
    def ung_vien(s, b):
        """Mọi ngọn cực đại đi qua b, dưới dạng đoạn nối vào một khối của chuỗi hiện tại, chỉ giữ ngọn được ưa thích hơn."""
        tren = {x.ten for x in s.chuoi}; goc = s.bat_bien.ten if s.bat_bien else None; dau = [b]
        while dau[0].cha != goc and dau[0].cha not in tren:
            if dau[0].cha not in s.tam or dau[0].cha in s.sai: return []        # không nối được vào chuỗi: chỉ lưu
            dau.insert(0, s.tam[dau[0].cha])
        def ngon(c):
            con = [x for x in s.tam.values() if x.cha == c[-1].ten and x.ten not in s.sai]
            return [d for x in con for d in ngon(c + [x])] if con else [c]
        return [c for c in ngon(dau) if s.thich(c)]
    def doi(s, c):
        i = next((i + 1 for i, x in enumerate(s.chuoi) if x.ten == c[0].cha), 0); lui = len(s.chuoi) - i; s.chuoi = s.chuoi[:i] + c
        while len(s.chuoi) > s.k: s.bat_bien = s.chuoi.pop(0); s.tam.pop(s.bat_bien.ten)
        return f'nối thêm {len(c)}' if not lui else f'đổi nhánh: lùi {lui}, nối {len(c)}'

def ke(tieu_de, k, ds):
    ghi('\n' + tieu_de); d = ChainDB(k)
    for b in ds: r = d.them(b); ghi(f"  {b.ten:<3} (cha {b.cha or 'gốc'}, số {b.so}, slot {b.slot}){'' if b.dung else ' SAI'}: {r}; chuỗi: {(d.bat_bien.ten + ' | ') if d.bat_bien else ''}{d.ten()}")
    return d
B = lambda ten, cha, so, slot, vrf=50, dung=True: Khoi(ten, cha, so, slot, vrf, dung)
if __name__ == '__main__':
    a = [B('a1', None, 1, 2), B('a2', 'a1', 2, 9)]
    ke('Khối con đến trước khối cha:', 3, a + [B('a4', 'a3', 4, 21), B('a3', 'a2', 3, 15)])
    ke('Nhánh dài hơn có khối sai ở giữa:', 5, a + [B('a3', 'a2', 3, 15), B('b2', 'a1', 2, 11), B('b4', 'b3', 4, 20, 50, False), B('b5', 'b4', 5, 26), B('b3', 'b2', 3, 13, 10), B('b5', 'b4', 5, 26)])
    ke('Ranh giới bất biến, k = 3:', 3, a + [B('a3', 'a2', 3, 15), B('a4', 'a3', 4, 21), B('c1', None, 1, 3), B('c2', 'a1', 2, 10), B('c3', 'c2', 3, 14), B('c4', 'c3', 4, 19), B('c5', 'c4', 5, 24)])
    ke('Ba đỉnh a, b, c của phản ví dụ, thứ tự a, c, b:', 5, [B('a', None, 9, 10, 3), B('c', None, 9, 16, 1), B('b', None, 9, 13, 2)])
    rd = random.Random(9); ket = {5: Counter(), None: Counter()}; N = 3000
    for _ in range(N):
        cay = [B('0', None, 1, 0, 0)]
        for i in range(1, 7):
            c = rd.choice(cay[-3:]); cay.append(B(str(i), c.ten, c.so + 1, c.slot + rd.randint(1, 8), rd.random()))
        for cs in ket:
            cuoi = set()
            for _ in range(20):
                tt = cay[:]; rd.shuffle(tt); d = ChainDB(20, cs)
                for b in tt: d.them(b)
                cuoi.add(d.chuoi[-1].ten); assert d.chuoi[-1].so == max(b.so for b in cay)
            ket[cs][len(cuoi)] += 1
    ghi(f'\n{N} cây ngẫu nhiên bảy khối, mỗi cây nhận theo 20 thứ tự: chuỗi cuối luôn đạt số khối lớn nhất;')
    for cs, x in ket.items(): ghi(f"  {'cửa sổ 5' if cs else 'không giới hạn'}: số đỉnh cuối khác nhau", dict(sorted(x.items())))
    open(G + '/ket-qua/chon_chuoi.txt', 'w').write('\n'.join(out) + '\n')
