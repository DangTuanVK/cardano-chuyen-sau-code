#!/usr/bin/env python3
"""Đổi tham số nOpt qua bỏ phiếu, chỉ dùng cardano-cli: đề xuất, phiếu của ủy ban và DRep, theo dõi tới khi có hiệu lực và cọc được hoàn.
Chạy: python3 doi_tham_so.py <thư mục chưa tồn tại>  -> ket-qua/doi_tham_so.txt   (khoảng 45 giây)"""
from chung import *
import functools, http.server, threading
os.environ['K'] = '3'; ghi = Ghi('doi_tham_so'); An, Binh = Khoa('an'), Khoa('binh')
with Mang13(sys.argv[1], epoch=60) as m:
    d = m.d; w = http.server.ThreadingHTTPServer(('127.0.0.1', 0), type('W', (http.server.SimpleHTTPRequestHandler,), {'log_message': lambda *a: ghi('  (cardano-cli tải tệp neo: ' + a[2] % a[3:] + ')') if 'GET' in str(a[3:]) else None, '__init__': functools.partialmethod(http.server.SimpleHTTPRequestHandler.__init__, directory=d)}))
    threading.Thread(target=w.serve_forever, daemon=True).start(); URL = f'http://127.0.0.1:{w.server_port}/ly-do.json'      # transaction build tải tệp neo để kiểm mã băm
    def lenh(*a, in_=True):
        if in_: ghi('$ cardano-cli conway ' + ' '.join(re.sub(r'^([0-9a-f]{8})[0-9a-f]{20,}', r'\1…', str(x)).replace(d + '/', '') for x in a))
        return m.cli('conway', *a)
    def tep_khoa(ten, k): json.dump({'type': 'PaymentSigningKeyShelley_ed25519', 'description': '', 'cborHex': '5820' + k.hat.hex()}, open(f'{d}/{ten}.skey', 'w')); return f'{d}/{ten}.skey'
    m.gd(1, cc=[cho_nong(l, n) for l, n in zip(LANH, NONG)] + [dk_drep(D1), dk_drep(D2)], khoa=LANH + [D1, D2], coc=1000 * ADA)
    m.gd(1, ra=[(An.dc(), 700 * NGHIN), (Binh.dc(), 300 * NGHIN)], cc=[dk_uy_phieu(An, D1), dk_uy_phieu(Binh, D2)], khoa=[An, Binh], coc=4 * ADA)
    def trang_thai():
        t = m.dinh(); L = m.so_cai(); g = L['stateBefore']['esLState']['utxoState']['ppups']; n = g['nextRatifyState']; tk = L['stateBefore']['esLState']['delegationState']['dstate']['accounts'][An.ten]['balance']; D = m.hoi('drep-stake-distribution', '--all-dreps'); fp = json.dumps(g['futurePParams'], default=str)
        loai = re.sub(r'.*?.tag.: .([A-Za-z]+).*', r'\1', fp) if 'tag' in fp else fp[:60]
        ghi(f"[epoch {t['epoch']}, slot {t['slotInEpoch']}] nOpt = {g['currentPParams']['stakePoolTargetNum']}; đề xuất đang mở: {len(g['proposals'])}; đã duyệt, chờ thi hành: {len(n['enactedGovActions'])}; nOpt dự kiến: {n['nextEnactState']['curPParams']['stakePoolTargetNum']}; futurePParams: {loai}; cổ phần D1: {so(D.get('drep-' + D1.ten, 0))}; số dư thưởng của An: {so(tk)}; tiền cọc của sổ cái: {so(int(L['stateBefore']['esLState']['utxoState']['deposited']))}")
    m.den(1); open(d + '/ly-do.json', 'w').write('{"body": {"title": "Tang nOpt len 20"}}\n')
    bam = m.cli('hash', 'anchor-data', '--file-text', d + '/ly-do.json')
    ghi(f'Băm của tệp lý do: {bam}; Blake2b-256 tính bằng Python: {"khớp" if H(open(d + "/ly-do.json", "rb").read()).hex() == bam else "LỆCH"}')
    trang_thai()
    lenh('governance', 'action', 'create-protocol-parameters-update', '--testnet', '--governance-action-deposit', 1000 * ADA, '--deposit-return-stake-key-hash', An.h.hex(), '--anchor-url', URL, '--anchor-data-hash', bam, '--number-of-pools', 20, '--out-file', d + '/doi.action')
    def gui(ten, *a, khoa):
        """Dựng, ký, gửi bằng cardano-cli."""
        lenh('transaction', 'build', '--tx-in', m.tien(1), '--change-address', m.vi[1], *a, '--witness-override', 1 + len(khoa), '--out-file', f'{d}/{ten}.than', in_=False)
        ghi(f'$ cardano-cli conway transaction build ... {" ".join(str(x).replace(d + "/", "") for x in a)}')
        lenh('transaction', 'sign', '--tx-body-file', f'{d}/{ten}.than', '--signing-key-file', m.khoa(1), *[x for k in khoa for x in ('--signing-key-file', k)], '--out-file', f'{d}/{ten}.ky', in_=False)
        ma = json.loads(m.tx('txid', '--tx-file', f'{d}/{ten}.ky'))['txhash']; m.gui(f'{d}/{ten}.ky', ma); return ma
    A = gui('dx', '--proposal-file', d + '/doi.action', khoa=[]); ghi(f'Mã hành động: {A[:8]}…#0, gửi ở epoch {m.dinh()["epoch"]}')
    trang_thai(); V = []; hd = ('--governance-action-tx-id', A, '--governance-action-index', 0)
    for i, (co, vk) in enumerate([(('--cc-hot-key-hash', n.h.hex()), n) for n in NONG[:3]] + [(('--drep-key-hash', D1.h.hex()), D1)]):
        lenh('governance', 'vote', 'create', '--yes', *hd, *co, '--out-file', f'{d}/phieu{i}', in_=i in (0, 3)); V.append((f'{d}/phieu{i}', tep_khoa(f'k{i}', vk)))
    gui('ph', *[x for v, _ in V for x in ('--vote-file', v)], khoa=[k for _, k in V]); ghi(f'Phiếu vào khối ở epoch {m.dinh()["epoch"]}'); trang_thai()
    m.den(2); trang_thai(); lenh('governance', 'vote', 'create', '--no', *hd, '--drep-key-hash', D1.h.hex(), '--out-file', d + '/doi-y', in_=False)
    gui('dy', '--vote-file', d + '/doi-y', khoa=[V[3][1]]); ghi(f'D1 đổi sang phiếu chống ở epoch {m.dinh()["epoch"]}: nút chấp nhận, phiếu đang ghi: {list(m.quan_tri()["proposals"][0]["dRepVotes"].values())}')
    trang_thai(); m.den(2, 50); trang_thai(); m.den(3); trang_thai(); m.den(4); trang_thai()
ghi.luu()
