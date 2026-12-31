#!/usr/bin/env python3
"""Các ngăn chứa ADA của sổ cái trước và sau từng giao dịch, và qua ranh giới epoch.
Chạy: python3 bao_toan.py <thư mục chưa tồn tại>  -> ket-qua/bao_toan.txt   (khoảng 60 giây)
Phần thưởng và số khối mỗi epoch khác nhau giữa các lần chạy; tổng thì không."""
import json, os, sys, time
G = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [G, G + '/../thuvien']
import bech32, ed25519 as ed
from gd import hat, tap, vao, goi, ma_gd, ghi_tep, h224
from mang import Mang
out = []
def ghi(*a): s = ' '.join(map(str, a)); print(s, flush=True); out.append(s)
COT = ['UTXO', 'phí', 'đặt cọc', 'đóng góp', 'thưởng', 'ngân khố', 'dự trữ']; dong_gop = 0      # nút không in khoản đóng góp trong JSON; chương trình tự ghi
with Mang(sys.argv[1], epoch=200) as m:
    d = m.d; an, k1 = bech32.giai(m.vi[1])[1], hat(m.khoa(1)); MAX = json.load(open(d + '/shelley-genesis.json'))['maxLovelaceSupply']; truoc = None
    def chup(ten, gop=0):
        """Đọc trạng thái sổ cái và tập UTXO tại cùng một đỉnh chuỗi."""
        global truoc, dong_gop; dong_gop = gop
        while True:
            t = m.cli('query', 'tip', js=True); L = m.cli('conway', 'query', 'ledger-state', '--output-json', js=True); u = m.cli('query', 'utxo', '--whole-utxo', '--output-json', js=True)
            if m.cli('query', 'tip', js=True)['hash'] == t['hash']: break
        s = L['stateBefore']; us = s['esLState']['utxoState']; a = s['esLState']['delegationState']['dstate']['accounts']
        nv = sum(y['deposit'] for y in a.values()) + sum(y['deposit'] for y in s['esLState']['delegationState']['vstate']['dreps'].values())
        x = [sum(v['value']['lovelace'] for v in u.values()), us['fees'], us['deposited'], dong_gop, sum(v['balance'] for v in a.values()), s['esChainAccountState']['treasury'], s['esChainAccountState']['reserves']]
        ghi(f'{ten} (epoch {L["lastEpoch"]}, slot {t["slot"]})')
        for n, v, c in zip(COT, x, truoc or x): ghi(f'    {n:<9}{v:>17}' + (f'  {v - c:+}' if v != c else ''))
        ghi(f'    {"tổng":<9}{sum(x):>17}  so với maxLovelaceSupply: {sum(x) - MAX:+}; nghĩa vụ hoàn cọc: {nv}'); truoc = x; return L
    def lam(them, tru, khoa=()):
        e = m.tien(1); A = m.utxo(e)[e]['value']['lovelace']; F = 200000
        t = goi({0: tap([vao(e)]), 1: [[an, A - F - tru]], 2: F, **them}, [k1, *khoa]); m.gui(ghi_tep(t, d + '/t'), ma_gd(t))
    L = chup('S0. ban đầu'); ghi('    khóa của utxoState:', sorted(L['stateBefore']['esLState']['utxoState']))
    lam({}, 0); chup('S1. sau giao dịch trả phí 200000')
    k = b'\x07' * 32; lam({4: tap([[7, [0, h224(ed.khoa_cong_khai(k))], 400000]])}, 400000, [k]); chup('S2. sau giao dịch đăng ký tài khoản, phí 200000')
    lam({22: 7000000}, 7000000); L = chup('S3. sau giao dịch đóng góp 7 ADA cho ngân khố, phí 200000', 7000000)
    ep = L['lastEpoch']
    for i in range(2):
        while m.cli('query', 'tip', js=True)['epoch'] == ep: time.sleep(.3)
        ep += 1; chup(f'S{4 + i}. sau ranh giới vào epoch {ep}')
open(G + '/ket-qua/bao_toan.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
