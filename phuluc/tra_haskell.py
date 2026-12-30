#!/usr/bin/env python3
"""Chỉ mục Haskell cho sách (ScanPulse 1.19.0 không đọc Haskell).
  tra_haskell.py lap <thư mục mã> <chi-muc.db>   lập chỉ mục
  tra_haskell.py ai-goi <db> <tên>               nơi định nghĩa và các hàm nhắc tới tên
  tra_haskell.py goi-gi <db> <tên> [đoạn đường dẫn]
  tra_haskell.py canh <db> <tệp: mỗi dòng "A B">  kiểm cặp A nhắc tới B
Phân giải tên theo thứ tự: cùng mô-đun, mô-đun được import, tên duy nhất trong toàn chỉ mục.
Cần: pip install tree-sitter tree-sitter-haskell. Giới hạn: "nhắc tới" chưa chắc là gọi; không phân giải thể hiện của lớp kiểu (đánh dấu 'lop'),
không theo tái xuất (đánh dấu 'mo'). Kết quả chỉ để tìm đường: phải mở mã đọc lại."""
import os, re, sqlite3, sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
KIEU = {'function', 'bind', 'signature'}

def phan_tich(a):
    goc, p = a
    import tree_sitter_haskell; from tree_sitter import Language, Parser
    src = open(os.path.join(goc, p), 'rb').read()
    # thay chỉ thị CPP bằng dòng trống, giữ số dòng
    src = re.sub(rb'(?m)^#(if|ifdef|ifndef|else|elif|endif|include|define|undef|error)[^\n]*', b'', src)
    cay = Parser(Language(tree_sitter_haskell.language())).parse(src)
    val = lambda x: x() if callable(x) else x
    root = val(cay.root_node); kind = lambda n: val(n.type) if hasattr(n, 'type') else val(n.kind)
    def con(n):
        c = n.children
        if callable(c): c = c()
        return c
    def chu(n):
        b = (val(n.start_byte), val(n.end_byte)); return src[b[0]:b[1]].decode('utf-8', 'replace')
    def dong(n): 
        s = val(n.start_point) if hasattr(n, 'start_point') else val(n.start_position)
        return (s[0] if isinstance(s, tuple) else s.row) + 1
    t = src.decode('utf-8', 'replace')
    m = re.search(r'(?m)^module\s+([\w.\']+)', t); mod = m.group(1) if m else p
    imp = re.findall(r'(?m)^import\s+(?:safe\s+)?(?:qualified\s+)?(?:"[^"]*"\s+)?([A-Z][\w.\']*)', t)
    dn, nh = {}, set()
    def ten(n):
        for c in con(n):
            if kind(c) in ('variable', 'prefix_id'): return chu(c).strip('()')
        return None
    def di(n, chu_ham, lop):
        k = kind(n)
        if k in ('import', 'imports', 'header', 'comment', 'haddock', 'pragma'): return
        if k in ('class', 'instance', 'class_declarations', 'instance_declarations'): lop = 'lop'
        if k in KIEU and chu_ham is None:
            x = ten(n)
            if x:
                cu = dn.get(x)
                if cu is None or cu[1] == 'signature' : dn[x] = (cu[0] if cu else dong(n), k, lop)
                if k == 'signature': return
                chu_ham = x
                for c in con(n)[1:]: di(c, chu_ham, lop)
                return
        if k == 'signature': return
        if k == 'variable' and chu_ham: nh.add((chu_ham, chu(n), dong(n)))
        for c in con(n): di(c, chu_ham, lop)
    di(root, None, '')
    return p, mod, imp, [(a, *b) for a, b in dn.items()], list(nh)

def lap(goc, db):
    fs = []
    for d, ds, f in os.walk(goc):
        ds[:] = [x for x in ds if x not in ('.git', 'dist-newstyle', 'golden', 'doc', 'cardano-ledger-mary', 'cardano-ledger-protocol') and not re.match(r'(test|bench|demo)', x)]
        fs += [(goc, os.path.relpath(os.path.join(d, x), goc)) for x in f if x.endswith('.hs')]
    if os.path.exists(db): os.remove(db)
    c = sqlite3.connect(db)
    c.executescript('create table dn(ten,tep,mod,dong,kieu,lop);create table nhac(tu,tep,mod,den,dong);create table imp(mod,tep,den);')
    loi = []
    with ProcessPoolExecutor(16) as ex:
        kq = [ex.submit(phan_tich, a) for a in fs]
        for a, k in zip(fs, kq):
            try: p, m, i, ds, ns = k.result()
            except Exception as e: loi.append((a[1], repr(e)[:100])); continue
            c.executemany('insert into dn values(?,?,?,?,?,?)', [(x, p, m, l, k2, lp) for x, l, k2, lp in ds])
            c.executemany('insert into nhac values(?,?,?,?,?)', [(u, p, m, v, l) for u, v, l in ns])
            c.executemany('insert into imp values(?,?,?)', [(m, p, x) for x in i])
    c.executescript('create index a on dn(ten);create index b on nhac(den);create index d on nhac(tu);create index e on imp(tep);'); c.commit()
    n = lambda s: c.execute(s).fetchone()[0]
    print(f"{len(fs)} tệp, {n('select count(*) from dn')} định nghĩa, {n('select count(*) from nhac')} lời nhắc tên, {len(loi)} tệp lỗi")
    for l in loi[:5]: print('  lỗi', *l)

def giai(c, ten, tep, mod):
    ds = c.execute('select tep,mod,dong,lop from dn where ten=?', (ten,)).fetchall()
    x = [d for d in ds if d[0] == tep]
    if x: return x, 'cung-mo-dun'
    im = {r[0] for r in c.execute('select den from imp where tep=?', (tep,))}
    x = [d for d in ds if d[1] in im]
    if x: return x, 'import'
    if len(ds) == 1: return ds, 'duy-nhat'
    return ds, 'mo' if ds else 'ngoai'

def main():
    v = sys.argv
    if len(v) < 4: sys.exit(__doc__)
    if v[1] == 'lap': return lap(v[2], v[3])
    c = sqlite3.connect(v[2])
    if v[1] == 'ai-goi':
        for d in c.execute('select tep,dong,kieu,lop from dn where ten=?', (v[3],)): print('ĐN ', f'{d[0]}:{d[1]}', d[3])
        for tu, tep, mod, l in c.execute('select tu,tep,mod,min(dong) from nhac where den=? group by tu,tep', (v[3],)).fetchall():
            ds, k = giai(c, v[3], tep, mod)
            if ds: print('   ', tu, f'{tep}:{l}', k, '->', '; '.join(f'{x[0]}:{x[2]}' for x in ds[:2]))
    elif v[1] == 'goi-gi':
        q = '%' + (v[4] if len(v) > 4 else '') + '%'
        for tep, mod, den, l in c.execute('select tep,mod,den,min(dong) from nhac where tu=? and tep like ? group by tep,den order by tep,min(dong)', (v[3], q)).fetchall():
            ds, k = giai(c, den, tep, mod)
            if ds: print(f'{tep}:{l}', den, k, '->', '; '.join(f'{x[0]}:{x[2]}{" lop" if x[3] else ""}' for x in ds[:2]))
    elif v[1] == 'canh':
        for s in open(v[3], encoding='utf-8'):
            if len(s.split()) != 2: continue
            a, b = s.split(); r = c.execute('select tep,mod,min(dong) from nhac where tu=? and den=? group by tep', (a, b)).fetchall()
            if not r: print(f'KHÔNG   {a} -> {b}')
            for tep, mod, l in r[:3]: print(f'{giai(c, b, tep, mod)[1]:<12}{a} -> {b}  {tep}:{l}')
main()
