"""Untyped Plutus Core: đọc và in văn bản, mã hóa và giải mã flat (đặc tả Plutus Core, Mục 2.1 và Phụ lục C).

Hạng là bộ (tuple); biến chỉ ghi chỉ số de Bruijn (từ 1), tên của lam chỉ để in:
  ('var', i) ('lam', tên, M) ('app', M, N) ('delay', M) ('force', M) ('con', kiểu, giá trị)
  ('builtin', tên) ('error',) ('constr', i, [M...]) ('case', M, [N...])
Kiểu: 'integer', 'bytestring', ... , ('list', A), ('pair', A, B). Data: ('Constr', i, [..]) ('Map', [(k, v)..]) ('List', [..]) ('I', n) ('B', b)
Chạy trực tiếp: thử ví dụ C.5 của đặc tả."""
import re, sys
sys.setrecursionlimit(100000)
if hasattr(sys, 'set_int_max_str_digits'): sys.set_int_max_str_digits(0)
HAM = """addInteger subtractInteger multiplyInteger divideInteger quotientInteger remainderInteger modInteger equalsInteger lessThanInteger
lessThanEqualsInteger appendByteString consByteString sliceByteString lengthOfByteString indexByteString equalsByteString lessThanByteString
lessThanEqualsByteString sha2_256 sha3_256 blake2b_256 verifyEd25519Signature appendString equalsString encodeUtf8 decodeUtf8 ifThenElse chooseUnit
trace fstPair sndPair chooseList mkCons headList tailList nullList chooseData constrData mapData listData iData bData unConstrData unMapData unListData
unIData unBData equalsData mkPairData mkNilData mkNilPairData serialiseData verifyEcdsaSecp256k1Signature verifySchnorrSecp256k1Signature
bls12_381_G1_add bls12_381_G1_neg bls12_381_G1_scalarMul bls12_381_G1_equal bls12_381_G1_compress bls12_381_G1_uncompress bls12_381_G1_hashToGroup
bls12_381_G2_add bls12_381_G2_neg bls12_381_G2_scalarMul bls12_381_G2_equal bls12_381_G2_compress bls12_381_G2_uncompress bls12_381_G2_hashToGroup
bls12_381_millerLoop bls12_381_mulMlResult bls12_381_finalVerify keccak_256 blake2b_224 integerToByteString byteStringToInteger andByteString
orByteString xorByteString complementByteString readBit writeBits replicateByte shiftByteString rotateByteString countSetBits findFirstSetBit
ripemd_160 expModInteger dropList lengthOfArray listToArray indexArray bls12_381_G1_multiScalarMul bls12_381_G2_multiScalarMul insertCoin lookupCoin
unionValue valueContains valueData unValueData scaleValue multiIndexArray policies assetCount keepPolicies dropPolicies""".split()   # vị trí = thẻ flat 7 bit
SO = {t: i for i, t in enumerate(HAM)}
class LoiDoc(Exception): pass
class ChuaHoTro(Exception): pass
class BienTuDo(Exception): pass

# ---------------------------------------------------------------- văn bản
KY = re.compile(r'''\s+|--[^\n]*|(?P<t>"(?:[^"\\]|\\.)*"|[\[\](),]|0x[0-9a-fA-F]*|\#[0-9a-fA-F]*|`[^`]*`(?:-\d+)?|[+-]?\d+(?:\.\d+)*|[A-Za-z_][\w']*(?:-\d+)?)''')
DON = {'integer', 'bytestring', 'string', 'unit', 'bool', 'data'}
KHAC = {'array', 'value', 'bls12_381_G1_element', 'bls12_381_G2_element', 'bls12_381_mlresult'}
THOAT = {'n': '\n', 't': '\t', 'r': '\r', '\\': '\\', '"': '"', "'": "'", 'a': '\a', 'b': '\b', 'f': '\f', 'v': '\v'}

class Doc:
    def __init__(s, vb):
        vb = re.sub(r'\{-.*?-\}', ' ', vb, flags=re.S); s.tu, i = [], 0
        while i < len(vb):
            m = KY.match(vb, i)
            if not m: raise LoiDoc(f'ký tự lạ {vb[i]!r}')
            if m['t']: s.tu.append(m['t'])
            i = m.end()
        s.i, s.pb = 0, None
    def nhin(s): return s.tu[s.i] if s.i < len(s.tu) else None
    def lay(s, can=None):
        t = s.nhin()
        if t is None or can is not None and t != can: raise LoiDoc(f'cần {can}, gặp {t}')
        s.i += 1; return t
    def nguyen(s):
        t = s.lay()
        if not re.fullmatch(r'[+-]?\d+', t): raise LoiDoc('cần số nguyên')
        return int(t)
    def kieu(s, ngoac=True):
        t = s.lay()
        if t == '(':
            k = s.kieu(False); s.lay(')'); return k
        if t == 'list' and not ngoac: return ('list', s.kieu())
        if t == 'pair' and not ngoac: return ('pair', s.kieu(), s.kieu())
        if t in KHAC: raise ChuaHoTro('kiểu ' + t)
        if t not in DON: raise LoiDoc('kiểu lạ ' + t)
        return t
    def day(s, muc):
        s.lay('['); ds = []
        while s.nhin() != ']':
            if ds: s.lay(',')
            ds.append(muc())
        s.lay(']'); return ds
    def hang_so(s, k, ngoai=False):
        if k == 'integer': return s.nguyen()
        if k == 'bytestring':
            t = s.lay()
            if t[0] != '#' or len(t) % 2 == 0: raise LoiDoc('chuỗi byte sai')
            return bytes.fromhex(t[1:])
        if k == 'string':
            t = s.lay()
            if t[0] != '"': raise LoiDoc('chuỗi ký tự sai')
            def ma(m):
                c = m[1]
                if c in THOAT: return THOAT[c]
                n = int(c[1:], 16) if c[0] == 'x' else int(c[1:], 8) if c[0] == 'o' else int(c) if c.isdigit() else None
                if n is None: raise ChuaHoTro('ký tự thoát \\' + c)
                return '\ufffd' if 0xd800 <= n < 0xe000 else chr(n)
            return re.sub(r'\\(x[0-9a-fA-F]+|o[0-7]+|\d+|[A-Z]+|.)', ma, t[1:-1])
        if k == 'unit': s.lay('('); s.lay(')'); return None
        if k == 'bool':
            t = s.lay()
            if t not in ('True', 'False'): raise LoiDoc('bool sai')
            return t == 'True'
        if k == 'data':
            if ngoai: s.lay('(')
            c = s.lay(); con = lambda: s.hang_so('data')
            if c == 'Constr': d = ('Constr', s.nguyen(), s.day(con))
            elif c == 'List': d = ('List', s.day(con))
            elif c == 'Map': d = ('Map', s.day(lambda: s.hang_so(('pair', 'data', 'data'))))
            elif c == 'I': d = ('I', s.nguyen())
            elif c == 'B': d = ('B', s.hang_so('bytestring'))
            else: raise LoiDoc('data sai')
            if ngoai: s.lay(')')
            return d
        if k[0] == 'list': return s.day(lambda: s.hang_so(k[1]))
        s.lay('('); a = s.hang_so(k[1]); s.lay(','); b = s.hang_so(k[2]); s.lay(')'); return (a, b)
    def hang(s, mt):
        t = s.lay()
        if t == '[':
            m = s.hang(mt); n = 0
            while s.nhin() != ']': m = ('app', m, s.hang(mt)); n += 1
            s.lay(']')
            if not n: raise LoiDoc('phép áp thiếu đối số')
            return m
        if t != '(':
            if not re.match(r"[A-Za-z_`]", t): raise LoiDoc('cần một hạng, gặp ' + t)
            for i, x in enumerate(mt, 1):
                if x == t: return ('var', i)
            return ('var', len(mt) + 1)                                 # biến tự do: chỉ số vượt mọi lam bao ngoài
        c = s.lay()
        if c == 'lam': x = s.lay(); r = ('lam', x, s.hang([x] + mt))
        elif c in ('delay', 'force'): r = (c, s.hang(mt))
        elif c == 'error': r = ('error',)
        elif c == 'builtin':
            f = s.lay()
            if f not in SO: raise LoiDoc('hàm dựng sẵn lạ ' + f)
            r = ('builtin', f)
        elif c == 'con': k = s.kieu(); r = ('con', k, s.hang_so(k, True))
        elif c in ('constr', 'case'):
            if s.pb and s.pb < (1, 1, 0): raise LoiDoc(c + ' chỉ có từ 1.1.0')
            dau = s.nguyen() if c == 'constr' else s.hang(mt)
            if c == 'constr' and not 0 <= dau < 1 << 64: raise LoiDoc('thẻ constr vượt 64 bit')
            ds = []
            while s.nhin() != ')': ds.append(s.hang(mt))
            r = (c, dau, ds)
        else: raise LoiDoc('từ khóa lạ ' + c)
        s.lay(')'); return r

def doc_hang(vb):
    d = Doc(vb); m = d.hang([])
    if d.nhin() is not None: raise LoiDoc('còn thừa ký hiệu')
    return m
def doc(vb):
    """(program v M) -> (phiên bản, hạng)."""
    d = Doc(vb); d.lay('('); d.lay('program'); v = tuple(map(int, d.lay().split('.')))
    if len(v) != 3: raise LoiDoc('phiên bản sai')
    d.pb = v; m = d.hang([]); d.lay(')')
    if d.nhin() is not None: raise LoiDoc('còn thừa ký hiệu')
    return v, m

def in_kieu(k): return k if isinstance(k, str) else '(' + ' '.join([k[0], *map(in_kieu, k[1:])]) + ')'
def in_hs(k, v, ngoai=False):
    if k == 'integer': return str(v)
    if k == 'bytestring': return '#' + v.hex()
    if k == 'string': return '"' + v.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n') + '"'
    if k == 'unit': return '()'
    if k == 'bool': return str(v)
    if k == 'data':
        c = v[0]
        r = {'I': lambda: f'I {v[1]}', 'B': lambda: f'B #{v[1].hex()}', 'List': lambda: 'List ' + in_hs(('list', 'data'), v[1]),
             'Map': lambda: 'Map ' + in_hs(('list', ('pair', 'data', 'data')), v[1]), 'Constr': lambda: f'Constr {v[1]} ' + in_hs(('list', 'data'), v[2])}[c]()
        return f'({r})' if ngoai else r
    if k[0] == 'list': return '[' + ', '.join(in_hs(k[1], x) for x in v) + ']'
    return f'({in_hs(k[1], v[0])}, {in_hs(k[2], v[1])})'
def in_hang(m, ten=()):
    """In hạng; tên trùng được thêm số để không che khuất."""
    c = m[0]
    if c == 'var': return ten[m[1] - 1] if m[1] <= len(ten) else f'?{m[1]}'
    if c == 'lam':
        x = goc = m[1] or 'x'; j = 0
        while x in ten: j += 1; x = f'{goc}{j}'
        return f'(lam {x} {in_hang(m[2], (x,) + tuple(ten))})'
    if c == 'app':
        ds = []
        while m[0] == 'app': ds.append(in_hang(m[2], ten)); m = m[1]
        return '[' + ' '.join([in_hang(m, ten)] + ds[::-1]) + ']'
    if c in ('delay', 'force'): return f'({c} {in_hang(m[1], ten)})'
    if c == 'con': return f'(con {in_kieu(m[1])} {in_hs(m[1], m[2], True)})'
    if c == 'builtin': return f'(builtin {m[1]})'
    if c == 'error': return '(error)'
    if c == 'constr': return '(' + ' '.join(['constr', str(m[1])] + [in_hang(x, ten) for x in m[2]]) + ')'
    return '(' + ' '.join(['case', in_hang(m[1], ten)] + [in_hang(x, ten) for x in m[2]]) + ')'
def bo_ten(m):
    """Thay mọi tên bằng chuỗi rỗng: hai hạng tương đương alpha cho cùng kết quả."""
    c = m[0]
    if c == 'lam': return ('lam', '', bo_ten(m[2]))
    if c in ('delay', 'force'): return (c, bo_ten(m[1]))
    if c == 'app': return ('app', bo_ten(m[1]), bo_ten(m[2]))
    if c == 'constr': return (c, m[1], [bo_ten(x) for x in m[2]])
    if c == 'case': return (c, bo_ten(m[1]), [bo_ten(x) for x in m[2]])
    return m
def con_truc_tiep(m):
    c = m[0]
    return {'lam': lambda: [m[2]], 'app': lambda: [m[1], m[2]], 'delay': lambda: [m[1]], 'force': lambda: [m[1]],
            'constr': lambda: m[2], 'case': lambda: [m[1]] + m[2]}.get(c, lambda: [])()
def dong(m, n=0):
    """Hạng đóng: mọi chỉ số nằm trong [1, số lam bao ngoài] (hàm checkScope của Plutus)."""
    ds = [(m, n)]
    while ds:
        m, n = ds.pop()
        if m[0] == 'var' and not 1 <= m[1] <= n: return False
        ds += [(x, n + (m[0] == 'lam')) for x in con_truc_tiep(m)]
    return True

# ---------------------------------------------------------------- flat
THE = {'var': 0, 'delay': 1, 'lam': 2, 'app': 3, 'con': 4, 'force': 5, 'error': 6, 'builtin': 7, 'constr': 8, 'case': 9}
TEN = {v: k for k, v in THE.items()}
KIEU = ['integer', 'bytestring', 'string', 'unit', 'bool']

class Ghi:
    def __init__(s): s.b = []
    def bit(s, v, n): s.b += [v >> i & 1 for i in range(n - 1, -1, -1)]
    def tu_nhien(s, n):
        while n >= 128: s.bit(128 | n & 127, 8); n >>= 7
        s.bit(n, 8)
    def dem(s): s.b += [0] * (7 - len(s.b) % 8) + [1]
    def byte(s, x):
        s.dem()
        for i in range(0, len(x), 255): k = x[i:i + 255]; s.bit(len(k), 8); s.b += [c >> j & 1 for c in k for j in range(7, -1, -1)]
        s.bit(0, 8)
    def day(s, ds, muc):
        for x in ds: s.bit(1, 1); muc(x)
        s.bit(0, 1)
    def kieu(s, k): return [KIEU.index(k)] if k in KIEU else [8] if k == 'data' else [7, 5] + s.kieu(k[1]) if k[0] == 'list' else [7, 7, 6] + s.kieu(k[1]) + s.kieu(k[2])
    def hs(s, k, v):
        if k == 'integer': s.tu_nhien(2 * v if v >= 0 else -2 * v - 1)
        elif k == 'bytestring': s.byte(v)
        elif k == 'string': s.byte(v.encode())
        elif k == 'unit': pass
        elif k == 'bool': s.bit(v, 1)
        elif k == 'data': s.byte(ma_data(v))
        elif k[0] == 'list': s.day(v, lambda x: s.hs(k[1], x))
        else: s.hs(k[1], v[0]); s.hs(k[2], v[1])
    def hang(s, m):
        c = m[0]; s.bit(THE[c], 4)
        if c == 'var': s.tu_nhien(m[1])
        elif c == 'con': s.day(s.kieu(m[1]), lambda t: s.bit(t, 4)); s.hs(m[1], m[2])
        elif c == 'builtin': s.bit(SO[m[1]], 7)
        elif c == 'constr': s.tu_nhien(m[1]); s.day(m[2], s.hang)
        elif c == 'case': s.hang(m[1]); s.day(m[2], s.hang)
        else:
            for x in con_truc_tiep(m): s.hang(x)
def ma(v, m):
    g = Ghi()
    for x in v: g.tu_nhien(x)
    g.hang(m); g.dem(); return bytes(int(''.join(map(str, g.b[i:i + 8])), 2) for i in range(0, len(g.b), 8))

class Lay:
    def __init__(s, b): s.d, s.i = b, 0
    def bit(s, n):
        v = 0
        for _ in range(n):
            if s.i >= 8 * len(s.d): raise LoiDoc('hết dữ liệu')
            v = v << 1 | s.d[s.i >> 3] >> 7 - (s.i & 7) & 1; s.i += 1
        return v
    def tu_nhien(s):
        n = k = 0
        while True:
            b = s.bit(8); n |= (b & 127) << k; k += 7
            if b < 128: return n
    def dem(s):
        while not s.bit(1): pass
        if s.i % 8: raise LoiDoc('phần đệm sai')
    def byte(s):
        s.dem(); r = b''
        while True:
            n = s.bit(8)
            if n == 0: return r
            i = s.i >> 3
            if i + n > len(s.d): raise LoiDoc('hết dữ liệu')
            r += s.d[i:i + n]; s.i += 8 * n
    def day(s, muc):
        ds = []
        while s.bit(1): ds.append(muc())
        return ds
    def kieu(s, t):
        """Ghép dãy thẻ kiểu; 7 là phép áp kiểu."""
        k = t.pop(0)
        if k != 7: return KIEU[k] if k < 5 else 'data' if k == 8 else 'list' if k == 5 else 'pair' if k == 6 else ('khác', k)
        f = s.kieu(t); a = s.kieu(t)
        return (f, a) if isinstance(f, str) else f + (a,)
    def hs(s, k):
        if k == 'integer': n = s.tu_nhien(); return n >> 1 if n % 2 == 0 else -(n + 1 >> 1)
        if k == 'bytestring': return s.byte()
        if k == 'string': return s.byte().decode()
        if k == 'unit': return None
        if k == 'bool': return bool(s.bit(1))
        if k == 'data': return giai_data(s.byte())
        if k[0] == 'list': return s.day(lambda: s.hs(k[1]))
        if k[0] == 'pair': return (s.hs(k[1]), s.hs(k[2]))
        raise ChuaHoTro(f'kiểu {k}')
    def hang(s):
        t = s.bit(4)
        if t not in TEN: raise LoiDoc(f'thẻ hạng {t}')
        c = TEN[t]
        if c == 'var': return (c, s.tu_nhien())
        if c == 'lam': return (c, 'x', s.hang())
        if c in ('delay', 'force'): return (c, s.hang())
        if c == 'app': f = s.hang(); return (c, f, s.hang())
        if c == 'con': k = s.kieu(s.day(lambda: s.bit(4))); return (c, k, s.hs(k))
        if c == 'error': return (c,)
        if c == 'builtin':
            n = s.bit(7)
            if n >= len(HAM): raise LoiDoc(f'thẻ hàm dựng sẵn {n}')
            return (c, HAM[n])
        dau = s.tu_nhien() if c == 'constr' else s.hang()
        return (c, dau, s.day(s.hang))
def giai(b):
    d = Lay(b); v = tuple(d.tu_nhien() for _ in range(3)); m = d.hang(); d.dem()
    if d.i != 8 * len(b): raise LoiDoc('thừa byte')
    return v, m

# ---------------------------------------------------------------- Data dạng CBOR (đặc tả, Phụ lục B)
def dau(l, n):
    if n < 24: return bytes([l << 5 | n])
    k = next(k for k in (1, 2, 4, 8) if n < 256 ** k); return bytes([l << 5 | {1: 24, 2: 25, 4: 26, 8: 27}[k]]) + n.to_bytes(k, 'big')
def ma_byte(b): return dau(2, len(b)) + b if len(b) <= 64 else b'\x5f' + b''.join(dau(2, len(b[i:i + 64])) + b[i:i + 64] for i in range(0, len(b), 64)) + b'\xff'
def ma_data(d):
    ds = lambda v: b'\x9f' + b''.join(map(ma_data, v)) + b'\xff' if v else b'\x80'
    if d[0] == 'I':
        n = d[1]; a = n if n >= 0 else -1 - n
        return dau(0 if n >= 0 else 1, a) if a < 1 << 64 else (b'\xc2' if n >= 0 else b'\xc3') + ma_byte(a.to_bytes((a.bit_length() + 7) // 8, 'big'))
    if d[0] == 'B': return ma_byte(d[1])
    if d[0] == 'List': return ds(d[1])
    if d[0] == 'Map': return dau(5, len(d[1])) + b''.join(ma_data(k) + ma_data(v) for k, v in d[1])
    i = d[1]
    return dau(6, 121 + i) + ds(d[2]) if 0 <= i < 7 else dau(6, 1280 + i - 7) + ds(d[2]) if 7 <= i < 128 else dau(6, 102) + b'\x82' + ma_data(('I', i)) + ds(d[2])
def giai_data(b):
    def mot(i):
        l, m = b[i] >> 5, b[i] & 31; i += 1
        if m < 24: n = m
        elif m < 28: k = 1 << m - 24; n = int.from_bytes(b[i:i + k], 'big'); i += k
        else: n = None
        def day(i):
            ds = []
            while b[i] != 0xff if n is None else len(ds) < n: x, i = mot(i); ds.append(x)
            return ds, i + (n is None)
        if l == 0: return ('I', n), i
        if l == 1: return ('I', -1 - n), i
        if l == 2:
            if n is not None: return ('B', b[i:i + n]), i + n
            ds, i = day(i); return ('B', b''.join(x[1] for x in ds)), i
        if l == 4: ds, i = day(i); return ('List', ds), i
        if l == 5:
            ds = []
            while b[i] != 0xff if n is None else len(ds) < n: k, i = mot(i); v, i = mot(i); ds.append((k, v))
            return ('Map', ds), i + (n is None)
        x, i = mot(i)
        if n in (2, 3): a = int.from_bytes(x[1], 'big'); return ('I', a if n == 2 else -1 - a), i
        if n == 102: return ('Constr', x[1][0][1], x[1][1][1]), i
        return ('Constr', n - 121 if n < 128 else n - 1280 + 7, x[1]), i
    d, i = mot(0)
    if i != len(b): raise LoiDoc('data thừa byte')
    return d

if __name__ == '__main__':
    vb = '(program 5.0.2 [[(builtin indexByteString) (con bytestring #1a5f783625ee8c)] (con integer 54321)])'
    b = ma(*doc(vb)); print(b.hex(' ')); print('khớp ví dụ C.5 của đặc tả:', b.hex() == '0500023371c911071a5f783625ee8c004838b40181', '; giải mã rồi in lại:', in_hang(giai(b)[1]))
