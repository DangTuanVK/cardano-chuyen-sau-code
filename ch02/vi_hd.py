#!/usr/bin/env python3
"""Ví HD: câu ghi nhớ BIP-39 -> khóa gốc Icarus (CIP-0003) -> đường dẫn CIP-1852 -> địa chỉ.
Đối chiếu vectơ của CIP-0003 và cardano-cli key derive-from-mnemonic.
Cần danh sách từ BIP-39: curl -o bip39-english.txt https://raw.githubusercontent.com/bitcoin/bips/master/bip-0039/english.txt
Chạy: python3 vi_hd.py  -> ket-qua/vi_hd.txt (cardano-cli phải có trên PATH)"""
import hashlib, hmac, os, subprocess, sys, tempfile
G = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [G, G + '/../thuvien']
import bech32, ed25519 as ed
from dia_chi import ma_hoa, h224
out = []; CUNG = 1 << 31
def ghi(*a): s = ' '.join(map(str, a)); print(s); out.append(s)
def F(c, *m): return hmac.new(c, b''.join(m), hashlib.sha512).digest()

def entropy(cau):
    """Câu ghi nhớ -> entropy, có kiểm phần tổng kiểm SHA-256 của BIP-39."""
    tu = open(G + '/bip39-english.txt').read().split(); w = cau.split(); n = 0
    for x in w: n = n << 11 | tu.index(x)
    k = len(w) // 3; e = (n >> k).to_bytes(4 * k, 'big')
    if hashlib.sha256(e).digest()[0] >> 8 - k != n & (1 << k) - 1: raise ValueError('sai tổng kiểm')
    return e

def khoa_goc(e, mat_khau=b''):
    """Khóa gốc Icarus: 96 byte kL || kR || mã chuỗi."""
    d = bytearray(hashlib.pbkdf2_hmac('sha512', mat_khau, e, 4096, 96))
    d[0] &= 0b11111000; d[31] = d[31] & 0b00011111 | 0b01000000
    return bytes(d)

def con(k, i):
    """Dẫn xuất khóa con riêng thứ i của BIP32-Ed25519."""
    kL, kR, c = k[:32], k[32:64], k[64:]; so = i.to_bytes(4, 'little')
    d = kL + kR if i >= CUNG else ed.ma(ed.nhan(ed.le(kL), ed.B))
    Z = F(c, b'\x00' if i >= CUNG else b'\x02', d, so)
    cc = F(c, b'\x01' if i >= CUNG else b'\x03', d, so)[32:]
    l = 8 * ed.le(Z[:28]) + ed.le(kL); r = (ed.le(Z[32:]) + ed.le(kR)) % 2 ** 256
    return l.to_bytes(32, 'little') + r.to_bytes(32, 'little') + cc

def con_cong_khai(A, c, i):
    """Dẫn xuất khóa con công khai, chỉ cho chỉ số không gia cố."""
    so = i.to_bytes(4, 'little'); Z = F(c, b'\x02', A, so)
    return ed.ma(ed.cong(ed.giai(A), ed.nhan(8 * ed.le(Z[:28]), ed.B))), F(c, b'\x03', A, so)[32:]

def duong(k, *ds):
    for i in ds: k = con(k, i)
    return k
def ck(k): return ed.ma(ed.nhan(ed.le(k[:32]), ed.B))

if __name__ == '__main__':
    cau = 'eight country switch draw meat scout mystery blade tip drift useless good keep usage title'
    e = entropy(cau); g = khoa_goc(e)
    ghi('câu ghi nhớ:', cau); ghi('entropy:', e.hex(), f'({8 * len(e)} bit, {len(cau.split())} từ)')
    ghi('khóa gốc khớp CIP-0003 (không mật khẩu):', g.hex() == 'c065afd2832cd8b087c4d9ab7011f481ee1e0721e78ea5dd609f3ab3f156d245d176bd8fd4ec60b4731c3918a2a72a0226c0cd119ec35b47e4d55884667f552a23f7fdcd4a10c6cd2c7393ac61d877873e248f417634aa3d812af327ffe9d620')
    ghi('khóa gốc khớp CIP-0003 (mật khẩu foo)  :', khoa_goc(e, b'foo').hex() == '70531039904019351e1afb361cd1b312a4d0565d4ff9f8062d38acf4b15cce41d7b5738d9c893feea55512a3004acb0d222c35d3e3d5cde943a15a9824cbac59443cf67e589614076ba01e354b1a432e0e6db3b59e37fc56b5fb0222970a010e')
    tk = duong(g, 1852 | CUNG, 1815 | CUNG, CUNG); chi = duong(tk, 0, 0); uy = duong(tk, 2, 0)
    for t, k in (("m/1852'/1815'/0'", tk), ("m/1852'/1815'/0'/0/0", chi), ("m/1852'/1815'/0'/2/0", uy)): ghi(f'{t:<22} A = {ck(k).hex()}')
    A, c = con_cong_khai(*con_cong_khai(ck(tk), tk[64:], 0), 0)
    ghi('nhánh công khai cho cùng khóa .../0/0:', A == ck(chi) and c == chi[64:])
    s = ed.ky_mo_rong(ed.le(chi[:32]), chi[32:64], b'cardano'); ghi('chữ ký bằng khóa con kiểm được bằng Ed25519 thường:', ed.kiem(ck(chi), b'cardano', s))
    for i in range(3):
        ghi(f'địa chỉ {i}:', bech32.ma('addr', ma_hoa(1, h224(ck(duong(tk, 0, i))), h224(ck(uy)))))
    ghi('địa chỉ phần thưởng:', bech32.ma('stake', ma_hoa(1, None, h224(ck(uy)))))
    with tempfile.TemporaryDirectory() as d:
        open(d + '/m', 'w').write(cau)
        for t, lc, k in (('chi trả', ['--payment-key-with-number', '0'], chi), ('ủy quyền', ['--stake-key-with-number', '0'], uy),
                         ('DRep', ['--drep-key'], duong(tk, 3, 0)), ('ủy ban, khóa lạnh', ['--cc-cold-key'], duong(tk, 4, 0)), ('ủy ban, khóa nóng', ['--cc-hot-key'], duong(tk, 5, 0))):
            subprocess.run(['cardano-cli', 'key', 'derive-from-mnemonic', '--key-output-bech32', *lc, '--account-number', '0', '--mnemonic-from-file', d + '/m', '--signing-key-file', d + '/k'], check=True, capture_output=True)
            h, b = bech32.giai(open(d + '/k').read().strip()); ghi(f'cardano-cli, khóa {t}: tiền tố {h}, {len(b)} byte, khớp {b == k[:64] + ck(k) + k[64:]}')
    lo = duong(tk, 0)                                       # khóa cha công khai (A, c) và một khóa con riêng bị lộ
    Z = F(lo[64:], b'\x02', ck(lo), bytes(4)); cha = ed.le(chi[:32]) - 8 * ed.le(Z[:28])
    ghi('từ khóa con riêng chỉ số 0 và (A, c) của cha tính lại được kL của cha:', cha == ed.le(lo[:32]))
    os.makedirs(G + '/ket-qua', exist_ok=True); open(G + '/ket-qua/vi_hd.txt', 'w').write('\n'.join(out) + '\n')
