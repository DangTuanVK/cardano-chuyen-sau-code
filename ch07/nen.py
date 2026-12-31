"""Phần dùng chung của các chương trình chương 7: kịch bản đã biên dịch, đơn hàng, giao dịch trên mạng cục bộ."""
import datetime, json, os, sys, time
G7 = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [G7, G7 + '/../ch06']
from chung import *
import chung
from cbor import Tag
from fractions import Fraction as Q

class Ghi(chung.Ghi):
    def luu(s): open(f'{G7}/ket-qua/{s.ten}.txt', 'w', encoding='utf-8').write('\n'.join(s.ds) + '\n')

HH = {v['title']: v for v in json.load(open(G7 + '/ky-quy/plutus.json'))['validators']}   # hợp đồng đã biên dịch, theo CIP-0057
BT = {k: (3, bytes.fromhex(v)) for k, v in json.load(open(G7 + '/bien_the.json')).items()}  # các biến thể của ky_quy, xem bien_the.py
def kich_ban(ten): return 3, bytes.fromhex(HH[ten]['compiledCode'])
def ap_tham_so(k, d):
    """Áp một tham số kiểu Data vào kịch bản: [chương trình (con data d)]."""
    p = uplc.giai(cbor.giai(k[1])[0]); t = ('app', p[1], ('con', 'data', uplc.giai_data(cbor.ma(d)))); return k[0], cbor.ma(uplc.ma(p[0], t))

def C(i, *x): return Tag(121 + i, list(x))                                      # Constr i của Data
GIAO, NHAN, TRA_LAI, HUY, KHIEU_NAI, HET_KIEM = (C(i) for i in range(6))
def PHAN_XU(cho_ban): return C(6, C(int(cho_ban)))
CHO, TRANH = C(0), C(2)
def DA_GIAO(t): return C(1, t)
HAT = {n: H(n.encode()) for n in ('An', 'Bình', 'Chi')}                         # khóa cố định của ba bên
import ed25519 as ed
KH = {n: h224(ed.khoa_cong_khai(k)) for n, k in HAT.items()}
VI = {n: b'\x60' + k for n, k in KH.items()}
def don(tt, han, kiem=5000, mua='An', ban='Bình'): return C(0, KH[mua], KH[ban], KH['Chi'], han, kiem, tt)
def tc(v): h, i = v; return C(0, h, i)                                          # OutputReference của V3
def dt(x): return [1, Tag(24, cbor.ma(x))]                                      # datum gắn trực tiếp

class San(Ban):
    """Bàn thử: ví ngoài cuộc (Mai) trả phí và thế chấp; slot <-> mili giây POSIX."""
    def __init__(s, m):
        super().__init__(m); doc = lambda t: json.load(open(f'{m.d}/{t}-genesis.json'))
        a, _, le = doc('shelley')['systemStart'].rstrip('Z').partition('.')
        s.t0, s.dai = int(datetime.datetime.fromisoformat(a + '+00:00').timestamp()) + Q('0.' + (le or '0')), Q(str(doc('shelley')['slotLength']))
        s.lech = doc('byron')['startTime'] * 1000 - int(s.t0 * 1000)               # cardano-cli lấy gốc thời gian ở genesis Byron (tròn giây), sổ cái lấy ở genesis Shelley
    def gio(s, slot): return int((s.t0 + slot * s.dai) * 1000)                    # cắt phần lẻ dưới mili giây như sổ cái
    def slot(s): return s.m.cli('query', 'tip', js=True)['slot']
    def tx(s, vao_kb, ra, phi=ADA, khoang=None, ky=(), kbs=(), them=None, du=(5000000, 2000000000), rdm_them=None, vi=None):
        """vao_kb: [(TxIn, redeemer)]; ra: đầu ra; khoang: (slot đầu, slot cuối); ky: tên các bên ký; vi: (TxIn, số lovelace) của Mai."""
        vi = vi or s.lay(); td = sorted([v for v, _ in vao_kb] + [vi[0]]); r = {(0, td.index(v)): [x, list(du)] for v, x in vao_kb}
        t = {0: tap(td), 1: ra, 2: phi, 13: tap([s.tc]), 14: tap([KH[n] for n in ky]), **(them or {})}
        if not ky: del t[14]
        if khoang: t[8], t[3] = khoang
        return goi_kb(t, [s.k] + [HAT[n] for n in ky], s.mh, {**r, **(rdm_them or {})}, kbs)
    def mo(s, ra, so_vi=30, moi=60 * ADA):
        """Một giao dịch tạo mọi đầu ra ra, một đầu ra thế chấp và các đầu ra của Mai -> các TxIn của ra."""
        i = bytes.fromhex(s.chuan_bi(ra + [[s.an, 10 * ADA]] + [[s.an, moi]] * so_vi)); n = len(ra); s.tc = [i, n]; s.kho = [([i, n + 1 + j], moi) for j in range(so_vi)]; return [[i, j] for j in range(n)]
    def lay(s): return s.kho.pop()
    def don_vi(s, t):
        """Đơn vị thực thi do nút tính cho từng kịch bản của giao dịch: [(mem, cpu)]."""
        f = ghi_tep(t, s.m.d + '/tinh'); r = s.m.tx('calculate-plutus-script-cost', 'online', '--tx-file', f, js=True)
        return [(x['executionUnits']['memory'], x['executionUnits']['steps']) for x in r]
    def cho_slot(s, n):
        while s.slot() < n: time.sleep(.2)
