"""Phần dùng chung của chương 12: chứng chỉ ủy thác, giao dịch dựng từ byte, đọc trạng thái sổ cái và tính lại bản cập nhật thưởng."""
import json, os, sys, time
from fractions import Fraction as Q
G = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [G, G + '/../thuvien']
import bech32, cbor, ed25519 as ed
from gd import H, h224, hat, tap, vao, goi, ma_gd, ghi_tep, gon
from mang import Mang, Loi
from thuong import cap_phat, mot_pool, thanh_vien
ADA = 10**6
os.environ.update(HESO='0.5', K='5')            # 4k/f = 40 slot, 8k/f = 80 slot
THAMSO = {'rho': 0.02, 'tau': 0.2, 'a0': 0.3, 'nOpt': 5, 'minPoolCost': 170 * ADA, 'keyDeposit': 2 * ADA, 'poolDeposit': 500 * ADA, 'minFeeA': 44, 'minFeeB': 155381}
os.environ['THAMSO'] = json.dumps(THAMSO)

class Khoa:
    """Khóa cổ phần hoặc khóa lạnh sinh từ một số; dùng cho mạng thử."""
    def __init__(s, so=None, tep=None): s.hat = hat(tep) if tep else H(b'ch12' + bytes([so])); s.vk = ed.khoa_cong_khai(s.hat); s.h = h224(s.vk)
    cred = property(lambda s: [0, s.h]); tk = property(lambda s: b'\xe0' + s.h); ten = property(lambda s: 'keyHash-' + s.h.hex())
    def dc(s): return b'\x00' + h224(ed.khoa_cong_khai(H(b'chi' + s.hat))) + s.h        # địa chỉ cơ sở có phần ủy quyền là khóa này
    def hat_chi(s): return H(b'chi' + s.hat)

KHONG_PHIEU = [2]                                # DRep định sẵn AlwaysAbstain
def dang_ky(k, coc=2 * ADA): return [7, k.cred, coc]
def huy(k, coc=2 * ADA): return [8, k.cred, coc]
def uy_thac(k, pool): return [2, k.cred, pool]
def dk_uy_thac(k, pool, coc=2 * ADA): return [13, k.cred, pool, KHONG_PHIEU, coc]
def dk_pool(lanh, vrf, cam_ket, phi, bien, tk, chu): return [3, lanh.h, vrf, cam_ket, phi, cbor.Tag(30, [Q(bien).numerator, Q(bien).denominator]), tk, tap([c.h for c in chu]), [], None]
def rut_pool(lanh, epoch): return [4, lanh.h, epoch]

class Mang12(Mang):
    def lanh(s, n): return Khoa(tep=f'{s.d}/pools-keys/pool{n}/cold.skey')
    def vrf(s, n): return H(bytes.fromhex(json.load(open(f'{s.d}/pools-keys/pool{n}/vrf.vkey'))['cborHex'])[2:])
    def gd(s, n, ra=(), cc=(), khoa=(), rut=None, coc=0, phi=300000, cho=True):
        """Giao dịch của ví n: ra = [(địa chỉ, lovelace)], cc = chứng chỉ, rut = {tài khoản: số tiền}, coc = tiền cọc ròng phải nộp."""
        e = s.tien(n); A = s.utxo(e)[e]['value']['lovelace']; toi = bech32.giai(s.vi[n])[1]
        t = {0: tap([vao(e)]), 1: [[toi, A - phi - coc - sum(v for _, v in ra) + sum((rut or {}).values())]] + [[d, v] for d, v in ra], 2: phi}
        if cc: t[4] = tap(cc)
        if rut: t[5] = rut
        b = goi(t, [hat(s.khoa(n)), *{k.hat for k in khoa}]); tep = ghi_tep(b, f'{s.d}/gd{n}')
        if cho: s.gui(tep, ma_gd(b))
        else: s.tx('submit', '--tx-file', tep)
        return len(b)
    def gui(s, tep, ma, sau=3):
        """Gửi lại khi khối chứa giao dịch bị thay bằng nhánh khác; trả về khi giao dịch nằm dưới ít nhất `sau` khối."""
        s.tx('submit', '--tx-file', tep); thay = None; het = time.time() + 40; lan = time.time()
        while time.time() < het:
            if s.utxo(ma + '#0'):
                b = s.dinh()['block']; thay = b if thay is None else thay
                if b >= thay + sau: return ma
            else:
                thay = None
                if time.time() > lan + 1:
                    lan = time.time()
                    try: s.tx('submit', '--tx-file', tep)
                    except Loi: pass
            time.sleep(.1)
        raise Loi('giao dịch không vào khối')
    def dinh(s): return s.cli('query', 'tip', js=True)
    def den(s, epoch, slot=0):
        while True:
            t = s.dinh()
            if (t['epoch'], t['slotInEpoch']) >= (epoch, slot): return t
            time.sleep(.1)
    def so_cai(s):
        """Trạng thái sổ cái; số thập phân đọc thành phân số chính xác."""
        return json.loads(s.cli('conway', 'query', 'ledger-state', '--output-json'), parse_float=Q)

def tai_khoan(L): return L['stateBefore']['esLState']['delegationState']['dstate']['accounts']
def tinh_lai(L, max_ll, epoch_dai, f=Q(1, 2), ts=THAMSO):
    """Tính lại bản cập nhật thưởng từ trạng thái sổ cái, không dùng trường possibleRewardUpdate.
    -> (dr1, dt1, R, {pool: (mục nhập)}, {tài khoản: {(loại, pool): số tiền}})"""
    s = L['stateBefore']; anh = s['esSnapshots']['pstakeGo']['snapShot']; khoi = L['blocksBefore']; du = s['esChainAccountState']['reserves']
    dr1, dt1, R = cap_phat(du, s['esSnapshots']['feeSS'], sum(khoi.values()), int(epoch_dai * f), Q(str(ts['rho'])), Q(str(ts['tau'])))
    T = max_ll - du; uy = anh['activeStake']; Ta = sum(x['swdStake'] for x in uy.values()); N = sum(khoi.values()); pool, rs = {}, {}
    for h, p in anh['stakePoolsSnapShot'].items():
        mem = {c: x['swdStake'] for c, x in uy.items() if x['swdDelegation'] == h}; chu = {'keyHash-' + o for o in p['selfDelegatedOwners']}
        q = dict(co_phan=sum(mem.values()), cam_ket=p['pledge'], chu=sum(mem.get(c, 0) for c in chu), khoi=khoi.get(h, 0), phi=p['cost'], bien=Q(p['margin']))
        if h not in khoi: pool[h] = (q, 0, 0, 0); continue
        td, fp, lead = mot_pool(q, R, T, Ta, N, Q(str(ts['a0'])), ts['nOpt']); pool[h] = (q, td, fp, lead)
        rs.setdefault('keyHash-' + p['accountId']['keyHash'], {})['LeaderReward', h] = lead
        for c, v in mem.items():
            r = thanh_vien(fp, q['phi'], q['bien'], Q(v, T), Q(q['co_phan'], T))
            if c not in chu and r: rs.setdefault(c, {})['MemberReward', h] = r
    return dr1, dt1, R, pool, rs
def cua_nut(L):
    """Bản cập nhật thưởng của nút -> None nếu chưa xong, ngược lại (dt, dr, df, rs)."""
    u = L['possibleRewardUpdate']
    if not u: return None
    return u['deltaT'], u['deltaR'], u['deltaF'], {c: {(r['rewardType'], r['rewardPool']): r['rewardAmount'] for r in x} for c, x in u['rs'].items()}
def so(x): return f'{x:,}'.replace(',', ' ')
