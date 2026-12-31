"""Phần dùng chung của chương 14: mạng thử ở kỷ nguyên Dijkstra (giao thức 12), giao dịch lồng dựng từ byte CBOR."""
import json, os, re, sys, time
G = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [G, G + '/../thuvien']
import bech32, cbor, ed25519 as ed, plutus, uplc
from gd import H, h224, hat, tap, vao, goi, ma_gd, gon as _gon
from mang import Mang, Loi
from plutus import kb, bam_kb, dc_kb, toan_ven, tai_dung, doi_so
ADA = 10**6
os.environ.update(HESO='0.5', K='5', NUT='1', DIJKSTRA='1', THAMSO=json.dumps({'minFeeA': 44, 'minFeeB': 155381, 'keyDeposit': 2 * ADA}))
plutus.NN['PlutusV4'] = 4; plutus.KHOA_NC[4] = 8                                                                          # ngôn ngữ mới của kỷ nguyên
VAO, RA, PHI, HAN, CC, RUT, DUC, GUARD, CON, GUARD_CAN, GUI, KHOANG, KHOANG_DAU = 0, 1, 2, 3, 4, 5, 9, 14, 23, 24, 25, 26, 27    # số khóa trong thân giao dịch

class Khoa:
    """Khóa sinh từ một nhãn; dùng cho mạng thử."""
    def __init__(s, nhan=None, tep=None): s.hat = hat(tep) if tep else H(b'ch14 ' + nhan.encode()); s.h = h224(ed.khoa_cong_khai(s.hat))
    cred = property(lambda s: [0, s.h]); dc = property(lambda s: b'\x60' + s.h); tk = property(lambda s: b'\xe0' + s.h)     # địa chỉ enterprise, tài khoản
    chinh = property(lambda s: [0, s.h]); chinh_sach = property(lambda s: h224(b'\x00' + cbor.ma(s.chinh)))                   # kịch bản gốc: cần chữ ký của khóa này

def nc_kb(rdm, mh, kbs=(), dat=None, nn=None):
    """(nhân chứng, mã toàn vẹn) cho một mức có kịch bản; rdm: {(loại, chỉ số): [dữ liệu, [mem, cpu]]}."""
    w = {plutus.KHOA_NC[n]: tap([b for m, b in kbs if m == n]) for n in {m for m, _ in kbs}}
    if dat: w[4] = tap(dat)
    if rdm: w[5] = rdm
    return w, toan_ven(rdm, w.get(4), sorted({m for m, _ in kbs}) if nn is None else nn, mh)
def con(than, khoa=(), nc=None):
    """Giao dịch con: [thân, nhân chứng, phụ]; ký trên băm của chính thân con."""
    w = dict(nc or {})
    if khoa: w[0] = tap([ed.khoa_cong_khai(k.hat), ed.ky(k.hat, H(cbor.ma(than)))] for k in khoa)
    return [than, w, None]
def ma_con(c): return H(cbor.ma(c[0])).hex()
def gon(e):
    s = re.sub(r'\s+', ' ', str(e)).split(' CallStack')[0].split('(DijkstraApplyTxError ')[-1]; s = _gon(s)
    return s

class Mang14(Mang):
    def tx(s, *a, **k): return s.cli('dijkstra', 'transaction', *a, **k)
    def gui14(s, b, cho=True):
        """Gửi byte giao dịch -> mã; ném Loi khi nút từ chối."""
        t = f'{s.d}/gd.tx'; json.dump({'type': 'Tx DijkstraEra', 'description': '', 'cborHex': b.hex()}, open(t, 'w')); m = ma_gd(b)
        if cho: s.gui(t, m)
        else: s.tx('submit', '--tx-file', t)
        return m
    def xem(s, *vao): return s.utxo(*vao)
    def dinh(s): return s.cli('query', 'tip', js=True)
    def mo_hinh(s): return s.cli('dijkstra', 'query', 'protocol-parameters', js=True)['costModels']
    def vi_dau(s, ra, cc=(), khoa=(), coc=0, duc=None, nc=None, phi=400000):
        """Giao dịch chuẩn bị: ví 1 của mạng thử trả các đầu ra ra (từ chỉ số 1), tiền thừa ở chỉ số 0."""
        e = s.tien(1); A = s.utxo(e)[e]['value']['lovelace']; v = bech32.giai(s.vi[1])[1]; q = lambda x: x if isinstance(x, int) else x[0]
        t = {VAO: tap([vao(e)]), RA: [[v, A - sum(q(x) for _, x in ra) - coc - phi]] + [[d, x] for d, x in ra], PHI: phi}
        if cc: t[CC] = tap(cc)
        if duc: t[DUC] = duc
        return s.gui14(goi(t, [hat(s.khoa(1)), *(k.hat for k in khoa)], nc))

def ten_loi(e):
    """Tên các lỗi ở lá của cây PredicateFailure trong thông báo từ chối."""
    s = str(e)
    if 'BearerClosed' in s: return ['BearerClosed']
    m = re.search(r'DeserialiseFailure \d+ \\?"(.*?)\\?"\)', s)
    if m: return ['DeserialiseFailure: ' + re.sub(r'.*: ', '', m[1])]
    s = re.sub(r'".*?(?<!\\)"', '', s.replace('\\"', '')); ds = []
    BO = r'Dijkstra\w+Failure|SubLedgerFailure|SubUtx\w*Failure|SubEntitiesFailure|UtxoFailure|UtxosFailure|LedgerFailure|CertsFailure|CollectErrors|BadTranslation|\w*ApplyTxError|ShelleyTxValidationError|ShelleyBasedEraDijkstra'
    for x in re.split(r'LedgerFailure \((?=Dijkstra)', s)[1:]:
        for t in re.findall(r'\(?([A-Z]\w+)', x):
            if not re.fullmatch(BO, t): ds.append(t); break
    return ds

class Ghi:
    """In ra màn hình và ghi vào ket-qua/<tên>.txt."""
    def __init__(s, ten): s.f = open(f'{G}/ket-qua/{ten}.txt', 'w'); s.dung = s.tong = 0
    def __call__(s, *a): print(*a, flush=True); print(*a, file=s.f, flush=True)
    def thu(s, m, nhan, doan, b, cho=True, sau=None):
        """Gửi b, so phản ứng của nút với dự đoán doan (None: nhận). -> mã giao dịch hoặc lỗi"""
        try: r = m.gui14(b, cho=cho); kq = None; chu = f'NHẬN, {len(b)} byte' + (sau() if sau else '')
        except Loi as e: r = e; kq = ten_loi(e); chu = ' + '.join(kq)
        ok = kq is None if doan is None else kq is not None and kq == ([doan] if isinstance(doan, str) else list(doan)); s.tong += 1; s.dung += ok
        s(f'{nhan:<58} {chu}' + ('' if ok else f'   [KHÁC DỰ ĐOÁN: {doan}]')); return r
    def het(s): s(f'\n{s.dung}/{s.tong} phép thử đúng dự đoán'); s.f.close()

def ngu_canh(e):
    """ScriptContext của PlutusV4 mà nút kèm trong lỗi FailedUnexpectedly -> Data."""
    import base64
    b = base64.b64decode(re.findall(r'"([A-Za-z0-9+/]{200,}={0,2})"', str(e))[0]); i, j = cbor.cat(b)[2]; return uplc.giai_data(b[i:j])
def in_data(d):
    """In Data gọn: chuỗi byte lấy 8 ký tự hex đầu."""
    t = d[0]
    if t in 'BI': return ((d[1].hex()[:8] + '…' if d[1] else '""') if t == 'B' else str(d[1]))
    if t == 'Constr': return f'Constr {d[1]}[' + ', '.join(map(in_data, d[2])) + ']'
    if t == 'List': return '[' + ', '.join(map(in_data, d[1])) + ']'
    return '{' + ', '.join(in_data(a) + ': ' + in_data(b) for a, b in d[1]) + '}'
