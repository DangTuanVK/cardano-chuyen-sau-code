#!/usr/bin/env python3
"""Chọn nút từ sổ cái với phân bố stake thật của mạng chính: ngưỡng nút sổ cái lớn và xác suất theo căn bậc hai.
Chạy: python3 mang_chinh.py [tai]   (lần đầu, hoặc khi có `tai`, đọc danh sách pool qua Koios, chỉ đọc)  -> ket-qua/mang_chinh.txt"""
import json, urllib.request
from fractions import Fraction as Q
from giao_thuc import *
ghi = Ghi('mang_chinh'); F = G + '/du-lieu/pool.json'; U = 'https://api.koios.rest/api/v1/'
def goi(p): return json.load(urllib.request.urlopen(urllib.request.Request(U + p, headers={'accept': 'application/json', 'user-agent': 'python'}), timeout=40))
if 'tai' in sys.argv or not os.path.exists(F):
    e = goi('tip')[0]; p = []
    while True:
        x = goi(f'pool_list?pool_status=eq.registered&select=pool_id_bech32,active_stake,relays&order=pool_id_bech32&limit=1000&offset={len(p)}'); p += x
        if len(x) < 1000: break
    # chỉ giữ stake và số điểm tiếp nhận, không giữ địa chỉ của ai
    json.dump({'epoch': e['epoch_no'], 'luc': e['block_time'], 'pool': [[int(a['active_stake'] or 0), len(a['relays'] or [])] for a in p]}, open(F, 'w'))
d = json.load(open(F)); ghi(f"epoch {d['epoch']}, {time.strftime('%Y-%m-%d', time.gmtime(d['luc']))}: {len(d['pool'])} pool đăng ký")
S = sorted((s for s, r in d['pool'] if s and r), reverse=True); T = sum(S)
ghi(f'có stake và có điểm tiếp nhận: {len(S)} pool, tổng {T / 1e15:.2f} tỷ ADA')
def lon(S, q=Q(9, 10)):
    """accumulateBigLedgerStake: lấy cả pool làm tổng vượt ngưỡng."""
    t, c = sum(S), 0
    for i, s in enumerate(S, 1):
        c += s
        if c >= q * t: return i
n = lon(S); ghi(f'nút sổ cái lớn (90% stake): {n} pool, bằng {100 * n / len(S):.1f}% số pool; pool cuối cùng trong nhóm {S[n-1] / 1e12:.2f} triệu ADA')
R = [s ** .5 for s in S]; TR = sum(R)
ghi('xác suất một lần chọn trúng nhóm, %'.ljust(44), 'theo stake'.rjust(12), 'căn bậc hai'.rjust(12), 'đều'.rjust(8))
for t, a, b in (('10 pool lớn nhất', 0, 10), ('100 pool lớn nhất', 0, 100), (f'{n} pool lớn (nút sổ cái lớn)', 0, n), (f'{len(S) - n} pool còn lại', n, len(S))):
    ghi(t.ljust(44), f'{100 * sum(S[a:b]) / T:12.2f} {100 * sum(R[a:b]) / TR:12.2f} {100 * (b - a) / len(S):8.2f}')
ghi(f'tỷ số xác suất giữa pool lớn nhất và pool trung vị: theo stake {S[0] / S[len(S)//2]:.0f}, căn bậc hai {R[0] / R[len(S)//2]:.1f}')
ghi.luu()
