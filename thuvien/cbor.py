"""Mã hóa và giải mã CBOR (RFC 8949), đủ cho giao dịch và khối Cardano. giai() trả thêm vị trí byte để cắt đúng byte gốc."""
import struct
class Tag:
    def __init__(s, so, gt): s.so, s.gt = so, gt
    def __repr__(s): return f'Tag({s.so}, {s.gt!r})'

def dau(loai, n):
    if n < 24: return bytes([loai << 5 | n])
    for k, m in ((1, 24), (2, 25), (4, 26), (8, 27)):
        if n < 256 ** k: return bytes([loai << 5 | m]) + n.to_bytes(k, 'big')
    raise ValueError('số quá lớn')

def ma(x):
    if x is None: return b'\xf6'
    if x is True or x is False: return b'\xf5' if x else b'\xf4'
    if isinstance(x, int): return dau(0, x) if x >= 0 else dau(1, -1 - x)
    if isinstance(x, bytes): return dau(2, len(x)) + x
    if isinstance(x, str): return dau(3, len(x.encode())) + x.encode()
    if isinstance(x, (list, tuple)): return dau(4, len(x)) + b''.join(map(ma, x))
    if isinstance(x, dict): return dau(5, len(x)) + b''.join(ma(k) + ma(v) for k, v in x.items())
    if isinstance(x, Tag): return dau(6, x.so) + ma(x.gt)
    raise TypeError(type(x))

def giai(b, i=0):
    """Giải mã một phần tử ở vị trí i -> (giá trị, vị trí ngay sau)."""
    loai, m = b[i] >> 5, b[i] & 31; i += 1
    if loai == 7:
        if m in (20, 21, 22): return {20: False, 21: True, 22: None}[m], i
        if m in (25, 26, 27): k = 1 << m - 24; return struct.unpack({2: '>e', 4: '>f', 8: '>d'}[k], b[i:i + k])[0], i + k
        raise ValueError('chưa hỗ trợ')
    if m < 24: n = m
    elif m < 28: k = 1 << m - 24; n = int.from_bytes(b[i:i + k], 'big'); i += k
    elif m == 31 and 2 <= loai <= 5: n = None                    # độ dài không xác định
    else: raise ValueError('đầu mục sai')
    if loai == 0: return n, i
    if loai == 1: return -1 - n, i
    if loai == 6: v, i = giai(b, i); return Tag(n, v), i
    if loai in (2, 3) and n is not None:
        if i + n > len(b): raise ValueError('thiếu byte')
        v = b[i:i + n]; return (v if loai == 2 else v.decode()), i + n
    ds = []
    while (len(ds) < n * (2 if loai == 5 else 1)) if n is not None else b[i] != 0xff:
        v, i = giai(b, i); ds.append(v)
    i += n is None
    if loai in (2, 3): return (b'' if loai == 2 else '').join(ds), i
    return (ds if loai == 4 else {(k if not isinstance(k, list) else tuple(k)): v for k, v in zip(ds[::2], ds[1::2])}), i

def cat(b, i=0):
    """Vị trí (đầu, cuối) của từng phần tử trong một mảng có độ dài xác định hoặc không."""
    n = b[i] & 31; i += 1
    if n == 31: n = None
    elif n >= 24: k = 1 << n - 24; n = int.from_bytes(b[i:i + k], 'big'); i += k
    ds = []
    while b[i] != 0xff if n is None else len(ds) < n:
        j = giai(b, i)[1]; ds.append((i, j)); i = j
    return ds
