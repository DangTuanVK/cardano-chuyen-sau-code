#!/usr/bin/env python3
"""Chọn nút tải theo số đo KeepAlive: một nút tạo khối, một nút theo dõi nối tới nút đó qua bốn đường truyền có trễ khác nhau.
Mỗi đường là một nút thượng nguồn riêng đối với nút theo dõi (khác địa chỉ). Giữa chừng, đường nhanh nhất bị tăng trễ.
Chạy: python3 chon_tai.py <thư mục chưa tồn tại>  -> ket-qua/chon_tai.txt"""
import json, signal, subprocess
from collections import Counter
from giao_thuc import *
sys.path += [G + '/../ch08', G + '/../ch10']
from duong_truyen import Lien
from nut import Nut
ghi = Ghi('chon_tai'); TRE = (.02, .04, .08, .16)
class Dem(Lien):
    """Đường truyền đếm yêu cầu RequestRange đi qua chiều từ nút theo dõi."""
    def __init__(s, *a): s.yc = []; super().__init__(*a)
    def doc(s, x, h):
        dem = b''; di = x.getsockname()[1] == s.cong                    # chiều từ bên mở kết nối
        while True:
            try: d = x.recv(65536)
            except OSError: d = b''
            h.put((time.time() + s.tre, d)); dem += d if di else b''
            while len(dem) >= 8:
                _, p, n = struct.unpack('>IHH', dem[:8])
                if len(dem) < 8 + n: break
                if p == KHOI and dem[8:10] == b'\x83\x00': s.yc.append(time.time())
                dem = dem[8 + n:]
            if not d: return
if __name__ == '__main__':
    with Nut(sys.argv[1], k=200, epoch=4000, cong=4170) as m:
        m.sua('configuration.yaml', lambda c: c['Configuration']['HermodTracing']['TraceOptions'].update({x: {'severity': 'Debug'} for x in ('BlockFetch.Decision', 'BlockFetch.Client', 'Net.KeepAliveClient', 'Net.PeerSelection')}))
        m.chay(); ls = [Dem(m.cong, d) for d in TRE]; d2 = m.d + '/theo'; os.mkdir(d2)
        top = json.load(open(m.d + '/node-data/node1/topology.json')); top['localRoots'][0].update(accessPoints=[{'address': '127.0.0.1', 'port': l.cong} for l in ls], hotValency=4, warmValency=4); json.dump(top, open(d2 + '/top.json', 'w'))
        t0 = time.time()
        p = subprocess.Popen(['cardano-node', 'run', '--config', m.d + '/configuration.yaml', '--topology', d2 + '/top.json', '--database-path', d2 + '/db', '--socket-path', d2 + '/sock', '--port', '4171', '--host-addr', '127.0.0.1'], stdout=open(d2 + '/nk', 'w'), stderr=subprocess.STDOUT, start_new_session=True)
        try:
            time.sleep(18); t1 = time.time(); ls[0].tre = .5; time.sleep(38); t2 = time.time()
        finally: p.send_signal(signal.SIGKILL); p.wait()
        cong = {l.cong: i for i, l in enumerate(ls)}; nk = []
        for l in open(d2 + '/nk'):
            if l.startswith('{'): x = json.loads(l); nk.append((x['at'], x['ns'], x['data']))
        from datetime import datetime, timezone
        nk = [(datetime.strptime(a[:26].rstrip('Z'), '%Y-%m-%dT%H:%M:%S.%f').replace(tzinfo=timezone.utc).timestamp(), n, d) for a, n, d in nk]
        ghi('A. số yêu cầu RequestRange qua từng đường; giữa chừng đường 0 tăng từ 20 lên 500 ms')
        for i, l in enumerate(ls): ghi(f'  đường {i}, d = {1000 * TRE[i]:.0f} ms: {sum(t0 + 5 < y < t1 for y in l.yc)} trước, {sum(t1 + 1 < y for y in l.yc)} sau')
        ghi('B. kết quả quyết định theo đường (trước / sau khi đổi trễ)'); q = [Counter(), Counter()]
        for a, n, d in nk:
            if n == 'BlockFetch.Decision.PeersFetch' and (t0 + 5 < a < t1 or a > t1 + 1):
                for x in d['decisions']: q[a > t1][cong[int(x['peer']['connectionId'].rsplit(':', 1)[1])], x.get('declined', 'tải')] += 1
        for k in sorted(set(q[0]) | set(q[1])): ghi(f'  đường {k[0]}  {k[1]:<32}{q[0][k]:>6} /{q[1][k]:>6}')
        ghi('C. mẫu KeepAlive và G ước lượng (ms); cột cuối: tính lại bằng công thức'); cu, lech = {}, 0
        for a, n, d in nk:
            if n != 'Net.KeepAliveClient': continue
            i = cong[int(re.findall(r'remoteAddress = [^:]*:(\d+)', d['address'])[0])]; t = float(d['sampleTime']); v = d['rtt'] / 2
            if i in cu: v = cu[i][1] + min((t - cu[i][0]) / 1000, 1) * (v - cu[i][1])
            cu[i] = t, d['outboundG']; lech = max(lech, abs(v - d['outboundG']))
            if i == 0: ghi(f'  đường 0, giây {a - t1:6.1f}: rtt {1000 * d["rtt"]:7.1f}  G {1000 * d["outboundG"]:6.2f}  tính lại {1000 * v:6.2f}')
        ghi('  G cuối cùng của bốn đường:', *[f'{1000 * cu[i][1]:.2f}' for i in range(4)], f'; lệch lớn nhất giữa công thức và nhật ký, mọi mẫu: {1e6 * lech:.3f} micro giây')
    ghi.luu()
