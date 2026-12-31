"""Mở, dùng và đóng mạng cục bộ một nút (code/mang/mang.sh) từ chương trình Python."""
import glob, json, os, signal, subprocess, time
G = os.path.dirname(os.path.abspath(__file__))

class Loi(RuntimeError): pass

class Mang:
    """with Mang(thư mục chưa tồn tại) as m: m.cli(...); nút và cardano-testnet dừng khi ra khỏi khối with."""
    def __init__(s, d, epoch=500): s.d, s.epoch = os.path.abspath(d), epoch
    def __enter__(s):
        s.p = subprocess.Popen([G + '/../mang/mang.sh', 'chay', s.d, str(s.epoch)], stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT, start_new_session=True)
        for _ in range(120):
            try:
                if s.cli('query', 'tip', js=True).get('block', 0) and s.da_kiem_pool(): break
            except Loi: pass
            time.sleep(.5)
        else: s.__exit__(); raise Loi('mạng không tạo khối')
        s.vi = {n: s.cli('address', 'build', '--payment-verification-key-file', f'{s.d}/utxo-keys/utxo{n}/utxo.vkey') for n in (1, 2)}
        return s
    def da_kiem_pool(s):
        """cardano-testnet đếm pool một lần lúc khởi động (ghi current-stake-pools.json) và tự đóng mạng nếu số pool khác cấu hình.
        Phải chờ phép kiểm này xong; đăng ký pool trước đó làm mạng bị đóng."""
        try: return bool(json.load(open(s.d + '/current-stake-pools.json')))
        except (OSError, ValueError): return False
    def __exit__(s, *a):
        try: s.dong_nhom()
        finally: s.dong_nut()
    def dong_nut(s):
        """Dừng nút còn sót: nút ở nhóm tiến trình riêng, và không nhận được tín hiệu nếu đang bị gdb giữ."""
        for f in glob.glob(s.d + '/logs/node*/node.pid'):
            try:
                pid = int(open(f).read())
                if os.path.realpath(os.readlink(f'/proc/{pid}/cwd')) == os.path.realpath(s.d): os.kill(pid, signal.SIGKILL)
            except (OSError, ValueError): pass
    def dong_nhom(s):
        for t, cho in ((signal.SIGINT, 5), (signal.SIGTERM, 3), (signal.SIGKILL, 1)):
            try: os.killpg(s.p.pid, t)
            except ProcessLookupError: return
            for _ in range(cho * 5):
                s.p.poll()
                try: os.killpg(s.p.pid, 0)
                except ProcessLookupError: return
                time.sleep(.2)
    def cli(s, *a, js=False):
        r = subprocess.run(['cardano-cli', *map(str, a)], capture_output=True, text=True,
                           env={**os.environ, 'CARDANO_NODE_SOCKET_PATH': s.d + '/socket/node1/sock', 'CARDANO_NODE_NETWORK_ID': '42'})
        if r.returncode: raise Loi(r.stderr)
        return json.loads(r.stdout) if js else r.stdout.strip()
    def tx(s, *a, **k): return s.cli('conway', 'transaction', *a, **k)
    def khoa(s, n): return f'{s.d}/utxo-keys/utxo{n}/utxo.skey'
    def utxo(s, *vao, dia_chi=None):
        return s.cli('query', 'utxo', *(['--address', dia_chi] if dia_chi else [x for v in vao for x in ('--tx-in', v)]), '--output-json', js=True)
    def tien(s, n):
        """Đầu ra nhiều ADA nhất, không có token, của ví n."""
        u = {k: v for k, v in s.utxo(dia_chi=s.vi[n]).items() if set(v['value']) == {'lovelace'}}
        return max(u, key=lambda k: u[k]['value']['lovelace'])
    def ky(s, than, *ds):
        """Ký thân giao dịch bằng khóa của các ví ds -> (tệp đã ký, mã giao dịch)."""
        r = than + '.ky'; s.tx('sign', '--tx-body-file', than, *[x for n in ds for x in ('--signing-key-file', s.khoa(n))], '--out-file', r)
        return r, s.tx('txid', '--tx-file', r, '--output-text')
    def gui(s, tep, ma):
        """Gửi và chờ giao dịch vào khối."""
        s.tx('submit', '--tx-file', tep)
        for _ in range(240):
            if s.utxo(ma + '#0'): return ma
            time.sleep(.25)
        raise Loi('giao dịch không vào khối')
