#!/usr/bin/env python3
"""Đọc mạng chính qua Koios: cổ phần của các pool và số khối của 60 epoch gần nhất; lưu ở du-lieu/ để chạy lại không cần mạng.
Chạy: python3 mang_chinh.py  -> ket-qua/mang_chinh.txt"""
import json, os, time, urllib.request, urllib.error
G = os.path.dirname(os.path.abspath(__file__)); U = 'https://api.koios.rest/api/v1/'; T = G + '/du-lieu/mang_chinh.json'
def get(p):
    for lan in range(6):
        try:
            r = urllib.request.Request(U + p, headers={'accept': 'application/json', 'user-agent': 'python'})
            time.sleep(1.5); return json.load(urllib.request.urlopen(r, timeout=60))
        except urllib.error.HTTPError as e:
            if e.code != 429: raise
            time.sleep(12)
    raise SystemExit('Koios từ chối yêu cầu (429)')
if not os.path.exists(T):
    e = get('tip')[0]['epoch_no']; pool = []
    while True:
        x = get(f'pool_list?select=pool_id_bech32,active_stake&order=pool_id_bech32.asc&offset={len(pool)}&limit=1000'); pool += x
        if len(x) < 1000: break
    ep = get(f'epoch_info?select=epoch_no,blk_count,active_stake&epoch_no=gte.{e-60}&epoch_no=lt.{e}&order=epoch_no.asc')
    os.makedirs(G + '/du-lieu', exist_ok=True)
    json.dump({'epoch': e, 'ngay': time.strftime('%d/%m/%Y', time.gmtime()), 'pool': [int(p["active_stake"] or 0) for p in pool], 'epoch_info': ep}, open(T, 'w'))
D = json.load(open(T)); out = []
def ghi(*a): s = ' '.join(map(str, a)); print(s); out.append(s)
s = sorted((x for x in D['pool'] if x), reverse=True); S = sum(s); f = .05; al = [x / S for x in s]
ghi(f"Epoch {D['epoch']}, đọc ngày {D['ngay']}: {len(s)} pool có cổ phần, tổng {S/1e15:.3f} tỷ ADA")
ghi(f'  pool lớn nhất {al[0]*100:.3f}% , 10 pool đầu {sum(al[:10])*100:.2f}%, số pool ít nhất để vượt 50%: {next(i for i in range(len(al)) if sum(al[:i+1]) > .5) + 1}')
phi = [1 - (1 - f) ** a for a in al]; p0 = 1.
for p in phi: p0 *= 1 - p
p1 = sum(p / (1 - p) for p in phi) * p0
ghi(f'Mỗi slot: trống {p0:.6f}; một pool trúng {p1:.6f}; từ hai pool {1-p0-p1:.6f}')
ghi(f'  trong các slot hoạt động, tỷ lệ slot có từ hai pool trúng: {(1-p0-p1)/(1-p0)*100:.2f}%; số slot như vậy mỗi epoch: {432000*(1-p0-p1):.0f}')
ghi(f'  số khối được tạo kỳ vọng mỗi epoch {432000*sum(phi):.0f}, số slot hoạt động kỳ vọng {432000*(1-p0):.0f}')
b = [x['blk_count'] for x in D['epoch_info']]; n = len(b); tb = sum(b) / n; sd = (sum((x - tb) ** 2 for x in b) / (n - 1)) ** .5
ghi(f"\nSố khối trên chuỗi, {n} epoch {D['epoch_info'][0]['epoch_no']}..{D['epoch_info'][-1]['epoch_no']}: trung bình {tb:.1f}, nhỏ nhất {min(b)}, lớn nhất {max(b)}, độ lệch chuẩn {sd:.1f}")
ghi(f'  so với kỳ vọng 21600 ± {(432000*f*(1-f))**.5:.1f}: tỷ lệ {tb/21600:.4f}; mật độ {tb/432000:.5f} khối mỗi slot')
open(G + '/ket-qua/mang_chinh.txt', 'w').write('\n'.join(out) + '\n')
