#!/usr/bin/env python3
"""Vết (trace) của hợp đồng ký quỹ dịch ở mức silent và verbose: đơn vị thực thi của một giao dịch đúng, nhật ký của các giao dịch sai.
Chạy: python3 vet.py <thư mục chưa tồn tại>  -> ket-qua/vet.txt   (khoảng 40 giây; cần them.json do them.py tạo)"""
from nen import *
import re
ghi = Ghi('vet'); TH = {k: (3, bytes.fromhex(v)) for k, v in json.load(open(G7 + '/them.json')).items()}; V = 50 * ADA
with Mang(sys.argv[1], epoch=4000) as m:
    b = San(m); KS = [TH['vet-silent'], TH['vet-verbose']]; xa = b.gio(20000); vs = b.mo([{0: dc_kb(k), 1: V, 2: dt(don(CHO, xa))} for k in KS]); s = b.slot(); kh = (s - 5, s + 600)
    def thu(k, v, hd, ky, a, tien=V):
        t = b.tx([(v, hd)], [{0: VI[a], 1: tien, 2: dt(tc(v))}, [b.an, 59 * ADA + V - tien]], ADA, kh, ky, [k], vi=b.kho[0])
        try: return '%d mem %d cpu' % b.don_vi(t)[0]
        except Loi as e: r = re.search(r'Script execution logs:(.*?)Script base64', str(e), re.S); return 'hỏng, nhật ký: ' + (' | '.join(x.strip() for x in r[1].strip().split('\n') if x.strip()) or 'trống')
    for ten, k, v in zip(('silent', 'verbose'), KS, vs):
        ghi(ten, len(k[1]), 'byte')
        for chu, *x in (('Nhan đúng', NHAN, ['An'], 'Bình'), ('Nhan thiếu chữ ký của An', NHAN, ['Bình'], 'Bình'), ('Nhan trả thiếu 1 ADA', NHAN, ['An'], 'Bình', V - ADA), ('PhanXu khi còn ChoGiao', PHAN_XU(True), ['Chi'], 'Bình'), ('Huy trước hạn', HUY, [], 'An')):
            ghi(f'    {chu:<26}', thu(k, v, *x))
ghi.luu()
