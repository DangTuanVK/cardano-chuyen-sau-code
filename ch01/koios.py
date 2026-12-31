#!/usr/bin/env python3
"""Đọc mạng chính qua Koios: các mốc đổi phiên bản giao thức, cung ADA, 1000 khối gần nhất.
Chạy: python3 koios.py (nếu lỗi chứng chỉ TLS, đặt SSL_CERT_FILE trỏ tới kho chứng chỉ của hệ thống)  -> ket-qua/koios.txt (số liệu đổi theo thời điểm chạy)"""
import json, os, urllib.request, datetime as dt
U = 'https://api.koios.rest/api/v1/'
def get(p):
    r = urllib.request.Request(U + p, headers={'accept': 'application/json', 'user-agent': 'python'})
    return json.load(urllib.request.urlopen(r, timeout=40))
out = []
def ghi(*a):
    s = ' '.join(map(str, a)); print(s); out.append(s)
def gio(t): return dt.datetime.fromtimestamp(t, dt.timezone.utc).strftime('%d/%m/%Y %H:%M:%S')
tip = get('tip')[0]
ghi('Thời điểm đầu chuỗi (UTC):', gio(tip['block_time']))
ghi('Đầu chuỗi:', {k: tip[k] for k in ('epoch_no', 'epoch_slot', 'abs_slot', 'block_height')})
ghi('\nMốc đổi phiên bản giao thức: epoch, bắt đầu (UTC), phiên bản')
ds = []
for o in range(0, tip['epoch_no'] + 1, 500):
    ds += get(f'epoch_params?select=epoch_no,protocol_major,protocol_minor&order=epoch_no.asc&offset={o}&limit=500')
cu = None
for d in ds:
    v = (d['protocol_major'], d['protocol_minor'])
    if v != cu:
        i = get(f"epoch_info?_epoch_no={d['epoch_no']}&select=start_time")[0]
        ghi(f"{d['epoch_no']:>4}  {gio(i['start_time'])}  {v[0]}.{v[1]}"); cu = v
t = get(f"totals?_epoch_no={tip['epoch_no']}")[0]
ghi('\nCung ADA ở epoch', t['epoch_no'])
for k in ('supply', 'reserves', 'treasury', 'circulation', 'reward'):
    ghi(f'  {k:<12}{int(t[k])//10**6:>16,}.{int(t[k])%10**6:06d}')
ghi('  supply + reserves =', (int(t['supply']) + int(t['reserves'])), 'lovelace')
b = get('blocks?select=block_height,abs_slot,block_time,block_size,tx_count,pool&limit=1000')
b.sort(key=lambda x: x['abs_slot'])
kc = [y['abs_slot'] - x['abs_slot'] for x, y in zip(b, b[1:])]
ghi(f"\n{len(b)} khối {b[0]['block_height']}..{b[-1]['block_height']}")
ghi(f'  khoảng cách slot: trung bình {sum(kc)/len(kc):.2f}, lớn nhất {max(kc)}, nhỏ nhất {min(kc)}')
tb = sum(kc)/len(kc); se = (.95**.5/.05)/len(kc)**.5
ghi(f'  theo mô hình f = 0,05: kỳ vọng 20, sai số chuẩn của trung bình {se:.3f}, lệch {(tb-20)/se:.2f} lần sai số chuẩn')
ghi(f"  giao dịch mỗi khối: trung bình {sum(x['tx_count'] for x in b)/len(b):.2f}")
ghi(f"  kích thước khối: trung bình {sum(x['block_size'] for x in b)/len(b):.0f} byte, lớn nhất {max(x['block_size'] for x in b)}")
ghi(f"  số pool khác nhau: {len({x['pool'] for x in b})}")
os.makedirs('ket-qua', exist_ok=True)
json.dump(kc, open('ket-qua/khoang_cach_slot.json', 'w'))
open('ket-qua/koios.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
