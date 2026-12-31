#!/usr/bin/env python3
"""Chuyển kỷ nguyên Babbage -> Conway bằng đề xuất cập nhật thật (2/3 khóa genesis ký), không dùng TestConwayHardForkAtEpoch.
Chạy: python3 ky_nguyen.py <thư mục chưa tồn tại>  -> ket-qua/ky_nguyen.txt"""
import collections, glob, json, os, sys, time
from nut import Nut, Loi
G = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [G + '/../thuvien']
import cbor
ra = open(G + '/ket-qua/ky_nguyen.txt' if __name__ == '__main__' else os.devnull, 'w')   # không xóa kết quả khi được nhập
def in_(*a): print(*a); print(*a, file=ra, flush=True)
TEN = ['Byron', 'Shelley', 'Allegra', 'Mary', 'Alonzo', 'Babbage', 'Conway', 'Dijkstra']
def tom_tat(m):
    """Danh sách kỷ nguyên theo câu truy vấn era-history: (đầu, cuối, tham số), mỗi mốc là (giây, slot, epoch)."""
    p = m.d + '/eh'; m.cli('query', 'era-history', '--out-file', p); x = cbor.giai(bytes.fromhex(json.load(open(p))['cborHex']))[0]
    s = lambda t: float(t) / 1e12 if not isinstance(t, (list, tuple)) else t
    r = []
    for dau, cuoi, ts in x: r.append(((s(dau[0]), *dau[1:3]), cuoi and (s(cuoi[0]), *cuoi[1:3]), ts))
    return r
def in_tom_tat(m, nhan):
    t = m.dinh(); r = tom_tat(m); in_(f'{nhan}: khối {t["block"]}, slot {t["slot"]}, epoch {t["epoch"]}, {t["era"]}')
    for n, (a, b, ts) in enumerate(r):
        if b != a: in_(f'  {TEN[n]:8} từ (t={a[0]:g} s, slot {a[1]}, epoch {a[2]}) đến ' + (f'(t={b[0]:g} s, slot {b[1]}, epoch {b[2]})' if b else 'vô hạn') + f'; epoch {ts[0]} slot, slot {ts[1]} ms, vùng an toàn {ts[2][1] if len(ts[2]) > 1 else "vô hạn"} slot')
    return t, r
if __name__ == '__main__':
    with Nut(sys.argv[1], ky_nguyen='Babbage', pv=8, cong=4001) as m:
        m.chay(); m.cho(lambda t: t.get('block', 0) >= 2); in_tom_tat(m, 'Ban đầu')
        vi = m.cli('address', 'build', '--payment-verification-key-file', m.d + '/utxo-keys/utxo1/utxo.vkey')
        u = m.cli('query', 'utxo', '--address', vi, '--output-json', js=True); v = next(iter(u)); tien = u[v]['value']['lovelace']
        B = ('compatible', 'babbage'); E = m.dinh()['epoch']; tep = m.d + '/dx'
        m.cli(*B, 'governance', 'action', 'create-protocol-parameters-update', '--epoch', E, *[x for i in (1, 2) for x in ('--genesis-verification-key-file', f'{m.d}/genesis-keys/genesis{i}/key.vkey')], '--protocol-major-version', 9, '--protocol-minor-version', 0, '--out-file', tep)
        m.cli(*B, 'transaction', 'signed-transaction', '--tx-in', v, '--tx-out', f'{vi}+{tien - 10**6}', '--update-proposal-file', tep, '--signing-key-file', m.d + '/utxo-keys/utxo1/utxo.skey',
              *[x for i in (1, 2) for x in ('--signing-key-file', f'{m.d}/delegate-keys/delegate{i}/key.skey')], '--fee', 10**6, '--out-file', tep + '.tx')
        m.cli('latest', 'transaction', 'submit', '--tx-file', tep + '.tx'); in_('gửi đề xuất nâng giao thức 8 -> 9 cho epoch', E, 'ở slot', m.dinh()['slot'])
        truoc = tom_tat(m); biet = None; diem = []
        while True:
            t = m.dinh(); r = tom_tat(m)
            if m.dinh()['hash'] != t['hash']: continue            # khối mới đến giữa hai câu truy vấn
            diem.append((t['slot'], t['block'], t['era'], r[5][1], r[-1][1] if len(r) > 6 else None))
            if t['era'] == 'Conway' and biet is None: raise Loi('không thấy lúc chuyển được biết')
            if len(r) > 6 and biet is None: biet = t; in_tom_tat(m, 'Vừa biết điểm chuyển')
            if t['slot'] >= 185: break
            time.sleep(.03)
        in_tom_tat(m, 'Sau khi chuyển'); m.dung()
    in_('\nCuối kỷ nguyên Babbage trong bản tóm tắt theo đỉnh chuỗi (đỉnh slot, khối, slot cuối đoán được):'); cu = None
    for d in diem:
        if (d[3], d[4]) != cu: in_(f'  đỉnh slot {d[0]:4} khối {d[1]:3} {d[2]:8} cuối Babbage: slot {d[3] and d[3][1]} (epoch {d[3] and d[3][2]})' + (f'; cuối Conway: slot {d[4][1]}' if d[4] else '')); cu = (d[3], d[4])
    the = []
    for t in sorted(glob.glob(m.db + '/immutable/*.chunk')):
        b = open(t, 'rb').read(); i = 0
        while i < len(b): x, j = cbor.giai(b, i); h = x[1][0][0]; the.append((h[1], x[0])); i = j
    han = 100 - 2 * 3 * 5 * 2; in_(f'\nhạn bỏ phiếu của epoch 0: slot {han}; khối sau hạn tính đến lúc biết điểm chuyển (slot {biet["slot"]}):', sum(han <= x[0] <= biet['slot'] for x in the), '; k = 5')
    d = collections.Counter(x[1] for x in the); in_('\nthẻ kỷ nguyên trong kho bất biến:', dict(d)); c = next(n for n, x in enumerate(the) if x[1] == 7); in_('khối cuối thẻ 6 ở slot', the[c - 1][0], '; khối đầu thẻ 7 ở slot', the[c][0])
