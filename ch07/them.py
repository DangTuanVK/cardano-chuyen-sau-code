#!/usr/bin/env python3
"""Biên dịch các hợp đồng bổ sung (them/): đơn có token chứng nhận, kiểm gộp bằng hai kịch bản; dịch ky_quy ở ba mức vết;
kiểm thử đột biến ở biên của bốn phép so thời gian.
Chạy: python3 them.py  -> them.json, ket-qua/them.txt   (khoảng 30 giây; cần aiken 1.1.24)"""
import json, os, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from bien_the import D, G, V
sys.path[:0] = [G + '/../ch05', G + '/../thuvien']
import cbor, uplc
MT = {**os.environ, 'RAYON_NUM_THREADS': '1'}
BIEN = [('goc', '', '', 'bản gốc'),
        ('giao', '(t <= don.han_giao)', '(t < don.han_giao)', 'Giao: u < H'),
        ('huy', '> don.han_giao)', '>= don.han_giao)', 'Huy: l >= H'),
        ('khieu-nai', '<= han_kiem)', '< han_kiem)', 'KhieuNai: u < h'),
        ('het-kiem', '> han_kiem)', '>= han_kiem)', 'HetKiem: l >= h')]
KHONG_DOT = ('assets.quantity_of(gd.mint, ma, ten) == -1,', 'True,')                        # biến thể hở của chung_nhan: kết thúc đơn mà không đòi đốt token
def dich(t, ten, *co, tep=(), sua=None):
    """Bản sao của ky-quy kèm các tệp của them/ -> {tên: mã biên dịch}."""
    d = f'{t}/{ten}'; shutil.copytree(D, d)
    for f in tep: shutil.copy(f'{G}/them/{f}.ak', f'{d}/validators/{f}.ak')
    if sua: q = f'{d}/validators/chung_nhan.ak'; s = open(q).read(); assert s.count(sua[0]) == 1; open(q, 'w').write(s.replace(*sua))
    r = subprocess.run(['aiken', 'build', *co, d], capture_output=True, text=True, env=MT); assert not r.returncode, r.stderr
    return {v['title']: v['compiledCode'] for v in json.load(open(d + '/plutus.json'))['validators'] if not v['title'].endswith('.else')}
def thu(t, bt):
    ten, cu, moi, _ = bt; d = f'{t}/b-{ten}'; shutil.copytree(D, d); shutil.copy(G + '/them/bien.ak', d + '/validators/bien.test.ak'); s = open(f'{d}/{V}').read(); assert not cu or s.count(cu) == 1, ten
    open(f'{d}/{V}', 'w').write(s.replace(cu, moi) if cu else s)
    k = json.loads(subprocess.run(['aiken', 'check', '--seed', '1', d], capture_output=True, text=True, env=MT).stdout)
    return {m['name']: [(x['title'], x['status'] == 'pass') for x in m['tests']] for m in k['modules']}
def nut(m): return 1 + sum(map(nut, uplc.con_truc_tiep(m)))
TEN = 'ma_d c tail head cons chooseList snd fst ifThenElse ma truong sau rdm muc_dich f_md khoa_tk tim ds chua_dung1 chua_dung2 tim_ rut'.split()
def doc_lai(m, ten=(), bo=None):
    """Hạng viết lại cho dễ đọc: [(lam x M) N] và case (constr 0 N...) (lam x... M) thành let; force (f a (delay b) (delay c)) thành f(a, b, c). Tên biến lấy theo thứ tự từ TEN."""
    bo = bo if bo is not None else iter(TEN); d = lambda x, t=ten: doc_lai(x, t, bo); c = m[0]
    if c == 'var': return ten[m[1] - 1]
    if c == 'builtin': return m[1]
    if c == 'con': return uplc.in_hs(m[1], m[2])
    if c == 'error': return 'error'
    if c == 'delay': return d(m[1])
    if c == 'force': return d(m[1])
    if c == 'lam': x = next(bo); return f'fn({x}) {{\n{d(m[2], (x,) + tuple(ten))}\n}}'
    if c == 'case' and m[1][0] == 'constr' and m[1][1] == 0 and len(m[2]) == 1: ds, f = m[1][2], m[2][0]
    elif c == 'app':
        ds = []
        while m[0] == 'app': ds.insert(0, m[2]); m = m[1]
        f = m
    else: raise ValueError(c)
    v = [d(x) for x in ds]; t = tuple(ten); g = ''
    while f[0] == 'lam' and v: x = next(bo); g += f'let {x} = {v.pop(0)}\n'; t = (x,) + t; f = f[2]
    if g and not v: return g + d(f, t)
    return g + d(f, t) + '(' + ', '.join(v) + ')'
if __name__ == '__main__':
    ra = []; ghi = lambda *a: (print(*a), ra.append(' '.join(map(str, a))))
    with tempfile.TemporaryDirectory() as t, ThreadPoolExecutor(8) as p:
        a = p.submit(dich, t, 'them', tep=('chung_nhan', 'tach')); kd = p.submit(dich, t, 'kd', tep=('chung_nhan',), sua=KHONG_DOT); m = {x: p.submit(dich, t, x, '-t', x, '-f', f) for x, f in (('silent', 'all'), ('compact', 'all'), ('verbose', 'all'))}
        nd = p.submit(dich, t, 'nd', '-t', 'verbose', '-f', 'user-defined'); b = list(p.map(lambda x: thu(t, x), BIEN))
        k = a.result(); them = {n.split('.')[-2]: k[n] for n in k if n.startswith(('chung_nhan', 'tach'))}
        them['khong_dot'] = kd.result()['chung_nhan.chung_nhan.spend']
        vet = {**{x: f.result()['ky_quy.ky_quy.spend'] for x, f in m.items()}, 'verbose, chỉ vết của người viết': nd.result()['ky_quy.ky_quy.spend']}
    ghi('[1] kịch bản bổ sung, byte:', {n: len(x) // 2 for n, x in them.items()})
    ghi('[2] ky_quy theo mức vết')
    for n, x in vet.items(): h = uplc.giai(cbor.giai(bytes.fromhex(x))[0])[1]; ghi(f'    {n:<33}{len(x)//2:>5} byte {nut(h):>5} nút {uplc.in_hang(h).count("(builtin trace)"):>3} lần nhắc hàm trace')
    h = uplc.giai(cbor.giai(bytes.fromhex(them['khoa']))[0])[1]; ghi('[3] kịch bản khóa của tach.ak,', nut(h), 'nút, viết lại cho dễ đọc (tên biến do chương trình đặt):'); ghi(doc_lai(h))
    ghi('[4] đột biến ở biên: phép thử hỏng trong bộ 14 phép thử | trong tám ca biên')
    for (ten, _, _, mt), r in zip(BIEN, b):
        h = lambda f: ', '.join(x for n, ds in r.items() if f(n) for x, dat in ds if not dat) or 'không có'
        ghi(f'    {mt:<17} {h(lambda n: "bien" not in n)} | {h(lambda n: "bien" in n)}')
    json.dump({**them, **{'vet-' + n: vet[n] for n in ('silent', 'compact', 'verbose')}}, open(G + '/them.json', 'w'), indent=1); open(G + '/ket-qua/them.txt', 'w').write('\n'.join(ra) + '\n')
