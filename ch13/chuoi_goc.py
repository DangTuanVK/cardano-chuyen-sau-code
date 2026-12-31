#!/usr/bin/env python3
"""Mạng chính qua Koios: chuỗi hành động có hiệu lực của từng mục đích, dựng lại ủy ban bằng phép đổi thành viên của ENACT, tổng chi ngân khố.
Chạy: python3 chuoi_goc.py  -> ket-qua/chuoi_goc.txt   (dữ liệu lưu ở du-lieu/chuoi_goc.json, xóa tệp đó để tải lại)"""
import collections, json, os, time, urllib.request
G = os.path.dirname(os.path.abspath(__file__)); U = 'https://api.koios.rest/api/v1/'; T = G + '/du-lieu/chuoi_goc.json'; out = []
def ghi(*a): s = ' '.join(map(str, a)); print(s); out.append(s)
def get(p): time.sleep(.3); return json.load(urllib.request.urlopen(urllib.request.Request(U + p, headers={'accept': 'application/json', 'user-agent': 'python'}), timeout=60))
if not os.path.exists(T):
    C = 'proposed_epoch,ratified_epoch,enacted_epoch'; D = {'ngay': time.strftime('%d/%m/%Y', time.gmtime()), 'goc': get(f'proposal_list?enacted_epoch=not.is.null&proposal_type=neq.TreasuryWithdrawals&select=proposal_tx_hash,proposal_index,proposal_type,{C},proposal_description&order=enacted_epoch.asc'),
        'chi': get(f'proposal_list?enacted_epoch=not.is.null&proposal_type=eq.TreasuryWithdrawals&select={C},withdrawal&order=enacted_epoch.asc'), 'uyban': get('committee_info')[0]}; json.dump(D, open(T, 'w'))
D = json.load(open(T)); ghi('Đọc ngày', D['ngay']); goc = {}
# ủy ban trong conway-genesis.json của mạng chính: bảy người, nhiệm kỳ tới epoch 580
GENESIS = 'df0e83bde65416dade5b1f97e7f115cc1ff999550ad968850783fe50 b6012034ba0a7e4afbbf2c7a1432f8824aee5299a48e38e41a952686 ce8b37a72b178a37bbd3236daa7b2c158c9d3604e7aa667e6c6004b7 f0dc2c00d92a45521267be2d5de1c485f6f9d14466d7e16062897cf7 349e55f83e9af24813e6cb368df6a80d38951b2a334dfcdf26815558 84aebcfd3e00d0f87af918fc4b5e00135f407e379893df7e7d392c6a e8165b3328027ee0d74b1f07298cb092fd99aa7697a1436f5997f625'.split()
uy_ban = {'scriptHash-' + h: 580 for h in GENESIS}
MD = dict(ParameterChange='tham số', HardForkInitiation='phiên bản', NewCommittee='ủy ban', NoConfidence='ủy ban', NewConstitution='hiến pháp')
for x in D['goc']:
    m = MD[x['proposal_type']]; c = x['proposal_description']['contents']; cha = c[0] and (c[0]['txId'], c[0]['govActionIx']); ma = (x['proposal_tx_hash'], x['proposal_index']); dung = cha == goc.get(m)
    nd = ''
    if m == 'tham số': nd = ', '.join(c[1])
    if m == 'phiên bản': nd = f"{c[1]['major']}.{c[1]['minor']}"
    if m == 'ủy ban':
        bo = {k + '-' + v for y in c[1] for k, v in y.items()}; truoc = set(uy_ban); uy_ban = {**{k: e for k, e in uy_ban.items() if k not in bo}, **c[2]}; nd = f"bớt {len(bo)}, thêm hoặc sửa {len(c[2])}, ngưỡng {c[3]['numerator']}/{c[3]['denominator']}; sửa nhiệm kỳ của người có sẵn: {len(truoc & set(c[2]) - bo)}; sau đó {len(uy_ban)} người, hạn {dict(sorted(collections.Counter(uy_ban.values()).items()))}"
    ghi(f"  {m}: {ma[0][:8]}#{ma[1]}, cha {cha[0][:8] + '#' + str(cha[1]) if cha else 'chưa có'} ({'đúng gốc' if dung else 'LỆCH GỐC'}); gửi {x['proposed_epoch']}, duyệt {x['ratified_epoch']}, hiệu lực {x['enacted_epoch']}; {nd}"); goc[m] = ma
koios = {('script' if y['cc_cold_has_script'] else 'key') + 'Hash-' + y['cc_cold_hex']: y['expiration_epoch'] for y in D['uyban']['members']}; ghi('Ủy ban dựng lại so với danh sách hiện tại của Koios:', 'khớp' if koios == uy_ban else 'LỆCH')
hoan = collections.Counter(x['ratified_epoch'] for x in D['goc'] if x['proposal_type'] != 'ParameterChange'); ghi('Epoch có hơn một hành động gây hoãn được duyệt:', [e for e, n in hoan.items() if n > 1] or 'không có')
cung = [x['proposed_epoch'] for x in D['chi'] if x['ratified_epoch'] in hoan]; ghi('Đề xuất chi ngân khố được duyệt cùng epoch với một hành động gây hoãn:', len(cung))
t = collections.defaultdict(lambda: [0, 0])
for x in D['chi']: y = t[x['enacted_epoch']]; y[0] += 1; y[1] += sum(int(w['amount']) for w in x['withdrawal'])
ghi(f"Chi ngân khố: {len(D['chi'])} đề xuất, {sum(y[1] for y in t.values()) / 1e12:.3f} triệu ADA, trong {len(t)} epoch; lớn nhất: " + ', '.join(f'epoch {e} {n} đề xuất {a / 1e12:.3f}' for e, (n, a) in sorted(t.items(), key=lambda x: -x[1][1])[:3]))
ghi('Theo epoch (epoch: triệu ADA):', ', '.join(f'{e}: {a / 1e12:.3f}' for e, (_, a) in sorted(t.items())))
open(G + '/ket-qua/chuoi_goc.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
