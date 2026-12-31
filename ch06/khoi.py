#!/usr/bin/env python3
"""Cờ hợp lệ ở mức khối: đọc byte của một khối có giao dịch hỏng, danh sách invalid_transactions, băm thân khối, quỹ phí.
Chạy: python3 khoi.py <thư mục chưa tồn tại>  -> ket-qua/khoi.txt   (khoảng 40 giây)"""
import glob, sys, time
from chung import *
def cac_khoi(m):
    """Mọi khối trong hai kho của nút -> [byte của mảng năm phần tử]."""
    ds = {}
    for t in glob.glob(m.d + '/**/*.chunk', recursive=True) + glob.glob(m.d + '/**/volatile/*.dat', recursive=True):
        d = open(t, 'rb').read(); i = 0
        while i < len(d):
            try: j = cbor.giai(d, i)[1]
            except (ValueError, IndexError): break                                # khối đang được ghi dở
            x, y = cbor.cat(d[i:j])[1]; k = d[i:j][x:y]; ds[H(k)] = k; i = j
    return ds.values()
def co(n, hong):
    """alignedValidFlags: từ số giao dịch và danh sách chỉ số hỏng -> dãy cờ; đếm khoảng trống giữa hai chỉ số liên tiếp."""
    ra, truoc = [], -1
    for x in hong: ra += [True] * (x - truoc - 1) + [False]; truoc = x
    return ra + [True] * (n - truoc - 1)
def bam_than(ds): return H(b''.join(map(H, ds)))
if __name__ == '__main__':
    ghi = Ghi('khoi')
    with Mang(sys.argv[1], epoch=4000) as m:
        b = Ban(m); an = b.an; KD = {0: dc_kb(CBH), 1: 5 * ADA, 2: [1, cbor.Tag(24, cbor.ma(1764))]}; DK = [True, False, True, False, True]
        for lan in range(5):
            i = b.chuan_bi([[an, 10 * ADA]] * 5 + [KD] * 5); X = lambda n: tap([vao(f'{i}#{n}')])
            ts = [goi_kb({0: X(n + 5), 1: [[an, 4 * ADA]], 2: ADA, 13: X(n), 16: [an, 10 * ADA - 1500000 - n]}, [b.k], b.mh, {(0, 0): [42 if d else 41, DU]}, [CBH], hop_le=d) for n, d in enumerate(DK)]
            for t in ts:
                e = b.gui(t)
                if e: raise SystemExit(gon(e))
            ma = [ma_gd(t) for t in ts]
            while not m.utxo(ma[4] + '#0'): time.sleep(.3)
            time.sleep(1)
            for k in cac_khoi(m):
                p = [k[x:y] for x, y in cbor.cat(k)]
                if [H(p[1][x:y]).hex() for x, y in cbor.cat(p[1])] == ma: break
            else: continue                                                        # năm giao dịch nằm ở hai khối: thử lại
            break
        dau = cbor.giai(p[0])[0][0]; hong = cbor.giai(p[4])[0]; ghi(f'[1] Khối số {dau[0]}, slot {dau[1]}, {len(ma)} giao dịch gửi theo thứ tự với cờ {DK}')
        for ten, x in zip(('header', 'thân giao dịch', 'nhân chứng', 'dữ liệu phụ', 'giao dịch hỏng'), p): ghi(f'    {ten:<16}{len(x):6} byte   băm {H(x).hex()[:16]}…' + (f'   byte {x.hex()}' if len(x) < 10 else ''))
        ghi(f'    chỉ số hỏng {hong} -> cờ {co(len(ma), hong)}'); nc = cbor.giai(p[2])[0]; ghi('    redeemer trong phần nhân chứng:', [w[5][(0, 0)][0] if isinstance(w[5], dict) else w[5] for w in nc])
        ghi('\n[2] Băm thân khối'); ghi('    trong header:', dau[7].hex()); ghi('    tự tính     :', bam_than(p[1:]).hex(), '| khớp:', bam_than(p[1:]) == dau[7])
        for ten, x in (('đổi danh sách hỏng thành rỗng', b'\x80'), ('thêm chỉ số 0', cbor.ma([0, 1, 3]))): ghi(f'    {ten}: {bam_than(p[1:4] + [x]).hex()[:16]}…')
        ghi(f'    số byte khai trong header {dau[6]}, tổng bốn phần {sum(map(len, p[1:]))}')
        ghi('\n[3] Tiền thu của năm giao dịch'); thu = []
        for n, (t, c) in enumerate(zip(ts, co(len(ma), hong))): u = m.utxo(*[f'{ma[n]}#{o}' for o in (0, 1)]); thu.append(ADA if c else 1500000 + n); ghi(f'    giao dịch {n}: cờ {c}, đầu ra trong tập UTXO', sorted(int(z.split('#')[1]) for z in u), 'giá trị', [v['value']['lovelace'] for v in u.values()], '| quỹ phí nhận', thu[-1])
        ghi('    tổng', sum(thu))
    ghi.luu()
