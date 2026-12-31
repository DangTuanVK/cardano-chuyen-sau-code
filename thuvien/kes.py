"""KES dạng tổng (SumKES của cardano-crypto-class) trên Ed25519 và Blake2b-256.
Khóa bí mật tầng 0 là hạt 32 byte; tầng d là bộ (khóa con đang dùng, r1, vk0, vk1)."""
import hashlib, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ed25519 as ed

def H(b): return hashlib.blake2b(b, digest_size=32).digest()

def sinh(hat, d):
    """Sinh khóa có 2^d chu kỳ -> (khóa bí mật ở chu kỳ 0, khóa kiểm tra)."""
    if d == 0: return hat, ed.khoa_cong_khai(hat)
    r0, r1 = H(b'\x01' + hat), H(b'\x02' + hat)
    sk0, vk0 = sinh(r0, d - 1); _, vk1 = sinh(r1, d - 1)
    return (sk0, r1, vk0, vk1), H(vk0 + vk1)

def cap_nhat(sk, t, d):
    """Khóa ở chu kỳ t -> khóa ở chu kỳ t + 1; None khi đã hết chu kỳ."""
    if d == 0: return None
    con, r1, vk0, vk1 = sk; T = 2 ** (d - 1)
    if t + 1 < T: return cap_nhat(con, t, d - 1), r1, vk0, vk1
    if t + 1 == T: return sinh(r1, d - 1)[0], bytes(32), vk0, vk1
    con = cap_nhat(con, t - T, d - 1)
    return con and (con, r1, vk0, vk1)

def ky(sk, t, m, d):
    if d == 0: return ed.ky(sk, m)
    con, _, vk0, vk1 = sk
    return ky(con, t % 2 ** (d - 1), m, d - 1) + vk0 + vk1

def kiem(vk, t, m, s, d):
    if d == 0: return ed.kiem(vk, m, s)
    con, vk0, vk1 = s[:-64], s[-64:-32], s[-32:]; T = 2 ** (d - 1)
    if H(vk0 + vk1) != vk: return False
    return kiem(vk0, t, m, con, d - 1) if t < T else kiem(vk1, t - T, m, con, d - 1)

def xuat(sk):
    return sk if isinstance(sk, bytes) else xuat(sk[0]) + sk[1] + sk[2] + sk[3]
