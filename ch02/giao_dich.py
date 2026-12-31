#!/usr/bin/env python3
"""CBOR của một giao dịch: dựng bằng cardano-cli (không gửi đi), giải mã từng byte, băm, kiểm chữ ký.
Khóa lấy từ câu ghi nhớ thử nghiệm của CIP-0003; đầu vào là giá trị giả định.
Chạy: python3 giao_dich.py  -> ket-qua/giao_dich.txt (cardano-cli phải có trên PATH)"""
import hashlib, json, os, subprocess, sys, tempfile
G = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [G, G + '/../thuvien']
import bech32, cbor, ed25519 as ed
from dia_chi import giai_ma, h224
out = []
def ghi(*a): s = ' '.join(map(str, a)); print(s); out.append(s)
def cli(*a): return subprocess.run(['cardano-cli', *a], check=True, capture_output=True, text=True).stdout.strip()
def H(b): return hashlib.blake2b(b, digest_size=32).digest()
A0 = 'addr1vx2fxv2umyhttkxyxp8x0dlpdt3k6cwng5pxj3jhsydzers66hrl8'
with tempfile.TemporaryDirectory() as d:
    open(d + '/m', 'w').write('eight country switch draw meat scout mystery blade tip drift useless good keep usage title')
    cli('key', 'derive-from-mnemonic', '--payment-key-with-number', '0', '--account-number', '0', '--mnemonic-from-file', d + '/m', '--signing-key-file', d + '/k')
    cli('conway', 'transaction', 'build-raw', '--tx-in', 'ab' * 32 + '#1', '--tx-out', A0 + '+2000000', '--fee', '170000', '--invalid-hereafter', '1000000', '--out-file', d + '/b')
    cli('conway', 'transaction', 'sign', '--tx-body-file', d + '/b', '--signing-key-file', d + '/k', '--mainnet', '--out-file', d + '/t')
    tx = bytes.fromhex(json.load(open(d + '/t'))['cborHex']); ma = cli('conway', 'transaction', 'txid', '--tx-file', d + '/t')
ghi('giao dịch:', len(tx), 'byte'); ghi(tx.hex())
def cay(b, i, sau, nhan=''):
    """In từng đầu mục CBOR: vị trí, byte đầu mục, ý nghĩa."""
    loai = b[i] >> 5; v, j = cbor.giai(b, i); m = b[i] & 31; h = 1 + (0 if m < 24 or m == 31 else 1 << m - 24)
    ten = ['số không âm', 'số âm', 'chuỗi byte', 'chuỗi văn bản', 'mảng', 'ánh xạ', 'thẻ', 'đơn'][loai]
    gt = {0: lambda: v, 2: lambda: f'{len(v)} byte {v[:6].hex()}...', 4: lambda: f'{len(v)} phần tử', 5: lambda: f'{len(v)} cặp', 6: lambda: v.so, 7: lambda: v}[loai]()
    ghi(f'{i:>4}  {"  " * sau}{b[i:i + h].hex():<{12 - 2 * sau if sau < 5 else 2}} {nhan}{ten}: {gt}')
    k = i + h
    if loai == 6: return cay(b, k, sau + 1)
    if loai in (4, 5):
        for u in range(len(v) * (2 if loai == 5 else 1)): k = cay(b, k, sau + 1, ('khóa, ' if u % 2 == 0 else '') if loai == 5 else '')
        return k
    return j
cay(tx, 0, 0)
i, j = cbor.cat(tx)[0]; than = tx[i:j]; than_gt, wit = cbor.giai(tx)[0][:2]
ghi('thân giao dịch:', len(than), 'byte, từ', i, 'tới', j - 1); ghi('H(thân) =', H(than).hex())
ghi('khớp transaction txid:', H(than).hex() in ma)
vk, sig = wit[0].gt[0] if isinstance(wit[0], cbor.Tag) else wit[0][0]
ghi('chữ ký trên H(thân):', ed.kiem(vk, H(than), sig), '| chữ ký trên thân:', ed.kiem(vk, than, sig))
ra = than_gt[1][0]; ghi('đầu ra:', 'địa chỉ kiểu', giai_ma(ra[0] if isinstance(ra, list) else ra[0])[0], '| lovelace', ra[1])
# Cùng giá trị, cách mã hóa khác: mảng đầu ra dùng độ dài không xác định 9f ... ff

vt = than.index(b'\x01\x81') + 1; het = cbor.giai(than, vt)[1]; khac = than[:vt] + b'\x9f' + than[vt + 1:het] + b'\xff' + than[het:]
gion = repr(cbor.giai(khac)[0]) == repr(than_gt)
ghi('\ncách mã hóa thứ hai:', len(khac), 'byte; cùng giá trị:', gion); ghi('H =', H(khac).hex())
ghi('chữ ký cũ còn đúng:', ed.kiem(vk, H(khac), sig))
os.makedirs(G + '/ket-qua', exist_ok=True); open(G + '/ket-qua/giao_dich.txt', 'w').write('\n'.join(out) + '\n')
