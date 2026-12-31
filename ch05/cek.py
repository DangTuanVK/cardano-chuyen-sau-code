"""Máy CEK cho UPLC theo Hình 2.10 của đặc tả, kèm mô hình chi phí và cách trừ ngân sách của bản Haskell (Cek/Internal.hs).

Trạng thái: ('tính', ngăn xếp, môi trường, hạng) | ('trả', ngăn xếp, giá trị) | ('dừng', giá trị). Ngăn xếp và môi trường là danh sách liên kết.
Giá trị: ('con', kiểu, v) ('delay', M, env) ('lam', tên, M, env) ('constr', i, [V]) ('builtin', tên, số force đã nhận, [V])
52 hàm dựng sẵn của lô 1 và 2; hàm khác ném ChuaHoTro. Chi phí lấy ở mo_hinh_v3.json (mạng chính, PlutusV3, giao thức 11)."""
import hashlib, json, os, sys
G = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [G, G + '/../thuvien']
from uplc import ma_data, bo_ten, in_hang, in_hs, dong, ChuaHoTro
import ed25519
MH = json.load(open(G + '/mo_hinh_v3.json')); CP = MH['ham']
class LoiChay(Exception): pass
class HetNganSach(LoiChay): pass

# ---------------------------------------------------------------- hàm dựng sẵn: (số force, kiểu đối số, cách tính)
def loi(s): raise LoiChay(s)
def chia(tat):
    def f(a, b):
        if b == 0: loi('chia cho 0')
        q, r = divmod(a, b)                          # Python làm tròn về âm vô cùng, như div và mod của Haskell
        if tat in ('quot', 'rem') and r and (a < 0) != (b < 0): q, r = q + 1, r - b
        return ('integer', q if tat in ('div', 'quot') else r)
    return f
def nguyen(f): return lambda a, b: ('integer', f(a, b))
def dung(f): return lambda *a: ('bool', f(*a))
def data(nhan): return lambda d: d if d[0] == nhan else loi('Data không có dạng ' + nhan)
def utf8(b):
    try: return ('string', b.decode())
    except UnicodeDecodeError: loi('không phải UTF-8')
def cat_byte(i, n, b): i, n = max(i, 0), max(n, 0); return ('bytestring', b[i:i + n])
def chu_ky(k, m, s): return ('bool', ed25519.kiem(k, m, s)) if len(k) == 32 and len(s) == 64 else loi('khóa hoặc chữ ký sai độ dài')
def bam(ten, **k): return lambda b: ('bytestring', hashlib.new(ten, b, **k).digest())
def dat_dau(c, ds):
    if ds[1] != ('list', c[1]): loi('mkCons: kiểu phần tử không khớp')
    return (ds[1], [c[2]] + ds[2])
def con_dau(ds): return (ds[1][1], ds[2][0]) if ds[2] else loi('danh sách rỗng')
def con_duoi(ds): return (ds[1], ds[2][1:]) if ds[2] else loi('danh sách rỗng')
LD, LP = ('list', 'data'), ('list', ('pair', 'data', 'data')); Z, B, S, U, L, D = 'integer', 'bytestring', 'string', 'unit', 'bool', 'data'
BANG = {  # '*' nhận mọi giá trị; '[]' và '(,)' nhận hằng danh sách hoặc hằng cặp bất kỳ; '#' nhận hằng bất kỳ
    'addInteger': (0, [Z, Z], nguyen(lambda a, b: a + b)), 'subtractInteger': (0, [Z, Z], nguyen(lambda a, b: a - b)), 'multiplyInteger': (0, [Z, Z], nguyen(lambda a, b: a * b)),
    'divideInteger': (0, [Z, Z], chia('div')), 'modInteger': (0, [Z, Z], chia('mod')), 'quotientInteger': (0, [Z, Z], chia('quot')), 'remainderInteger': (0, [Z, Z], chia('rem')),
    'equalsInteger': (0, [Z, Z], dung(lambda a, b: a == b)), 'lessThanInteger': (0, [Z, Z], dung(lambda a, b: a < b)), 'lessThanEqualsInteger': (0, [Z, Z], dung(lambda a, b: a <= b)),
    'appendByteString': (0, [B, B], lambda a, b: (B, a + b)), 'consByteString': (0, [Z, B], lambda n, b: (B, bytes([n]) + b) if 0 <= n < 256 else loi('byte ngoài 0..255')),
    'sliceByteString': (0, [Z, Z, B], cat_byte), 'lengthOfByteString': (0, [B], lambda b: (Z, len(b))), 'indexByteString': (0, [B, Z], lambda b, i: (Z, b[i]) if 0 <= i < len(b) else loi('chỉ số ngoài chuỗi')),
    'equalsByteString': (0, [B, B], dung(lambda a, b: a == b)), 'lessThanByteString': (0, [B, B], dung(lambda a, b: a < b)), 'lessThanEqualsByteString': (0, [B, B], dung(lambda a, b: a <= b)),
    'sha2_256': (0, [B], bam('sha256')), 'sha3_256': (0, [B], bam('sha3_256')), 'blake2b_256': (0, [B], lambda b: (B, hashlib.blake2b(b, digest_size=32).digest())),
    'verifyEd25519Signature': (0, [B, B, B], chu_ky), 'appendString': (0, [S, S], lambda a, b: (S, a + b)), 'equalsString': (0, [S, S], dung(lambda a, b: a == b)),
    'encodeUtf8': (0, [S], lambda s: (B, s.encode())), 'decodeUtf8': (0, [B], utf8), 'ifThenElse': (1, [L, '*', '*'], lambda b, x, y: x if b else y), 'chooseUnit': (1, [U, '*'], lambda _, x: x),
    'trace': (1, [S, '*'], lambda s, x: x), 'fstPair': (2, ['(,)'], lambda p: (p[1][1], p[2][0])), 'sndPair': (2, ['(,)'], lambda p: (p[1][2], p[2][1])),
    'chooseList': (2, ['[]', '*', '*'], lambda l, x, y: y if l[2] else x), 'mkCons': (1, ['#', '[]'], dat_dau), 'headList': (1, ['[]'], con_dau), 'tailList': (1, ['[]'], con_duoi), 'nullList': (1, ['[]'], lambda l: (L, not l[2])),
    'chooseData': (1, [D, '*', '*', '*', '*', '*'], lambda d, *a: a[('Constr', 'Map', 'List', 'I', 'B').index(d[0])]), 'constrData': (0, [Z, LD], lambda i, l: (D, ('Constr', i, l)) if 0 <= i < 1 << 64 else loi('thẻ ngoài 64 bit')),
    'mapData': (0, [LP], lambda l: (D, ('Map', l))), 'listData': (0, [LD], lambda l: (D, ('List', l))), 'iData': (0, [Z], lambda n: (D, ('I', n))), 'bData': (0, [B], lambda b: (D, ('B', b))),
    'unConstrData': (0, [D], lambda d: (('pair', Z, LD), data('Constr')(d)[1:])), 'unMapData': (0, [D], lambda d: (LP, data('Map')(d)[1])), 'unListData': (0, [D], lambda d: (LD, data('List')(d)[1])),
    'unIData': (0, [D], lambda d: (Z, data('I')(d)[1])), 'unBData': (0, [D], lambda d: (B, data('B')(d)[1])), 'equalsData': (0, [D, D], dung(lambda a, b: a == b)),
    'mkPairData': (0, [D, D], lambda a, b: (('pair', D, D), (a, b))), 'mkNilData': (0, [U], lambda _: (LD, [])), 'mkNilPairData': (0, [U], lambda _: (LP, [])), 'serialiseData': (0, [D], lambda d: (B, ma_data(d))),
}
def ep(can, v):
    """Ép giá trị máy về đối số của hàm; sai kiểu là lỗi thực thi."""
    if can == '*': return v
    if v[0] != 'con': loi('cần hằng, gặp ' + v[0])
    if can == '#': return v
    if can in ('[]', '(,)'): return v if v[1][0] == {'[]': 'list', '(,)': 'pair'}[can] else loi('sai kiểu hằng')
    return v[2] if v[1] == can else loi('sai kiểu hằng')

# ---------------------------------------------------------------- kích thước và chi phí
def co_nguyen(n): return max(0, abs(n).bit_length() - 1) // 64 + 1
def co_byte(b): return max(0, len(b) - 1) // 8 + 1
def co_data(d):
    k = d[0]
    return 4 + (co_nguyen(d[1]) if k == 'I' else co_byte(d[1]) if k == 'B' else sum(co_data(a) + co_data(b) for a, b in d[1]) if k == 'Map' else sum(map(co_data, d[-1])))
def co(v):
    """Kích thước của một giá trị, theo ExMemoryUsage.hs (số từ 64 bit; danh sách tính số phần tử)."""
    if v[0] != 'con': return 1
    k, x = v[1], v[2]
    if k == 'integer': return co_nguyen(x)
    if k == 'bytestring': return co_byte(x)
    if k == 'string': return len(x.encode()) // 4
    if k == 'data': return co_data(x)
    return len(x) if k[0] == 'list' else 1
def gia(m, a):
    """Giá trị một hàm chi phí m = {type, arguments} tại các kích thước a."""
    t, c = m['type'], m['arguments']
    if t == 'constant_cost': return c
    x, y = a[0], a[1] if len(a) > 1 else 0; d = lambda s: c['intercept'] + c['slope'] * s
    if t in ('linear_in_x', 'linear_in_y', 'linear_in_z'): return d(a['xyz'.index(t[-1])])
    if t == 'added_sizes': return d(x + y)
    if t == 'multiplied_sizes': return d(x * y)
    if t == 'min_size': return d(min(x, y))
    if t == 'max_size': return d(max(x, y))
    if t == 'subtracted_sizes': return d(max(c['minimum'], x - y))
    if t == 'linear_on_diagonal': return d(x) if x == y else c['constant']
    if t == 'const_above_diagonal': return c['constant'] if x < y else gia(c['model'], a)
    if t == 'above_and_below_diagonal': return gia(c['model'], (max(x, y), min(x, y)))
    if t == 'quadratic_in_x_and_y': return max(c['minimum'], c['c00'] + c['c10'] * x + c['c01'] * y + c['c20'] * x * x + c['c11'] * x * y + c['c02'] * y * y)
    raise ChuaHoTro('dạng chi phí ' + t)
def gia_ham(f, ds, cp=CP): a = [co(v) for v in ds]; return gia(cp[f]['cpu'], a), gia(cp[f]['memory'], a)

BUOC = {'var': 'Var', 'con': 'Const', 'lam': 'Lam', 'delay': 'Delay', 'force': 'Force', 'app': 'Apply', 'builtin': 'Builtin', 'constr': 'Constr', 'case': 'Case'}
class May:
    """Máy CEK. han = (cpu, mem) hoặc None (chỉ đếm); truot = số bước gộp trước mỗi lần trừ ngân sách."""
    def __init__(s, han=None, truot=200, case_hang=True, case_data=False, cp=CP):
        s.cpu = s.mem = 0; s.han, s.truot, s.case_hang, s.case_data, s.cp = han, truot, case_hang, case_data, cp
        s.dem = dict.fromkeys(BUOC, 0); s.cho = dict.fromkeys(BUOC, 0); s.gop = s.so_tru = 0; s.goi = {}; s.nhat_ky = []
        s.tru(cp['cekStartupCost'])
    def tru(s, c, m=None):
        if m is None: c, m = c['exBudgetCPU'], c['exBudgetMemory']
        s.cpu += c; s.mem += m; s.so_tru += 1
        if s.han and (s.cpu > s.han[0] or s.mem > s.han[1]): raise HetNganSach(f'cpu {s.cpu}, mem {s.mem}')
    def tru_buoc(s):
        """Trừ chi phí các bước đã gộp (spendAccumulatedBudget)."""
        for k, n in s.cho.items():
            if n: c = s.cp[f'cek{BUOC[k]}Cost']; s.cho[k] = 0; s.tru(n * c['exBudgetCPU'], n * c['exBudgetMemory'])
        s.gop = 0
    def ghi_buoc(s, k):
        s.dem[k] += 1; s.cho[k] += 1; s.gop += 1
        if s.gop >= s.truot: s.tru_buoc()

    def goi_ham(s, f, nf, ds):
        """Hàm dựng sẵn f đã nhận nf force và các đối số ds: chờ thêm, hoặc tính chi phí, trừ, sau đó mới chạy."""
        if f not in BANG: raise ChuaHoTro('hàm ' + f)
        can, kieu, lam = BANG[f]
        if nf < can or len(ds) < len(kieu): return ('builtin', f, nf, ds)
        a = [ep(k, v) for k, v in zip(kieu, ds)]; s.goi[f] = s.goi.get(f, 0) + 1
        if f in SO_CHAN and not all(-(1 << 262143) <= v[2] < 1 << 262143 for v in ds if v[1] == Z): loi('số nguyên vượt giới hạn')   # kiểm khi đọc đối số, trước khi trừ chi phí
        s.tru(*gia_ham(f, ds, s.cp))
        if f == 'trace': s.nhat_ky.append(a[0])
        r = lam(*a); return r if r[0] in GT and isinstance(r, tuple) and len(r) > 2 else ('con',) + r

    def buoc(s, tt):
        """Một bước chuyển của Hình 2.10."""
        if tt[0] == 'tính':
            _, ng, env, m = tt; c = m[0]
            if c == 'error': loi('gặp (error)')
            s.ghi_buoc(c)
            if c == 'var':
                for _ in range(m[1] - 1): env = env[1]
                return ('trả', ng, env[0])
            if c == 'con': return ('trả', ng, m)
            if c == 'lam': return ('trả', ng, ('lam', m[1], m[2], env))
            if c == 'delay': return ('trả', ng, ('delay', m[1], env))
            if c == 'builtin': return ('trả', ng, s.goi_ham(m[1], 0, []))
            if c == 'force': return ('tính', (('force',), ng), env, m[1])
            if c == 'app': return ('tính', (('áp_hạng', m[2], env), ng), env, m[1])
            if c == 'case': return ('tính', (('case', m[2], env), ng), env, m[1])
            if not m[2]: return ('trả', ng, ('constr', m[1], []))
            return ('tính', (('constr', m[1], [], m[2][1:], env), ng), env, m[2][0])
        _, ng, v = tt
        if ng is None: s.tru_buoc(); return ('dừng', v)
        k, ng = ng; c = k[0]
        if c == 'áp_hạng': return ('tính', (('áp_hàm', v), ng), k[2], k[1])          # hàm đã có giá trị, tính đối số
        if c == 'áp_hàm': return s.ap(ng, k[1], v)
        if c == 'áp_giá_trị': return s.ap(ng, v, k[1])
        if c == 'force':
            if v[0] == 'delay': return ('tính', ng, v[2], v[1])
            if v[0] == 'builtin' and v[2] < BANG[v[1]][0]: return ('trả', ng, s.goi_ham(v[1], v[2] + 1, v[3]))
            loi('force một giá trị không bị hoãn')
        if c == 'constr':
            _, i, xong, con, env = k; xong = xong + [v]
            return ('tính', (('constr', i, xong, con[1:], env), ng), env, con[0]) if con else ('trả', ng, ('constr', i, xong))
        nhanh, env = k[1], k[2]                                                       # khung case
        if v[0] == 'constr': i, doi = v[1], v[2]
        elif v[0] == 'con' and s.case_hang: i, doi = s.chon(v, len(nhanh))
        else: loi('case trên giá trị không phải constr')
        if i >= len(nhanh): loi('thiếu nhánh case')
        for x in reversed(doi): ng = (('áp_giá_trị', x), ng)
        return ('tính', ng, env, nhanh[i])
    def ap(s, ng, f, v):
        if f[0] == 'lam': return ('tính', ng, (v, f[3]), f[2])
        if f[0] == 'builtin':
            if f[2] < BANG[f[1]][0]: loi('thiếu force trước đối số')
            if len(f[3]) < len(BANG[f[1]][1]): return ('trả', ng, s.goi_ham(f[1], f[2], f[3] + [v]))
        loi('áp một giá trị không phải hàm')
    def chon(s, v, n):
        """case trên hằng (giao thức 11, Bảng 4.8 của đặc tả): (nhánh, các đối số đẩy cho nhánh)."""
        k, x = v[1], v[2]
        if k == 'unit' and n == 1: return 0, []
        if k == 'bool' and (n == 2 or n == 1 and not x): return int(x), []
        if k == 'integer' and 0 <= x < n: return x, []
        if k[0] == 'list' and n in (1, 2) and (x or n == 2): return (0, [('con', k[1], x[0]), ('con', k, x[1:])]) if x else (1, [])
        if k[0] == 'pair' and n == 1: return 0, [('con', k[1], x[0]), ('con', k[2], x[1])]
        if k == 'data' and s.case_data and x[0] == 'Constr' and x[1] < n: return x[1], [('con', LD, x[2])]
        loi('case trên hằng không hợp lệ')

    def chay(s, m, xem=None):
        tt = ('tính', None, None, m)
        while tt[0] != 'dừng':
            if xem: xem(s, tt)
            tt = s.buoc(tt)
        if xem: xem(s, tt)
        return tt[1]
GT = {'con', 'delay', 'lam', 'constr', 'builtin'}
SO_CHAN = {'addInteger', 'subtractInteger', 'multiplyInteger', 'divideInteger', 'modInteger', 'quotientInteger', 'remainderInteger', 'lessThanInteger', 'lessThanEqualsInteger'}

# ---------------------------------------------------------------- giải nén giá trị thành hạng (Hình 2.11)
def the(m, env, n=0):
    """M@ρ: thay biến tự do của M bằng giá trị trong môi trường; n là số lam đã đi qua."""
    c = m[0]
    if c == 'var':
        if m[1] <= n: return m
        for _ in range(m[1] - n - 1): env = env[1]
        return giai_nen(env[0])
    if c == 'lam': return ('lam', m[1], the(m[2], env, n + 1))
    if c in ('delay', 'force'): return (c, the(m[1], env, n))
    if c == 'app': return (c, the(m[1], env, n), the(m[2], env, n))
    if c == 'constr': return (c, m[1], [the(x, env, n) for x in m[2]])
    if c == 'case': return (c, the(m[1], env, n), [the(x, env, n) for x in m[2]])
    return m
def giai_nen(v):
    if v[0] == 'delay': return ('delay', the(v[1], v[2]))
    if v[0] == 'lam': return ('lam', v[1], the(v[2], v[3], 1))
    if v[0] == 'constr': return ('constr', v[1], [giai_nen(x) for x in v[2]])
    if v[0] == 'builtin':
        m = ('builtin', v[1])
        for _ in range(v[2]): m = ('force', m)
        for x in v[3]: m = ('app', m, giai_nen(x))
        return m
    return v

# ---------------------------------------------------------------- rút gọn theo ngữ cảnh (Hình 2.5 đến 2.7), dùng để đối chiếu
def la_gia_tri(m):
    c = m[0]
    if c in ('con', 'lam', 'delay', 'builtin'): return True
    if c == 'constr': return all(map(la_gia_tri, m[2]))
    return dang_do(m) is not None
def dang_do(m):
    """Hàm dựng sẵn chưa đủ đối số -> (tên, số force, đối số); None nếu m không có dạng này."""
    ds, nf = [], 0
    while m[0] == 'app' and la_gia_tri(m[2]): ds.append(m[2]); m = m[1]
    while m[0] == 'force': nf += 1; m = m[1]
    if m[0] != 'builtin' or m[1] not in BANG: return None
    can, kieu, _ = BANG[m[1]]
    return (m[1], nf, ds[::-1]) if nf <= can and (not ds or nf == can and len(ds) < len(kieu)) else None
def thay(m, v, k=1):
    """[V/x]M với x có chỉ số k; V đóng nên không cần dịch chỉ số của V."""
    c = m[0]
    if c == 'var': return v if m[1] == k else m
    if c == 'lam': return ('lam', m[1], thay(m[2], v, k + 1))
    if c in ('delay', 'force'): return (c, thay(m[1], v, k))
    if c == 'app': return (c, thay(m[1], v, k), thay(m[2], v, k))
    if c == 'constr': return (c, m[1], [thay(x, v, k) for x in m[2]])
    if c == 'case': return (c, thay(m[1], v, k), [thay(x, v, k) for x in m[2]])
    return m
def gt_may(m):
    """Hạng là giá trị (đóng) -> giá trị máy với môi trường rỗng."""
    c = m[0]
    if c == 'con': return m
    if c == 'lam': return ('lam', m[1], m[2], None)
    if c == 'delay': return ('delay', m[1], None)
    if c == 'constr': return ('constr', m[1], [gt_may(x) for x in m[2]])
    f, nf, ds = dang_do(m) if c != 'builtin' else (m[1], 0, []); return ('builtin', f, nf, [gt_may(x) for x in ds])
def rut(m, may):
    """Một bước rút gọn m -> m'; may chỉ dùng để tính hàm dựng sẵn và chọn nhánh. Trả None nếu m là giá trị."""
    if la_gia_tri(m): return None
    c = m[0]
    if c == 'error': loi('gặp (error)')
    if c == 'constr':
        i = next(i for i, x in enumerate(m[2]) if not la_gia_tri(x)); return (c, m[1], m[2][:i] + [rut(m[2][i], may)] + m[2][i + 1:])
    if not la_gia_tri(m[1]): r = rut(m[1], may); return (c, r) + m[2:]
    if c == 'force':
        if m[1][0] == 'delay': return m[1][1]
        r = may.buoc(('trả', (('force',), None), gt_may(m[1]))); return giai_nen(r[2])
    if c == 'app':
        if not la_gia_tri(m[2]): return ('app', m[1], rut(m[2], may))
        if m[1][0] == 'lam': return thay(m[1][2], m[2])
        r = may.ap(None, gt_may(m[1]), gt_may(m[2])); return giai_nen(r[2])
    i, doi = (m[1][1], m[1][2]) if m[1][0] == 'constr' else may.chon(m[1], len(m[2])) if m[1][0] == 'con' else loi('case sai')
    if i >= len(m[2]): loi('thiếu nhánh case')
    r = m[2][i]
    for x in doi: r = ('app', r, x)
    return r
