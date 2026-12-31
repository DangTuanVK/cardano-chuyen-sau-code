#!/usr/bin/env python3
"""Ước lượng hiệu suất dùng để xếp hạng pool: tính lại dữ liệu likelihood và ước lượng hiệu suất, so với trạng thái CBOR của nút và câu hỏi GetRewardInfoPools.
Chạy: python3 xep_hang.py                        -> ket-qua/xep_hang_tinh.txt (phần tính tay, không cần nút)
      python3 xep_hang.py <thư mục chưa tồn tại> -> ket-qua/xep_hang.txt      (mạng ba nút, khoảng 95 giây)"""
import json, os, signal, struct, subprocess, sys
from math import exp, log
os.environ['NUT'] = '3'
from chung import *
from hoi_nut import hoi
f32 = lambda x: struct.unpack('f', struct.pack('f', x))[0]       # làm tròn về Float của Haskell
X = [(i + .5) / 100 for i in range(100)]; GIAM = f32(.9)
def kha_nang(n, t, slot):
    """likelihood: n log x + (slot - n) log(1 - t x) tại 100 điểm x."""
    return [f32(n * log(x) + (slot - n) * log(1 - t * x)) for x in X]
def cap_nhat(cu, moi):
    """applyDecay rồi cộng (Semigroup Likelihood), chuẩn hóa về min = 0."""
    v = [f32((f32(GIAM * a) if cu else 0) + b) for a, b in zip(cu or moi, moi)]; m = min(v); return [f32(a - m) for a in v]
def chuan(v):
    m = max(v); w = [f32(a - m) for a in v]; dt = f32(log(sum(.01 * exp(a) for a in w))); return [f32(a - dt) for a in w]
TIEN = chuan([f32(39 * log(x)) for x in X])                      # tiên nghiệm Beta(40, 1)
def phan_bo(v): return [exp(a) for a in chuan([f32(a + b) for a, b in zip(TIEN, v or [0.] * 100)])]
def uoc_luong(v, p=.5):
    """percentile': điểm x đầu tiên có tổng cộng dồn các giá trị mật độ (chưa nhân bề rộng 0,01) lớn hơn p."""
    s = 0
    for x, d in zip(X, phan_bo(v)):
        if s > p: return x
        s += d
    return 1.
def xac_suat(sigma, f): return 1 - (1 - f) ** float(sigma)
if __name__ == '__main__' and len(sys.argv) < 2:
    out = []
    def ghi(*a): s = ' '.join(map(str, a)); print(s); out.append(s)
    ghi(f'Tổng 100 giá trị mật độ sau chuẩn hóa: {sum(phan_bo(None)):.4f}, nên ngưỡng 0,5 ứng với phân vị {.5/sum(phan_bo(None))*100:.2f}%')
    ghi(f'Pool chưa có dữ liệu: ước lượng {uoc_luong(None):.3f}; nếu lấy trung vị (ngưỡng 50): {uoc_luong(None, 50):.3f}')
    ghi('\nMạng chính (f = 0,05; 432000 slot), pool có S/T = 0,0005; mỗi epoch pool tạo đúng số khối trung bình ứng với hiệu suất thật p, lặp 60 epoch')
    S = 432000; ty = .55; sig = .0005
    for nhan, chia in (('theo T, như mã', 1), ('theo cổ phần hoạt động, T_a/T = 0,55', ty)):
        t = xac_suat(sig / chia, .05); tt = xac_suat(sig / ty, .05); o = []
        for p in (.1, .2, .3, .4, .5, .55, .6, .7, .8, .9, 1.):
            v = None
            for _ in range(60): v = cap_nhat(v, [f32(tt * p * S * log(x) + (S - tt * p * S) * log(1 - t * x)) for x in X])
            o.append((p, uoc_luong(v)))
        ghi(f'  {nhan}: t = {t:.4e}; ' + ' '.join(f'({p},{u:.3f})' for p, u in o))
    ghi(f'  số khối kỳ vọng mỗi epoch khi p = 1: {xac_suat(sig/ty, .05)*S:.2f}; số khối tương ứng với t của mã: {xac_suat(sig, .05)*S:.2f}')
    ghi('\nTrí nhớ: tổng trọng số 1 + 0,9 + 0,9^2 + ... =', f'{1/(1-.9):.0f} epoch; trọng số của dữ liệu cũ 20 epoch {.9**20:.3f}')
    ghi('\nVí dụ tính tay: epoch 120 slot, f = 0,5, S/T = 1/6'); t = xac_suat(1/6, .5); ghi(f'  t = {t:.4f}, t*120 = {t*120:.2f}')
    for n in (0, 5, 13, 25): v = [n * log(x) + (120 - n) * log(1 - t * x) for x in (.25, .5, .75, .95)]; ghi(f'  n = {n}: log L tại x = 0,25; 0,5; 0,75; 0,95: ' + ' '.join(f'{a:.2f}' for a in v) + f'; ước lượng sau một epoch {uoc_luong(cap_nhat(None, kha_nang(n, t, 120))):.3f}')
    open(G + '/ket-qua/xep_hang_tinh.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
elif __name__ == '__main__':
    out = []; E = 110
    def ghi(*a): s = ' '.join(map(str, a)); print(s, flush=True); out.append(s)
    def cbor_tt(m): return subprocess.run(['cardano-cli', 'conway', 'query', 'ledger-state', '--output-text'], stdout=subprocess.PIPE, check=True, env={**os.environ, 'CARDANO_NODE_SOCKET_PATH': m.d + '/socket/node1/sock', 'CARDANO_NODE_NETWORK_ID': '42'}).stdout
    L4, O4 = Khoa(20), Khoa(7)
    with Mang12(sys.argv[1], epoch=E) as m:
        ten = {**{m.lanh(n).h.hex(): f'P{n}' for n in (1, 2, 3)}, L4.h.hex(): 'P4'}; MAX = json.load(open(m.d + '/shelley-genesis.json'))['maxLovelaceSupply']
        m.gd(1, [(O4.dc(), 4 * 10**12)], [dk_pool(L4, H(b'vrf cua P4'), 0, 170 * ADA, 0, O4.tk, []), dk_uy_thac(O4, L4.h)], [L4, O4], coc=502 * ADA)
        ghi(f'Ba pool cùng cổ phần 15 triệu ADA, mỗi pool một nút; P4 có 4 triệu ADA và không có nút. Nút của P3 bị dừng từ epoch 2. Epoch {E} slot, f = 0,5.')
        nut3 = int(open(m.d + '/logs/node3/node.pid').read()); cho, khop, dem, truoc = {}, 0, 0, {}
        for e in range(7):
            if e == 2: m.den(2, 1); os.kill(nut3, signal.SIGSTOP)
            m.den(e, 84); L = m.so_cai(); b = cbor_tt(m); i = hoi(m.d + '/socket/node1/sock', [18])
            if L['lastEpoch'] != e or m.dinh()['epoch'] != e: raise SystemExit('đọc trạng thái trễ sang epoch sau')
            nes = cbor.giai(b)[0]; nm = {k.hex(): v for k, v in nes[3][3][0].items()}; hq = {k.hex(): v[5] for k, v in i[0][1].items()}
            dung = truoc == nm; uoc = {h: uoc_luong(truoc.get(h)) for h in hq}; dung2 = uoc == hq; dem += 2; khop += dung + dung2
            s = L['stateBefore']; anh = s['esSnapshots']['pstakeGo']['snapShot']; T = MAX - s['esChainAccountState']['reserves']; kh = L['blocksBefore']
            ghi(f'\nEpoch {e}: likelihood trong trạng thái {"khớp từng bit" if dung else "LỆCH"} ({len(nm)} pool x 100 số); ước lượng của nút {"khớp" if dung2 else "LỆCH"}')
            if not dung2: ghi(uoc, hq)
            for h in sorted(hq, key=ten.get): ghi(f'  {ten[h]}: hiệu suất ước lượng {hq[h]:.3f}; khối của epoch trước: {kh.get(h, 0)}')
            moi = {}
            for h, p in anh['stakePoolsSnapShot'].items(): t = xac_suat(Q(p['stake'], T), .5); moi[h] = cap_nhat(truoc.get(h), kha_nang(kh.get(h, 0), t, E))
            truoc = moi
        os.kill(nut3, signal.SIGCONT)
        ghi(f'\n{khop}/{dem} phép so khớp')
    open(G + '/ket-qua/xep_hang.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
