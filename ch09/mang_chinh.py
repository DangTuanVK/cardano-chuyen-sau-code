#!/usr/bin/env python3
"""Mạng chính qua Koios (chỉ đọc): khoảng cách slot giữa hai khối kế tiếp và bộ đếm chứng chỉ vận hành.
Chạy: python3 mang_chinh.py        dùng du-lieu/khoi.json, lần đầu tải về
      python3 mang_chinh.py tai    tải lại các khối gần nhất   -> ket-qua/mang_chinh.txt"""
import json, os, sys, time, urllib.request
from collections import Counter
G = os.path.dirname(os.path.abspath(__file__)); F = G + '/du-lieu/khoi.json'; out = []
def ghi(*a): s = ' '.join(map(str, a)); print(s); out.append(s)
def goi(p):
    r = urllib.request.Request('https://api.koios.rest/api/v1/' + p, None, {'accept': 'application/json', 'user-agent': 'python'})
    for lan in range(4):
        try: return json.load(urllib.request.urlopen(r, timeout=12))
        except OSError: time.sleep(1)
    raise SystemExit('Koios không trả lời')
if 'tai' in sys.argv or not os.path.exists(F):
    dau = goi('blocks?select=block_height&limit=1')[0]['block_height'] - 20; ds = []
    for i in range(10):
        ds += goi(f'blocks?block_height=lte.{dau - 1000*i}&block_height=gt.{dau - 1000*i - 1000}&order=block_height.desc&limit=1000&select=hash,block_height,abs_slot,epoch_no,epoch_slot,pool,op_cert_counter,parent_hash,proto_major'); time.sleep(.3)
    os.makedirs(G + '/du-lieu', exist_ok=True); json.dump(ds, open(F, 'w'))
d = sorted(json.load(open(F)), key=lambda x: x['block_height']); N = len(d)
ghi(f"{N} khối kế tiếp, từ {d[0]['block_height']} tới {d[-1]['block_height']}, epoch {d[0]['epoch_no']}..{d[-1]['epoch_no']}; băm khối cha nối liền:", all(b['parent_hash'] == a['hash'] for a, b in zip(d, d[1:])))
c = [b['abs_slot'] - a['abs_slot'] for a, b in zip(d, d[1:])]; ghi(f'khoảng cách slot trung bình {sum(c)/len(c):.2f}; lý thuyết 1/f = 20')
for x in (1, 5, 20, 60): ghi(f'  cách nhau <= {x:>2} slot: {100*sum(y<=x for y in c)/len(c):.2f}%, lý thuyết {100*(1-.95**x):.2f}%')
ghi('khoảng cách lớn nhất:', max(c), 'slot; 3k/f = 129600')
b = {}; lui = nhay = tang = 0
for x in d:
    p, m = x['pool'], x['op_cert_counter']
    if p in b: lui += m < b[p]; nhay += m > b[p] + 1; tang += m == b[p] + 1
    b[p] = m
v = sorted(b.values()); ghi(f'{len(b)} pool tạo khối; bộ đếm chứng chỉ: nhỏ nhất {v[0]}, trung vị {v[len(v)//2]}, lớn nhất {v[-1]}')
ghi(f'bộ đếm tăng đúng 1 trong đoạn này: {tang} lần, tăng hơn 1: {nhay}, giảm: {lui}')
ghi('phiên bản giao thức trong header:', dict(Counter(x['proto_major'] for x in d)))
open(G + '/ket-qua/mang_chinh.txt', 'w').write('\n'.join(out) + '\n')
