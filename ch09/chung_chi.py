#!/usr/bin/env python3
"""Vòng đời chứng chỉ vận hành trên mạng cục bộ: hết hạn KES, bộ đếm tăng 1, nhảy cóc, lùi, chu kỳ chưa tới.
Chạy: python3 chung_chi.py <thư mục chưa tồn tại>  -> ket-qua/chung_chi.txt
Mạng hai pool, f = 0,5, k = 40, một chu kỳ KES 40 slot, mỗi chứng chỉ dùng được 7 chu kỳ (280 slot).
Phần sau: mạng một pool, k = 10, ngừng có khối hợp lệ để thấy tầm dự báo 3k/f = 60 slot."""
import json, os, re, shutil, signal, sys, time
G = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [G, G + '/../thuvien']
os.environ.update(NUT='2', HESO='0.5', K='40', KES='40', TIENHOA='7')
from mang import Mang
out = []; CK = 40
def ghi(*a): s = ' '.join(map(str, a)); print(s, flush=True); out.append(s)

class Nhat:
    """Đọc phần nhật ký mới của một nút."""
    def __init__(s, t): s.t, s.v = t, 0
    def moi(s):
        with open(s.t, 'rb') as f: f.seek(s.v); b = f.read()
        b = b[:b.rfind(b'\n') + 1]; s.v += len(b); r = []
        for l in b.splitlines():
            try: r.append(json.loads(l))
            except ValueError: pass
        return r

def cap(m, i, dem, c0):
    """Cấp cho pool i khóa KES mới và chứng chỉ có bộ đếm dem, bắt đầu ở chu kỳ c0; nạp lại bằng SIGHUP."""
    k = f'{m.d}/pools-keys/pool{i}'; t = f'{m.d}/cc-{i}-{dem}-{c0}'; os.mkdir(t)
    m.cli('conway', 'node', 'key-gen-KES', '--verification-key-file', t + '/kes.vkey', '--signing-key-file', t + '/kes.skey')
    m.cli('conway', 'node', 'new-counter', '--cold-verification-key-file', k + '/cold.vkey', '--counter-value', dem, '--operational-certificate-issue-counter-file', t + '/dem')
    m.cli('conway', 'node', 'issue-op-cert', '--kes-verification-key-file', t + '/kes.vkey', '--cold-signing-key-file', k + '/cold.skey',
          '--operational-certificate-issue-counter-file', t + '/dem', '--kes-period', c0, '--out-file', t + '/opcert.cert')
    for x in ('kes.skey', 'kes.vkey', 'opcert.cert'): shutil.copy(t + '/' + x, k + '/' + x)
    os.kill(int(open(f'{m.d}/logs/node{i}/node.pid').read()), signal.SIGHUP)

def theo_doi(m):
    """Trả về hàm quan(slot, tên) theo dõi nút 1 của mạng m."""
    l = Nhat(m.d + '/logs/node1/stdout.log'); slot = lambda: m.cli('query', 'tip', js=True)['slot']; gio = 0; mk = m.cli('conway', 'stake-pool', 'id', '--cold-verification-key-file', m.d + '/pools-keys/pool1/cold.vkey', '--output-hex')
    def quan(den, ten):
        """Theo dõi nút 1 tới slot den, tóm tắt sự kiện tạo khối."""
        dem, loi, s = {}, {}, 0
        while s < den:
            time.sleep(.2)
            for e in l.moi():
                n, x = e['ns'], e['data']
                if n == 'Forge.Loop.StartLeadershipCheck': s = x['slot']
                if n.startswith('Forge') and 'StartLeadership' not in n and 'StateInfo.StateInfo' not in n or 'Invalid' in n:
                    dem.setdefault(n, []).append(x.get('slot', s))
                    if n.rsplit('.', 1)[-1] not in ('NodeIsLeader', 'NodeNotLeader', 'ForgedBlock', 'AdoptedBlock', 'ForgeStateUpdateError') or n.endswith('Error'): loi.setdefault(n, json.dumps(x, ensure_ascii=False))
        p = m.cli('conway', 'query', 'protocol-state', js=True)['oCertCounters'].get(mk)
        ghi(f'\n[{ten}] tới slot {s}, chu kỳ {s // CK}; bộ đếm của pool 1 trong trạng thái: {p}')
        for n, v in sorted(dem.items()): ghi(f'  {n:<38}{len(v):>4} lần, slot {v[0]}..{v[-1]}')
        for n, x in loi.items(): ghi('    ' + n + ': ' + re.sub(r'\s+', ' ', x)[:700])
    return quan

with Mang(sys.argv[1], epoch=1000) as m:
    quan = theo_doi(m); quan(200, 'chứng chỉ gốc: bộ đếm 0, bắt đầu ở chu kỳ 0')
    cap(m, 2, 1, 5)                                            # pool 2 đổi chứng chỉ sớm, giữ cho chuỗi chạy
    quan(279, 'tiếp tục với chứng chỉ gốc'); quan(315, 'hết 7 chu kỳ')
    cap(m, 1, 2, 7); quan(355, 'bộ đếm 2, chu kỳ 7'); cap(m, 2, 2, 8); cap(m, 1, 1, 8); quan(400, 'bộ đếm 1, chu kỳ 8')
    cap(m, 1, 0, 9); quan(435, 'bộ đếm 0, chu kỳ 9'); cap(m, 1, 2, 12); quan(479, 'bộ đếm 2, chu kỳ 12 (chưa tới)')
    quan(515, 'cùng chứng chỉ, đã tới chu kỳ 12'); ghi('\nNút 2 ngắt kết nối vì header của pool 1:'); thay = {}
    for e in Nhat(m.d + '/logs/node2/stdout.log').moi():
        x = re.search(r'blockPointSlot = SlotNo (\d+).*?((?:Counter|KES|VRF)\w+)([\d ]*)', json.dumps(e['data']))
        if x and 'HeaderError' in str(e['data']): thay.setdefault(x.groups(), e['ns'])
    for (s, ten, so), ns in thay.items(): ghi(f'  header ở slot {s}: {ten}{so}  [{ns}]')
os.environ.update(NUT='1', K='10', TIENHOA='60')
with Mang(sys.argv[1] + 'b', epoch=1000) as m:
    quan = theo_doi(m); quan(100, 'mạng một pool, chứng chỉ gốc'); cap(m, 1, 5, 2); quan(190, 'bộ đếm 5: không còn khối hợp lệ'); d = m.cli('query', 'tip', js=True)
    ghi(f"  đỉnh chuỗi ở slot {d['slot']}; 3k/f = 60 slot")
open(G + '/ket-qua/chung_chi.txt', 'w').write('\n'.join(out) + '\n')
