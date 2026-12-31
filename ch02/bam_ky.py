#!/usr/bin/env python3
"""Blake2b, Ed25519 (vectơ RFC 8032), đối chiếu khóa và băm khóa với cardano-cli.
Chạy: python3 bam_ky.py  -> ket-qua/bam_ky.txt (cardano-cli phải có trên PATH)"""
import hashlib, json, os, subprocess, sys, tempfile
G = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, G + '/../thuvien')
import cbor, ed25519 as ed
f = bytes.fromhex; out = []
def ghi(*a): s = ' '.join(map(str, a)); print(s); out.append(s)
def cli(*a): return subprocess.run(['cardano-cli', *a], check=True, capture_output=True, text=True).stdout.strip()
def b2(m, n): return hashlib.blake2b(m, digest_size=n).digest()

ghi('1. Blake2b của ba byte "abc"')
for n in (28, 32, 64): ghi(f'   Blake2b-{8 * n}: {b2(b"abc", n).hex()}')
ghi('   Blake2b-224 là 28 byte đầu của Blake2b-256?', b2(b'abc', 32)[:28] == b2(b'abc', 28))
a, b = b2(b'abc', 32), b2(b'abd', 32)
ghi('   số bit khác nhau giữa băm "abc" và "abd":', sum(bin(x ^ y).count('1') for x, y in zip(a, b)), '/ 256')

ghi('\n2. Ed25519, vectơ TEST 2 của RFC 8032 (thông điệp một byte 72)')
hat, m = f('4ccd089b28ff96da9db6c346ec114e0f5b8a319f35aba624da8cf6ed4fb8a6fb'), f('72')
s0, tt = ed.tach(hat); A = ed.khoa_cong_khai(hat); s = ed.ky(hat, m)
ghi('   A =', A.hex()); ghi('   R =', s[:32].hex()); ghi('   S =', s[32:].hex())
ghi('   khớp RFC 8032:', s.hex() == '92a009a9f0d4cab8720e820b5f642540a2b27b5416503f8fb3762223ebdb69da085ac1e43e15996e458f3613d0f11d8c387b2eaeb4302aeeb00d291612bb0c00')
ghi('   kiểm đúng:', ed.kiem(A, m, s), '| đổi thông điệp:', ed.kiem(A, b's', s))
s2 = s[:32] + (ed.le(s[32:]) + ed.L).to_bytes(32, 'little')
ghi('   thay S bằng S + L:', ed.kiem(A, m, s2), '(điều kiện S < L)')

ghi('\n3. Đối chiếu cardano-cli (khóa sinh mới mỗi lần chạy, chỉ in kết quả so sánh)')
with tempfile.TemporaryDirectory() as d:
    cli('conway', 'address', 'key-gen', '--verification-key-file', d + '/v', '--signing-key-file', d + '/s')
    sk, vk = (cbor.giai(f(json.load(open(d + x))['cborHex']))[0] for x in ('/s', '/v'))
    ghi('   độ dài skey, vkey:', len(sk), len(vk), 'byte; khóa công khai tính lại khớp:', ed.khoa_cong_khai(sk) == vk)
    h = cli('conway', 'address', 'key-hash', '--payment-verification-key-file', d + '/v')
    ghi('   Blake2b-224(vkey) khớp address key-hash:', b2(vk, 28).hex() == h)
os.makedirs(G + '/ket-qua', exist_ok=True); open(G + '/ket-qua/bam_ky.txt', 'w').write('\n'.join(out) + '\n')
