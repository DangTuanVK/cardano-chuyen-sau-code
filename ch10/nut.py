"""Một cardano-node cục bộ chạy trực tiếp (không qua cardano-testnet) để dừng, mở lại, đổi backend và đổi kỷ nguyên.
Thư mục mạng do `cardano-testnet create-env` sinh; tham số thu nhỏ: k = 5, f = 0,5, slot 0,1 giây, epoch 100 slot, chunk 50 slot."""
import json, os, signal, subprocess, time
from hashlib import blake2b

class Loi(RuntimeError): pass

class Nut:
    KY = ['Shelley', 'Allegra', 'Mary', 'Alonzo', 'Babbage', 'Conway']
    def __init__(s, d, ky_nguyen='Conway', pv=11, k=5, f=0.5, epoch=100, them=None, slot=None, cong=3999, quy=0, kho=None):
        """them: khóa ghi đè vào Configuration; mọi kỷ nguyên tới ky_nguyen bắt đầu từ epoch 0.
        quy: số UTXO 2 ADA thêm vào genesis; kho: khóa LedgerDB (backend, lịch chụp)."""
        s.d, s.cong, s.p, s.lan = os.path.abspath(d), cong, None, 0
        if os.path.exists(s.d): raise Loi(f'{d} đã tồn tại')
        subprocess.run(['cardano-testnet', 'create-env', '--num-pool-nodes', '1', '--active-slots-coeff', str(f), '--epoch-length', str(epoch), '--output', s.d], check=True, stdout=subprocess.DEVNULL)
        def cau_hinh(c):
            C = c['Configuration']; C['Network']['ExperimentalProtocolsEnabled'] = False
            C['Testing'] = {'ExperimentalHardForksEnabled': False, **{f'Test{x}HardForkAtEpoch': 0 for x in s.KY[:s.KY.index(ky_nguyen) + 1]}}
            C['HermodTracing']['TraceOptions']['ChainDB'] = {'severity': 'Debug'}
            for x in list(C['HermodTracing']['TraceOptions']):
                if x.startswith('ChainDB.'): del C['HermodTracing']['TraceOptions'][x]      # bỏ giới hạn tần suất
            if kho: C['Storage'] = {'LedgerDB': kho}
            C.update(them or {})
        s.sua('configuration.yaml', cau_hinh)
        def genesis(g):
            g['protocolParams']['protocolVersion'] = {'major': pv, 'minor': 0}; g['protocolParams']['decentralisationParam'] = 0
            g['securityParam'] = k; g['slotLength'] = slot or g['slotLength']
            for i in range(quy): g['extraConfig']['initialFunds']['data']['60' + blake2b(b'%d' % i, digest_size=28).hexdigest()] = 2 * 10**6
        s.sua('shelley-genesis.json', genesis)
        t = int(time.time()) + 3 + quy // 20000
        s.sua('shelley-genesis.json', lambda g: g.update(systemStart=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(t))))
        s.sua('byron-genesis.json', lambda g: g.update(startTime=t)); s.t0 = t
        h = s.cli('byron', 'genesis', 'print-genesis-hash', '--genesis-json', s.d + '/byron-genesis.json')
        hs = s.cli('hash', 'genesis-file', '--genesis', s.d + '/shelley-genesis.json')
        s.sua('configuration.yaml', lambda c: c['Configuration']['Protocol'].update(ByronGenesisHash=h, ShelleyGenesisHash=hs))
        s.db = s.d + '/db'
    def sua(s, tep, f):
        p = f'{s.d}/{tep}'; x = json.load(open(p)); f(x); json.dump(x, open(p, 'w'), indent=1)
    def chay(s, *them, tao_khoi=True, cho=True):
        """Khởi động nút; nhật ký JSON ở nhat-ky.<lần>."""
        s.lan += 1; s.nk = f'{s.d}/nhat-ky.{s.lan}'; K = s.d + '/pools-keys/pool1/'
        khoa = ['--shelley-kes-key', K + 'kes.skey', '--shelley-vrf-key', K + 'vrf.skey', '--shelley-operational-certificate', K + 'opcert.cert',
                '--byron-delegation-certificate', K + 'byron-delegation.cert', '--byron-signing-key', K + 'byron-delegate.key'] if tao_khoi else []
        s.p = subprocess.Popen(['cardano-node', 'run', '--config', s.d + '/configuration.yaml', '--topology', s.d + '/node-data/node1/topology.json', '--database-path', s.db,
                                '--socket-path', s.d + '/sock', '--port', str(s.cong), '--host-addr', '127.0.0.1', *khoa, *them], stdout=open(s.nk, 'w'), stderr=subprocess.STDOUT, start_new_session=True)
        for _ in range(240 if cho else 0):
            if s.p.poll() is not None: raise Loi(f'nút dừng, mã {s.p.returncode}: ' + open(s.nk).read()[-1500:])
            try: s.dinh(); return s
            except Loi: time.sleep(.25)
        return s
    def dung(s, tin=signal.SIGINT):
        """Dừng đúng nút này; trả về mã thoát."""
        if s.p and s.p.poll() is None: s.p.send_signal(tin); s.p.wait(60)
        return s.p and s.p.returncode
    def __enter__(s): return s
    def __exit__(s, *a): s.dung(signal.SIGKILL)
    def cli(s, *a, js=False):
        r = subprocess.run(['cardano-cli', *map(str, a)], capture_output=True, text=True, env={**os.environ, 'CARDANO_NODE_SOCKET_PATH': s.d + '/sock', 'CARDANO_NODE_NETWORK_ID': '42'})
        if r.returncode: raise Loi(r.stderr)
        return json.loads(r.stdout) if js else r.stdout.strip()
    def dinh(s): return s.cli('query', 'tip', js=True)
    def cho(s, f, toi_da=120):
        """Chờ tới khi f(đỉnh chuỗi) đúng; trả về đỉnh lúc đó."""
        h = time.time() + toi_da
        while time.time() < h:
            t = s.dinh()
            if f(t): return t
            time.sleep(.05)
        raise Loi('quá thời gian chờ')
    def su_kien(s, *ns, lan=None):
        """Các sự kiện trong nhật ký có tên bắt đầu bằng một trong ns: (giây kể từ lúc bắt đầu mạng, tên, dữ liệu)."""
        from datetime import datetime, timezone
        r = []
        for l in open(f'{s.d}/nhat-ky.{lan or s.lan}'):
            if not l.startswith('{'): continue
            x = json.loads(l)
            if x['ns'].startswith(tuple(ns)): r.append((datetime.strptime(x['at'][:26].rstrip('Z'), '%Y-%m-%dT%H:%M:%S.%f').replace(tzinfo=timezone.utc).timestamp() - s.t0, x['ns'], x['data']))
        return r
