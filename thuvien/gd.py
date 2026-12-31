"""Dựng, ký và gói một giao dịch Conway từ byte CBOR, không qua cardano-cli."""
import hashlib, json, re
import cbor, ed25519 as ed
def H(b): return hashlib.blake2b(b, digest_size=32).digest()
def h224(b): return hashlib.blake2b(b, digest_size=28).digest()
def hat(tep): return bytes.fromhex(json.load(open(tep))['cborHex'])[2:]        # 5820 + 32 byte hạt giống
def tap(ds): return cbor.Tag(258, list(ds))                                    # tập hợp: thẻ 258
def vao(s): h, i = s.split('#'); return [bytes.fromhex(h), int(i)]             # 'mã#chỉ số' -> TxIn

def goi(than, khoa=(), nc=None, phu=None, hop_le=True):
    """than: ánh xạ số khóa -> giá trị; khoa: các hạt giống; nc: nhân chứng thêm; phu: dữ liệu phụ (byte CBOR)."""
    t = cbor.ma(than); w = dict(nc or {})
    if khoa: w = {0: tap([ed.khoa_cong_khai(k), ed.ky(k, H(t))] for k in khoa), **w}
    return b'\x84' + t + cbor.ma(w) + cbor.ma(hop_le) + (phu if phu is not None else b'\xf6')
def ma_gd(tx): i, j = cbor.cat(tx)[0]; return H(tx[i:j]).hex()
def kich_thuoc(tx): return len(tx) - 1                                          # không tính byte cờ hợp lệ
def ghi_tep(tx, tep): json.dump({'type': 'Tx ConwayEra', 'description': '', 'cborHex': tx.hex()}, open(tep, 'w')); return tep

def bu_phi(dung, a, b, them=0):
    """Tìm phí nhỏ nhất: dung(phí) -> byte giao dịch; lặp tới điểm bất động của f = a * kích thước(f) + b + them."""
    f, buoc = 0, []
    while True:
        n = kich_thuoc(dung(f)); g = a * n + b + them; buoc.append((f, n, g))
        if g <= f: return f, buoc
        f = g
def gon(e):
    """Rút gọn thông báo từ chối của nút."""
    s = re.sub(r'\s+', ' ', str(e)).split(' CallStack')[0].split('(ConwayApplyTxError ')[-1]
    return re.sub(r'([0-9a-f]{8})[0-9a-f]{20,}', r'\1…', s)
