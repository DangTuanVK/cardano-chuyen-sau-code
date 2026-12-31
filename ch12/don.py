#!/usr/bin/env python3
"""Phép tính thưởng bị dồn: dừng nút tạo khối giữa cửa sổ tính, xem khối nào tính nốt, và so kết quả với phép tính lại.
A: chạy lại nút ngay sau mốc 2W (slot 80 của epoch); B: epoch 85 slot, chạy lại nút khi đã sang epoch mới. Hai mạng riêng, chạy song song.
Chạy: python3 don.py <tiền tố thư mục chưa tồn tại>  -> ket-qua/don.txt   (khoảng 75 giây)"""
import datetime, os, re, signal, subprocess, sys, threading, traceback
os.environ['NUT'] = '1'
from chung import *
SO = 300
class K2(Khoa):
    def __init__(s, n): s.hat = H(b'don %d' % n); s.vk = ed.khoa_cong_khai(s.hat); s.h = h224(s.vk)
def doc(m):
    while True:
        t = m.dinh()
        b = subprocess.run(['cardano-cli', 'conway', 'query', 'ledger-state', '--output-text'], stdout=subprocess.PIPE, check=True, env={**os.environ, 'CARDANO_NODE_SOCKET_PATH': m.d + '/socket/node1/sock', 'CARDANO_NODE_NETWORK_ID': '42'}).stdout
        if m.dinh()['block'] == t['block']: break
    i = cbor.cat(b); ru = cbor.giai(b, i[4][0])[0]; r = ru[0] if ru else None
    return t, ('chưa bắt đầu' if r is None else f'xong, {len(r[1][2])} tài khoản có thưởng' if r[0] == 1 else f'mỗi khối {r[2][0]}, còn {len(r[2][2])} tài khoản chưa tính')
def chay(thu, nhan, ghi):
    # Dừng ngay sau khối đầu tiên có slot từ mốc thứ nhất. Khoảng trống phải dưới 3k/f = 30 slot để nút còn dự báo được góc nhìn sổ cái.
    E, dung, tiep = {'A': (100, 53, 80.4), 'B': (85, 58, 85.4)}[nhan]
    with Mang12(thu, epoch=E) as m:
        P1 = m.lanh(1).h; ks = [K2(n) for n in range(SO)]; nut = int(open(m.d + '/logs/node1/node.pid').read())
        for j in range(0, SO, 50): nh = ks[j:j + 50]; m.gd(1, [(k.dc(), 1000 * ADA) for k in nh], [dk_uy_thac(k, P1) for k in nh], nh, coc=100 * ADA, phi=900000)
        e = m.dinh()['epoch'] + 3; m.den(e, 20); L = m.so_cai(); MAX = json.load(open(m.d + '/shelley-genesis.json'))['maxLovelaceSupply']
        g = json.load(open(m.d + '/shelley-genesis.json'))
        t0 = datetime.datetime.fromisoformat(g['systemStart'][:26].rstrip('Z') + '+00:00').timestamp(); t0 = round(t0); dai = float(g['slotLength'])   # nút làm tròn systemStart tới giây
        slot = lambda: (time.time() - t0) / dai - e * E
        ghi(f'{nhan}. Mỗi epoch {E} slot. Epoch {e}, {len(L["stateBefore"]["esSnapshots"]["pstakeGo"]["snapShot"]["activeStake"])} tài khoản trong ảnh go; dừng nút sau khối đầu tiên từ slot {dung}, chạy lại ở khoảng slot {tiep:.0f}'); truoc = None; da = False
        while True:
            t, s = doc(m); x = t['slot'] - e * E
            if t['block'] != truoc and x > 38: truoc = t['block']; ghi(f'  slot {x:>3}, khối {t["block"]}: {s}')
            if da and x > tiep: break
            if not da and x >= dung:
                os.kill(nut, signal.SIGSTOP); a = slot()
                while slot() < tiep: time.sleep(.01)
                os.kill(nut, signal.SIGCONT); da = True; ghi(f'  (nút dừng từ slot {a:.1f} tới slot {slot():.1f})')
            if slot() > 140: raise SystemExit('nút không tạo khối trở lại')
        nk = open(m.d + '/logs/node1/stdout.log', encoding='utf-8', errors='replace').read(); tao = [(int(x), int(y) - e * E) for x, y in re.findall(r'"ns":"Forge\.Loop\.ForgedBlock".*?"blockNo":(\d+).*?"slot":(\d+)', nk)]
        k = [x for x in tao if x[1] > dung - 6][:9]; ghi('  khối quanh khoảng dừng theo nhật ký của nút (khối, slot):', ' '.join(f'({x},{y})' for x, y in k))
        dr1, dt1, R, _, rs = tinh_lai(L, MAX, E); tong = sum(sum(v.values()) for v in rs.values()); M = m.so_cai(); a, b = L['stateBefore']['esChainAccountState'], M['stateBefore']['esChainAccountState']
        if nhan == 'A': ghi('  bản cập nhật của nút so với phép tính lại:', 'khớp từng lovelace' if cua_nut(M) == (dt1, -dr1 + R - tong, -L['stateBefore']['esSnapshots']['feeSS'], rs) else 'LỆCH', f'({sum(map(len, rs.values()))} khoản, tổng {so(tong)})')
        else:
            tk, tk0 = tai_khoan(M), tai_khoan(L); lech = [c for c in tk if tk[c]['balance'] - tk0.get(c, {'balance': 0})['balance'] != sum(rs.get(c, {}).values())]
            ghi(f'  sau ranh giới (epoch {M["lastEpoch"]}): dự trữ {b["reserves"] - a["reserves"]:+}, tính lại {-dr1 + R - tong:+}; ngân khố {b["treasury"] - a["treasury"]:+}, tính lại {dt1:+}; tài khoản lệch số dư: {len(lech)}/{len(tk)}')
kq = {'A': [], 'B': []}
def luong(n):
    def ghi(*a): s = ' '.join(map(str, a)); print(s, flush=True); kq[n].append(s)
    try: chay(sys.argv[1] + n, n, ghi)
    except BaseException: ghi('LỖI', traceback.format_exc())
T = [threading.Thread(target=luong, args=(n,)) for n in 'AB']; [x.start() for x in T]; [x.join() for x in T]
open(G + '/ket-qua/don.txt', 'w', encoding='utf-8').write('\n'.join(kq['A'] + [''] + kq['B']) + '\n')
