#!/usr/bin/env python3
"""Chạy uplc.py và cek.py trên bộ kiểm hợp chuẩn của kho plutus (kết quả, ngân sách, tệp flat), và đối chiếu máy CEK với rút gọn từng bước.
Chạy: python3 hop_chuan.py  -> ket-qua/hop_chuan.txt (cần kho plutus, biến KHO_PLUTUS)"""
import glob, os, re, sys, threading
from collections import Counter
G = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, G)
import uplc, cek
K = os.environ.get('KHO_PLUTUS', G + '/../../code-cardano/plutus') + '/plutus-conformance/test-cases/uplc/evaluation'; out = []
def ghi(*a): s = ' '.join(map(str, a)); print(s); out.append(s)
def chay_mot(vb):
    """-> (kết luận, hạng kết quả, ngân sách)"""
    try:
        v, m = uplc.doc(vb)
        if not uplc.dong(m): return 'parse/decode error', None, None
    except uplc.LoiDoc: return 'parse/decode error', None, None
    # bộ kiểm chạy với giao thức mới nhất của kho (12): case trên Data có hiệu lực ở 1.2.0; biến thể mặc định không chặn độ lớn số nguyên
    may = cek.May(case_data=v >= (1, 2, 0))
    try: r = cek.giai_nen(may.chay(m))
    except cek.LoiChay: return 'evaluation failure', None, None
    return 'giá trị', r, (may.cpu, may.mem)
def chinh():
    D, flat, rg, lech, ho = Counter(), Counter(), Counter(), [], Counter()
    for f in sorted(glob.glob(K + '/**/*.uplc', recursive=True)):
        ten = os.path.relpath(f, K); vb = open(f, encoding='utf-8').read(); mong = open(f + '.expected', encoding='utf-8').read().strip()
        try: kl, r, ns = chay_mot(vb)
        except uplc.ChuaHoTro as e: D['không hỗ trợ'] += 1; ho[str(e).split('_')[0]] += 1; continue
        if mong in ('evaluation failure', 'parse/decode error'): dat = kl == mong
        else:
            b = open(f[:-5] + '.budget.expected').read(); c, m = map(int, re.findall(r'\d+', b)[:2])
            dat = kl == 'giá trị' and uplc.bo_ten(r) == uplc.bo_ten(uplc.doc(mong)[1]) and ns == (c, m)
        D[('đạt: ' if dat else 'lệch: ') + (mong if mong in ('evaluation failure', 'parse/decode error') else 'giá trị và ngân sách')] += 1
        if not dat: lech.append((ten, kl, ns))
        if kl == 'parse/decode error': continue
        v, h = uplc.doc(vb); g = f[:-5] + '.flat'
        if os.path.exists(g):
            b = open(g, 'rb').read(); flat['mã hóa trùng từng byte' if uplc.ma(v, h) == b else 'mã hóa khác'] += 1; flat['giải mã trùng' if uplc.bo_ten(uplc.giai(b)[1]) == uplc.bo_ten(h) else 'giải mã khác'] += 1
        # rút gọn từng bước, giới hạn 3000 bước để tránh các ca dài
        may = cek.May(case_data=v >= (1, 2, 0)); x, n = h, 0
        try:
            while n < 3000 and (y := cek.rut(x, may)) is not None: x, n = y, n + 1
            if n == 3000: rg['bỏ qua (trên 3000 bước)'] += 1
            else: rg['trùng máy CEK' if kl == 'giá trị' and uplc.bo_ten(x) == uplc.bo_ten(r) else 'khác'] += 1
        except cek.LoiChay: rg['trùng máy CEK' if kl == 'evaluation failure' else 'khác'] += 1
    ghi('số ca:', sum(D.values()))
    for k, v in sorted(D.items()): ghi(f'  {k}: {v}')
    ghi('không hỗ trợ theo nhóm:', dict(ho.most_common()))
    ghi('flat:', dict(flat)); ghi('rút gọn từng bước so với máy CEK:', dict(rg))
    ghi('các ca lệch:', len(lech))
    for x in lech: ghi('  ', *x)
    # độ nhạy của phép kiểm: tăng hệ số cpu theo kích thước của addInteger thêm 1, đếm số ca lệch ngân sách
    c = cek.CP['addInteger']['cpu']['arguments']; c['slope'] += 1; n = 0
    for f in sorted(glob.glob(K + '/**/*.uplc', recursive=True)):
        if not os.path.exists(f[:-5] + '.budget.expected') or open(f + '.expected', encoding='utf-8').read().strip() in ('evaluation failure', 'parse/decode error'): continue
        try: kl, r, ns = chay_mot(open(f, encoding='utf-8').read())
        except uplc.ChuaHoTro: continue
        n += ns != tuple(map(int, re.findall(r'\d+', open(f[:-5] + '.budget.expected').read())[:2]))
    c['slope'] -= 1; ghi('tăng hệ số cpu của addInteger thêm 1: số ca lệch ngân sách:', n)
    open(G + '/ket-qua/hop_chuan.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
threading.stack_size(512 << 20); t = threading.Thread(target=chinh); t.start(); t.join()
