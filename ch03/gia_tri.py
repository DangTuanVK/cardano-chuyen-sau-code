#!/usr/bin/env python3
"""Đại số giá trị đa tài sản, dạng nén CompactValue, min-UTXO, vân tay CIP-0014, nhãn CIP-0067.
Chạy: python3 gia_tri.py  -> ket-qua/gia_tri.txt (cardano-cli phải có trên PATH để đối chiếu)"""
import hashlib, json, os, subprocess, sys
G = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, G + '/../thuvien')
import bech32, cbor
CPB, OV = 4310, 160                       # coinsPerUTxOByte và hằng số 160 byte của babbageMinUTxOValue

class GiaTri:
    """Số lovelace và ánh xạ hai tầng {chính sách: {tên: số lượng}}; không lưu số 0 và ánh xạ rỗng."""
    def __init__(s, ada=0, ts=None):
        s.ada = ada; s.ts = {}
        for p, m in (ts or {}).items():
            m = {t: n for t, n in m.items() if n}
            if m: s.ts[p] = m
    def __add__(s, o):
        ts = {p: dict(m) for p, m in s.ts.items()}
        for p, m in o.ts.items():
            for t, n in m.items(): d = ts.setdefault(p, {}); d[t] = d.get(t, 0) + n
        return GiaTri(s.ada + o.ada, ts)
    def __neg__(s): return GiaTri(-s.ada, {p: {t: -n for t, n in m.items()} for p, m in s.ts.items()})
    def __eq__(s, o): return (s.ada, s.ts) == (o.ada, o.ts)
    def lay(s, p, t): return s.ts.get(p, {}).get(t, 0)
    def khong_am(s): return s.ada >= 0 and all(n >= 0 for m in s.ts.values() for n in m.values())
    def cbor(s):
        thu_tu = lambda d: dict(sorted(d.items(), key=lambda x: (len(x[0]), x[0])))
        return s.ada if not s.ts else [s.ada, {p: thu_tu(m) for p, m in thu_tu(s.ts).items()}]
    def __repr__(s): return f'({s.ada}, ' + str({(p.hex()[:4] if isinstance(p, bytes) else p): {(t.decode() if isinstance(t, bytes) else t): n for t, n in sorted(m.items())} for p, m in s.ts.items()}) + ')'

def nen(ts):
    """Năm vùng A..E của biểu diễn nén trong Value.hs: (danh sách bộ ba, B, C, chuỗi byte). Theo hàm nén: tên giảm dần, mã chính sách tăng dần, không đệm."""
    ba = sorted(((t, p, n) for p, m in sorted(ts.items()) for t, n in m.items()), key=lambda x: x[0], reverse=True)
    cs = sorted({p for _, p, _ in ba}); ten = sorted({t for t, _, _ in ba}, reverse=True)
    d0 = 12 * len(ba); e0 = d0 + 28 * len(cs); E = b''.join(ten); vt = {}; k = e0
    for t in ten: vt[t] = k; k += len(t)
    A = b''.join(n.to_bytes(8, 'little') for _, _, n in ba)
    B = [d0 + 28 * cs.index(p) for _, p, _ in ba]; C = [vt[t] for t, _, _ in ba]
    return ba, B, C, A + b''.join(x.to_bytes(2, 'little') for x in B + C) + b''.join(cs) + E

def dau_ra(dc, v, datum=None, cu=False):
    """CBOR của một đầu ra: dạng ánh xạ (Babbage) hoặc dạng mảng của Shelley/Alonzo (cu=True).
    datum: [0, băm] hoặc [1, Tag(24, byte)]; dạng mảng chỉ chứa được băm."""
    if cu: return cbor.ma([dc, v.cbor()] + ([datum[1]] if datum else []))
    return cbor.ma({0: dc, 1: v.cbor(), **({2: datum} if datum else {})})
def min_utxo(b): return (OV + len(b)) * CPB
def van_tay(p, t): return bech32.ma('asset', hashlib.blake2b(p + t, digest_size=20).digest())
def nhan(so):
    """Tiền tố 4 byte của CIP-0067: 0000 | nhãn 16 bit | CRC-8 | 0000."""
    b = so.to_bytes(2, 'big'); c = 0
    for x in b:
        c ^= x
        for _ in range(8): c = (c << 1 ^ (7 if c & 128 else 0)) & 255
    return (int.from_bytes(b, 'big') << 12 | c << 4).to_bytes(4, 'big')

if __name__ == '__main__':
    out = []
    def ghi(*a): s = ' '.join(map(str, a)); print(s); out.append(s)
    ghi('1. Phép cộng'); P, Q = 'P', 'Q'
    a = GiaTri(5, {P: {'xu': 7, 'mu': 1}}); b = GiaTri(3, {P: {'xu': 2}, Q: {'kiem': 1}}); c = GiaTri(0, {P: {'xu': -9, 'mu': -1}})
    ghi('a =', a); ghi('b =', b); ghi('a + b =', a + b); ghi('c =', c); ghi('a + b + c =', a + b + c)
    ghi('a + (-a) =', a + -a, '| (a+b)+c == a+(b+c):', (a + b) + c == a + (b + c), '| a+b == b+a:', a + b == b + a)

    ghi('\n2. Dạng nén, ví dụ trong chú thích của Value.hs')
    p1, p2 = bytes.fromhex('f820a82c') + bytes(24), bytes.fromhex('a519f84e') + bytes(24)
    ba, B, C, r = nen({p1: {b'Snark': 1, b'Boojum': 1}, p2: {b'': 42}})
    ghi('thứ tự:', [(t.decode(), p.hex()[:8], n) for t, p, n in ba]); ghi('B =', B, 'C =', C, '| dài', len(r), 'byte')
    ghi('trần 44n + 28p <= 65535: một chính sách, n tối đa =', (65535 - 28) // 44, '; mỗi token một chính sách, n tối đa =', 65535 // 72)
    for L in (0, 4, 32):
        n = 0
        while True:
            m = {bytes(28): {(i.to_bytes(4, 'big') * 8)[:L] if L else b'': 1 for i in range(n + 1)}}
            if len(cbor.ma(GiaTri(2 * 10**6, m).cbor())) > 5000 or L == 0 and n == 1: break
            n += 1
        if L: ghi(f'maxValueSize 5000 byte: tên {L} byte, một chính sách, nhiều nhất {n} loại token trong một đầu ra')
    n = 0
    while len(cbor.ma(GiaTri(2 * 10**6, {i.to_bytes(28, 'big'): {b'': 1} for i in range(n + 1)}).cbor())) <= 5000: n += 1
    ghi('maxValueSize 5000 byte: tên rỗng, mỗi token một chính sách, nhiều nhất', n)

    ghi('\n3. min-UTXO: (số byte -> lovelace) dạng ánh xạ, dạng mảng; kết quả của cardano-cli')
    k, s = bytes(range(28)), bytes(range(28, 56)); DN, DC = b'\x61' + k, b'\x01' + k + s; pid = bytes(range(100, 128)); v0 = 10**6
    NFT = b'Token000001'
    tr = [('địa chỉ 29 byte, chỉ ADA', DN, GiaTri(v0), None), ('địa chỉ 57 byte, chỉ ADA', DC, GiaTri(v0), None),
          ('57 byte, 1 token, tên rỗng', DC, GiaTri(v0, {pid: {b'': 1}}), None), ('57 byte, 1 token, tên 11 byte', DC, GiaTri(v0, {pid: {NFT: 1}}), None),
          ('57 byte, 1 token, tên 32 byte, 10^15', DC, GiaTri(v0, {pid: {bytes(range(65, 97)): 10**15}}), None),
          ('57 byte, 10 token cùng chính sách, tên 11 byte', DC, GiaTri(v0, {pid: {b'Token%06d' % i: 1 for i in range(10)}}), None),
          ('57 byte, 10 token khác chính sách, tên 11 byte', DC, GiaTri(v0, {bytes([i]) * 28: {NFT: 1} for i in range(10)}), None),
          ('29 byte, chỉ ADA, băm datum', b'\x71' + k, GiaTri(v0), ('b', bytes(32))), ('29 byte, chỉ ADA, datum trực tiếp 0', b'\x71' + k, GiaTri(v0), ('i', 0))]
    for ten, dc, v, dt in tr:
        dv = None if dt is None else [0, dt[1]] if dt[0] == 'b' else [1, cbor.Tag(24, cbor.ma(dt[1]))]
        b = dau_ra(dc, v, dv); g = None if dt and dt[0] == 'i' else dau_ra(dc, v, dv, cu=True); h = bech32.ma('addr', dc)
        txt = h + f'+{v.ada}' + ''.join(f'+{n} {p.hex()}' + ('.' + t.hex() if t else '') for p, m in v.ts.items() for t, n in m.items())
        cl = subprocess.run(['cardano-cli', 'conway', 'transaction', 'calculate-min-required-utxo', '--protocol-params-file', G + '/tham_so.json', '--tx-out', txt] +
                            ([] if dt is None else ['--tx-out-datum-hash', dt[1].hex()] if dt[0] == 'b' else ['--tx-out-inline-datum-value', json.dumps(dt[1])]), capture_output=True, text=True)
        cl = cl.stdout.split()[-1] if cl.returncode == 0 else cl.stderr
        ghi(f'{ten:<48} {len(b):>4} {min_utxo(b):>8} ', f'{len(g):>4} {min_utxo(g):>8}' if g else f'{"-":>4} {"-":>8}', f' cli {cl}', 'khớp' if str(min_utxo(g or b)) == cl else 'LỆCH')
    ghi('(160 + 67) * 4310 =', 227 * 4310, '; (160 + 39) * 4310 =', 199 * 4310)
    ghi('kích thước đầu ra theo số lovelace:', {x: len(dau_ra(DC, GiaTri(x))) for x in (0, 23, 65535, 65536, 2**32 - 1, 2**32)})

    ghi('\n4. Vân tay CIP-0014')
    for p, t in (('7eae28af2208be856f7a119668ae52a49b73725e326dc16579dcc373', ''), ('1e349c9bdea19fd6c147626a5260bc44b71635f398b67c59881df209', '504154415445')):
        ghi(p[:8] + '…', repr(t), van_tay(bytes.fromhex(p), bytes.fromhex(t)))
    ghi('\n5. Nhãn CIP-0067:', {n: nhan(n).hex() for n in (100, 222, 333, 444)})
    open(G + '/ket-qua/gia_tri.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
