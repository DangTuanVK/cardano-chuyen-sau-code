#!/usr/bin/env python3
"""Các phép tính bổ sung của chương: điểm bất động, phép thế và môi trường, kích thước đối số, chia số nguyên, gán biến, bình phương liên tiếp, flat.
Chạy: python3 bo_sung.py  -> ket-qua/bo_sung.txt"""
import os, sys
G = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, G)
import cek, uplc
from uplc import doc_hang, in_hang
from vi_du import phi, HAN
out = []
def ghi(*a): s = ' '.join(map(str, a)); print(s); out.append(s)
def chay(ten, vb, **k):
    may = cek.May(**k); m = doc_hang(vb) if isinstance(vb, str) else vb
    try: r = in_hang(cek.giai_nen(may.chay(m)))[:70]
    except cek.LoiChay as e: r = f'LỖI {type(e).__name__}: {e}'
    ghi(f'  {ten}: {r} | bước {sum(may.dem.values())} | cpu {may.cpu}, mem {may.mem} | {float(phi(may.cpu, may.mem)):.2f} lovelace'); return may
def so_nut(m): return 1 + sum(map(so_nut, uplc.con_truc_tiep(m)))
I = lambda n: f'(con integer {n})'; H2 = lambda f, a, b: f'[(builtin {f}) {a} {b}]'

THAN = f"(lam s (lam n (case {H2('equalsInteger', 'n', I(0))} {H2('addInteger', 'n', '[s ' + H2('subtractInteger', 'n', I(1)) + ']')} {I(0)})))"
TU_AP = f"[(lam f [f f {I('{n}')}]) (lam s (lam n (case {H2('equalsInteger', 'n', I(0))} {H2('addInteger', 'n', '[s s ' + H2('subtractInteger', 'n', I(1)) + ']')} {I(0)})))]"
Z = '(lam f [(lam x [f (lam v [x x v])]) (lam x [f (lam v [x x v])])])'
Y = '(lam f [(lam x [f [x x]]) (lam x [f [x x]])])'
def tang(k):
    """x0 = 0, x_(i+1) = constr 0 x_i x_i, k tầng, viết bằng các phép áp lồng nhau."""
    t = ('var', 1)
    for _ in range(k): t = ('app', ('lam', 'x', t), ('constr', 0, [('var', 1), ('var', 1)]))
    return ('app', ('lam', 'x', t), ('con', 'integer', 0))
def nut_gia_tri(v, nho):
    if v[0] != 'constr': return 1
    if id(v) not in nho: nho[id(v)] = 1 + sum(nut_gia_tri(x, nho) for x in v[2])
    return nho[id(v)]
def binh_phuong(k, cuoi='x'):
    t = cuoi
    for _ in range(k): t = f'[(lam x {t}) [(builtin multiplyInteger) x x]]'
    return f'[(lam x {t}) {I(2)}]'

if __name__ == '__main__':
    ghi('1. Đệ quy bằng tự áp và bằng tổ hợp Z, tổng 1..n')
    for ten, vb in (('tự áp', TU_AP), ('Z', f"[{Z} {THAN} {I('{n}')}]")):
        a, b = (chay(f'{ten}, n = {n}', vb.replace('{n}', str(n))) for n in (10, 11)); ghi(f'    mỗi vòng: {sum(b.dem.values()) - sum(a.dem.values())} bước, cpu {b.cpu - a.cpu}, mem {b.mem - a.mem}, {float(phi(b.cpu - a.cpu, b.mem - a.mem)):.2f} lovelace')
    chay('Y, n = 1, hạn mức giao dịch', f'[{Y} {THAN} {I(1)}]', han=HAN)

    ghi('\n2. Phép thế và môi trường: x0 = 0, x(i+1) = constr 0 x(i) x(i)')
    for k in (1, 2, 4, 8, 12, 64):
        may = cek.May(); v = may.chay(tang(k)); n = nut_gia_tri(v, {}); lon = '-'
        if k <= 12:
            m, may2, lon = tang(k), cek.May(), 0
            while m is not None: lon = max(lon, so_nut(m)); m = cek.rut(m, may2)
        ghi(f'  k = {k}: nút của chương trình {so_nut(tang(k))}, bước máy {sum(may.dem.values())}, cpu {may.cpu}, mem {may.mem} | nút của kết quả đã giải nén {n} | nút lớn nhất khi rút gọn bằng phép thế {lon}')

    ghi('\n3. Kích thước đối số')
    D = lambda *a: ('Constr', 0, list(a))
    for ten, v in (('integer 0', ('integer', 0)), ('integer 2^64 - 1', ('integer', 2 ** 64 - 1)), ('integer 2^64', ('integer', 2 ** 64)), ('bytestring rỗng', ('bytestring', b'')), ('bytestring 28 byte', ('bytestring', bytes(28))), ('bytestring 32 byte', ('bytestring', bytes(32))),
                   ('list 5 số', (('list', 'integer'), [1, 2, 3, 4, 5])), ('unit', ('unit', None)), ('data I 5', ('data', ('I', 5))), ('data B 28 byte', ('data', ('B', bytes(28)))), ('data Constr 0 []', ('data', D())), ('data Constr 0 [I 5, B 28 byte]', ('data', D(('I', 5), ('B', bytes(28)))))):
        ghi(f'  {ten}: {cek.co(("con",) + v)}')
    nho, lon = ('con', 'data', D(('I', 5), ('B', bytes(28)))), ('con', 'data', ('List', [('I', i) for i in range(1000)]))
    ghi('  kích thước danh sách data 1000 số:', cek.co(lon), '| equalsData nhỏ-nhỏ', cek.gia_ham('equalsData', [nho, nho]), 'nhỏ-lớn', cek.gia_ham('equalsData', [nho, lon]), 'lớn-lớn', cek.gia_ham('equalsData', [lon, lon]), '| serialiseData lớn', cek.gia_ham('serialiseData', [lon]))
    b = lambda n: ('con', 'bytestring', bytes(n)); ghi('  equalsByteString 32-32:', cek.gia_ham('equalsByteString', [b(32), b(32)]), '32-28:', cek.gia_ham('equalsByteString', [b(32), b(28)]), '32-29:', cek.gia_ham('equalsByteString', [b(32), b(29)]))

    ghi('\n4. Chia số nguyên')
    for a, c in ((17, 5), (-17, 5), (17, -5), (-17, -5)): ghi(f'  {a}, {c}:', ', '.join(f'{f} {cek.BANG[f + "Integer"][2](a, c)[1]}' for f in ('divide', 'mod', 'quotient', 'remainder')))
    for x, y in ((1, 1), (16, 1), (1, 16), (16, 16), (256, 1), (256, 128), (256, 256), (1, 256)): ghi(f'  kích thước {x}, {y}:', ', '.join(f'{f} {cek.gia(cek.CP[f + "Integer"]["cpu"], (x, y))}/{cek.gia(cek.CP[f + "Integer"]["memory"], (x, y))}' for f in ('divide', 'quotient', 'mod')))

    ghi('\n5. Tính lại hoặc gán biến, t = unIData d (3 bước)')
    T = '[(builtin unIData) d]'; bao = lambda t: f'[(lam d {t}) (con data (I 5))]'; cong = lambda ds: ds[0] if len(ds) == 1 else H2('addInteger', ds[0], cong(ds[1:]))
    for so in (2, 3, 4):
        a, c = chay(f'dùng {so} lần, tính lại', bao(cong([T] * so))), chay(f'dùng {so} lần, gán biến', bao(f'[(lam t {cong(["t"] * so)}) {T}]'))
        ghi(f'    gán biến trừ tính lại: {float(phi(c.cpu - a.cpu, c.mem - a.mem)):.2f} lovelace')
    ghi('  phí của unIData:', float(phi(*cek.gia_ham('unIData', [('con', 'data', ('I', 5))]))), '| một bước máy:', float(phi(16000, 100)))

    ghi('\n6. Bình phương liên tiếp từ 2: sau k lần được 2^(2^k)')
    for k in (6, 7, 10, 16, 17, 18, 19): chay(f'k = {k}', binh_phuong(k, '(con unit ())'), han=HAN)
    chay('k = 18, cộng thêm 0', binh_phuong(18, H2('addInteger', 'x', I(0))), han=HAN); chay('k = 17, cộng thêm 0', '[(lam r (con unit ())) ' + binh_phuong(17, H2('addInteger', 'x', I(0))) + ']', han=HAN)
    for z in (1025, 2049, 4097): ghi(f'  một phép nhân {z} x {z} từ:', cek.gia(cek.CP['multiplyInteger']['cpu'], (z, z)), 'cpu')

    ghi('\n7. flat: số tự nhiên, số nguyên, chuỗi byte')
    def bit(f): g = uplc.Ghi(); f(g); s = ''.join(map(str, g.b)); return ' '.join(s[i:i + 8] for i in range(0, len(s), 8))
    for n in (1, 127, 128, 300): ghi(f'  số tự nhiên {n}:', bit(lambda g: g.tu_nhien(n)))
    for n in (0, -1, 1, -2, 150, -150): ghi(f'  số nguyên {n}:', bit(lambda g: g.hs('integer', n)))
    e = uplc.ma((1, 1, 0), doc_hang('(lam x x)')); ghi('  lam x x:', e.hex(), '|', ' '.join(f'{x:08b}' for x in e))
    ghi('  300 byte 0xab: độ dài mã', len(uplc.ma((1, 1, 0), ('con', 'bytestring', b'\xab' * 300))))
    g = uplc.Ghi(); [g.tu_nhien(x) for x in (1, 1, 0)]; g.bit(2, 4); g.bit(0, 4); g.bit(0b10000001, 8); g.bit(0, 8); g.dem(); s = ''.join(map(str, g.b)); dai = bytes(int(s[i:i + 8], 2) for i in range(0, len(s), 8))
    ghi('  lam x x, chỉ số ghi bằng hai nhóm:', dai.hex(), '| giải mã:', in_hang(uplc.giai(dai)[1]), '| mã lại trùng:', uplc.ma(*uplc.giai(dai)) == dai)
    open(G + '/ket-qua/bo_sung.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
