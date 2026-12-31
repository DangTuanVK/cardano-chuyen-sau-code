"""Đọc mọi khối từ kho của một nút trong mạng cục bộ và tách header Praos."""
import glob, hashlib, os, sys
G = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, G + '/../thuvien')
import cbor
def H(b): return hashlib.blake2b(b, digest_size=32).digest()

class Dau:
    """Các trường của một header; b là byte của khối kể cả vỏ kỷ nguyên."""
    def __init__(s, b):
        vo = cbor.cat(b); d = cbor.cat(b, vo[1][0]); s.dau = b[d[0][0]:d[0][1]]; s.than = [b[i:j] for i, j in d[1:]]
        i, j = cbor.cat(s.dau)[0]; s.hb = s.dau[i:j]; (x, s.sig) = cbor.giai(s.dau)[0]; s.ma = H(s.dau)
        s.so, s.slot, s.truoc, s.vk, s.vrfvk, (s.beta, s.pi), s.kt, s.bam_than, (s.hot, s.dem, s.c0, s.tau), s.pv = x

def doc_kho(d, nut=1):
    """Mọi khối trong kho bất biến và kho tạm của nút: mã khối -> Dau (kho tạm giữ cả các nhánh)."""
    r = {}; D = f'{d}/node-data/node{nut}/db'
    for t in sorted(glob.glob(D + '/immutable/*.chunk') + glob.glob(D + '/volatile/*.dat')):
        b = open(t, 'rb').read(); i = 0
        while i < len(b):
            try: j = cbor.giai(b, i)[1]
            except (IndexError, ValueError): break          # khối đang được ghi dở ở cuối tệp
            x = Dau(b[i:j]); r[x.ma] = x; i = j
    return r

def chuoi(kho, dinh):
    """Chuỗi từ khối đầu tiên tới dinh."""
    r = []
    while dinh in kho: r.append(kho[dinh]); dinh = kho[dinh].truoc
    return r[::-1]

def khoa_kes(tep, t):
    """Khóa KES cấp 6 trong tệp của cardano-cli (chu kỳ 0), tiến hóa tới chu kỳ t."""
    import json, kes
    def doc(b, d): return b if d == 0 else (doc(b[:-96], d - 1), b[-96:-64], b[-64:-32], b[-32:])
    sk = doc(cbor.giai(bytes.fromhex(json.load(open(tep))['cborHex']))[0], 6)
    for u in range(t): sk = kes.cap_nhat(sk, u, 6)
    return sk
def hat(tep):
    """32 byte hạt của khóa ký Ed25519 hoặc VRF trong tệp của cardano-cli."""
    import json
    return bytes.fromhex(json.load(open(tep))['cborHex'])[2:34]
