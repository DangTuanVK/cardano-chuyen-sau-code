#!/usr/bin/env python3
"""Kiểm header theo thứ tự của nút (validateEnvelope, doValidateKESSignature, doValidateVRFSignature) bằng Python,
trên chuỗi thật và trên các header giả được ký lại bằng khóa của pool để chỉ sai đúng một chỗ.
Chạy: python3 kiem_dau.py <thư mục mạng của boc_tham.py>  -> ket-qua/kiem_dau.txt (cần du-lieu/boc.json)"""
import copy, json, os, sys, time
G = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [G, G + '/../thuvien']
import cbor, ed25519 as ed, kes, nonce
from dau import H, doc_kho, chuoi, khoa_kes, hat
from nonce import TrangThai, H28
D = sys.argv[1]; bo = json.load(open(G + '/du-lieu/boc.json')); g = json.load(open(D + '/shelley-genesis.json')); out = []
def ghi(*a): s = ' '.join(map(str, a)); print(s, flush=True); out.append(s)
nonce.E = bo['E']; CK, MAX, PP, F = g['slotsPerKESPeriod'], g['maxKESEvolutions'], g['protocolParams'], bo['f']
SIG = {bytes.fromhex(p): a / b for p, (a, b) in zip(bo['pool'], bo['sigma'])}; u8 = lambda n: n.to_bytes(8, 'big')
VRF = {p: H(ed.khoa_cong_khai(hat(f'{D}/pools-keys/pool{i}/vrf.skey'))) for i, p in enumerate(SIG, 1)}

class Hong(Exception): pass
def can(dk, loi):
    if not dk: raise Hong(loi)

def kiem(truoc, x, dem, eta, stake=SIG):
    """Kiểm header x đặt trên khối truoc; dem là bộ đếm chứng chỉ, eta là nonce epoch."""
    can(x.so == truoc.so + 1, 'UnexpectedBlockNo'); can(x.slot >= truoc.slot + 1, 'UnexpectedSlotNo'); can(x.truoc == truoc.ma, 'UnexpectedPrevHash')
    can(len(x.dau) <= PP['maxBlockHeaderSize'], 'HeaderSizeTooLarge'); can(x.kt <= PP['maxBlockBodySize'], 'BlockSizeTooLarge')
    kp, hk = x.slot // CK, H28(x.vk)
    can(x.c0 <= kp, 'KESBeforeStartOCERT'); can(kp < x.c0 + MAX, 'KESAfterEndOCERT')
    can(ed.kiem(x.vk, x.hot + u8(x.dem) + u8(x.c0), x.tau), 'InvalidSignatureOCERT'); can(kes.kiem(x.hot, kp - x.c0, x.hb, x.sig, 6), 'InvalidKesSignatureOCERT')
    m = dem.get(hk, 0 if hk in stake else None); can(m is not None, 'NoCounterForKeyHashOCERT')
    can(m <= x.dem, 'CounterTooSmallOCERT'); can(x.dem <= m + 1, 'CounterOverIncrementedOCERT')
    can(hk in stake, 'VRFKeyUnknown'); can(VRF[hk] == H(x.vrfvk), 'VRFKeyWrongVRFKey')
    can(ed.vrf_kiem(x.vrfvk, H(u8(x.slot) + eta), x.pi) == x.beta, 'VRFKeyBadProof')
    can(int.from_bytes(H(b'L' + x.beta), 'big') / 2 ** 256 < 1 - (1 - F) ** stake[hk], 'VRFLeaderValueTooBig')

class Gia:
    """Header dựng lại từ header thật x với vài trường bị thay, ký lại bằng khóa của pool i."""
    def __init__(s, x, i=1, eta=None, sua_sau=False, lanh=None, **thay):
        s.__dict__.update({k: getattr(x, k) for k in 'so slot truoc vk vrfvk beta pi kt bam_than hot dem c0 tau pv'.split()}); s.__dict__.update(thay); k = f'{D}/pools-keys/pool{i}'
        if 'slot' in thay and 'pi' not in thay: s.pi = ed.vrf_chung_minh(hat(k + '/vrf.skey'), H(u8(s.slot) + eta)); s.beta = ed.vrf_dau_ra(s.pi)
        cold = lanh or hat(k + '/cold.skey')
        if lanh: s.vk = ed.khoa_cong_khai(lanh)
        if {'dem', 'c0'} & set(thay) or lanh: s.tau = ed.ky(cold, s.hot + u8(s.dem) + u8(s.c0))
        if 'tau' in thay: s.tau = thay['tau']
        s.hb = s.ma_hoa(); t = max(0, s.slot // CK - s.c0); s.sig = kes.ky(khoa_kes(k + '/kes.skey', t), t % 64, s.hb, 6)
        if sua_sau: s.kt += 1; s.hb = s.ma_hoa()
        s.dau = b'\x82' + s.hb + cbor.ma(s.sig); s.ma = H(s.dau)
    def ma_hoa(s): return cbor.ma([s.so, s.slot, s.truoc, s.vk, s.vrfvk, [s.beta, s.pi], s.kt, s.bam_than, [s.hot, s.dem, s.c0, s.tau], s.pv])

kho = doc_kho(D); dinh = max(kho.values(), key=lambda x: x.so); c = chuoi(kho, dinh.ma); goc = H(open(D + '/shelley-genesis.json', 'rb').read())
tt = TrangThai(goc); hop = 0; t0 = time.time(); e2 = [i for i, x in enumerate(c) if x.slot // bo['E'] == 2]; luu = {}
for i, x in enumerate(c):
    ta = copy.deepcopy(tt); ta.tick(x.slot); luu[i] = (dict(tt.dem), ta.epoch)
    if i in e2: kiem(c[i - 1], x, *luu[i]); hop += 1
    tt.nhan(x)
ghi(f'{hop}/{len(e2)} header thật của epoch 2 qua mọi phép kiểm bằng Python ({(time.time()-t0)/len(e2)*1000:.0f} ms mỗi header)')
p1 = bytes.fromhex(bo['pool'][0]); i = next(i for i in e2[3:] if H28(c[i].vk) == p1); x, tr = c[i], c[i - 1]; dem, eta = luu[i]
ghi(f'header gốc: khối {x.so}, slot {x.slot}, pool 1, bộ đếm {x.dem}, c0 = {x.c0}, chu kỳ hiện tại {x.slot // CK}; khối cha ở slot {tr.slot}')
ghi('mã hóa lại header bằng Python cho đúng byte gốc:', Gia(x).dau == x.dau)
khong = next(s for s in range(x.slot + 1, 3 * bo['E']) if int.from_bytes(H(b'L' + ed.vrf_dau_ra(ed.vrf_chung_minh(hat(D + '/pools-keys/pool1/vrf.skey'), H(u8(s) + eta)))), 'big') / 2 ** 256 >= 1 - (1 - F) ** SIG[p1])
moi = bytes(range(32)); vk2 = ed.khoa_cong_khai(hat(D + '/pools-keys/pool2/vrf.skey')); a2 = ed.vrf_chung_minh(hat(D + '/pools-keys/pool1/vrf.skey'), H(u8(x.slot + 1) + eta)); k1 = H28(x.vk)
TH = [('số khối cộng 1', Gia(x, so=x.so + 1), {}), ('slot bằng slot của khối cha', Gia(x, slot=tr.slot, eta=eta), {}), ('đổi một bit của băm khối cha', Gia(x, truoc=bytes([x.truoc[0] ^ 1]) + x.truoc[1:]), {}),
      ('khai thân dài hơn maxBlockBodySize', Gia(x, kt=PP['maxBlockBodySize'] + 1), {}), (f'chứng chỉ bắt đầu ở chu kỳ {x.slot // CK + 1}', Gia(x, c0=x.slot // CK + 1), {}),
      (f'slot {MAX * CK} (chu kỳ {MAX})', Gia(x, slot=MAX * CK, eta=eta), {}), ('chứng chỉ do khóa lạnh của pool 2 ký', Gia(x, tau=ed.ky(hat(D + '/pools-keys/pool2/cold.skey'), x.hot + u8(0) + u8(0))), {}),
      ('sửa một trường sau khi ký KES', Gia(x, sua_sau=True), {}), ('bộ đếm 2, trạng thái giữ 0', Gia(x, dem=2), {}), ('bộ đếm 1, trạng thái giữ 0', Gia(x, dem=1), {}), ('bộ đếm 0, trạng thái giữ 1', Gia(x), {'dem': {k1: 1}}),
      ('khóa lạnh lạ, chưa có bộ đếm', Gia(x, lanh=moi), {}), ('pool đã rút, bộ đếm còn trong trạng thái', Gia(x), {'dem': {k1: 0}, 'stake': {k: v for k, v in SIG.items() if k != k1}}),
      ('khóa VRF của pool 2', Gia(x, vrfvk=vk2), {}), (f'chứng minh VRF của slot {x.slot + 1}', Gia(x, pi=a2, beta=ed.vrf_dau_ra(a2)), {}), (f'slot {khong}, nơi pool 1 không trúng', Gia(x, slot=khong, eta=eta), {}),
      ('khai phiên bản giao thức 12', Gia(x, pv=[12, 0]), {}), ('băm thân khối bịa', Gia(x, bam_than=bytes(32)), {})]
ghi('\nMỗi header sai một chỗ và được ký lại -> lỗi đầu tiên:')
for ten, h, kw in TH:
    try: kiem(tr, h, kw.get('dem', dem), eta, kw.get('stake', SIG)); r = '(header được chấp nhận)'
    except Hong as l: r = str(l)
    ghi(f'  {ten:<44}{r}')
open(G + '/ket-qua/kiem_dau.txt', 'w').write('\n'.join(out) + '\n')
