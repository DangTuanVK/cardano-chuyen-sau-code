#!/usr/bin/env python3
"""Ví dụ của chương: chạy tay từng bước, tính chi phí, gọi theo giá trị và đánh giá lười, vòng lặp vô hạn, trượt ngân sách, kích thước flat.
Chạy: python3 vi_du.py  -> ket-qua/vi_du.txt"""
import os, sys
from fractions import Fraction
G = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, G)
import uplc, cek
from uplc import in_hang, doc_hang
out = []; MH = cek.MH; PM, PC = Fraction(str(MH['price_mem'])), Fraction(str(MH['price_step'])); HAN = (MH['max_tx_ex_steps'], MH['max_tx_ex_mem'])
def ghi(*a): s = ' '.join(map(str, a)); print(s); out.append(s)
def gt(v): return in_hang(cek.giai_nen(v))
def moi_truong(e, ds=()):
    r = []
    while e: r.append(gt(e[0])); e = e[1]
    return '[' + ', '.join(r) + ']'
def khung(k):
    c = k[0]
    if c == 'áp_hạng': return f'[_ ({h_env(k[1], k[2])}, {moi_truong(k[2])})]'
    if c == 'áp_hàm': return f'[{gt(k[1])} _]'
    if c == 'áp_giá_trị': return f'[_ {gt(k[1])}]'
    if c == 'force': return '(force _)'
    if c == 'case': return f'(case _ {len(k[1])} nhánh)'
    return f'(constr {k[1]} {" ".join(map(gt, k[2]))} _ còn {len(k[3])})'
def h_env(m, e):
    n = 0
    while e: n, e = n + 1, e[1]
    return in_hang(m, tuple('xyzuvw'[:n][::-1]) if n > 1 else ('x',) * n)
def ngan(ng):
    r = []
    while ng: r.append(khung(ng[0])); ng = ng[1]
    return ' · '.join(r) or 'rỗng'
def in_tt(tt):
    if tt[0] == 'tính': return f'{ngan(tt[1])} ; {moi_truong(tt[2])} ▷ {h_env(tt[3], tt[2])}'
    if tt[0] == 'trả': return f'{ngan(tt[1])} ◁ {gt(tt[2])}'
    return f'dừng {gt(tt[1])}'
def phi(c, m): return PC * c + PM * m
def chay(ten, vb, tung_buoc=False, **k):
    m = doc_hang(vb) if isinstance(vb, str) else vb; may = cek.May(**k); n = [0]
    def xem(s, tt): ghi(f'  {n[0]:2d}. {in_tt(tt)}'); n[0] += 1
    try: r = gt(may.chay(m, xem if tung_buoc else None))
    except cek.LoiChay as e: r = f'LỖI ({type(e).__name__}: {e})'
    ghi(f'{ten}: {r} | bước {sum(may.dem.values())} {({k: v for k, v in may.dem.items() if v})} | hàm {may.goi} | cpu {may.cpu}, mem {may.mem} | {float(phi(may.cpu, may.mem)):.2f} lovelace | flat {len(uplc.ma((1, 1, 0), m))} byte')
    return may

def thu(vb, mem, t):
    try: return gt(cek.May((10 ** 10, mem), t).chay(doc_hang(vb)))
    except cek.HetNganSach: return None

VD = '[(lam x [(builtin multiplyInteger) x x]) [(builtin addInteger) (con integer 2) (con integer 3)]]'
if __name__ == '__main__':
    ghi('1. Ví dụ xuyên suốt:', VD); chay('kết quả', VD, True)
    b = uplc.ma((1, 1, 0), doc_hang(VD)); ghi('flat:', b.hex(), len(b), 'byte'); ghi('dãy bit:', ' '.join(f'{x:08b}' for x in b))
    ghi('\n2. Rút gọn từng bước cùng hạng'); m, may = doc_hang(VD), cek.May(); ghi('  ', in_hang(m))
    while (y := cek.rut(m, may)) is not None: m = y; ghi('->', in_hang(m))

    ghi('\n3. Thứ tự tính và nhánh lười')
    DK = '[(builtin equalsInteger) (con integer 0) (con integer 0)]'; CH = '[(builtin divideInteger) (con integer 1) (con integer 0)]'
    chay('ifThenElse, hai nhánh tính trước', f'[(force (builtin ifThenElse)) {DK} (con integer 7) {CH}]')
    chay('ifThenElse, hai nhánh bọc delay', f'(force [(force (builtin ifThenElse)) {DK} (delay (con integer 7)) (delay {CH})])')
    chay('case trên bool', f'(case {DK} {CH} (con integer 7))')
    chay('tham số không dùng tới', f'[(lam x (con integer 7)) {CH}]')
    chay('đối số sai kiểu, chưa đủ đối số', '[(builtin addInteger) (con unit ())]'); chay('đối số sai kiểu, đủ đối số', '[(builtin addInteger) (con unit ()) (con integer 1)]')

    ghi('\n4. constr và case'); chay('tổng hai trường', '(case (constr 1 (con integer 2) (con integer 3)) (error) (lam a (lam b [(builtin addInteger) a b])))', True)

    ghi('\n5. Đệ quy: tổng 1..n bằng tự áp')
    # s = λs.λn. case (n = 0) (n + s s (n-1)) 0
    TONG = '[(lam f [f f (con integer {n})]) (lam s (lam n (case [(builtin equalsInteger) n (con integer 0)] [(builtin addInteger) n [s s [(builtin subtractInteger) n (con integer 1)]]] (con integer 0))))]'
    for n in (0, 1, 2, 10, 100, 1000): chay(f'n = {n}', TONG.format(n=n))
    a, c = chay('n = 10', TONG.format(n=10)), chay('n = 11', TONG.format(n=11)); dc, dm = c.cpu - a.cpu, c.mem - a.mem; z = chay('n = 0', TONG.format(n=0))
    ghi('mỗi vòng thêm', dc, 'cpu,', dm, 'mem; số vòng tối đa trong một giao dịch: theo cpu', (HAN[0] - z.cpu) // dc, ', theo mem', (HAN[1] - z.mem) // dm)
    N = min((HAN[0] - z.cpu) // dc, (HAN[1] - z.mem) // dm)
    for n in (N, N + 1): chay(f'n = {n}, hạn mức giao dịch', TONG.format(n=n), han=HAN)

    ghi('\n6. Vòng lặp vô hạn và trượt ngân sách, hạng [(lam x [x x]) (lam x [x x])]'); W = '[(lam x [x x]) (lam x [x x])]'
    for t in (1, 200): m = chay(f'trượt {t}, hạn mức giao dịch', W, han=HAN, truot=t); ghi('   số lần trừ ngân sách:', m.so_tru, '| vượt mem:', m.mem - HAN[1])
    c, b = 16000, 100; ghi('giá một bước máy:', float(phi(c, b)), 'lovelace | bước tối đa theo mem:', HAN[1] // b, '| theo cpu:', HAN[0] // c, '| phí khi dùng hết hạn mức giao dịch:', float(phi(*HAN)))
    ghi('trượt không đổi kết luận, thử mọi hạn mức mem từ 0 tới 2000 với ví dụ xuyên suốt:', all(thu(VD, h, 1) == thu(VD, h, 200) for h in range(2001)), '| hạn mức mem nhỏ nhất đủ chạy:', next(h for h in range(2001) if thu(VD, h, 200)))

    ghi('\n7. Giá của các hàm theo kích thước (số từ 64 bit)')
    for f in ('addInteger', 'multiplyInteger', 'divideInteger', 'equalsInteger'):
        ghi(f, '|', '; '.join(f'{x}x{y}: {cek.gia(cek.CP[f]["cpu"], (x, y))}/{cek.gia(cek.CP[f]["memory"], (x, y))}' for x, y in ((1, 1), (2, 1), (1, 2), (4, 4), (16, 16), (64, 64), (256, 256))))
    for n in (0, 1, -1, 2 ** 64 - 1, 2 ** 64, -2 ** 64, 2 ** 128 - 1, 2 ** 128): ghi('  kích thước của', n, '=', cek.co_nguyen(n))
    ghi('  chuỗi byte 0, 8, 9, 32, 64 byte:', [cek.co_byte(bytes(n)) for n in (0, 8, 9, 32, 64)], '| Data:', in_hang(('con', 'data', ('Constr', 0, [('I', 5), ('B', bytes(28))]))), '=', cek.co_data(('Constr', 0, [('I', 5), ('B', bytes(28))])))
    ghi('\n8. Phạm vi tĩnh và bài toán chữ ký')
    chay('phạm vi tĩnh', '[(lam x [(lam f [(lam x [f (con integer 0)]) (con integer 2)]) (lam y x)]) (con integer 1)]')
    c, m = cek.gia_ham('verifyEd25519Signature', [('con', 'bytestring', bytes(n)) for n in (32, 32, 64)]); ghi('verifyEd25519Signature, thông điệp 32 byte: cpu', c, 'mem', m)
    ct, mt = c + 300000, m + 3000; ghi('mỗi chữ ký kèm một vòng 300000 cpu, 3000 mem: tối đa', min(HAN[0] // ct, HAN[1] // mt), '(cpu', HAN[0] // ct, ', mem', HAN[1] // mt, ') | phí mỗi chữ ký', f'{float(phi(ct, mt)):.1f}')
    c, m = cek.gia_ham('multiplyInteger', [('con', 'integer', 1 << 16383)] * 2); ghi('nhân hai số 256 từ: cpu', c, 'mem', m, '| bằng', c // 16000, 'bước máy | số lần tối đa theo cpu', HAN[0] // c, 'theo mem', HAN[1] // m)
    open(G + '/ket-qua/vi_du.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
