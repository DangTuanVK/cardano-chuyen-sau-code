#!/usr/bin/env python3
"""Các mốc kỷ nguyên của mạng chính: tính bằng mkUpperBound từ tham số kỷ nguyên và epoch chuyển, đối chiếu với Koios.
Chạy: python3 moc_mainnet.py  -> ket-qua/moc_mainnet.txt   (chỉ đọc api.koios.rest)"""
import json, os, urllib.request
from datetime import datetime, timezone
G = os.path.dirname(os.path.abspath(__file__)); ra = open(G + '/ket-qua/moc_mainnet.txt', 'w')
def in_(*a): print(*a); print(*a, file=ra, flush=True)
def lay(d): return json.load(urllib.request.urlopen(urllib.request.Request('https://api.koios.rest/api/v1/' + d, headers={'User-Agent': 'python-urllib', 'Accept': 'application/json'}), timeout=60))
T0 = 1506203091                                                     # systemStart của mạng chính, giây Unix
BYRON, SHELLEY = (21600, 20, 4320), (432000, 1, 129600)             # số slot mỗi epoch, giây mỗi slot, vùng an toàn
KY = [('Byron', BYRON, 208), ('Shelley', SHELLEY, 236), ('Allegra', SHELLEY, 251), ('Mary', SHELLEY, 290), ('Alonzo', SHELLEY, 365), ('Babbage', SHELLEY, 507), ('Conway', SHELLEY, None)]
def can_tren(ts, dau, epoch):
    """mkUpperBound: mốc (giây, slot, epoch) của đầu epoch cho trước."""
    n = (epoch - dau[2]) * ts[0]; return dau[0] + n * ts[1], dau[1] + n, epoch
def slot_epoch(ts, dau, slot):
    """slotToEpochBound: epoch đầu tiên bắt đầu không sớm hơn slot."""
    q, r = divmod(slot - dau[1], ts[0]); return dau[2] + q + (r > 0)
def tom_tat(dinh):
    r, dau = [], (0, 0, 0)
    for ten, ts, cuoi in KY:
        m = can_tren(ts, dau, cuoi if cuoi else slot_epoch(ts, dau, dinh + 1 + ts[2])); r.append((ten, dau, m, ts)); dau = m
    return r
def slot_sang_giay(r, s):
    for ten, a, b, ts in r:
        if a[1] <= s < b[1]: return ten, a[0] + (s - a[1]) * ts[1], a[2] + (s - a[1]) // ts[0]
    raise OverflowError('PastHorizon')
if __name__ == '__main__':
    t = lay('tip')[0]; dinh = t['abs_slot']; r = tom_tat(dinh); in_(f'đỉnh lúc chạy: slot {dinh}, epoch {t["epoch_no"]}, khối {t.get("block_no") or t.get("block_height")}')
    p = {x['epoch_no']: x for x in lay('epoch_params?select=epoch_no,protocol_major&epoch_no=in.(' + ','.join(str(x[2]) for x in KY if x[2]) + ',' + ','.join(str(x[2] - 1) for x in KY[1:] if x[2]) + ')')}
    in_(f'{"kỷ nguyên":10} {"epoch đầu":>9} {"slot đầu":>10} {"giây từ T0":>11}  thời điểm UTC tính được     Koios start_time   phiên bản trước -> tại epoch')
    for ten, a, b, ts in r:
        s = '' if ten == 'Byron' else lay(f'epoch_info?_epoch_no={a[2]}')[0]['start_time']; v = '' if ten == 'Byron' else f'{p[a[2] - 1]["protocol_major"] if a[2] - 1 in p else "-"} -> {p[a[2]]["protocol_major"]}'
        in_(f'{ten:10} {a[2]:9} {a[1]:10} {a[0]:11}  {datetime.fromtimestamp(T0 + a[0], timezone.utc):%Y-%m-%d %H:%M:%S}   {("khớp" if s == T0 + a[0] else "LỆCH") if s else "":>12}   {v}')
    ten, a, b, ts = r[-1]; in_(f'cuối {ten} đoán được từ đỉnh: slot {b[1]}, epoch {b[2]}')
    x = slot_sang_giay(r, dinh); in_(f'đỉnh slot {dinh} -> {x[0]}, epoch {x[2]}, Unix {T0 + x[1]}; Koios: epoch {t["epoch_no"]}, block_time {t["block_time"]}:', 'khớp' if (x[2], T0 + x[1]) == (t['epoch_no'], t['block_time']) else 'LỆCH')
    try: slot_sang_giay(r, b[1])
    except OverflowError as e: in_(f'slot {b[1]} -> {e}')
    in_(f'số hiệu chunk của đỉnh (21600 slot): {dinh // 21600}, slot tương đối {dinh % 21600 + 1}')
