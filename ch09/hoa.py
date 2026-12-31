#!/usr/bin/env python3
"""Hai nhánh bằng nhau trên mạng thật: tách nút 3 khỏi hai nút kia, nối lại đúng lúc hai đỉnh cùng số khối,
xem nút nào đổi nhánh. Luật Conway: chỉ so VRF khi hai slot cách nhau không quá 5.
Chạy: python3 hoa.py <thư mục chưa tồn tại> [số mạng chạy song song]  -> ket-qua/hoa.txt"""
import json, os, sys, time
from collections import Counter
G = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [G, G + '/../thuvien', G + '/../ch08']
os.environ.update(NUT='3', HESO='0.1', K='10')
from mang import Mang
from duong_truyen import DuongTruyen
from so_chuoi import Dinh, nen_doi
out = []
def ghi(*a): s = ' '.join(map(str, a)); print(s, flush=True); out.append(s)

class Nut:
    """Đỉnh hiện tại của từng nút và số khối đã tạo, đọc từ nhật ký."""
    def __init__(s, d): s.t = [f'{d}/logs/node{i}/stdout.log' for i in (1, 2, 3)]; s.v = [0] * 3; s.dinh = [None] * 3; s.tao = 0
    def doc(s):
        for i in range(3):
            with open(s.t[i], 'rb') as f: f.seek(s.v[i]); b = f.read()
            b = b[:b.rfind(b'\n') + 1]; s.v[i] += len(b)
            for l in b.splitlines():
                if b'"Forge.Loop.ForgedBlock"' in l: s.tao += 1
                if b'.AddedToCurrentChain"' in l or b'.SwitchedToAFork"' in l:
                    y = json.loads(l)['data']['newSuffixSelectView']; s.dinh[i] = Dinh(y['blockNo'], y['slotNo'], y['issuerHash'], y['issueNo'], int(y['tieBreakVRF'], 16))
        return s.dinh

def chay(D, giay=60):
    """Một mạng: trả về (các lần đo (đỉnh A của nút 1 và 2, đỉnh C của nút 3, đỉnh ba nút sau khi nối), số lần bỏ qua)."""
    bang = []; bo = Counter()
    with Mang(D, epoch=1000) as m:
        dt = DuongTruyen(m); n = Nut(m.d); time.sleep(4); het = time.time() + giay
        while time.time() < het:
            d = n.doc()
            if len(set(d)) != 1: time.sleep(.05); continue
            dt.cat(2); t0 = time.time()                           # nút 3 (chỉ số 2) bị tách
            while time.time() < t0 + 8:
                a, b, c = n.doc()
                if a == b and a.so == c.so and a != c: break
                time.sleep(.02)
            else: dt.noi(); bo['không gặp cặp bằng nhau trong 8 giây'] += 1; time.sleep(1.5); continue
            tao = n.tao; dt.noi(); time.sleep(.45); s = n.doc()[:]
            if n.tao != tao: bo['có khối mới trước khi đo xong'] += 1
            else: bang.append((a, c, s))
            time.sleep(1)
    return bang, bo

if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    N = int(sys.argv[2]) if len(sys.argv) > 2 else 6; bang = []; bo = Counter()
    with ProcessPoolExecutor(N) as ex:
        for b, o in ex.map(chay, [f'{sys.argv[1]}-{i}' for i in range(N)]): bang += b; bo += o
    ghi(f'{N} mạng ba nút, f = 0,1; {len(bang)} lần nối lại khi hai đỉnh khác nhau có cùng số khối và không có khối mới trong 0,45 giây sau đó')
    ghi('bỏ qua:', ', '.join(f'{k}: {v}' for k, v in bo.items()))
    ghi('số khối  slot A  slot C  cách  VRF nhỏ hơn  sau khi nối: nút 1, 2, 3 giữ  theo luật'); dung = 0; dem = Counter()
    for a, c, s in sorted(bang, key=lambda x: abs(x[0].slot - x[1].slot)):
        k = tuple('A' if x == a else 'C' if x == c else '?' for x in s); l = ('C' if nen_doi(a, c)[0] else 'A',) * 2 + ('A' if nen_doi(c, a)[0] else 'C',)
        dung += k == l; dem[('trong cửa sổ' if abs(a.slot - c.slot) <= 5 else 'ngoài cửa sổ', 'hội tụ' if len(set(k)) == 1 else 'còn tách')] += 1
        ghi(f"{a.so:>7}  {a.slot:>6}  {c.slot:>6}  {abs(a.slot-c.slot):>4}  {'A' if a.vrf < c.vrf else 'C':>11}  {' '.join(k):>31}  {' '.join(l):>9}")
    ghi(f'khớp luật: {dung}/{len(bang)};', ', '.join(f'{k[0]} {k[1]}: {v}' for k, v in sorted(dem.items())))
    open(G + '/ket-qua/hoa.txt', 'w').write('\n'.join(out) + '\n')
