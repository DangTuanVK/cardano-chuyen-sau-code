#!/usr/bin/env python3
"""Tính lại kết quả bốc thăm của nút cục bộ từ khóa VRF, nonce và phân bố stake.
Chạy: python3 boc_tham.py <thư mục chưa tồn tại>  -> ket-qua/boc_tham.txt
Mạng hai pool, f = 0,4, k = 6, epoch 200 slot (4k/f = 60). Ngay sau khi nonce ứng viên của epoch 1 đóng băng, chương trình
tự tính nonce và lịch của epoch 2, đối chiếu với leadership-schedule của cardano-cli và, khi epoch 2 qua, với nhật ký nút."""
import json, os, sys, time
from fractions import Fraction as Q
G = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [G, G + '/../thuvien', G + '/../ch08']
os.environ.update(NUT='2', HESO='0.4', K='6', KES='20', TIENHOA='32')
from mang import Mang
from cay import Cay
from dau import H, hat
import ed25519 as ed
from nonce import lay, noi
E, F = 200, .4; out = []; f = bytes.fromhex
def ghi(*a): s = ' '.join(map(str, a)); print(s, flush=True); out.append(s)
def lich(khoa, eta, sigma, dau):
    """Các slot trúng của một pool trong epoch bắt đầu ở slot dau: H("L" ++ beta)/2^256 < 1 - (1-f)^sigma."""
    r = {}
    for s in range(dau, dau + E):
        beta = ed.vrf_dau_ra(ed.vrf_chung_minh(khoa, H(s.to_bytes(8, 'big') + eta)))
        r[s] = int.from_bytes(H(b'L' + beta), 'big') / 2 ** 256
    return r, 1 - (1 - F) ** float(sigma)

with Mang(sys.argv[1], epoch=E) as m:
    k = [f'{m.d}/pools-keys/pool{i}' for i in (1, 2)]; khoa = [hat(x + '/vrf.skey') for x in k]
    pid = [m.cli('conway', 'stake-pool', 'id', '--cold-verification-key-file', x + '/cold.vkey', '--output-hex') for x in k]
    while True:
        a, p = lay(m)
        if a['epoch'] == 1 and a['slotInEpoch'] > E - 55: break
        time.sleep(.5)
    eta = noi(f(p['candidateNonce']), f(p['lastEpochBlockNonce'])); ss = m.cli('conway', 'query', 'stake-snapshot', '--all-stake-pools', js=True)
    sig = [Q(ss['pools'][x]['stakeMark'], ss['total']['stakeMark']) for x in pid]
    ghi(f"slot {a['slot']} (epoch 1, slot thứ {a['slotInEpoch']}): nonce ứng viên đã đóng băng")
    ghi('nonce epoch 2 tự tính :', eta.hex()); t0 = time.time()
    KQ = [lich(khoa[i], eta, sig[i], 2 * E) for i in (0, 1)]; ghi(f'tính {2*E} giá trị VRF bằng Python thuần trong {time.time()-t0:.1f} giây; sigma =', *[f'{float(x):.6f}' for x in sig])
    sau = m.cli('query', 'tip', js=True)['slot']; cli = []
    while m.cli('query', 'tip', js=True)['slot'] < 2 * E + 20: time.sleep(.5)
    p2 = lay(m)[1]
    for i in (0, 1):
        r = m.cli('conway', 'query', 'leadership-schedule', '--genesis', m.d + '/shelley-genesis.json', '--stake-pool-id', pid[i], '--vrf-signing-key-file', k[i] + '/vrf.skey', '--current', '--output-json', js=True)
        cli.append({x['slotNumber'] for x in r})
    while m.cli('query', 'tip', js=True)['slot'] < 3 * E + 5: time.sleep(1)
    time.sleep(1); c = Cay(m.d, 2).doc()
ghi('nonce epoch 2 của nút :', p2['epochNonce'], '| trùng:', p2['epochNonce'] == eta.hex())
ghi('dự đoán xong ở slot', sau, '| epoch 2 bắt đầu ở slot', 2 * E)
for i in (0, 1):
    v, ng = KQ[i]; tu = {s for s in v if v[s] < ng}; kiem = {s for s in c.kiem[i] if 2 * E <= s < 3 * E}; nut = {s for s in c.trung if i in c.trung[s] and s in kiem}
    ghi(f'\npool {i+1}: ngưỡng 1-(1-f)^sigma = {ng:.6f}')
    ghi(f'  tự tính {len(tu)} slot trúng; leadership-schedule {len(cli[i])}, trùng khớp: {tu == cli[i]}')
    ghi(f'  nút kiểm {len(kiem)}/{E} slot, trúng {len(nut)}; trùng khớp trên các slot đã kiểm: {tu & kiem == nut}; slot nút không kiểm: {sorted(set(v) - kiem)}')
    ghi('  sáu slot đầu trúng:', ', '.join(f'{s} ({v[s]:.4f})' for s in sorted(tu)[:6]))
    g = min(v, key=lambda s: abs(v[s] - ng)); ghi(f'  giá trị sát ngưỡng nhất: slot {g}, {v[g]:.6f}, ' + ('trúng' if v[g] < ng else 'không trúng'))
tt = [{s for s in KQ[i][0] if KQ[i][0][s] < KQ[i][1]} for i in (0, 1)]
ghi(f'\ncả hai pool cùng trúng: {len(tt[0] & tt[1])} slot; không pool nào trúng: {E - len(tt[0] | tt[1])} slot, lý thuyết {E*(1-F):.0f}')
sai = lich(khoa[0], f(p['epochNonce']), sig[0], 2 * E); sai = {s for s in sai[0] if sai[0][s] < sai[1]}
ghi(f'thử với nonce cũ của epoch 1: pool 1 có {len(sai)} slot trúng, chung với lịch đúng {len(sai & tt[0])} slot')
json.dump({'eta': eta.hex(), 'pool': pid, 'sigma': [[x.numerator, x.denominator] for x in sig], 'dau': 2 * E, 'E': E, 'f': F}, open(G + '/du-lieu/boc.json', 'w'))
open(G + '/ket-qua/boc_tham.txt', 'w').write('\n'.join(out) + '\n')
