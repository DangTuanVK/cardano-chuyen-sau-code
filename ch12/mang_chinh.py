#!/usr/bin/env python3
"""Mạng chính qua Koios: tính lại thưởng của một pool ở ba epoch, dòng tiền của dự trữ và ngân khố, mức bão hòa, tốc độ giảm của dự trữ.
Chạy: python3 mang_chinh.py  -> ket-qua/mang_chinh.txt   (dữ liệu lưu ở du-lieu/, xóa tệp đó để tải lại)"""
import json, os, sys, time, urllib.error, urllib.request
from fractions import Fraction as Q
from math import log
G = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [G]
from thuong import cap_phat, mot_pool
U = 'https://api.koios.rest/api/v1/'; T = G + '/du-lieu/mang_chinh.json'; POOL = 'pool1g0nq3m3fnvd245k4favcvutn09vce0yshg535f68d2xa54vy0cc'
def get(p, than=None):
    for lan in range(6):
        try:
            r = urllib.request.Request(U + p, data=json.dumps(than).encode() if than else None, headers={'accept': 'application/json', 'content-type': 'application/json', 'user-agent': 'python'})
            time.sleep(1); return json.load(urllib.request.urlopen(r, timeout=60))
        except urllib.error.HTTPError as e:
            if e.code != 429: raise
            time.sleep(12)
    raise SystemExit('Koios từ chối yêu cầu (429)')
if not os.path.exists(T):
    e = get('tip')[0]['epoch_no']; pool = []; D = {'epoch': e, 'ngay': time.strftime('%d/%m/%Y', time.gmtime())}
    D['totals'] = get('totals?select=epoch_no,reserves,treasury,fees&order=epoch_no.asc')
    D['ei'] = get(f'epoch_info?select=epoch_no,blk_count,active_stake,total_rewards&epoch_no=gte.{e-6}&order=epoch_no.asc')
    D['pp'] = get(f'epoch_params?_epoch_no={e-3}&select=min_pool_cost,optimal_pool_count,influence,monetary_expand_rate,treasury_growth_rate,key_deposit,pool_deposit,max_epoch')[0]
    D['his'] = get(f'pool_history?_pool_bech32={POOL}&epoch_no=gte.{e-6}'); D['pi'] = get('pool_info', {'_pool_bech32_ids': [POOL]})[0]
    while True:
        x = get(f'pool_list?select=pool_id_bech32,active_stake,margin,fixed_cost,pledge,pool_status,retiring_epoch,reward_addr&order=pool_id_bech32.asc&offset={len(pool)}&limit=1000'); pool += x
        if len(x) < 1000: break
    D['pool'] = [p for p in pool if int(p['active_stake'] or 0)]; D['nghi'] = [p for p in pool if p['retiring_epoch'] and e - 3 <= p['retiring_epoch'] <= e]
    tk = sorted({p['reward_addr'] for p in D['nghi']}); D['tk'] = {x['stake_address']: x['status'] for i in range(0, len(tk), 10) for x in get('account_info', {'_stake_addresses': tk[i:i + 10]})}
    os.makedirs(G + '/du-lieu', exist_ok=True); json.dump(D, open(T, 'w'))
D = json.load(open(T)); out = []; E = D['epoch']
def ghi(*a): s = ' '.join(map(str, a)); print(s); out.append(s)
so = lambda x: f'{x:,}'.replace(',', ' ')
P = D['pp']; ghi(f"Đọc ngày {D['ngay']}, epoch {E}. Tham số ở epoch {E-3}:", json.dumps(P))
t = {x['epoch_no']: x for x in D['totals']}; ei = {x['epoch_no']: x for x in D['ei']}; h = {x['epoch_no']: x for x in D['his']}
rho, tau, a0, nopt = Q(str(P['monetary_expand_rate'])), Q(str(P['treasury_growth_rate'])), Q(str(P['influence'])), P['optimal_pool_count']; TD = 45 * 10**15
ghi(f"\nPool {POOL}: cam kết {so(int(D['pi']['pledge']))}, chủ đang giữ {so(int(D['pi']['live_pledge']))}, phí {so(int(D['pi']['fixed_cost']))}, biên {D['pi']['margin']}")
for e in (E - 4, E - 3, E - 2):
    r = int(t[e + 1]['reserves']); d1, dt, R = cap_phat(r, int(t[e + 1]['fees']), ei[e]['blk_count'], 21600, rho, tau); x = h[e]; ck = int(D['pi']['pledge'])
    p = dict(co_phan=int(x['active_stake']), cam_ket=ck, chu=ck, khoi=x['block_cnt'], phi=int(x['fixed_cost']), bien=Q(str(x['margin'])))
    td, f, _ = mot_pool(p, R, TD - r, int(ei[e]['active_stake']), ei[e]['blk_count'], a0, nopt); k = int(x['pool_fees']) + int(x['deleg_rewards'])
    ghi(f"Epoch {e}: {so(ei[e]['blk_count'])}/21 600 khối; dự trữ {so(r)}; dr1 {so(d1)}; dt1 {so(dt)}; R {so(R)}\n  cổ phần pool {so(p['co_phan'])}, {p['khoi']} khối, tối đa {so(td)}, thưởng tính lại {so(f)}, Koios {so(k)}, lệch {f-k} lovelace với {x['delegator_cnt']} tài khoản ủy thác")
    if ei[e]['total_rewards'] and e + 2 in t:
        S = int(ei[e]['total_rewards']); a = r - int(t[e + 2]['reserves']); b = int(t[e + 2]['treasury']) - int(t[e + 1]['treasury']); gi = d1 - (R - S)
        ghi(f'  tổng thưởng đã trả {so(S)} = {S/R*100:.2f}% của R; cổ phần hoạt động / T = {int(ei[e]["active_stake"])/(TD-r)*100:.2f}%')
        nghi = [x for x in D['nghi'] if x['retiring_epoch'] == e + 2 and x['pool_status'] == 'retired']; kh = [x for x in nghi if D['tk'].get(x['reward_addr']) != 'registered']
        ghi(f'  dự trữ giảm {so(a)}, hơn dr1 - (R - trả) là {so(a-gi)}; ngân khố tăng {so(b)}, hơn dt1 là {so(b-dt)}; hiệu hai phần dư {so(b-dt-(a-gi))}')
        ghi(f'  pool nghỉ hưu ở epoch {e+2}: {len(nghi)}, trong đó tài khoản nhận cọc hiện không đăng ký: {len(kh)}')
s = sorted((int(x['active_stake']) for x in D['pool']), reverse=True); r = int(t[E]['reserves']); z = Q(TD - r, nopt)
ghi(f'\nMức bão hòa z0·T = {so(int(z))} lovelace; {len(s)} pool có cổ phần; quá bão hòa {sum(x > z for x in s)}; từ 50% tới 100% mức bão hòa {sum(z/2 <= x <= z for x in s)}; tổng cổ phần {sum(s)/(TD-r)*100:.2f}% của T')
s2 = [x for x in D['pool']]; ghi(f"Phí cố định: {sum(int(x['fixed_cost'] or 0) == 340*10**6 for x in s2)} pool 340 ADA, {sum(int(x['fixed_cost'] or 0) == 170*10**6 for x in s2)} pool 170 ADA; cam kết 0: {sum(int(x['pledge'] or 0) == 0 for x in s2)} pool")
ghi('\nDự trữ (tỷ ADA) và tỷ lệ giảm trung bình mỗi epoch giữa hai mốc'); truoc = None
for e in [211, 250, 300, 350, 400, 450, 500, 550, 600, 650, E]:
    r = int(t[e]['reserves']); ghi(f'  {e} {r/1e15:.3f}' + (f'  {(1-(r/truoc[1])**(1/(e-truoc[0])))*100:.3f}%' if truoc else '')); truoc = e, r
q = 1 - (int(t[E]['reserves']) / int(t[E - 50]['reserves'])) ** (1 / 50); ghi(f'Tốc độ của 50 epoch gần nhất {q*100:.3f}% mỗi epoch: dự trữ giảm một nửa sau {log(2)/-log(1-q):.0f} epoch = {log(2)/-log(1-q)*5/365.25:.1f} năm; nếu không có phần trả lại (đúng rho = {float(rho)*100}%): {log(2)/-log(1-float(rho)):.0f} epoch')
open(G + '/ket-qua/mang_chinh.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
