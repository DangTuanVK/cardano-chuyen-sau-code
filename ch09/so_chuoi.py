#!/usr/bin/env python3
"""Luật so hai đỉnh cùng số khối (comparePraos) viết lại bằng Python: phản ví dụ bắc cầu, bảng quyết định,
xác suất, và đối chiếu với mọi lần đổi nhánh trong nhật ký của mạng ba pool ở chương 8 hoặc mạng đã chỉ định.
Chạy: python3 so_chuoi.py [thư mục mạng đã chạy xong ...]  -> ket-qua/so_chuoi.txt"""
import itertools, json, os, random, sys
from collections import Counter, namedtuple
G = os.path.dirname(os.path.abspath(__file__)); out = []
def ghi(*a): s = ' '.join(map(str, a)); print(s); out.append(s)
Dinh = namedtuple('Dinh', 'so slot ai dem vrf')

def nen_doi(ta, ho, cua_so=5):
    """(đổi hay giữ, lý do) khi đang giữ ta và nhận ho; cua_so=None là luật cũ không giới hạn."""
    if ta.so != ho.so: return ho.so > ta.so, 'số khối'
    if ta.slot == ho.slot and ta.ai == ho.ai and ta.dem != ho.dem: return ho.dem > ta.dem, 'bộ đếm'
    if cua_so is None or abs(ta.slot - ho.slot) <= cua_so: return ho.vrf < ta.vrf, 'VRF'
    return False, 'ngoài cửa sổ'

if __name__ == '__main__':
    a, b, c = Dinh(9, 0, 'A', 0, 3), Dinh(9, 3, 'B', 0, 2), Dinh(9, 6, 'C', 0, 1); T = {'a': a, 'b': b, 'c': c}
    ghi('Ba đỉnh cùng số khối: a (slot 0, VRF 3), b (slot 3, VRF 2), c (slot 6, VRF 1); cửa sổ 5')
    for x, y in itertools.permutations(T, 2): ghi(f'  đang giữ {x}, nhận {y}:', *nen_doi(T[x], T[y]))
    ghi('Đỉnh cuối cùng theo thứ tự nhận:')
    for tt in itertools.permutations(T):
        g = tt[0]; h = tt[0]
        for x in tt[1:]:
            if nen_doi(T[g], T[x])[0]: g = x
            if nen_doi(T[h], T[x], None)[0]: h = x
        ghi('  ', ' '.join(tt), '-> cửa sổ 5:', g, '| không giới hạn:', h)
    ghi('\nBảng quyết định khi đang giữ (số khối 9, slot 100, pool X, bộ đếm 4, VRF 50):'); ta = Dinh(9, 100, 'X', 4, 50)
    for t, h in (('dài hơn', Dinh(10, 130, 'Y', 0, 99)), ('ngắn hơn', Dinh(8, 90, 'Y', 9, 1)), ('cùng slot, cùng pool, bộ đếm 5', Dinh(9, 100, 'X', 5, 50)),
                 ('cùng slot, cùng pool, bộ đếm 3', Dinh(9, 100, 'X', 3, 50)), ('cùng slot, cùng pool, cùng bộ đếm', Dinh(9, 100, 'X', 4, 50)),
                 ('cùng slot, pool khác, VRF 20', Dinh(9, 100, 'Y', 0, 20)), ('slot 105, VRF 20', Dinh(9, 105, 'Y', 0, 20)), ('slot 106, VRF 20', Dinh(9, 106, 'Y', 0, 20)),
                 ('slot 94, VRF 20', Dinh(9, 94, 'Y', 0, 20)), ('slot 103, VRF 70', Dinh(9, 103, 'Y', 0, 70))):
        n, o = nen_doi(ta, h), nen_doi(ta, h, None); ghi(f"  {t:<36}{'đổi' if n[0] else 'giữ'} ({n[1]}); luật cũ: {'đổi' if o[0] else 'giữ'}")
    ghi('\nTỷ lệ hai khối kế tiếp cách nhau không quá d slot khi mỗi slot có khối với xác suất f = 0,05: 1 - 0,95^d')
    ghi('  ', ', '.join(f'd = {d}: {1-.95**d:.4f}' for d in (1, 3, 5, 10, 20)))
    for D in sys.argv[1:]:
        d = os.path.basename(os.path.normpath(D)); kq = Counter(); ly = Counter(); lech = Counter()
        for i in range(1, 10):
            t = f'{D}/logs/node{i}/stdout.log'
            if not os.path.exists(t): break
            for l in open(t):
                if '.SwitchedToAFork"' not in l: continue
                x = json.loads(l)['data']; v = [Dinh(y['blockNo'], y['slotNo'], y['issuerHash'], y['issueNo'], int(y['tieBreakVRF'], 16)) for y in (x['oldSuffixSelectView'], x['newSuffixSelectView'])]
                r = nen_doi(*v); kq[r[0]] += 1; ly[(r[1], str((x.get('reason') or {}).get('reason')))] += 1; lech[abs(v[0].slot - v[1].slot)] += 1
        ghi(f'\nmạng {d}: {sum(kq.values())} lần nút đổi nhánh; luật Python cũng chọn đổi: {kq[True]}, chọn giữ: {kq[False]}')
        ghi('  (lý do tính lại, lý do nút ghi):', dict(ly)); ghi('  khoảng cách slot giữa hai đỉnh:', dict(sorted(lech.items())))
    open(G + '/ket-qua/so_chuoi.txt', 'w').write('\n'.join(out) + '\n')
