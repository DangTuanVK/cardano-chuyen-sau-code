#!/usr/bin/env python3
"""Chia cắt mạng ba pool thành {1,2} và {3} rồi nối lại; genesis của mạng cục bộ đặt k = 5.
Lần đầu nối lại khi nhánh dài nhất chưa tới k khối, lần sau khi cả hai nhánh dài hơn k khối.
Chạy: python3 chia_cat.py <thư mục chưa tồn tại>  -> ket-qua/chia_cat.txt"""
import json, os, sys, time
G = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [G, G + '/../thuvien']
os.environ.update(NUT='3', HESO='0.2')
from mang import Mang
from cay import Cay
from duong_truyen import DuongTruyen
out = []
def ghi(*a): s = ' '.join(map(str, a)); print(s, flush=True); out.append(s)
with Mang(sys.argv[1]) as m:
    k = json.load(open(m.d + '/shelley-genesis.json'))['securityParam']
    c = Cay(m.d, 3); dt = DuongTruyen(m); time.sleep(10)
    def nhanh(): c.doc(); a, _, b = c.dinh_cuoi(); return c.tach(a, b)
    ghi(f'k = {k}, f = 0.2; mỗi pool giữ 1/3 cổ phần')
    for ten, dk, cho in (('Lần 1: nối lại khi cả hai nhánh có khối riêng, nhánh dài nhất chưa tới k khối', lambda x, y: min(x, y) >= 1 and max(x, y) >= k - 2, 8),
                         ('Lần 2: nối lại khi cả hai nhánh dài hơn k khối', lambda x, y: min(x, y) > k + 1, 20)):
        ghi('\n' + ten); x, y, _ = nhanh(); ghi(f'  trước khi cắt, số khối riêng của nút 1: {x}, của nút 3: {y}'); dt.cat(2); t = time.time()
        while time.time() - t < 40:
            x, y, _ = nhanh()
            if dk(x, y): break
            time.sleep(.02)
        x, y, b = nhanh(); cu = c.dinh_cuoi(); dt.noi()
        ghi(f'  cắt {time.time()-t:.1f} giây; hai nhánh tách sau khối số {b}, dài {x} khối (nút 1, 2) và {y} khối (nút 3)')
        time.sleep(cho); x, y, b = nhanh(); moi = c.dinh_cuoi(); r = [c.tach(cu[i], moi[i])[0] for i in range(3)]
        if max(x, y) <= 2: ghi(f'  sau {cho} giây: cùng một chuỗi, khối chung cuối là {b}; số khối của nhánh cũ mà nút 1, 2, 3 đã bỏ: {r}')
        else: ghi(f'  sau {cho} giây: vẫn khác chuỗi, tách sau khối số {b}, dài {x} và {y} khối; số khối đã bỏ: {r}')
open(G + '/ket-qua/chia_cat.txt', 'w').write('\n'.join(out) + '\n')
