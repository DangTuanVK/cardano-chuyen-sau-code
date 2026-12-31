#!/usr/bin/env python3
"""Mạng chính qua Koios: tham số quản trị, kết cục của mọi đề xuất, đếm lại phiếu của lần nâng lên giao thức 11 tại từng ranh giới epoch.
Chạy: python3 mang_chinh.py  -> ket-qua/mang_chinh.txt   (dữ liệu lưu ở du-lieu/, xóa tệp đó để tải lại)"""
import collections, json, os, time, urllib.error, urllib.request
from fractions import Fraction as Q
G = os.path.dirname(os.path.abspath(__file__)); U = 'https://api.koios.rest/api/v1/'; T = G + '/du-lieu/mang_chinh.json'
HF = 'gov_action1lh2x3kjucjkggvwu6l3txggkvmrnhs3flpv8j35lvlcan4gax3xsq3cxfjc'; EP = range(638, 644); dau = lambda e: 1596059091 + (e - 208) * 432000    # giây Unix ở đầu epoch e
def get(p):
    for lan in range(6):
        try: time.sleep(.7); return json.load(urllib.request.urlopen(urllib.request.Request(U + p, headers={'accept': 'application/json', 'user-agent': 'python'}), timeout=60))
        except urllib.error.HTTPError as e:
            if e.code != 429: raise
            time.sleep(12)
    raise SystemExit('Koios từ chối yêu cầu (429)')
def het(p):
    r = []
    while True:
        x = get(f'{p}&offset={len(r)}&limit=1000'); r += x
        if len(x) < 1000: return r
if not os.path.exists(T):
    e = get('tip')[0]['epoch_no']; D = {'epoch': e, 'ngay': time.strftime('%d/%m/%Y', time.gmtime())}; D['pp'] = get(f'epoch_params?_epoch_no={e}')[0]; D['uyban'] = get('committee_info')[0]
    D['dx'] = het('proposal_list?select=proposal_id,proposal_type,proposed_epoch,ratified_epoch,enacted_epoch,dropped_epoch,expired_epoch,expiration&order=proposal_id.asc'); D['hien_phap'] = get('proposal_list?proposal_type=eq.NewConstitution&select=proposed_epoch,enacted_epoch,proposal_description')
    D['phieu'] = het(f'vote_list?proposal_id=eq.{HF}&select=voter_role,voter_id,vote,block_time&order=block_time.asc,voter_id.asc')       # đủ lịch sử; proposal_votes chỉ giữ phiếu cuối và bỏ phiếu của DRep đã rút
    D['tom'] = get(f'proposal_voting_summary?_proposal_id={HF}')[0]; D['tong'] = {x: get(f'drep_epoch_summary?_epoch_no={x}')[0] for x in (*EP, e)}
    D['drep'] = {x: {y['drep_id']: y['amount'] for y in het(f'drep_voting_power_history?_epoch_no={x}&order=drep_id.asc')} for x in (*EP, e)}; D['pool'] = {x: {y['pool_id_bech32']: y['amount'] for y in het(f'pool_voting_power_history?_epoch_no={x}&order=pool_id_bech32.asc')} for x in EP}
    os.makedirs(G + '/du-lieu', exist_ok=True); json.dump(D, open(T, 'w'))
D = json.load(open(T)); out = []; so = lambda x: f'{x:,}'.replace(',', ' '); ty = lambda x: f'{x/1e15:.3f}'
def ghi(*a): s = ' '.join(map(str, a)); print(s); out.append(s)
E = D['epoch']; P = D['pp']; ghi(f"Đọc ngày {D['ngay']}, epoch {E}")
ghi('Ngưỡng DRep:', ', '.join(f'{k[4:]} {v}' for k, v in P.items() if k.startswith('dvt_'))); ghi('Ngưỡng pool:', ', '.join(f'{k[4:]} {v}' for k, v in P.items() if k.startswith('pvt')))
ghi('Khác:', ', '.join(f'{k} {P[k]}' for k in ('committee_min_size', 'committee_max_term_length', 'gov_action_lifetime', 'gov_action_deposit', 'drep_deposit', 'drep_activity')))
u = D['uyban']; ghi(f"Ủy ban: ngưỡng {u['quorum_numerator']}/{u['quorum_denominator']}, {len(u['members'])} người, nhiệm kỳ tới epoch", dict(collections.Counter(m['expiration_epoch'] for m in u['members'])))
t = D['drep'][str(E)]; v = sorted(((int(a), k) for k, a in t.items() if not k.startswith('drep_always')), reverse=True); s = sum(a for a, _ in v); luy = 0; n = {}
for i, (a, _) in enumerate(v, 1):
    luy += a
    for q in ('1/3', '1/2', '2/3'):
        if Q(luy, s) >= Q(q) and q not in n: n[q] = i
tr, bt = int(t.get('drep_always_abstain', 0)), int(t.get('drep_always_no_confidence', 0)); ghi(f'Cổ phần đã chọn DRep: {ty(s+tr+bt)} tỷ ADA; phiếu trắng định sẵn {ty(tr)}, bất tín nhiệm định sẵn {ty(bt)}, {len(v)} DRep còn lại {ty(s)}; số DRep lớn nhất gộp đủ 1/3, 1/2, 2/3 phần còn lại: {n}')
M = s + bt; chan = {}
for q in ('0.60', '0.67', '0.75'):
    luy = bt
    for i, (a, _) in enumerate(v, 1):
        luy += a
        if luy > (1 - Q(q)) * M: chan[q] = i; break
ghi(f'Mẫu số khi không ai bỏ phiếu trắng và mọi DRep còn hạn: {ty(M)} tỷ ADA; số DRep lớn nhất đủ để chặn một hành động có ngưỡng 0,60, 0,67, 0,75: {chan}; cổ phần cần để chặn: ' + ', '.join(ty((1 - Q(q)) * M) for q in chan))
ghi('\nLoại hành động: tổng, có hiệu lực, đã duyệt chờ thi hành, hết hạn, bị loại do hành động khác, đang mở'); kq = collections.defaultdict(collections.Counter); cho = collections.Counter()
for x in D['dx']:
    l = 'hiệu lực' if x['enacted_epoch'] else 'đã duyệt' if x['ratified_epoch'] else 'hết hạn' if x['expired_epoch'] else 'bị loại' if x['dropped_epoch'] else 'đang mở'; kq[x['proposal_type']][l] += 1
    if x['ratified_epoch']: cho[x['ratified_epoch'] - x['proposed_epoch']] += 1; assert x['enacted_epoch'] in (None, x['ratified_epoch'] + 1)
for k in sorted(kq): ghi(f'  {k}: {sum(kq[k].values())}, ' + ', '.join(str(kq[k][l]) for l in ('hiệu lực', 'đã duyệt', 'hết hạn', 'bị loại', 'đang mở')))
ghi(f"  Tổng: {len(D['dx'])}. Mọi hành động có hiệu lực đều ở đúng epoch sau epoch được duyệt. Số epoch từ đề xuất tới duyệt: {dict(sorted(cho.items()))}")
for x in sorted(D['hien_phap'], key=lambda x: x['proposed_epoch']): c = x['proposal_description']['contents'][1]; ghi(f"  Hiến pháp đề xuất ở epoch {x['proposed_epoch']}, hiệu lực {x['enacted_epoch']}, mã băm văn bản {c['anchor']['dataHash'][:16]}…, kịch bản {c.get('script')}")
ph = D['phieu']; ghi(f"\nNâng lên giao thức 11 (đề xuất ở epoch 637): {len(ph)} phiếu, {len({(x['voter_role'], x['voter_id']) for x in ph})} người bỏ phiếu"); ghi('Ranh giới vào epoch: ủy ban thuận/7; DRep thuận, mẫu, tỷ lệ; pool thuận, mẫu, tỷ lệ')
for e in EP:
    c = {(x['voter_role'], x['voter_id']): x['vote'] for x in ph if x['block_time'] < dau(e)}; dr = {k: int(a or 0) for k, a in D['drep'][str(e)].items()}; po = {k: int(a or 0) for k, a in D['pool'][str(e)].items()}
    ub = sum(v == 'Yes' for (r, _), v in c.items() if r[0] == 'C'); f = lambda r, b, l: sum(b.get(k, 0) for (q, k), v in c.items() if q == r and v == l)
    y, m = f('DRep', dr, 'Yes'), sum(dr.values()) - dr.get('drep_always_abstain', 0) - f('DRep', dr, 'Abstain'); yp, mp = f('SPO', po, 'Yes'), sum(po.values()) - f('SPO', po, 'Abstain')
    ghi(f'  {e}: {ub}/7; {ty(y)} / {ty(m)} = {y/m:.4f}; {ty(yp)} / {ty(mp)} = {yp/mp:.4f}')
s = D['tom']; ghi(f"Koios ở epoch {s['epoch_no']}, gồm cả phiếu gửi trong epoch đó: DRep {s['drep_yes_pct']}%, pool {s['pool_yes_pct']}%, ủy ban {s['committee_yes_votes_cast']}; mẫu DRep {ty(int(s['drep_yes_vote_power'])+int(s['drep_no_vote_power']))} (đã trừ DRep hết hạn), mẫu của chương trình không trừ được vì Koios không có lịch sử hạn")
D1 = Q('0.51') * mp - yp; ghi(f'Phần vượt ngưỡng 0,51 của pool ở ranh giới 643: {ty(-D1)} tỷ ADA; nếu không có phiếu trắng, mẫu số là {ty(sum(po.values()))} và tỷ lệ là {yp / sum(po.values()):.4f}')
c, kh, tr, md = (int(s[k]) for k in ('pool_yes_vote_power', 'pool_no_vote_power', 'pool_active_abstain_vote_power', 'pool_passive_always_abstain_vote_power'))
ghi(f"Phía pool theo Koios: thuận {ty(c)}, tính là chống {ty(kh)} (phiếu chống đã gửi: {s['pool_no_votes_cast']}), phiếu trắng đã gửi {ty(tr)}, im lặng và mặc định trắng {ty(md)}; tỷ lệ {c / (c + kh):.4f}; nếu phiếu mặc định có tác dụng {c / (c + kh - md):.4f}, mẫu {ty(c + kh - md)}; lượng thuận tối thiểu {ty(.51 * (c + kh))} và {ty(.51 * (c + kh - md))}, chênh {ty(.51 * md)}")
os.makedirs(G + '/ket-qua', exist_ok=True); open(G + '/ket-qua/mang_chinh.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
