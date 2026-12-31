#!/usr/bin/env python3
"""Leios tuyến tính bằng số: xác suất một EB được chứng nhận, thông lượng trần, ủy ban chọn từ phân bố cổ phần mạng chính, kích thước chứng chỉ.
Chạy: python3 leios.py  -> ket-qua/leios.txt   (vài giây; đọc ch08/du-lieu/mang_chinh.json)"""
import json, math, os, random
G = os.path.dirname(os.path.abspath(__file__)); ra = open(G + '/ket-qua/leios.txt', 'w') if __name__ == '__main__' else None
def ghi(*a): print(*a); print(*a, file=ra)
F, KHOI = 0.05, 90112                                             # hệ số slot hoạt động và kích thước thân khối của mạng chính
gs = dict(hdr=1000, vote=4000, diff=7000, tau=0.75, size=900, refs=524288, txs=12582912)      # dijkstra-genesis của cardano-testnet 11.2.4

def cach(hdr, vote, diff, slot=1000): return -(-(3 * hdr + vote + diff) // slot)              # số slot tối thiểu giữa RB công bố và RB chở chứng chỉ
def mo_phong(n, hat, g):
    """n slot; RB nào cũng công bố một EB đầy. RB kế tiếp cách ít nhất g slot thì chở chứng chỉ và không có giao dịch."""
    rnd = random.Random(hat); truoc = None; rb = cc = 0
    for s in range(n):
        if rnd.random() < F: rb += 1; cc += truoc is not None and s - truoc >= g; truoc = s
    return rb, cc
def uy_ban(ung_vien, n):
    """selectLeiosCommittee: n pool nhiều cổ phần nhất, hòa thì theo mã pool tăng dần. ung_vien: [(cổ phần, mã)]."""
    return sorted(ung_vien, key=lambda x: (-x[0], x[1]))[:n]

if __name__ == '__main__':
    g = cach(gs['hdr'], gs['vote'], gs['diff']); p = (1 - F) ** (g - 1)
    ghi(f'Khoảng cách tối thiểu: ceil((3*1000 + 4000 + 7000) / 1000) = {g} slot; xác suất không có RB trong {g - 1} slot kế tiếp: 0,95^{g - 1} = {p:.4f}')
    kq = [mo_phong(1_000_000, h, g) for h in (1, 2, 3)]; ghi('Mô phỏng ba lần, mỗi lần 10^6 slot: tỷ lệ RB chở chứng chỉ ' + ', '.join(f'{c / r:.4f}' for r, c in kq))
    praos = F * KHOI; leios = F * (p * gs['txs'] + (1 - p) * KHOI); ghi(f'Trần thông lượng: Praos {praos / 1000:.2f} kB/s; Leios khi mọi EB đầy {leios / 1000:.1f} kB/s, gấp {leios / praos:.0f} lần')
    ghi(f'Tham chiếu trong một EB: ({gs["refs"]} - 5) / 37 = {(gs["refs"] - 5) // 37} mục (mã băm 34 byte và kích thước 3 byte); giao dịch trung bình tối thiểu để đầy phần giao dịch: {gs["txs"] / ((gs["refs"] - 5) // 37):.0f} byte')
    ghi('\n  L_diff (ms)   khoảng cách   xác suất   trần (kB/s)')
    for d in (3000, 7000, 13000, 23000): x = cach(1000, 4000, d); q = (1 - F) ** (x - 1); ghi(f'  {d:>11}   {x:>11}   {q:.4f}     {F * (q * gs["txs"] + (1 - q) * KHOI) / 1000:.1f}')

    d = json.load(open(G + '/../ch08/du-lieu/mang_chinh.json')); cp = [(x, i) for i, x in enumerate(d['pool']) if x > 0]; T = sum(x for x, _ in cp); ub = uy_ban(cp, gs['size'])
    ghi(f'\nMạng chính epoch {d["epoch"]}: {len(cp)} pool có cổ phần; ủy ban {len(ub)} ghế giữ {sum(x for x, _ in ub) / T:.4%} cổ phần')
    cong, moc = 0, {}
    for i, (x, _) in enumerate(ub, 1):
        cong += x
        for m in (0.5, 0.75, 0.9, 0.99):
            if cong >= m * T and m not in moc: moc[m] = i
    ghi('  số pool lớn nhất đủ giữ ' + ', '.join(f'{int(m * 100)}%: {i}' for m, i in moc.items()))
    tong = sum(x for x, _ in ub); ghi(f'  phiếu của {moc[0.75]} pool lớn nhất đủ ngưỡng 75%; ghế nhỏ nhất giữ {ub[-1][0] / 1e6:,.0f} ADA ({ub[-1][0] / T:.2e})')
    thieu = T * 0.25 - (T - tong); ghi(f'  phần cổ phần trong ủy ban được phép không bầu mà vẫn đủ ngưỡng: {thieu / T:.2%}')
    ghi(f'  chứng chỉ: trường bit {math.ceil(len(ub) / 8)} byte + chữ ký 48 byte + đầu mục CBOR 5 byte = {math.ceil(len(ub) / 8) + 53} byte; {len(ub)} phiếu rời, mỗi phiếu chỉ tính chữ ký 48 byte: {len(ub) * 48} byte')
    ghi('\nLuật hòa và cắt danh sách:', uy_ban([(5, 'c'), (9, 'b'), (5, 'a'), (1, 'd')], 3)); ra.close()
