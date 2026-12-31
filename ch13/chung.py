"""Phần dùng chung của chương 13: mạng thử có ủy ban và DRep, đề xuất, phiếu, chứng chỉ quản trị dựng từ byte, đọc trạng thái quản trị của nút."""
import json, os, re, sys, time
from fractions import Fraction as Q
G = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [G, G + '/../thuvien']
import bech32, cbor, ed25519 as ed
from gd import H, h224, hat, tap, vao, goi, ma_gd, ghi_tep, gon
from mang import Mang, Loi
ADA = 10**6; NGHIN = 1000 * ADA
os.environ.update(HESO='0.5', K='5', NUT='1')
THAMSO = {'rho': 0, 'tau': 1, 'a0': 0, 'nOpt': 10, 'minPoolCost': 170 * ADA, 'keyDeposit': 2 * ADA, 'poolDeposit': 500 * ADA, 'minFeeA': 44, 'minFeeB': 155381}
os.environ['THAMSO'] = json.dumps(THAMSO)

class Khoa:
    """Khóa sinh từ một nhãn; dùng cho mạng thử. Một khóa đóng được mọi vai trò (cổ phần, DRep, khóa lạnh, khóa nóng, pool)."""
    def __init__(s, nhan=None, tep=None): s.nhan, s.hat = nhan, hat(tep) if tep else H(b'ch13 ' + nhan.encode()); s.h = h224(ed.khoa_cong_khai(s.hat))
    cred = property(lambda s: [0, s.h]); tk = property(lambda s: b'\xe0' + s.h); ten = property(lambda s: 'keyHash-' + s.h.hex())
    def dc(s): return b'\x00' + h224(ed.khoa_cong_khai(s.hat_chi())) + s.h             # địa chỉ cơ sở có phần ủy quyền là khóa này
    def hat_chi(s): return H(b'chi' + s.hat)
LANH = [Khoa(f'lanh{i}') for i in range(1, 5)]; NONG = [Khoa(f'nong{i}') for i in range(1, 5)]       # bốn thành viên ủy ban
D1, D2, D3, D4 = DREP = [Khoa(f'drep{i}') for i in range(1, 5)]

# Ngưỡng giống mạng chính (epoch 676); ủy ban bốn người, ngưỡng 2/3, tối thiểu hai người.
NGUONG_DREP = dict(motionNoConfidence=0.67, committeeNormal=0.67, committeeNoConfidence=0.6, updateToConstitution=0.75, hardForkInitiation=0.6, ppNetworkGroup=0.67, ppEconomicGroup=0.67, ppTechnicalGroup=0.67, ppGovGroup=0.75, treasuryWithdrawal=0.67)
NGUONG_POOL = dict(motionNoConfidence=0.51, committeeNormal=0.51, committeeNoConfidence=0.51, hardForkInitiation=0.51, ppSecurityGroup=0.51)
def dat_conway(han_uy_ban=(50, 50, 50, 50), nguong=(2, 3), toi_thieu=2, **k):
    """Đặt genesis Conway cho mạng sắp mở (biến CONWAY của mang.sh)."""
    os.environ['CONWAY'] = json.dumps({'committee': {'members': {c.ten: e for c, e in zip(LANH, han_uy_ban)}, 'threshold': {'numerator': nguong[0], 'denominator': nguong[1]}}, 'committeeMinSize': toi_thieu, 'committeeMaxTermLength': 146,
        'dRepActivity': 20, 'dRepDeposit': 500 * ADA, 'govActionDeposit': 1000 * ADA, 'govActionLifetime': 3, 'dRepVotingThresholds': NGUONG_DREP, 'poolVotingThresholds': NGUONG_POOL, 'extraConfig': None, **k})
dat_conway()

# Chứng chỉ (số đầu là thẻ trong CDDL Conway)
KHONG_PHIEU, BAT_TIN = [2], [3]                                                       # hai DRep định sẵn
def cua(d): return d.cred if isinstance(d, Khoa) else d
def uy_phieu(k, d): return [9, k.cred, cua(d)]
def dk_uy_phieu(k, d, coc=2 * ADA): return [12, k.cred, cua(d), coc]
def dk_uy_ca_hai(k, pool, d, coc=2 * ADA): return [13, k.cred, pool, cua(d), coc]
def cho_nong(l, n): return [14, l.cred, n.cred]
def tu_chuc(l): return [15, l.cred, None]
def dk_drep(d, coc=500 * ADA): return [16, d.cred, coc, None]
def huy_drep(d, coc=500 * ADA): return [17, d.cred, coc]
def cap_nhat_drep(d): return [18, d.cred, None]
def dk_pool(lanh, tk): return [3, lanh.h, H(b'vrf' + lanh.h), 0, 170 * ADA, cbor.Tag(30, [0, 1]), tk.tk, tap([]), [], None]

# Hành động quản trị; truoc = (mã giao dịch hex, chỉ số) của hành động cùng mục đích có hiệu lực gần nhất, hoặc None
def ts(p): return None if p is None else (bytes.fromhex(p[0]), p[1])
def tl(x): x = Q(str(x)); return cbor.Tag(30, [x.numerator, x.denominator])
def doi_tham_so(truoc, rang=None, **k):
    so = dict(maxBlockBodySize=2, maxTxSize=3, keyDeposit=5, nOpt=8, minPoolCost=16, govActionLifetime=29, govActionDeposit=30, dRepActivity=32, committeeMinSize=27); return [0, ts(truoc), {so[a]: v for a, v in k.items()}, rang]
def hard_fork(truoc, a, b): return [1, ts(truoc), [a, b]]
def rut_ngan_kho(rut, rang=None): return [2, {k.tk: v for k, v in rut.items()}, rang]
def bat_tin_nhiem(truoc): return [3, ts(truoc)]
def doi_uy_ban(truoc, bo, them, nguong): return [4, ts(truoc), tap([c.cred for c in bo]), {tuple(c.cred): e for c, e in them.items()}, tl(nguong)]
def hien_phap(truoc, noi_dung, rang=None): return [5, ts(truoc), [neo(noi_dung), rang]]
THONG_TIN = [6]
def neo(noi_dung): return ['https://example.invalid/', H(noi_dung.encode())]
def de_xuat(hd, tk, coc=1000 * ADA): return [coc, tk.tk, hd, neo('de xuat')]
CO, KHONG, TRANG = 1, 0, 2                                                             # Yes, No, Abstain
def cu_tri(vai, k): return ({'uyban': 0, 'drep': 2, 'pool': 4}[vai], k.h)
def phieu(*ds):
    """ds: (vai, khóa, mã hành động, phiếu) -> trường 19 của thân giao dịch."""
    r = {}
    for vai, k, ma, p in ds: r.setdefault(cu_tri(vai, k), {})[ts(ma)] = [p, None]
    return r

class Mang13(Mang):
    def lanh(s, n=1): return Khoa(tep=f'{s.d}/pools-keys/pool{n}/cold.skey')
    def gd(s, n=1, ra=(), cc=(), khoa=(), dx=(), ph=None, coc=0, phi=400000, cho=True, them=None):
        """Giao dịch của ví n; dx: đề xuất, ph: phiếu, coc: tiền cọc ròng của chứng chỉ (cọc đề xuất tự cộng), them: trường khác. -> mã giao dịch"""
        e = s.tien(n); A = s.utxo(e)[e]['value']['lovelace']; toi = bech32.giai(s.vi[n])[1]; them = them or {}
        t = {0: tap([vao(e)]), 1: [[toi, A - phi - coc - sum(v for _, v in ra) - sum(d[0] for d in dx) - them.get(22, 0)]] + [[d, v] for d, v in ra], 2: phi}
        if cc: t[4] = tap(cc)
        if ph: t[19] = ph
        if dx: t[20] = tap(dx)
        b = goi({**t, **them}, [hat(s.khoa(n)), *{k.hat for k in khoa}]); tep = ghi_tep(b, f'{s.d}/gd{n}')
        if cho: s.gui(tep, ma_gd(b))
        else: s.tx('submit', '--tx-file', tep)
        return ma_gd(b)
    def dinh(s): return s.cli('query', 'tip', js=True)
    def den(s, epoch, slot=0):
        while True:
            t = s.dinh()
            if (t['epoch'], t['slotInEpoch']) >= (epoch, slot): return t
            time.sleep(.1)
    def so_cai(s): return json.loads(s.cli('conway', 'query', 'ledger-state', '--output-json'), parse_float=Q)
    def quan_tri(s): return json.loads(s.cli('conway', 'query', 'gov-state', '--output-json'), parse_float=Q)
    def hoi(s, *a): return s.cli('conway', 'query', *a, '--output-json', js=True)

def ma_hd(x): return x['actionId']['txId'], x['actionId']['govActionIx']
class Ghi:
    """In ra màn hình và gom lại để ghi vào ket-qua/<tên>.txt."""
    def __init__(s, ten): s.ten, s.ds = ten, []
    def __call__(s, *a): x = ' '.join(map(str, a)); print(x, flush=True); s.ds.append(x)
    def luu(s): open(f'{G}/ket-qua/{s.ten}.txt', 'w', encoding='utf-8').write('\n'.join(s.ds) + '\n')
def so(x): return f'{x:,}'.replace(',', ' ')
def pt(x): return f'{float(x):.4f}'
def pid_nut(m):
    """PID của cardano-node thuộc đúng mạng m."""
    import subprocess; return subprocess.run(['pgrep', '-f', 'cardano-node run .*' + re.escape(m.d)], capture_output=True, text=True).stdout.split()[0]
