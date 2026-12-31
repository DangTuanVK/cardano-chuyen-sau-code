#!/usr/bin/env python3
"""So chi phí các cách viết cùng một phép tính, đối chiếu với lệnh aiken uplc eval.
Chạy: python3 chi_phi.py  -> ket-qua/chi_phi.txt (cần aiken trên PATH)"""
import json, os, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
G = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, G)
import cek, uplc
from vi_du import VD, phi
out = []
def ghi(*a): s = ' '.join(map(str, a)); print(s); out.append(s)
I = lambda n: f'(con integer {n})'; B = lambda f, *a: '[' + ' '.join([f] + list(a)) + ']'; H = lambda f, n=0: '(force ' * n + f'(builtin {f})' + ')' * n
CONG = '(lam a (lam b [(builtin addInteger) a b]))'
DK = '[(builtin equalsInteger) (con integer 0) (con integer 0)]'
fs = lambda d: B(H('fstPair', 2), d); sn = lambda d: B(H('sndPair', 2), d); hd = lambda d: B(H('headList', 1), d); tl = lambda d: B(H('tailList', 1), d)
def boc(goi, n, than): return f'[(lam {n} {than}) {goi}]'
NHOM = [('Rẽ nhánh: 0 = 0 chọn 7 hay 8', [
    ('ifThenElse, nhánh là hằng', B(H('ifThenElse', 1), DK, I(7), I(8))), ('ifThenElse, delay và force', f"(force {B(H('ifThenElse', 1), DK, '(delay (con integer 7))', '(delay (con integer 8))')})"),
    ('case trên bool', f'(case {DK} {I(8)} {I(7)})'), ('case trên số nguyên', f'(case {I(0)} {I(7)} {I(8)})')]),
  ('Dựng cặp (2, 3) và cộng hai thành phần', [
    ('mã hóa Scott', f'[[(lam a (lam b (lam k [k a b]))) {I(2)} {I(3)}] {CONG}]'), ('constr và case', f'(case (constr 0 {I(2)} {I(3)}) {CONG})'),
    ('case trên hằng cặp', f'(case (con (pair integer integer) (2, 3)) {CONG})'),
    ('Data', boc(sn(B(H('unConstrData'), B(H('constrData'), I(0), B(H('mkCons', 1), B(H('iData'), I(2)), B(H('mkCons', 1), B(H('iData'), I(3)), '[(builtin mkNilData) (con unit ())]'))))), 'l',
             B(H('addInteger'), B(H('unIData'), hd('l')), B(H('unIData'), hd(tl('l')))))),]),
  ('Tổng danh sách [1, 2, 3, 4, 5]', [
    ('chooseList, headList, tailList', '[(lam f [f f (con (list integer) [1, 2, 3, 4, 5])]) (lam s (lam l (force [(force (force (builtin chooseList))) l (delay (con integer 0)) (delay [(builtin addInteger) [(force (builtin headList)) l] [s s [(force (builtin tailList)) l]]])])))]'),
    ('case trên danh sách', '[(lam f [f f (con (list integer) [1, 2, 3, 4, 5])]) (lam s (lam l (case l (lam x (lam r [(builtin addInteger) x [s s r]])) (con integer 0))))]')]),
  ('Tính lại hoặc dùng chung blake2b_256', [
    ('tính hai lần', B(H('equalsByteString'), *['[(builtin blake2b_256) (con bytestring #0102)]'] * 2)), ('tính một lần, gán biến', boc('[(builtin blake2b_256) (con bytestring #0102)]', 'h', B(H('equalsByteString'), 'h', 'h')))]),
  ('Ví dụ xuyên suốt', [('ví dụ', VD)])]
def aiken(vb):
    with tempfile.NamedTemporaryFile('w', suffix='.uplc') as f:
        f.write(f'(program 1.1.0 {vb})'); f.flush(); r = subprocess.run(['aiken', 'uplc', 'eval', f.name], capture_output=True, text=True); s = r.stdout
        try: d = json.loads(s); return d['cpu'], d['mem'], d['result']
        except ValueError: return ' '.join((r.stdout + r.stderr).split())[:200]
ds = [vb for _, x in NHOM for _, vb in x]
with ThreadPoolExecutor(4) as p: kq = dict(zip(ds, p.map(aiken, ds)))
ghi('aiken:', subprocess.run(['aiken', '--version'], capture_output=True, text=True).stdout.strip())
for ten, x in NHOM:
    ghi('\n' + ten); ghi(f'  {"cách viết":<34}{"flat":>5}{"bước":>6}{"cpu":>10}{"mem":>7}{"lovelace":>10}  kết quả; aiken')
    for t, vb in x:
        may = cek.May(); m = uplc.doc_hang(vb); r = uplc.in_hang(cek.giai_nen(may.chay(m))); a = kq[vb]
        ghi(f'  {t:<34}{len(uplc.ma((1, 1, 0), m)):>5}{sum(may.dem.values()):>6}{may.cpu:>10}{may.mem:>7}{float(phi(may.cpu, may.mem)):>10.1f}  {r}; {"trùng" if a[:2] == (may.cpu, may.mem) else a}')
open(G + '/ket-qua/chi_phi.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
