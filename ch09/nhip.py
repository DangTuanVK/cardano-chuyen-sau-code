#!/usr/bin/env python3
"""Các mốc của một khối trong slot của nó, đọc từ nhật ký Debug của hai nút: từ lúc slot bắt đầu tới lúc nút tạo và nút nhận đều nối khối.
Chạy: python3 nhip.py <thư mục chưa tồn tại> [số giây]  -> ket-qua/nhip.txt
Mạng hai pool, f = 0,2, slot 0,1 giây, khối rỗng, hai nút trên cùng một máy."""
import json, os, re, sys, time
from collections import Counter, defaultdict
from datetime import datetime, timezone
from statistics import median, quantiles
G = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [G, G + '/../thuvien']
os.environ.update(NUT='2', HESO='0.2', K='10', NHATKY='ChainDB,ChainSync.Client,BlockFetch,Forge.Loop')
from mang import Mang
out = []
def ghi(*a): s = ' '.join(map(str, a)); print(s, flush=True); out.append(s)
def gio(s):
    a, b = s.rstrip('Z').split('.'); return datetime.strptime(a, '%Y-%m-%dT%H:%M:%S').replace(tzinfo=timezone.utc).timestamp() + float('0.' + b)
def doc(m, i):
    for l in open(f'{m.d}/logs/node{i}/stdout.log', errors='replace'):
        if l.startswith('{'):
            try: e = json.loads(l)
            except ValueError: continue
            yield gio(e['at']), e['ns'], e['data'], l

m = Mang(sys.argv[1], epoch=2000)
if not os.path.exists(m.d):                                        # thư mục đã có: chỉ đọc lại nhật ký
    with m: time.sleep(float(sys.argv[2]) if len(sys.argv) > 2 else 45)
g = json.load(open(m.d + '/shelley-genesis.json')); T0 = json.load(open(m.d + '/byron-genesis.json'))['startTime']      # nút lấy mốc giờ ở genesis Byron, tính tròn giây
L = g['slotLength']; tao = {}; moc = defaultdict(dict); ten = Counter()
nk = {i: list(doc(m, i)) for i in (1, 2)}
for i in nk:
    slot = None
    for t, n, x, l in nk[i]:
        k = n.rsplit('.', 1)[-1]
        if n.startswith('Forge.Loop'):
            if k == 'StartLeadershipCheck': slot = x['slot']; buoc = {}
            buoc.setdefault(k, t)
            if k == 'ForgedBlock': tao[x['block']] = (i, x['slot']); moc[x['block']].update({('tạo', y): z for y, z in buoc.items()})
            if k == 'AdoptedBlock': moc[x.get('blockHash') or x.get('block') or next(h for h in reversed(tao) if tao[h] == (i, slot))][('tạo', k)] = t
for i in nk:
    for t, n, x, l in nk[i]:
        if n.startswith('Forge.Loop'): continue
        for h in set(re.findall(r'[0-9a-f]{64}', l)):
            if h in tao: moc[h].setdefault(('tạo' if tao[h][0] == i else 'nhận', n + ('/' + str(x.get('risingEdge')) if 'risingEdge' in x else '')), t); ten[('tạo' if tao[h][0] == i else 'nhận', n)] += 1
json.dump({h: [tao[h], {f'{a}|{b}': (t - T0 - tao[h][1] * L) * 1000 for (a, b), t in v.items()}] for h, v in moc.items() if h in tao}, open(G + '/du-lieu/nhip.json', 'w'))
ghi(f'{len(tao)} khối; các mốc theo thứ tự trung vị, tính bằng mili giây từ đầu slot (chỉ mốc có ở ít nhất một nửa số khối)')
gop = defaultdict(list)
for h, v in moc.items():
    if h in tao:
        for k, t in v.items(): gop[k].append((t - T0 - tao[h][1] * L) * 1000)
for k, v in sorted(gop.items(), key=lambda z: median(z[1])):
    if len(v) * 2 >= len(tao): q = quantiles(v, n=10); ghi(f'  {k[0]:<5} {k[1]:<62} n = {len(v):>4}  trung vị {median(v):7.2f}  phân vị 10%..90%: {q[0]:7.2f} .. {q[-1]:7.2f}')
def hieu(a, b, dk=lambda v: True):
    d = [(v[b] - v[a]) * 1000 for h, v in moc.items() if h in tao and a in v and b in v and dk(v)]; return f'trung vị {median(d):.2f} ms, nhỏ nhất {min(d):.2f}, lớn nhất {max(d):.2f} (n = {len(d)})'
A = 'ChainDB.AddBlockEvent.'; tt = ('tạo', A + 'PipeliningEvent.SetTentativeHeader'); nhan = ('nhận', 'ChainSync.Client.DownloadedHeader'); xong = ('tạo', A + 'ChangingSelection')
ghi('\nheader tạm công bố -> nút kia nhận header:', hieu(tt, nhan)); ghi('header tạm công bố -> nút tạo đổi chuỗi    :', hieu(tt, xong))
ghi('nút kia nhận header trước khi nút tạo đổi chuỗi:', sum(v[nhan] < v[xong] for h, v in moc.items() if h in tao and nhan in v and xong in v), 'trên', sum(h in tao and nhan in v and xong in v for h, v in moc.items()))
open(G + '/ket-qua/nhip.txt', 'w').write('\n'.join(out) + '\n')
