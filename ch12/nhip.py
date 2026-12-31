#!/usr/bin/env python3
"""Nhịp tính thưởng: số tài khoản còn phải tính sau từng khối, đọc từ trạng thái CBOR của nút.
Chạy: python3 nhip.py <thư mục chưa tồn tại>  -> ket-qua/nhip.txt   (khoảng 60 giây)
Vị trí các khối là ngẫu nhiên, nên số khối cần và việc có bị buộc xong hay không khác nhau giữa các lần chạy."""
import os, subprocess, sys
os.environ['NUT'] = '1'
from chung import *
out = []
def ghi(*a): s = ' '.join(map(str, a)); print(s, flush=True); out.append(s)
SO = 300
def doc(m):
    """Đỉnh chuỗi, số epoch và trường nesRu; --output-text của lệnh này in thẳng CBOR nhị phân. Đọc lại nếu có khối mới xen vào giữa."""
    while True:
        t = m.dinh()
        b = subprocess.run(['cardano-cli', 'conway', 'query', 'ledger-state', '--output-text'], stdout=subprocess.PIPE, check=True, env={**os.environ, 'CARDANO_NODE_SOCKET_PATH': m.d + '/socket/node1/sock', 'CARDANO_NODE_NETWORK_ID': '42'}).stdout
        if m.dinh()['block'] == t['block']: break
    i = cbor.cat(b); return t, cbor.giai(b, i[0][0])[0], cbor.giai(b, i[4][0])[0]
with Mang12(sys.argv[1], epoch=100) as m:
    P1 = m.lanh(1).h
    class K2(Khoa):
        def __init__(s, n): s.hat = H(b'nhip %d' % n); s.vk = ed.khoa_cong_khai(s.hat); s.h = h224(s.vk)
    ks = [K2(n) for n in range(SO)]
    for j in range(0, SO, 50):
        nh = ks[j:j + 50]; m.gd(1, [(k.dc(), 1000 * ADA) for k in nh], [dk_uy_thac(k, P1) for k in nh], nh, coc=100 * ADA, phi=900000)
    ep = m.dinh()['epoch']; ghi(f'{SO} tài khoản ủy thác thêm vào pool 1, đăng ký xong ở epoch {ep}; ảnh chụp chứa chúng được dùng tính thưởng ở epoch {ep + 3}')
    for e in (ep + 3,):
        m.den(e, 30); truoc = None; ghi(f'\nEpoch {e}: slot trong epoch, khối, trạng thái')
        while True:
            t, le, ru = doc(m)
            if t['epoch'] > e: break
            if t['block'] != truoc:
                truoc = t['block']; r = ru[0] if ru else None
                if r is None: s = 'chưa bắt đầu'
                elif r[0] == 1: s = f'xong, {len(r[1][2])} tài khoản có thưởng'
                else: p = r[2]; s = f'mỗi khối {p[0]} tài khoản, còn {len(p[2])}, đã có {len(p[3][0])} khoản'
                ghi(f'  {t["slotInEpoch"]:>3} {t["block"]:>5}  {s}')
                if r and r[0] == 1: break
open(G + '/ket-qua/nhip.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
