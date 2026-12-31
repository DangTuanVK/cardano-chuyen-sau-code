#!/usr/bin/env python3
"""Mã hóa và giải mã địa chỉ theo CIP-0019, đối chiếu mọi vectơ kiểm thử của CIP.
Chạy: python3 dia_chi.py [đường dẫn CIP-0019/README.md]  -> ket-qua/dia_chi.txt"""
import hashlib, os, re, sys
G = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, G + '/../thuvien')
import bech32
out = []
def ghi(*a): s = ' '.join(map(str, a)); print(s); out.append(s)
def h224(m): return hashlib.blake2b(m, digest_size=28).digest()

def so_bien_thien(n):
    """Số nguyên -> các nhóm 7 bit, nhóm cao trước; bit 7 bằng 1 nếu còn nhóm sau."""
    ra = [n & 127]
    while n := n >> 7: ra.append(n & 127 | 128)
    return bytes(ra[::-1])

def ma_hoa(mang, chi=None, uy=None, chi_script=False, uy_script=False):
    """chi, uy: băm 28 byte; uy có thể là con trỏ (slot, tx, cert) hoặc None."""
    if chi is None: return bytes([0xe0 | uy_script << 4 | mang]) + uy
    if uy is None: return bytes([0x60 | chi_script << 4 | mang]) + chi
    if isinstance(uy, tuple):
        return bytes([0x40 | chi_script << 4 | mang]) + chi + b''.join(map(so_bien_thien, uy))
    return bytes([uy_script << 5 | chi_script << 4 | mang]) + chi + uy

def giai_ma(b):
    """Byte -> (kiểu, mạng, phần chi trả, phần ủy quyền); ValueError nếu sai."""
    k, mang, than = b[0] >> 4, b[0] & 15, b[1:]
    if k == 8: return 'Byron', None, None, None
    if 8 < k < 14 or mang > 1: raise ValueError('đầu mục không hợp lệ')
    if k in (4, 5):
        so, n, i = [], 0, 28
        while i < len(than) and len(so) < 3:
            n = n << 7 | than[i] & 127
            if than[i] < 128: so.append(n); n = 0
            i += 1
        if len(so) < 3 or i != len(than): raise ValueError('con trỏ sai')
        return k, mang, than[:28], tuple(so)
    if len(than) != (56 if k < 4 else 28): raise ValueError('độ dài sai')
    if k >= 14: return k, mang, None, than
    return k, mang, than[:28], than[28:] or None

if __name__ == '__main__':
    chi = h224(bech32.giai('addr_vk1w0l2sr2zgfm26ztc6nl9xy8ghsk5sh6ldwemlpmp9xylzy4dtf7st80zhd')[1])
    uy = h224(bech32.giai('stake_vk1px4j0r2fk7ux5p23shz8f3y5y2qam7s954rgf3lg5merqcj6aetsft99wu')[1])
    sc = bech32.giai('script1cda3khwqv60360rp5m7akt50m6ttapacs8rqhn5w342z7r35m37')[1]
    tro = (2498243, 27, 3)
    ghi('băm khóa chi trả :', chi.hex()); ghi('băm khóa ủy quyền:', uy.hex()); ghi('băm script       :', sc.hex())
    ghi('con trỏ', tro, '->', b''.join(map(so_bien_thien, tro)).hex())
    CIP = sys.argv[1] if len(sys.argv) > 1 else G + '/../../code-cardano/CIPs/CIP-0019/README.md'
    vt = set(re.findall(r'type-\d\d: ((?:addr|stake)\w+)', open(CIP).read()))
    bo = {0: (chi, uy, 0, 0), 1: (sc, uy, 1, 0), 2: (chi, sc, 0, 1), 3: (sc, sc, 1, 1), 4: (chi, tro, 0, 0),
          5: (sc, tro, 1, 0), 6: (chi, None, 0, 0), 7: (sc, None, 1, 0), 14: (None, uy, 0, 0), 15: (None, sc, 0, 1)}
    dung = 0
    for mang in (1, 0):
        ghi(f'\nmạng {mang}: kiểu, byte đầu, độ dài byte, độ dài bech32, có trong CIP-0019')
        for k, x in bo.items():
            b = ma_hoa(mang, *x); s = bech32.ma(('stake' if k > 13 else 'addr') + ('' if mang else '_test'), b)
            assert giai_ma(b)[:2] == (k, mang) and bech32.giai(s)[1] == b
            dung += s in vt; ghi(f'{k:>4}  {b[0]:02x}  {len(b):>3}  {len(s):>4}  {s in vt}')
            if k in (0, 6, 14) and mang: ghi('      ', s)
    ghi(f'\nvectơ của CIP-0019: {len(vt)}, dựng lại đúng: {dung}')
    s = bech32.ma('addr', ma_hoa(1, chi)); sai = s[:20] + ('q' if s[20] != 'q' else 'p') + s[21:]
    ghi('kiểm lỗi một ký tự:'); ghi('  gốc', s); ghi('  sai', sai)
    try: bech32.giai(sai)
    except ValueError as e: ghi('  kết quả:', e)
    dem = 0
    for i in range(5, len(s)):
        for c in bech32.CHU:
            if c != s[i]:
                try: bech32.giai(s[:i] + c + s[i + 1:])
                except ValueError: dem += 1
    ghi(f'  thử mọi lỗi một ký tự: {dem} / {31 * (len(s) - 5)} bị phát hiện')
    os.makedirs(G + '/ket-qua', exist_ok=True); open(G + '/ket-qua/dia_chi.txt', 'w').write('\n'.join(out) + '\n')
