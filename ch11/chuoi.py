#!/usr/bin/env python3
"""Máy khách chain-sync và block-fetch bằng Python nối vào một cardano-node cục bộ: đồng bộ chuỗi header từ genesis, kiểm liên kết băm,
tải thân khối, tìm giao điểm, và đo tác dụng của việc gửi dồn yêu cầu (pipelining) khi đường truyền có trễ.
Chạy: python3 chuoi.py <thư mục chưa tồn tại>  -> ket-qua/chuoi.txt"""
from giao_thuc import *
sys.path += [G + '/../ch08', G + '/../ch10']
from duong_truyen import Lien
from nut import Nut
ghi = Ghi('chuoi')
def theo(k, tu, n, w):
    """Lấy n header kể từ điểm tu, luôn giữ tối đa w yêu cầu chưa được trả lời -> (danh sách, giây)."""
    k.gui(CHUOI, [4, [tu]]); k.nhan(CHUOI); k.gui(CHUOI, [0]); k.nhan(CHUOI)      # IntersectFound, sau đó RollBackward về tu
    t = time.monotonic(); ds, gui, cho = [], 0, 0
    while len(ds) < n:
        while cho < w and gui < n: k.gui(CHUOI, [0]); gui += 1; cho += 1
        ds.append(diem_cua(k.nhan(CHUOI)[1])); cho -= 1
    return ds, time.monotonic() - t
if __name__ == '__main__':
    with Nut(sys.argv[1], k=200, epoch=4000, cong=4110) as m:
        m.chay(); m.cho(lambda t: t.get('block', 0) >= 125)
        k = Noi.toi(m.cong); r = k.bat_tay(); ghi('[1] Bắt tay:', ten(BAT_TAY, r), 'phiên bản', r[1], 'dữ liệu', r[2])
        ghi('\n[2] Đồng bộ từ genesis, mỗi lần một yêu cầu'); k.gui(CHUOI, [4, [GOC]]); r, b = k.nhan(CHUOI, goc=True); ghi(f'  {ten(CHUOI, r):<16}{len(b):>5} byte, đỉnh của nút: khối {r[-1][1]}')
        ds, truoc, dem = [], None, 0
        while True:
            k.gui(CHUOI, [0]); r, b = k.nhan(CHUOI, goc=True); dem += 1
            if dem <= 3 or r[0] == 1: ghi(f'  RequestNext thứ {dem} -> {ten(CHUOI, r):<14}{len(b):>5} byte  {b[:6].hex()}...')
            if r[0] == 1: break
            if r[0] == 2:
                d, so, cha, h = diem_cua(r[1]); assert cha == truoc and so == len(ds); ds.append((d, so, len(h))); truoc = d[1]
        ghi(f'  {len(ds)} header, khối 0..{ds[-1][1]}, mọi header trỏ đúng băm của header trước; header dài {min(x[2] for x in ds)} tới {max(x[2] for x in ds)} byte')
        ghi('\n[3] Chờ khối mới (nút giữ lượt gửi)')
        for _ in range(3):
            t = time.monotonic(); r, b = k.nhan(CHUOI, goc=True); d, so, cha, h = diem_cua(r[1]); assert cha == truoc; truoc = d[1]; ds.append((d, so, len(h)))
            k.gui(CHUOI, [0]); q = k.nhan(CHUOI); ghi(f'  {ten(CHUOI, r)} khối {so} ở slot {d[0]}, chờ {1000*(time.monotonic()-t):6.0f} ms; yêu cầu kế tiếp -> {ten(CHUOI, q)}')
        ghi('\n[4] block-fetch: một yêu cầu cho cả đoạn'); so_c, so_n = ds[0][0], ds[99][0]
        k.gui(KHOI, [0, so_c, so_n]); r = k.nhan(KHOI); ds_t = [ten(KHOI, r)]; than = []
        while True:
            r, b = k.nhan(KHOI, goc=True)
            if r[0] == 5: break
            ky, kh = cbor.giai(r[1].gt)[0]; i, j = cbor.cat(r[1].gt, cbor.cat(r[1].gt)[1][0])[0]; than.append(H(r[1].gt[i:j])); 
        ghi(f'  RequestRange(khối 0, khối 99) -> {ds_t[0]}, {len(than)} lần Block, {ten(KHOI, r)}; băm header trong khối khớp chain-sync:', than == [x[0][1] for x in ds[:100]])
        la = [so_n[0], bytes(32)]; k.gui(KHOI, [0, la, la]); ghi('  RequestRange với băm không có thật ->', ten(KHOI, k.nhan(KHOI)))
        ghi('\n[5] Tìm giao điểm (kết nối mới)'); k2 = Noi.toi(m.cong); k2.bat_tay(); g = lambda i: ds[i][0]
        for t, p in (('danh sách rỗng', []), ('chỉ một điểm lạ', [la]), ('điểm lạ, khối 50, khối 10', [la, g(50), g(10)]), ('khối 10, khối 50', [g(10), g(50)])):
            k2.gui(CHUOI, [4, p]); r = k2.nhan(CHUOI); so = next((x[1] for x in ds if r[0] == 5 and x[0] == r[1]), None); ghi(f'  {t:<28} -> {ten(CHUOI, r)}' + (f' khối {so}' if so is not None else ''))
        k2.gui(CHUOI, [0]); r = k2.nhan(CHUOI); ghi(f'  RequestNext ngay sau đó        -> {ten(CHUOI, r)} khối {next(x[1] for x in ds if x[0] == r[1])}')
        ghi('\n[6] Gửi dồn: 100 header, trễ mỗi chiều d; w là số yêu cầu tối đa đang chờ trả lời'); ghi('  d (ms)    w   thời gian (ms)   100/w vòng x 2d (ms)')
        for d in (0.01, 0.025):
            l = Lien(m.cong, d); c = Noi.toi(l.cong); c.bat_tay()
            for w in (1, 5, 20, 100): x, t = theo(c, g(0), 100, w); assert [y[0] for y in x] == [y[0] for y in ds[1:101]]; ghi(f'  {d*1000:<6.0f} {w:>4}   {t*1000:>10.0f}   {100/w*2*d*1000:>14.0f}')
            c.dong()
    ghi.luu()
