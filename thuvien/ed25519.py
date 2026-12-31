"""Ed25519 (RFC 8032) và ECVRF-ED25519-SHA512-Elligator2 (draft-irtf-cfrg-vrf-03), Python thuần.
Dùng để học: phép tính không chạy trong thời gian hằng, không dùng với khóa thật."""
import hashlib
P = 2**255 - 19
L = 2**252 + 27742317777372353535851937790883648493
D = -121665 * pow(121666, P - 2, P) % P
I = pow(2, (P - 1) // 4, P)
O = (0, 1, 1, 0)

def sha512(*m): return hashlib.sha512(b''.join(m)).digest()
def le(b): return int.from_bytes(b, 'little')

def cong(p, q):
    """Cộng hai điểm ở tọa độ mở rộng (X, Y, Z, T)."""
    a = (p[1] - p[0]) * (q[1] - q[0]) % P; b = (p[1] + p[0]) * (q[1] + q[0]) % P
    c = 2 * p[3] * q[3] * D % P; d = 2 * p[2] * q[2] % P
    e, f, g, h = b - a, d - c, d + c, b + a
    return (e * f % P, g * h % P, f * g % P, e * h % P)

def nhan(k, p):
    r = O
    while k:
        if k & 1: r = cong(r, p)
        p = cong(p, p); k >>= 1
    return r

def tim_x(y, dau):
    u = (y * y - 1) % P; v = (D * y * y + 1) % P
    x = u * pow(v, 3, P) * pow(u * pow(v, 7, P), (P - 5) // 8, P) % P
    if v * x * x % P != u:
        if v * x * x % P != -u % P: raise ValueError('không nằm trên đường cong')
        x = x * I % P
    if x == 0 and dau: raise ValueError('mã hóa không hợp lệ')
    return P - x if x & 1 != dau else x

def giai(b):
    n = le(b); y = n & (1 << 255) - 1
    if y >= P: raise ValueError('mã hóa không chính tắc')
    x = tim_x(y, n >> 255); return (x, y, 1, x * y % P)

def ma(p):
    z = pow(p[2], P - 2, P); x, y = p[0] * z % P, p[1] * z % P
    return (y | (x & 1) << 255).to_bytes(32, 'little')

B = giai((4 * pow(5, P - 2, P) % P).to_bytes(32, 'little'))

def tach(hat):
    """Hạt 32 byte -> (số vô hướng a đã kẹp bit, tiền tố)."""
    h = sha512(hat); a = le(h[:32]) & (1 << 254) - 8 | 1 << 254
    return a, h[32:]

def khoa_cong_khai(hat): return ma(nhan(tach(hat)[0], B))

def ky_mo_rong(a, tien_to, m):
    """Ký bằng khóa mở rộng (a, tiền tố); khóa ví HD chỉ có dạng này."""
    A = ma(nhan(a, B)); r = le(sha512(tien_to, m)) % L
    R = ma(nhan(r, B)); return R + ((r + le(sha512(R, A, m)) * a) % L).to_bytes(32, 'little')

def ky(hat, m): return ky_mo_rong(*tach(hat), m)

def kiem(A, m, s):
    try: pa, pr = giai(A), giai(s[:32])
    except ValueError: return False
    if le(s[32:]) >= L: return False
    return ma(nhan(le(s[32:]), B)) == ma(cong(pr, nhan(le(sha512(s[:32], A, m)) % L, pa)))

# --- ECVRF, suite 0x04 -----------------------------------------------------
def bam_vao_duong_cong(Y, alpha):
    """Elligator2: băm (khóa, thông điệp) thành một điểm thuộc nhóm con cấp L."""
    h = bytearray(sha512(b'\x04\x01', Y, alpha)[:32]); h[31] &= 0x7f; r = le(h) % P
    A = 486662; w = -A * pow(1 + 2 * r * r, P - 2, P) % P
    e = pow(w * (w * w + A * w + 1), (P - 1) // 2, P)
    u = w if e == 1 else (-A - w) % P
    y = (u - 1) * pow(u + 1, P - 2, P) % P
    x = tim_x(y, 0); return nhan(8, (x, y, 1, x * y % P))

def bam_diem(*d): return sha512(b'\x04\x02', *map(ma, d))[:16]

def vrf_chung_minh(hat, alpha):
    x, tien_to = tach(hat); H = bam_vao_duong_cong(ma(nhan(x, B)), alpha)
    G = nhan(x, H); k = le(sha512(tien_to, ma(H))) % L
    c = bam_diem(H, G, nhan(k, B), nhan(k, H))
    return ma(G) + c + ((k + le(c) * x) % L).to_bytes(32, 'little')

def vrf_dau_ra(pi): return sha512(b'\x04\x03', ma(nhan(8, giai(pi[:32]))))

def vrf_kiem(Y, alpha, pi):
    """Trả về đầu ra 64 byte nếu chứng minh đúng, None nếu sai."""
    try: y, G = giai(Y), giai(pi[:32])
    except ValueError: return None
    c, s = le(pi[32:48]), le(pi[48:])
    if s >= L or ma(nhan(8, y)) == ma(O): return None
    H = bam_vao_duong_cong(Y, alpha); am = L * 8 - c
    U = cong(nhan(s, B), nhan(am, y)); V = cong(nhan(s, H), nhan(am, G))
    return vrf_dau_ra(pi) if bam_diem(H, G, U, V) == pi[32:48] else None
