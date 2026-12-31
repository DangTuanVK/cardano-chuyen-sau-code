#!/usr/bin/env python3
"""Phí tối thiểu của Conway: kích thước, đơn vị thực thi, kịch bản tham chiếu theo bậc; đối chiếu giao dịch mạng chính.
Chạy: python3 phi.py  -> ket-qua/phi.txt
Dùng ../ch03/du-lieu/giao_dich.json (tạo bằng ch03/mang_chinh.py); lần đầu hỏi thêm Koios kích thước kịch bản tham chiếu."""
import json, math, os, sys, time, urllib.request
from fractions import Fraction as Q
G = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [G, G + '/../thuvien']
BUOC, NHAN = 25600, Q(12, 10)                                             # Conway/PParams.hs

def phi_bac(n, gia):
    """tierRefScriptFee: mỗi bậc 25600 byte đắt gấp 1,2 lần bậc trước, làm tròn xuống một lần ở cuối."""
    tong, gia = Q(0), Q(gia)
    while n >= BUOC: tong, gia, n = tong + BUOC * gia, gia * NHAN, n - BUOC
    return math.floor(tong + n * gia)
def phi_thuc_thi(mem, buoc, gm=Q(577, 10**4), gs=Q(721, 10**7)): return math.ceil(mem * gm + buoc * gs)
def phi_toi_thieu(k, a, b, mem=0, buoc=0, kb=0, r=15): return a * k + b + phi_thuc_thi(mem, buoc) + phi_bac(kb, r)

if __name__ == '__main__':
    import cbor
    out = []
    def ghi(*a): s = ' '.join(map(str, a)); print(s); out.append(s)
    A, B, R = 44, 155381, 15; ghi('1. Phí kịch bản tham chiếu theo bậc, giá', R, 'lovelace/byte')
    for i in range(8): ghi(f'  bậc {i + 1}: từ byte {i * BUOC:>6}, giá {float(R * NHAN**i):9.4f}; phí tới hết bậc {phi_bac((i + 1) * BUOC, R):>8}')
    ghi('  một phần: ', {n: phi_bac(n, R) for n in (1000, 25599, 25600, 30000, 60000, 204800)})
    ghi('2. Phí tính tay: 234 byte ->', phi_toi_thieu(234, A, B), '; 700 byte, (mem 500000, bước 200000000), kịch bản tham chiếu 30000 byte ->', A * 700 + B, '+', phi_thuc_thi(500000, 200000000), '+', phi_bac(30000, R), '=', phi_toi_thieu(700, A, B, 500000, 200000000, 30000))
    d = json.load(open(G + '/../ch03/du-lieu/giao_dich.json')); F = G + '/du-lieu/kich_ban.json'; ds = []
    for h in d['tx']:
        x = bytes.fromhex(h); t, w = cbor.giai(x)[0][:2]; v = [y for k in (0, 18) for y in getattr(t.get(k, []), 'gt', t.get(k, []))]
        rd = w.get(5); ex = [z[1] for z in rd.values()] if isinstance(rd, dict) else [z[3] for z in rd or []]
        ds.append((len(x) - 1, t[2], sum(e[0] for e in ex), sum(e[1] for e in ex), [f'{y[0].hex()}#{y[1]}' for y in v]))
    if not os.path.exists(F):
        can = sorted({y for x in ds for y in x[4]}); kq = {}
        for i in range(0, len(can), 10):
            r = urllib.request.Request('https://api.koios.rest/api/v1/utxo_info?select=tx_hash,tx_index,reference_script', json.dumps({'_utxo_refs': can[i:i + 10], '_extended': True}).encode(), {'accept': 'application/json', 'content-type': 'application/json', 'user-agent': 'python'})
            for lan in range(6):
                try: c = json.load(urllib.request.urlopen(r, timeout=40)); break
                except OSError:
                    if lan == 5: raise
                    time.sleep(2 ** lan)
            for u in c: s = u['reference_script']; kq[f'{u["tx_hash"]}#{u["tx_index"]}'] = [s['type'], s['size'], len(s['bytes'] or '') // 2] if s else None
            time.sleep(.15)
        os.makedirs(G + '/du-lieu', exist_ok=True); json.dump({'can': len(can), 'kq': kq}, open(F, 'w'))
    K = json.load(open(F)); kq = K['kq']; ghi('3. Mạng chính, khối', *d['khoi'], ':', len(ds), 'giao dịch,', K['can'], 'đầu vào và đầu vào tham chiếu, tra được', len(kq), '; có kịch bản:', sum(v is not None for v in kq.values()))
    nhom = {}
    for k, f, mem, st, v in ds:
        n = sum(kq[y][1] for y in v if kq.get(y)); g = phi_toi_thieu(k, A, B, mem, st, n); x = nhom.setdefault('có redeemer' if mem else 'không redeemer', []); x.append((f - g, f, k, n, g))
    for t, x in nhom.items():
        s = sorted(y[0] for y in x); ghi(f'  {t}: {len(x)} giao dịch; phí thiếu so với công thức: {sum(y < 0 for y in s)}; đúng bằng: {sum(y == 0 for y in s)}; thừa dưới 1000: {sum(0 < y < 1000 for y in s)}; thừa từ 1000: {sum(y >= 1000 for y in s)}; thừa lớn nhất: {s[-1]}')
        ghi(f'     tổng phí {sum(y[1] for y in x)}, tổng tối thiểu {sum(y[4] for y in x)}, kích thước trung vị {sorted(y[2] for y in x)[len(x) // 2]} byte, kịch bản tham chiếu lớn nhất {max(y[3] for y in x)} byte')
        if s[0] < 0: ghi('     thiếu nhiều nhất:', min(x))
    open(G + '/ket-qua/phi.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
