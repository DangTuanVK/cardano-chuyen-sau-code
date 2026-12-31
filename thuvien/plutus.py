"""Giao dịch chạy kịch bản Plutus, dựng từ byte: mã toàn vẹn kịch bản, redeemer, địa chỉ kịch bản, đọc lỗi của nút."""
import base64, os, re, sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)) + '/../ch05']
import cbor, uplc
from gd import H, h224, tap, goi

NN = {'PlutusV1': 1, 'PlutusV2': 2, 'PlutusV3': 3}                              # tên ngôn ngữ -> byte tiền tố khi băm
KHOA_NC = {1: 3, 2: 6, 3: 7}                                                    # ngôn ngữ -> khóa trong phần nhân chứng
def kb(vb, pb=None, nn=3): return nn, cbor.ma(uplc.ma(pb or ((1, 1, 0) if nn == 3 else (1, 0, 0)), uplc.doc_hang(vb)))   # văn bản UPLC -> (ngôn ngữ, byte)
def bam_kb(k): return h224(bytes([k[0]]) + k[1])
def dc_kb(k): return b'\x70' + bam_kb(k)                                        # địa chỉ mạng thử, không có phần ủy quyền

def goc_ngon_ngu(ds, mh):
    """Phần 'language views' của mã toàn vẹn: V1 bọc hai lần, danh sách không xác định độ dài; V2, V3 mảng thường; khóa xếp ngắn trước."""
    ra = []
    for n in ds:
        gia = mh[f'PlutusV{n}']
        ra.append((b'\x41\x00', cbor.ma(b'\x9f' + b''.join(map(cbor.ma, gia)) + b'\xff')) if n == 1 else (cbor.ma(n - 1), cbor.ma(list(gia))))
    return cbor.dau(5, len(ra)) + b''.join(k + v for k, v in sorted(ra, key=lambda x: (len(x[0]), x[0])))
def toan_ven(rdm, dat, ds, mh): return H(cbor.ma(rdm) + (cbor.ma(dat) if dat is not None else b'') + goc_ngon_ngu(ds, mh))

def goi_kb(than, khoa, mh, rdm, kbs=(), dat=None, nn=None, hop_le=True, nc=None, tv=None, phu=None):
    """than: thân; rdm: {(loại, chỉ số): [dữ liệu, [mem, cpu]]}; kbs: kịch bản đính kèm; dat: danh sách datum đính kèm; nn: ngôn ngữ được dùng."""
    w = {KHOA_NC[n]: tap([b for m, b in kbs if m == n]) for n in {m for m, _ in kbs}}
    if dat: w[4] = tap(dat)
    if rdm: w[5] = rdm
    nn = sorted({m for m, _ in kbs}) if nn is None else nn
    t = {**than, 11: tv or toan_ven(rdm, w.get(4), nn, mh)}
    return goi(t, khoa, {**w, **(nc or {})}, phu=phu, hop_le=hop_le)

def phi_kb(rdm, gia):
    """Phần phí của đơn vị thực thi, làm tròn lên."""
    from fractions import Fraction as Q; import math
    return math.ceil(sum(Q(str(gia['priceMemory'])) * v[1][0] + Q(str(gia['priceSteps'])) * v[1][1] for v in rdm.values()))

def tai_dung(e):
    """Lấy PlutusWithContext mà nút kèm trong lỗi FailedUnexpectedly -> [phiên bản, [ngôn ngữ, byte], đối số, [mem, cpu], mô hình chi phí]."""
    ds = [x for x in re.findall(r'"([A-Za-z0-9+/]{200,}={0,2})"', str(e))]
    return cbor.giai(base64.b64decode(ds[0]))[0] if ds else None
def doi_so(e):
    """Các đối số Data của kịch bản, đọc từ byte gốc mà nút trả về."""
    b = base64.b64decode(re.findall(r'"([A-Za-z0-9+/]{200,}={0,2})"', str(e))[0]); i, j = cbor.cat(b)[2]; a = b[i:j]
    return [uplc.giai_data(a)] if b[cbor.cat(b)[1][0]:cbor.cat(b)[1][0] + 2] == b'\x82\x02' else [uplc.giai_data(a[x:y]) for x, y in cbor.cat(a)]
