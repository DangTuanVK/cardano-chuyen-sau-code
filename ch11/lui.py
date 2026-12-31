#!/usr/bin/env python3
"""Chỉ thị lùi nhìn từ đường truyền: ba pool, f = 0,5, slot 0,1 giây, mỗi gói giữa hai nút bị giữ 0,1 giây nên nhánh rẽ xuất hiện thường xuyên.
Hai máy khách theo chuỗi của nút 1: máy siêng luôn giữ sẵn một RequestNext, máy chậm chỉ hỏi dồn sau mỗi 6 giây.
Chạy: python3 lui.py <thư mục chưa tồn tại>  -> ket-qua/lui.txt"""
import threading
from collections import Counter
from giao_thuc import *
sys.path += [G + '/../ch08']
os.environ.update(NUT='3', HESO='0.5', K='100')
from mang import Mang
from cay import Cay
from duong_truyen import DuongTruyen
ghi = Ghi('lui'); GIAY = 40
class Khach:
    """Bên hỏi ChainSync: áp dụng từng chỉ thị vào bản sao chuỗi, kiểm liên kết băm và ghi lại mọi lần lùi."""
    def __init__(s, cong):
        s.k = Noi.toi(cong); s.k.bat_tay(); s.p, s.lui, s.tien, s.cho = [], [], 0, False      # p: danh sách (điểm, số khối)
        s.k.gui(CHUOI, [4, [GOC]]); s.k.nhan(CHUOI)
    def mot(s):
        """Gửi (nếu chưa có yêu cầu đang chờ) và áp dụng một câu trả lời -> số hiệu bản tin."""
        if not s.cho: s.k.gui(CHUOI, [0])
        s.cho = False; r = s.k.nhan(CHUOI); dinh = r[-1]
        if r[0] == 1: s.cho = True
        elif r[0] == 2:
            d, so, cha, _ = diem_cua(r[1]); assert not s.p or cha == s.p[-1][0][1]; s.p.append((d, so)); s.tien += 1
        else:
            i = next((i for i in range(len(s.p), 0, -1) if s.p[i - 1][0] == r[1]), 0); assert i or r[1] == GOC
            s.lui.append((s.p[-1][1] if s.p else None, len(s.p) - i, [x[0][1].hex() for x in s.p[i:]])); del s.p[i:]
        s.dinh = dinh; return r[0]
if __name__ == '__main__':
    dt = DuongTruyen.truoc(sys.argv[1])
    with Mang(sys.argv[1], epoch=2000) as m:
        time.sleep(5); [setattr(l, 'tre', .1) for l in dt.lien.values()]; c = cong_nut(m)
        a, b = Khach(c), Khach(c); dung = threading.Event(); loat = []
        while a.mot() != 1: pass
        def sieng():
            a.k.o.settimeout(1)
            while not dung.is_set():
                try: a.mot()
                except socket.timeout: a.cho = True                                             # vẫn còn yêu cầu đang chờ
        t = threading.Thread(target=sieng); t.start(); h = time.time() + GIAY
        while b.mot() != 1: pass
        while time.time() < h:
            time.sleep(6); n = [0, 0]; truoc = b.p[-1][1]; tin = 0
            while (x := b.mot()) != 1 or not tin: tin += 1; n[x == 3] += x in (2, 3)
            loat.append((truoc, n[1], sum(y[1] for y in b.lui[len(b.lui) - n[1]:]), n[0], b.p[-1][1], [y[0] for y in b.p] == [y[0] for y in a.p][:len(b.p)]))
        dung.set(); t.join(); nk = Cay(m.d, 3).doc(); doi = [x for x in nk.dinh[0] if x[1] == 'SwitchedToAFork']
    # khối đầu sau genesis: lần lùi đầu tiên của mỗi kết nối là lùi về điểm xuất phát
    L = [x for x in a.lui if x[0] is not None]
    ghi(f'Máy siêng: {a.tien} chỉ thị tiến, {len(L)} chỉ thị lùi (không tính lần lùi về genesis lúc mở kết nối); chuỗi cuối có {len(a.p)} khối')
    ghi('  số khối bị bỏ mỗi lần lùi -> số lần:', dict(sorted(Counter(x[1] for x in L).items())))
    ghi('  tiến - tổng số khối bị bỏ =', a.tien - sum(x[1] for x in L), '= độ dài chuỗi cuối:', a.tien - sum(x[1] for x in L) == len(a.p))
    hop = {h for x in L for h in x[2]}; ghi(f'  {len(hop)} khối khác nhau bị bỏ, đều do nút trong mạng tạo:', all(h in nk.khoi for h in hop))
    ghi(f'  sự kiện SwitchedToAFork của nút 1 từ lúc mở mạng: {len(doi)}')
    ghi('Máy chậm, mỗi 6 giây một loạt:'); ghi('  đỉnh trước  số chỉ thị lùi  số khối bỏ  số chỉ thị tiến  đỉnh sau  là tiền tố chuỗi của máy siêng')
    for x in loat: ghi(f'  {x[0]:>10}  {x[1]:>14}  {x[2]:>10}  {x[3]:>15}  {x[4]:>8}  {x[5]}')
    ghi.luu()
