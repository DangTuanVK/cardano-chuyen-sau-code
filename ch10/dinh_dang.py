#!/usr/bin/env python3
"""Giải mã ba tệp của một chunk trong kho bất biến và tệp của kho tạm bằng Python, đối chiếu với db-analyser.
Chạy: python3 dinh_dang.py <thư mục chưa tồn tại>  -> ket-qua/dinh_dang.txt"""
import collections, glob, os, re, struct, subprocess, sys, zlib
from nut import Nut
G = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [G + '/../thuvien']
import cbor
from hashlib import blake2b
ra = open(G + '/ket-qua/dinh_dang.txt' if __name__ == '__main__' else os.devnull, 'w')   # không xóa kết quả khi được nhập từ phuc_hoi.py
def in_(*a): print(*a); print(*a, file=ra, flush=True)
K = 5; SZ = 10 * K; MUC = struct.Struct('>QHHI32sQ')                    # blockOffset, headerOffset, headerSize, CRC, headerHash, slot
def chi_muc(goc):
    """Tệp .primary -> danh sách vị trí; tệp .secondary -> danh sách mục 56 byte."""
    p = open(goc + '.primary', 'rb').read(); s = open(goc + '.secondary', 'rb').read()
    assert p[0] == 1 and len(s) % MUC.size == 0
    return [x for x, in struct.iter_unpack('>I', p[1:])], [MUC.unpack_from(s, i) for i in range(0, len(s), MUC.size)]
def tra(imm, slot, bam=None):
    """Tra một khối theo slot như getHashForSlot và getBlockComponent: hai lần đọc chỉ mục, một lần đọc khối."""
    c, r = slot // SZ, slot % SZ + 1; goc = f'{imm}/{c:05}'; p, s = chi_muc(goc)
    if r + 1 >= len(p) or p[r] == p[r + 1]: return None
    i = p[r] // MUC.size; m = s[i]; cuoi = s[i + 1][0] if i + 1 < len(s) else os.path.getsize(goc + '.chunk')
    b = open(goc + '.chunk', 'rb').read()[m[0]:cuoi]
    if zlib.crc32(b) != m[3]: raise ValueError('sai CRC')
    return c, r, p[r], p[r + 1], m, b
if __name__ == '__main__':
    with Nut(sys.argv[1], k=K) as m:
        m.chay(); m.cho(lambda t: t.get('block', 0) >= 62); m.dung()
    I = m.db + '/immutable'; ds = sorted(glob.glob(I + '/*.chunk')); in_(f'k = {K}, kích thước chunk {SZ} slot, {len(ds)} chunk')
    in_(f'{"chunk":>5} {"khối":>5} {".chunk":>7} {".primary":>9} {".secondary":>11}'); tong = 0; dong = []
    for t in ds:
        g = t[:-6]; p, s = chi_muc(g); b = open(t, 'rb').read(); tong += len(s)
        in_(f'{g[-5:]:>5} {len(s):5} {len(b):7} {os.path.getsize(g + ".primary"):9} {os.path.getsize(g + ".secondary"):11}')
        vt = [x[0] for x in s] + [len(b)]
        for n, x in enumerate(s):
            kh = b[vt[n]:vt[n + 1]]; dau = kh[x[1]:x[1] + x[2]]
            assert zlib.crc32(kh) == x[3] and blake2b(dau, digest_size=32).digest() == x[4]
            r = x[5] % SZ + 1; assert (p[r], p[r + 1]) == (56 * n, 56 * n + 56); dong.append((x[5], cbor.giai(kh)[0][0], x[4].hex()))
        assert len({*p}) == len(s) + 1
    in_(f'mọi khối ({tong}): CRC32 khớp, băm header khớp, chỉ mục chính trỏ đúng mục phụ')
    p, s = chi_muc(ds[0][:-6]); in_('\nđầu chunk 0, chỉ mục chính (rel. slot: vị trí):', ' '.join(f'{i}:{x}' for i, x in enumerate(p[:14])))
    in_('mục phụ đầu tiên:', dict(zip(['blockOffset', 'headerOffset', 'headerSize', 'CRC', 'headerHash', 'slot'], [hex(v) if i == 3 else v.hex()[:16] + '...' if i == 4 else v for i, v in enumerate(s[0])])))
    kh = open(ds[0], 'rb').read()[:s[0][2] + s[0][1]]; in_('byte đầu của khối:', kh[:6].hex(' '), '-> cặp [thẻ kỷ nguyên', str(kh[1]) + ', khối]')
    dem = [d for d in dong if d[0] // SZ == 1]; S = dem[3][0]; r = tra(I, S)
    in_(f'\ntra slot {S}: chunk {r[0]}, slot tương đối {r[1]}, byte {1 + 4 * r[1]} của tệp .primary đọc được {r[2]} và {r[3]} -> mục phụ {r[2] // 56}: khối ở {r[4][0]}, dài {len(r[5])} byte, băm {r[4][4].hex()[:16]}...')
    trong = next(x for x in range(SZ, 2 * SZ) if x not in {d[0] for d in dong}); in_(f'tra slot {trong} (không có khối):', tra(I, trong))
    o = subprocess.run(['db-analyser', '--db', m.db, '--config', m.d + '/configuration.yaml', '--in-mem', '--show-slot-block-no'], capture_output=True, text=True)
    k_ = re.findall(r'BlockNo (\d+)\tSlotNo (\d+)\t(\w+)', o.stdout + o.stderr); (open(m.d + '/ana', 'w').write(o.stdout + o.stderr))
    in_(f'\ndb-analyser --show-slot-block-no: {len(k_)} khối;', 'slot và băm trùng với chỉ mục phụ' if [(int(b), c) for _, b, c in k_] == [(d[0], d[2]) for d in dong] else 'KHÔNG trùng')
    v = {}; n = 0
    for t in sorted(glob.glob(m.db + '/volatile/*.dat')):
        b = open(t, 'rb').read(); i = 0
        while i < len(b): x, j = cbor.giai(b, i); d = cbor.cat(b[i:j]); h = x[1][0][0]; v[h[1]] = h[0]; i = j; n += 1
    in_(f'kho tạm: {len(glob.glob(m.db + "/volatile/*.dat"))} tệp, {n} khối, slot {min(v)}..{max(v)}; khối có mặt ở cả hai kho: {len(set(v) & {d[0] for d in dong})}')
    in_('thẻ kỷ nguyên của các khối:', dict(collections.Counter(d[1] for d in dong)))
