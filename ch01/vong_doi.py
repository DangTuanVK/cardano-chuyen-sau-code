#!/usr/bin/env python3
"""Vòng đời một giao dịch trên mạng cục bộ (Conway, giao thức 11): gửi 5 ADA, lần theo nhật ký của nút.
Chạy: python3 vong_doi.py <thư mục trống>  -> ket-qua/vong_doi.txt
Mã băm, slot và thời gian khác nhau giữa các lần chạy; ba sự kiện cuối do các luồng khác nhau ghi nên có thể đổi thứ tự."""
import glob, json, os, signal, subprocess, sys, time
G = os.path.dirname(os.path.abspath(__file__)); D = os.path.abspath(sys.argv[1]); S = D + '/socket/node1/sock'
out = []
def ghi(*a):
    s = ' '.join(map(str, a)); print(s, flush=True); out.append(s)
def cli(*a, js=False):
    r = subprocess.run(['cardano-cli', *a], capture_output=True, text=True, env={**os.environ, 'CARDANO_NODE_SOCKET_PATH': S, 'CARDANO_NODE_NETWORK_ID': '42'})
    if r.returncode: raise RuntimeError(r.stderr[:1500])
    return json.loads(r.stdout) if js else r.stdout.strip()
def dau():
    try: return cli('query', 'tip', js=True)
    except Exception: return {}
p = subprocess.Popen([G + '/../mang/mang.sh', 'chay', D, '500'], stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT, start_new_session=True)
try:
    for _ in range(60):
        if dau().get('block', 0): break
        time.sleep(1)
    t = dau(); ghi('Trước khi gửi:', {k: t[k] for k in ('era', 'epoch', 'slot', 'block')})
    k = D + '/utxo-keys/utxo1/utxo'
    a = cli('address', 'build', '--payment-verification-key-file', k + '.vkey')
    b = cli('address', 'build', '--payment-verification-key-file', D + '/utxo-keys/utxo2/utxo.vkey')
    u = cli('query', 'utxo', '--address', a, '--output-json', js=True)
    vao, o = max(u.items(), key=lambda x: x[1]['value']['lovelace'])
    ghi('Đầu vào:', vao, o['value']['lovelace'], 'lovelace')
    cli('conway', 'transaction', 'build', '--tx-in', vao, '--tx-out', b + '+5000000', '--change-address', a, '--out-file', D + '/tx.raw')
    cli('conway', 'transaction', 'sign', '--tx-body-file', D + '/tx.raw', '--signing-key-file', k + '.skey', '--out-file', D + '/tx.signed')
    v = cli('debug', 'transaction', 'view', '--tx-file', D + '/tx.signed', js=True)
    cb = json.load(open(D + '/tx.signed'))['cborHex']
    i = cli('conway', 'transaction', 'txid', '--tx-file', D + '/tx.signed', '--output-text')
    ghi('Mã giao dịch:', i); ghi('Kích thước:', len(cb) // 2, 'byte; phí:', v.get('fee'))
    pp = cli('conway', 'query', 'protocol-parameters', js=True)
    ghi('Tham số phí của mạng: a =', pp['txFeePerByte'], ', b =', pp['txFeeFixed'])
    for n in ('1', '2'):
        cli('conway', 'transaction', 'build', '--tx-in', vao, '--tx-out', b + '+5000000', '--change-address', a, '--witness-override', n, '--out-file', D + '/thu.raw')
        ghi(f'Phí nếu lệnh build giả định {n} chữ ký:', cli('debug', 'transaction', 'view', '--tx-body-file', D + '/thu.raw', js=True).get('fee'))
    ghi('Gửi:', cli('conway', 'transaction', 'submit', '--tx-file', D + '/tx.signed').replace('\n', ' '))
    for _ in range(60):
        x = cli('query', 'utxo', '--tx-in', i + '#0', '--output-json', js=True)
        if x: break
        time.sleep(.5)
    for n, y in sorted(cli('query', 'utxo', '--tx-in', i + '#0', '--tx-in', i + '#1', '--output-json', js=True).items()):
        ghi('Đầu ra mới:', n[:12] + '…' + n[-2:], y['value'])
    t = dau(); ghi('Sau khi vào khối:', {k: t[k] for k in ('era', 'epoch', 'slot', 'block')})
    time.sleep(1)
finally:
    os.killpg(p.pid, signal.SIGINT); time.sleep(3)
    try: os.killpg(p.pid, signal.SIGTERM)
    except ProcessLookupError: pass
ghi('\nNhật ký của nút (từ lúc nhận giao dịch):')
L = []
for f in glob.glob(D + '/logs/node1/*'):
    for l in open(f, errors='replace'):
        if l.startswith('{'):
            try: L.append(json.loads(l))
            except ValueError: pass
L.sort(key=lambda e: e['at']); st = next((n for n, e in enumerate(L) if e['ns'].startswith('Mempool.AddedTx')), 0)
json.dump(L[max(0, st - 5):st + 400], open(D + '/su-kien.json', 'w'), indent=1)
for e in L[st:]:
    if e['ns'].startswith(('Mempool', 'Forge.Loop', 'ChainDB.AddBlockEvent')) and 'StartLeadershipCheck' not in e['ns'] and 'NodeNotLeader' not in e['ns']:
        ghi(e['at'][11:23], e['ns'], json.dumps({k: v for k, v in e['data'].items() if k in ('slot', 'currentSlot', 'newtip', 'block', 'blockNo')}))
    if e['ns'].startswith('Mempool.RemoveTxs'): break
os.makedirs(G + '/ket-qua', exist_ok=True); open(G + '/ket-qua/vong_doi.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
