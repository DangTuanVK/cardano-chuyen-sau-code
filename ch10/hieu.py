#!/usr/bin/env python3
"""Từ tập UTXO của ảnh chụp A, áp hiệu (xóa đầu vào, thêm đầu ra) của từng khối bất biến và so với ảnh chụp B; sau đó đo bằng db-analyser.
Chạy: python3 hieu.py <thư mục chưa tồn tại>  -> ket-qua/hieu.txt"""
import glob, os, shutil, subprocess, sys
import statistics as st
from hashlib import blake2b
from nut import Nut
G = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [G + '/../thuvien']
import cbor
ra = open(G + '/ket-qua/hieu.txt', 'w')
def in_(*a): print(*a); print(*a, file=ra, flush=True)
def bang(p):
    """Tệp tables: ánh xạ CBOR từ khóa (32 byte mã giao dịch, 2 byte thứ tự) sang giá trị MemPack."""
    x = cbor.giai(open(p, 'rb').read())[0]
    while isinstance(x, list): x = x[-1]
    return x
def khoi(D):
    for t in sorted(glob.glob(D + '/immutable/*.chunk')):
        b = open(t, 'rb').read(); i = 0
        while i < len(b): j = cbor.giai(b, i)[1]; yield b[i:j]; i = j
def hieu(b):
    """Khóa bị xóa và khóa được thêm của một khối; đầu ra sinh và tiêu trong cùng khối tự khử nhau."""
    xoa, them = set(), set(); vt = cbor.cat(b, cbor.cat(b)[1][0]); n = 0
    for i, j in cbor.cat(b, vt[1][0]):
        t = cbor.giai(b, i)[0]; ma = blake2b(b[i:j], digest_size=32).digest(); n += 1; vao = t[0].gt if isinstance(t[0], cbor.Tag) else t[0]
        for h, k in vao:
            x = (h, k); (them.remove if x in them else xoa.add)(x)
        them |= {(ma, k) for k in range(len(t[1]))}
    return xoa, them, n, cbor.giai(b)[0][1][0][0][1]
khoa = lambda b: (b[:32], int.from_bytes(b[32:34], 'big'))
if __name__ == '__main__':
    with Nut(sys.argv[1], cong=4031, kho={'Backend': 'V2InMemory', 'Snapshots': {'Interval': 100, 'Offset': 0, 'RateLimit': 0, 'MinDelay': 0, 'MaxDelay': 0, 'NumOfDiskSnapshots': 5}}) as m:
        m.chay(); m.cho(lambda t: t.get('block', 0) >= 2); K = m.d + '/utxo-keys/utxo1/utxo'; vi = m.cli('address', 'build', '--payment-verification-key-file', K + '.vkey')
        u = m.cli('query', 'utxo', '--address', vi, '--output-json', js=True); v = max(u, key=lambda x: u[x]['value']['lovelace']); tien = u[v]['value']['lovelace']; T = ('conway', 'transaction'); n = 0
        while m.dinh()['slot'] < 290:
            tien -= 3 * 10**6 + 10**6; m.cli(*T, 'build-raw', '--tx-in', v, *['--tx-out', f'{vi}+{tien}'] + ['--tx-out', f'{vi}+1500000'] * 2, '--fee', 10**6, '--out-file', m.d + '/t')
            m.cli(*T, 'sign', '--tx-body-file', m.d + '/t', '--signing-key-file', K + '.skey', '--out-file', m.d + '/t.ky'); v = m.cli(*T, 'txid', '--tx-file', m.d + '/t.ky', '--output-text') + '#0'
            m.cli(*T, 'submit', '--tx-file', m.d + '/t.ky'); n += 1
        m.cho(lambda t: t['slot'] >= 325); m.dung()
    L = m.db + '/ledger/'; A, B = sorted(map(int, os.listdir(L)))[-2:]; a, b = bang(f'{L}{A}/tables'), bang(f'{L}{B}/tables'); S = {khoa(x) for x in a}; n0 = len(S)
    in_(f'gửi {n} giao dịch nối nhau, mỗi giao dịch 1 đầu vào, 3 đầu ra; ảnh chụp A ở slot {A}: {len(a)} UTXO, B ở slot {B}: {len(b)} UTXO')
    in_('một mục của tables: khóa', len(next(iter(a))), 'byte, giá trị', sorted({len(x) for x in b.values()}), 'byte')
    X = Y = N = c = 0; dong = []; trong = 0
    for kh in khoi(m.db):
        xoa, them, sl, slot = hieu(kh)
        if A < slot <= B: assert xoa <= S; S = S - xoa | them; X += len(xoa); Y += len(them); N += sl; c += 1; trong += sl == 0; dong.append((slot, sl, len(xoa), len(them), len(S)))
    in_(f'{c} khối giữa hai ảnh chụp ({trong} khối rỗng), {N} giao dịch; tổng hiệu: xóa {X}, thêm {Y}'); in_('  slot   gd  xóa thêm  cỡ tập'); [in_(f'  {x[0]:4} {x[1]:4} {x[2]:4} {x[3]:4} {x[4]:7}') for x in [y for y in dong if y[1]][:6]]
    in_('áp hiệu lên A được đúng tập khóa của B:', S == {khoa(x) for x in b}, f'({n0} - {X} + {Y} = {len(S)})')
    shutil.copytree(m.db, m.d + '/db2')                               # db-analyser xóa ảnh chụp khi chạy lại từ genesis nên dùng bản sao
    def an(*x):
        r = subprocess.run(['db-analyser', '--db', m.d + '/db2', '--config', m.d + '/configuration.yaml', '--in-mem', *x], capture_output=True, text=True); return r.stdout + r.stderr
    in_('\ndb-analyser --count-tx-outputs:', [l.split('\t')[-2].split()[-1] for l in an('--count-tx-outputs').splitlines() if 'cumulative' in l][-1]); in_('db-analyser --count-blocks:', [l.split('] ')[1] for l in an('--count-blocks').splitlines() if 'Counted' in l][0])
    cot = ['tableReadTime', 'mut_forecast', 'mut_headerTick', 'mut_headerApply', 'mut_blockTick', 'mut_blockApply']; in_('--benchmark-ledger-ops, trung vị micro giây mỗi khối:'); in_(f'  {"":45}' + ' '.join(f'{x[4:] if x[:4] == "mut_" else x:>13}' for x in cot))
    for ten, them in (('áp dụng đầy đủ', []), ('áp dụng lại (--reapply)', ['--reapply'])):
        an('--benchmark-ledger-ops', *them, '--out-file', m.d + '/do'); h, *d = [l.rstrip('\n').split('\t') for l in open(m.d + '/do')]
        for nhan, loc in (('khối rỗng', lambda x: x[h.index('blockBytes') + 1] == '0'), ('khối có giao dịch', lambda x: x[h.index('blockBytes') + 1] != '0')):
            e = [x for x in d if len(x) > h.index('blockBytes') + 1 and loc(x)]; in_(f'  {ten + ", " + nhan:44} ' + ' '.join(f'{st.median(int(x[h.index(c)]) for x in e):13g}' for c in cot), f'  ({len(e)} khối)')
