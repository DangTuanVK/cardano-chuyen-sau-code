#!/usr/bin/env python3
"""Lặp thí nghiệm chi hai lần trên nhiều mạng và xem giao dịch C, gửi lại sau khi quay lui, có ở lại trên chuỗi không.
Chạy: python3 gui_lai.py <tiền tố thư mục chưa tồn tại> [số mạng]  -> ket-qua/gui_lai.txt
Với mạng mà C không có trên chuỗi sau 10 giây, in diễn biến ở nút 1 từ lúc nhận C, đọc trong nhật ký của nút."""
import json, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
G = os.path.dirname(os.path.abspath(__file__)); out = []
def ghi(*a): s = ' '.join(map(str, a)); print(s, flush=True); out.append(s)

def chay(i):
    d, xn = f'{sys.argv[1]}-{i}', (3, 6)[i % 2]
    r = subprocess.run([sys.executable, G + '/chi_hai_lan.py', d, str(xn), 'con'], capture_output=True, text=True, timeout=400)
    m = re.search(r'sau thêm ([\d.]+) giây, UTXO của nút 1: .*C (có|không)', r.stdout)
    return i, d, (float(m[1]), m[2] == 'có') if m else None, (r.stderr.strip().splitlines() or ['?'])[-1]

def nhat_ky(d):
    """Sự kiện ở nút 1 kể từ lần nhận C: (ms từ lúc nhận, sự kiện, số khối)."""
    r = []
    for l in open(d + '/logs/node1/stdout.log', errors='replace'):
        try: x = json.loads(l)
        except ValueError: continue
        t = x['ns'].split('.')[-1]; v = x['data']
        h, p, s = x['at'][11:-1].split(':'); ms = (int(h) * 3600 + int(p) * 60 + float(s)) * 1000
        if t == 'AddedTx': r = [(ms, t, '')]
        elif r and t in ('ForgedBlock', 'RemoveTxs', 'SwitchedToAFork', 'AddedToCurrentChain'): r.append((ms, t, v.get('blockNo', v.get('newSuffixSelectView', {}).get('blockNo', ''))))
    i = next((k for k, x in enumerate(r) if x[1] == 'RemoveTxs'), 0)          # khối làm C rời vùng chờ, và lần đổi nhánh kế tiếp
    j = next((k for k in range(i, len(r)) if r[k][1] == 'SwitchedToAFork'), len(r) - 1)
    return [(round(a - r[0][0]), b, c) for a, b, c in r[:1] + r[max(1, i - 2):j + 1]]

def nut_khac(d):
    """Các nút 2, 3 nhận C vào vùng chờ sau lần gửi lại (theo mã giao dịch cuối cùng nút 1 nhận)."""
    def them(i): return [(x['at'], x['data']['tx']['txid']) for l in open(f'{d}/logs/node{i}/stdout.log', errors='replace') if '"Mempool.AddedTx"' in l for x in [json.loads(l)]]
    t, c = them(1)[-1]
    return [i for i in (2, 3) if any(a >= t and b == c for a, b in them(i))]

if __name__ == '__main__':
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 40
    with ThreadPoolExecutor(10) as ex: kq = list(ex.map(chay, range(n)))
    xong = [x for x in kq if x[2]]; mat = [x for x in xong if not x[2][1]]; co = sorted(x[2][0] for x in xong if x[2][1])
    ghi(f'{n} mạng, {len(xong)} mạng chạy hết; C có trên chuỗi của nút 1: {len(co)}, không có sau 10 giây: {len(mat)}')
    if co: ghi(f'thời gian tới khi C có trên chuỗi: từ {co[0]:.1f} tới {co[-1]:.1f} giây, trung vị {co[len(co) // 2]:.1f} giây')
    ghi(f'nút 2 hoặc 3 nhận C vào vùng chờ sau lần gửi lại: {sum(bool(nut_khac(x[1])) for x in xong)}/{len(xong)} mạng')
    hong = [x for x in kq if not x[2]]
    for ly in sorted({x[3] for x in hong}): ghi(f'không tới bước gửi lại C: {sum(x[3] == ly for x in hong)} mạng, {ly}')
    for i, d, *_ in mat:
        ghi(f'mạng {i}, nút 1, tính từ lúc nhận C:')
        for ms, t, b in nhat_ky(d)[:8]: ghi(f'  {ms:>5} ms  {t}' + (f' khối {b}' if b != '' else ''))
    open(G + '/ket-qua/gui_lai.txt', 'w').write('\n'.join(out) + '\n')
