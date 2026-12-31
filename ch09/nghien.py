#!/usr/bin/env python3
"""Thử nhiều nonce trên một mạng thật: pool 1 giữ 2/3 cổ phần. Với dãy khối cuối cùng trước lúc ứng viên đóng băng đều của pool 1,
chương trình thử mọi cách giữ lại khối, tính nonce và lịch của pool 1 trong epoch sau cho từng cách.
Chạy: python3 nghien.py <thư mục chưa tồn tại, hoặc của lần chạy trước> [r tối đa]  -> ket-qua/nghien.txt
Mạng hai pool, f = 0,4, k = 6, epoch 200 slot, 4k/f = 60, như boc_tham.py."""
import os, sys, time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from statistics import mean
G = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [G, G + '/../thuvien']
os.environ.update(NUT='2', HESO='0.4', K='6', KES='20', TIENHOA='60')
from mang import Mang
from dau import H, hat, doc_kho, chuoi
import ed25519 as ed, nonce
from nonce import TrangThai, noi, h8
E, F, W = 200, .4, 60; nonce.E = E; out = []
def ghi(*a): s = ' '.join(map(str, a)); print(s, flush=True); out.append(s)
def lich(x):
    """Tập slot trúng của khóa trong epoch e với nonce eta."""
    khoa, eta, e, ng = x
    return [s for s in range(e * E, e * E + E) if int.from_bytes(H(b'L' + ed.vrf_dau_ra(ed.vrf_chung_minh(khoa, H(s.to_bytes(8, 'big') + eta)))), 'big') < ng * 2 ** 256]

if __name__ == '__main__':
    m = Mang(sys.argv[1], epoch=E); R = int(sys.argv[2]) if len(sys.argv) > 2 else 6
    if not os.path.exists(m.d):
        with m:
            while m.cli('query', 'tip', js=True)['epoch'] < 5: time.sleep(1)
    kho = doc_kho(m.d); c = chuoi(kho, max(kho.values(), key=lambda x: x.so).ma); khoa = hat(m.d + '/pools-keys/pool1/vrf.skey'); Y = ed.khoa_cong_khai(khoa)
    ng = 1 - (1 - F) ** (2 / 3); goc = H(open(m.d + '/shelley-genesis.json', 'rb').read()); tt = {}; s = TrangThai(goc, W)
    for x in c: s.nhan(x); tt[x.ma] = (s.tien, s.ung, s.epoch, s.lab, s.cuoi)
    ghi(f'mạng: f = {F}, epoch {E} slot, 4k/f = {W}; chuỗi {len(c)} khối; pool 1 giữ 2/3 cổ phần, ngưỡng {ng:.6f}, kỳ vọng {E*ng:.2f} slot trúng mỗi epoch')
    chon = None
    for e in range(1, c[-1].slot // E + 1):
        tr = [x for x in c if x.slot // E == e - 1 and x.slot % E + W < E]; r = 0
        while r < len(tr) and tr[-1 - r].vrfvk == Y: r += 1
        ghi(f'  trước lúc đóng băng của epoch {e-1}: {r} khối cuối thuộc pool 1 (slot {", ".join(str(x.slot) for x in tr[len(tr)-r:])})')
        if chon is None or r > chon[1]: chon = e, r, tr
    e, r, tr = chon; r = min(r, R); day = tr[-r:]; eta = tt[tr[-r - 1].ma][0]; v = [H(H(b'N' + x.beta)) for x in day]
    dau = next(x for x in c if x.slot // E == e); cu, that = tt[dau.ma][4], tt[dau.ma][2]; tr2 = [x for x in c if x.slot // E == e - 1][-1]; cu = tt[tr2.ma][4]
    ds = []
    for t in range(2 ** r):
        n = eta
        for i in range(r):
            if t >> i & 1: n = noi(n, v[i])
        ds.append(noi(n, cu))
    ghi(f'\nchọn epoch {e}, r = {r}: khối ở slot {", ".join(str(x.slot) for x in day)}; {len(set(ds))} nonce khác nhau; phát đủ khối cho đúng nonce thật: {ds[-1] == that} ({h8(that)})')
    t0 = time.time()
    with ProcessPoolExecutor(min(32, len(ds))) as ex: L = list(ex.map(lich, [(khoa, n, e, ng) for n in ds]))
    ghi(f'tính {len(ds)} lịch, {len(ds)*E} phép VRF, trong {time.time()-t0:.1f} giây trên {min(32, len(ds))} tiến trình')
    N = [len(x) for x in L]; bo = [r - bin(t).count('1') for t in range(2 ** r)]; tot = max(range(len(N)), key=lambda t: (N[t], -bo[t])); loi = max(range(len(N)), key=lambda t: (N[t] - bo[t], -bo[t]))
    ghi(f'số slot trúng của pool 1: thật {N[-1]}, trung bình {mean(N):.2f}, nhỏ nhất {min(N)}, lớn nhất {max(N)}')
    ghi('phân bố (số slot trúng: số nonce):', ', '.join(f'{k}: {n}' for k, n in sorted(Counter(N).items())))
    for ten, t in (('nhiều slot trúng nhất', tot), ('lợi ròng lớn nhất', loi)):
        ghi(f'  {ten}: phát {"".join(str(t >> i & 1) for i in range(r))}, giữ lại {bo[t]} khối, {N[t]} slot trúng, lợi ròng so với phát đủ {N[t] - bo[t] - N[-1]:+d}, nonce {h8(ds[t])}')
    from bai_toan_nonce import lon_nhat
    ghi(f'kỳ vọng của giá trị lớn nhất trong {2**r} biến nhị thức B({E}; {ng:.4f}): {lon_nhat(E, ng, 2**r):.2f}')
    ghi('\nbảng: phát (1) hay giữ lại (0) theo thứ tự slot; số slot trúng; lợi ròng')
    for t in sorted(range(len(N)), key=lambda t: -(N[t] - bo[t]))[:8]: ghi(f'  {"".join(str(t >> i & 1) for i in range(r))}  {h8(ds[t])}  {N[t]:>3}  {N[t] - bo[t] - N[-1]:+d}')
    open(G + '/ket-qua/nghien.txt', 'w').write('\n'.join(out) + '\n')
