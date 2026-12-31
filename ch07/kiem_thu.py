#!/usr/bin/env python3
"""Chạy bộ kiểm thử của hợp đồng gốc, sau đó in phản ví dụ và quá trình rút gọn ở vài biến thể hở.
Chạy: python3 kiem_thu.py  -> ket-qua/kiem_thu.txt   (khoảng 10 giây; cần aiken 1.1.24)"""
import json, os, re, shutil, subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor
from bien_the import BT, D, G
MT = {**os.environ, 'RAYON_NUM_THREADS': '1'}; TEN = ('goc', 'khong-nhan', 'bo-dia-chi-tra', 'bo-gia-tri-tra', 'bo-gia-tri-noi', 'bo-datum', 'bo-kich-ban', 'nhan-khong-ky')
def chay(ten, *them):
    _, tep, cu, moi, _ = next(b for b in BT if b[0] == ten)
    with tempfile.TemporaryDirectory() as t:
        d = t + '/k'; shutil.copytree(D, d); s = open(f'{d}/{tep}').read(); open(f'{d}/{tep}', 'w').write(s.replace(cu, moi) if cu else s)
        r = subprocess.run(['aiken', 'check', '--seed', '1', *them, d], capture_output=True, text=True, env=MT); return json.loads(r.stdout), r.stderr
if __name__ == '__main__':
    out = []; ghi = lambda *a: (print(*a), out.append(' '.join(map(str, a))))
    with ThreadPoolExecutor(8) as p: kq = list(p.map(lambda t: chay(t) if t == 'goc' else chay(t, '-m', 'sua_thi_tu_choi'), TEN))
    k, _ = kq[0]; ghi('[1] Bản gốc, aiken check --seed 1:', k['summary'])
    for m in k['modules']:
        for x in m['tests']: u = x.get('execution_units'); ghi(f'    {x["title"]:<36}{x["status"]:<6}' + (f'{u["mem"]:>8} mem {u["cpu"]:>11} cpu' if u else f'{x["iterations"]} lần'))
    ghi('\n[2] Tính chất sua_thi_tu_choi trên các biến thể: phản ví dụ sau khi rút gọn')
    for t, (k, e) in list(zip(TEN, kq))[1:]:
        x = next(x for m in k['modules'] for x in m['tests']); so = re.search(r'from (\d+)', e)[1], re.search(r'after (\d+)', e)[1]; ghi(f'    {t:<18}lần {x["iterations"]:>3}: {re.sub(chr(10) + " *", " ", str(x.get("counterexample")))}   | rút gọn từ {so[0]} lựa chọn, {so[1]} bước')
    open(G + '/ket-qua/kiem_thu.txt', 'w').write('\n'.join(out) + '\n')
