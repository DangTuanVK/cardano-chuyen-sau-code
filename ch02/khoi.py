#!/usr/bin/env python3
"""Giải mã các khối trong du-lieu/khoi.json và kiểm phần mật mã của đầu khối bằng Python thuần:
chứng chỉ vận hành (Ed25519), chữ ký KES, chứng minh VRF, băm thân khối.
Chạy: python3 khoi.py  -> ket-qua/khoi.txt"""
import hashlib, json, os, sys
G = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, G + '/../thuvien')
import cbor, ed25519 as ed, kes
f = bytes.fromhex; out = []; H = kes.H
def ghi(*a): s = ' '.join(map(str, a)); print(s); out.append(s)
def u64(n): return n.to_bytes(8, 'big')
d = json.load(open(G + '/du-lieu/khoi.json')); eta = f(d['nonce']); K = d['slotsPerKESPeriod']

def kiem_khoi(b):
    vo = cbor.cat(b); doan = cbor.cat(b, vo[1][0])  # năm phần của khối
    dau, than = b[doan[0][0]:doan[0][1]], [b[i:j] for i, j in doan[1:]]
    i, j = cbor.cat(dau)[0]; hb = dau[i:j]          # đúng các byte được ký KES
    than_dau, sig = cbor.giai(dau)[0]
    so, slot, truoc, vk, vrfvk, (beta, pi), kt, bam_than, (hot, dem, c0, tau), pv = than_dau
    t = slot // K - c0; bam = H(b''.join(map(H, than)))
    kq = {'chứng chỉ vận hành': ed.kiem(vk, hot + u64(dem) + u64(c0), tau),
          'chữ ký KES': 0 <= t < d['maxKESEvolutions'] and kes.kiem(hot, t, hb, sig, 6),
          'chứng minh VRF': ed.vrf_kiem(vrfvk, H(u64(slot) + eta), pi) == beta,
          'băm thân khối': bam == bam_than and sum(map(len, than)) == kt}
    return dict(so=so, slot=slot, truoc=truoc, vk=vk, vrfvk=vrfvk, beta=beta, pi=pi, kt=kt, hot=hot, dem=dem, c0=c0,
                sig=sig, t=t, hb=hb, dau=dau, pv=pv), kq

if __name__ == '__main__':
    ghi(f"mạng cục bộ: epoch {d['epoch']}, nonce {d['nonce'][:16]}..., {K} slot mỗi chu kỳ KES, tối đa {d['maxKESEvolutions']} chu kỳ")
    ghi('\nkhối   slot   t  OCert  KES    VRF    thân   H(L||beta)/2^256')
    for x in d['khoi']:
        k, kq = kiem_khoi(f(x['cbor'])); p = int.from_bytes(H(b'L' + k['beta']), 'big') / 2 ** 256
        ghi(f"{k['so']:>4}  {k['slot']:>5}  {k['t']:>2}  " + '  '.join(f'{str(v):<5}' for v in kq.values()) + f'  {p:.6f}')
    ghi('ngưỡng của bể nắm toàn bộ stake: f =', d['activeSlotsCoeff'])
    b = f(d['khoi'][-1]['cbor']); k, _ = kiem_khoi(b)
    ghi(f"\nkhối {k['so']}: {len(b)} byte cả vỏ kỷ nguyên; đầu khối {len(k['dau'])} byte, phần được ký {len(k['hb'])} byte, thân {k['kt']} byte")
    ghi('giao thức', k['pv'], '| mã khối H(đầu khối) =', H(k['dau']).hex())
    for t, v in (('khóa lạnh', k['vk']), ('khóa VRF', k['vrfvk']), ('đầu ra VRF', k['beta']), ('chứng minh VRF', k['pi']), ('khóa nóng KES', k['hot']), ('chữ ký KES', k['sig'])):
        ghi(f'  {t:<15}{len(v):>4} byte  {v[:8].hex()}...')
    ghi('\nđổi một dữ kiện của khối này:')
    ghi('  kiểm KES ở chu kỳ t + 1:', kes.kiem(k['hot'], k['t'] + 1, k['hb'], k['sig'], 6))
    ghi('  sửa một bit của phần được ký:', kes.kiem(k['hot'], k['t'], k['hb'][:-1] + bytes([k['hb'][-1] ^ 1]), k['sig'], 6))
    ghi('  VRF với slot + 1:', ed.vrf_kiem(k['vrfvk'], H(u64(k['slot'] + 1) + eta), k['pi']))
    os.makedirs(G + '/ket-qua', exist_ok=True); open(G + '/ket-qua/khoi.txt', 'w').write('\n'.join(out) + '\n')
