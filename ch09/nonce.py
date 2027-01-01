#!/usr/bin/env python3
"""Tính lại toàn bộ nonce của giao thức từ các header trên chuỗi và đối chiếu với `query protocol-state` của nút.
Chạy: python3 nonce.py <thư mục chưa tồn tại> [số epoch]  -> ket-qua/nonce.txt
Mạng hai pool, f = 0,2, k = 3, epoch 300 slot, một chu kỳ KES 100 slot."""
import json, os, sys, time
G = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [G, G + '/../thuvien']
from mang import Mang, Loi
from dau import H, doc_kho, chuoi
E, K, F = 300, 3, .2; W4, W3 = round(4 * K / F), round(3 * K / F); out = []
def ghi(*a): s = ' '.join(map(str, a)); print(s, flush=True); out.append(s)
def noi(a, b): return a if b is None else b if a is None else H(a + b)         # phép ⭒; None là NeutralNonce
def h8(x): return 'Neutral ' if x is None else x[:4].hex()

class TrangThai:
    """Trạng thái Praos phần nonce. khoi_cuoi=True: epoch nonce dùng khối cuối của epoch như bản đặc tả."""
    def __init__(s, goc, w=W4, khoi_cuoi=False):
        s.slot, s.tien, s.ung, s.epoch, s.epoch_truoc, s.lab, s.cuoi = -1, goc, goc, goc, goc, None, None
        s.w, s.kc, s.dem, s.moc = w, khoi_cuoi, {}, []
    def tick(s, slot):
        if slot // E > max(s.slot, 0) // E:
            s.moc.append((slot // E, s.ung, s.cuoi)); s.epoch_truoc = s.epoch; s.epoch, s.cuoi = noi(s.ung, s.cuoi), s.lab
    def nhan(s, x):
        s.tick(x.slot); s.slot = x.slot; s.lab = x.ma if s.kc else x.truoc
        s.tien = noi(s.tien, H(H(b'N' + x.beta)))
        if x.slot + s.w < (x.slot // E + 1) * E: s.ung = s.tien
        s.dem[H28(x.vk)] = x.dem
def H28(b):
    import hashlib
    return hashlib.blake2b(b, digest_size=28).digest()

def lay(m):
    """Một mẫu (đỉnh, trạng thái) nhất quán: đỉnh trước và sau khi hỏi phải trùng nhau."""
    while True:
        a = m.cli('query', 'tip', js=True); p = m.cli('conway', 'query', 'protocol-state', js=True)
        if m.cli('query', 'tip', js=True)['hash'] == a['hash']: return a, p

def chay(d, n):
    """Mở mạng, lấy mẫu tới epoch n -> (mẫu, chuỗi, nonce gốc); None nếu chuỗi ngừng.
    Quá 3k/f slot không có khối thì nút không dự báo được phân bố cổ phần (NoLedgerView) và mạng không tự chạy tiếp được."""
    mau, moi = [], time.time()
    try:
        with Mang(d, epoch=E) as m:
            while True:
                a, p = lay(m)
                if not mau or a['hash'] != mau[-1][0]['hash']: moi = time.time()
                mau.append((a, p))
                if a['epoch'] >= n and a['slotInEpoch'] > 100: break
                if time.time() - moi > W3 * .1 + 3: return None
                time.sleep(1.5)
            return mau, chuoi(doc_kho(m.d), bytes.fromhex(a['hash'])), H(open(m.d + '/shelley-genesis.json', 'rb').read())
    except Loi: return None

if __name__ == '__main__':
    os.environ.update(NUT='2', HESO='0.2', K='3', KES='100')
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    for lan in range(6):                                                       # chuỗi ngừng thì mở mạng khác, thư mục thêm đuôi -1, -2...
        kq = chay(sys.argv[1] + (f'-{lan}' if lan else ''), n)
        if kq: break
        print('chuỗi ngừng, mở mạng khác', flush=True)
    else: sys.exit('sáu mạng đều ngừng')
    mau, c, goc = kq
    json.dump([(a, p) for a, p in mau], open(G + '/du-lieu/mau.json', 'w'))
    ghi(f'mạng: k = {K}, f = {F}, epoch {E} slot; 3k/f = {W3}, 4k/f = {W4}; chuỗi {len(c)} khối, tới slot {c[-1].slot}')
    ghi('nonce gốc = Blake2b-256 của tệp genesis Shelley:', h8(goc))
    ghi('\nMẫu protocol-state lấy khi nút chạy:', len(mau))
    TR = ('evolvingNonce', 'candidateNonce', 'epochNonce', 'labNonce', 'lastEpochBlockNonce'); vt = {x.ma.hex(): i for i, x in enumerate(c)}
    bien = {'mã nguồn: cửa sổ 4k/f, khối áp chót': (W4, False), 'cửa sổ 3k/f': (W3, False), 'khối cuối của epoch': (W4, True)}
    for ten, (w, kc) in bien.items():
        dung = dict.fromkeys(TR, 0); tong = 0
        for a, p in mau:
            if a['hash'] not in vt: continue
            s = TrangThai(goc, w, kc); tong += 1
            for x in c[:vt[a['hash']] + 1]: s.nhan(x)
            for t, v in zip(TR, (s.tien, s.ung, s.epoch, s.lab, s.cuoi)): dung[t] += (p[t] if isinstance(p[t], str) else None) == (v and v.hex())
        ghi(f'  {ten}: {tong} mẫu; khớp', ', '.join(f'{t} {d}' for t, d in dung.items()))
    s = TrangThai(goc); theo = {}
    for i, x in enumerate(c): s.nhan(x); theo[i] = (s.tien, s.ung, s.epoch, s.lab, s.cuoi)
    ghi('\nDiễn biến ở hai đầu cửa sổ và ở ranh giới epoch 1 -> 2:')
    ghi('khối  slot  trong epoch  tiến hóa  ứng viên  epoch     lab       cuối epoch trước')
    for i, x in enumerate(c):
        e, r = divmod(x.slot, E)
        gan = [j for j, y in enumerate(c) if y.slot // E == e]
        if e == 1 and (E - W4 - 25 <= r <= E - W4 + 15 or i in gan[-3:]) or e == 2 and i in gan[:3]:
            ghi(f'{x.so:>4}  {x.slot:>4}  {r:>11}  ' + '  '.join(h8(v) for v in theo[i]) + ('  đóng băng' if r + W4 >= E else ''))
    ghi('\nNonce của từng epoch = ứng viên ⭒ băm ghi ở ranh giới epoch trước đó:')
    for e, ung, cu in s.moc:
        tr = [x for x in c if x.slot // E == e - 2]; ap = [x for x in tr if cu and x.truoc == cu]
        ghi(f'  epoch {e}: {h8(ung)} ⭒ {h8(cu)} = {h8(noi(ung, cu))}' + (f'; băm đó là mã của khối {ap[0].so - 1}, khối cuối của epoch {e-2} là khối {tr[-1].so}' if ap else ''))
    dem = mau[-1][1]['oCertCounters']; ghi('\nBộ đếm chứng chỉ vận hành: nút trả', sorted(dem.values()), '| tính lại', sorted(s.dem.values()), '| khóa trùng:', set(dem) == {k.hex() for k in s.dem})
    open(G + '/ket-qua/nonce.txt', 'w').write('\n'.join(out) + '\n')
