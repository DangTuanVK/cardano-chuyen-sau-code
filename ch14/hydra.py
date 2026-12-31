#!/usr/bin/env python3
"""Hydra Head thu nhỏ: ba bên ký ảnh chụp bằng Ed25519, đóng kênh bằng ảnh cũ, phản đối, phân phát. Theo các điều kiện ở Mục 5.6, 5.7 của đặc tả.
Chạy: python3 hydra.py  -> ket-qua/hydra.txt   (vài giây, không cần nút)"""
import os, sys
G = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, G + '/../thuvien')
import cbor, ed25519 as ed
from gd import H
ra = open(G + '/ket-qua/hydra.txt', 'w')
def ghi(*a): print(*a); print(*a, file=ra)
class Hong(Exception): pass
def dam_bao(dk, loi):
    if not dk: raise Hong(loi)
TEN = ['An', 'Bình', 'Cường']; SK = [H(t.encode()) for t in TEN]; VK = [ed.khoa_cong_khai(k) for k in SK]; CID, T = b'kenh-14', 100

def thong_diep(v, s, U): return cbor.ma([CID, v, s, H(cbor.ma(sorted(U.items())))])
class Anh:
    """Ảnh chụp đã xác nhận: số s, phiên bản v, tập UTXO U và đủ n chữ ký."""
    def __init__(a, v, s, U, ky=None): a.v, a.s, a.U = v, s, dict(U); a.ky = ky or [ed.ky(k, thong_diep(v, s, U)) for k in SK]
    def hop_le(a, v): return len(a.ky) == len(VK) and all(ed.kiem(p, thong_diep(v, a.s, a.U), k) for p, k in zip(VK, a.ky))
class Kenh:
    """Phần trên chuỗi: open -> closed -> final."""
    def __init__(k, von): k.tt, k.v, k.von = 'open', 0, von
    def dong(k, anh, ai, tu, den):
        dam_bao(k.tt == 'open', 'kênh không mở'); dam_bao(den - tu <= T, 'khoảng hiệu lực dài hơn T'); dam_bao(anh.hop_le(k.v), 'chữ ký ảnh chụp sai')
        k.tt, k.s, k.U, k.C, k.han = 'closed', anh.s, anh.U, set(), den + T
    def phan_doi(k, anh, ai, den):
        dam_bao(k.tt == 'closed', 'kênh chưa đóng'); dam_bao(den <= k.han, 'quá hạn phản đối'); dam_bao(anh.s > k.s, f'ảnh {anh.s} không mới hơn ảnh {k.s}'); dam_bao(ai not in k.C, f'{TEN[ai]} đã phản đối một lần'); dam_bao(anh.hop_le(k.v), 'chữ ký ảnh chụp sai')
        k.s, k.U = anh.s, anh.U; k.C.add(ai); k.han += 0 if len(k.C) == len(VK) else T
    def phan_phat(k, tu):
        dam_bao(k.tt == 'closed', 'kênh chưa đóng'); dam_bao(tu > k.han, 'chưa hết thời gian phản đối'); dam_bao(sum(k.U.values()) == k.von, 'giá trị không bảo toàn'); k.tt = 'final'; return k.U
if __name__ == '__main__':
    tt = [{'An': 60, 'Bình': 30, 'Cường': 10}, {'An': 40, 'Bình': 50, 'Cường': 10}, {'An': 20, 'Bình': 50, 'Cường': 30}, {'An': 5, 'Bình': 65, 'Cường': 30}]
    anh = [Anh(0, s, U) for s, U in enumerate(tt)]; k = Kenh(100); ghi(f'Ảnh chụp 0..3: ' + '; '.join(str(U).replace("'", '') for U in tt)); ghi(f'Mỗi ảnh có {len(VK)} chữ ký Ed25519, {sum(map(len, anh[1].ky))} byte')
    def thu(nhan, f):
        try: r = f(); ghi(f'  {nhan}: ' + (f'nhận; trạng thái {k.tt}, ảnh {k.s}, hạn {k.han}' if r is None else f'nhận; phân phát {r}'.replace("'", '')))
        except Hong as e: ghi(f'  {nhan}: từ chối, {e}')
    gia = Anh(0, 9, {'An': 100}, [anh[1].ky[0]] * 3)
    thu('An đóng bằng ảnh 9 tự tạo', lambda: k.dong(gia, 0, 0, 50)); thu('An đóng bằng ảnh 1 (cũ, có lợi cho An)', lambda: k.dong(anh[1], 0, 0, 50)); thu('phân phát ở thời điểm 120', lambda: k.phan_phat(120))
    thu('Bình phản đối bằng ảnh 1', lambda: k.phan_doi(anh[1], 1, 120)); thu('Bình phản đối bằng ảnh 2', lambda: k.phan_doi(anh[2], 1, 120)); thu('Bình phản đối lần nữa bằng ảnh 3', lambda: k.phan_doi(anh[3], 1, 130))
    thu('Cường phản đối bằng ảnh 3', lambda: k.phan_doi(anh[3], 2, 240)); thu('An phản đối ở thời điểm 400', lambda: k.phan_doi(anh[3], 0, 400)); thu('phân phát ở thời điểm 351', lambda: k.phan_phat(351)); ra.close()
