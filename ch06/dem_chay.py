#!/usr/bin/env python3
"""Đếm số lần một nút tạo khối chạy kịch bản của cùng một giao dịch: lúc nhận vào bộ nhớ chờ, lúc đóng khối và kiểm khối.
Chạy: python3 dem_chay.py <thư mục chưa tồn tại>  -> ket-qua/dem_chay.txt   (khoảng 100 giây; cần gdb có Python, nm)"""
import subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from chung import *
from tu_xa import nop
ghi = Ghi('dem_chay'); nut = subprocess.run(['which', 'cardano-node'], capture_output=True, text=True).stdout.strip()
ham = next(l.split()[-1] for l in subprocess.run(['nm', nut], capture_output=True, text=True).stdout.splitlines() if l.endswith('CardanoziLedgerziPlutusziEvaluate_zdwrunPlutusScriptWithLogs_info'))
with Mang(sys.argv[1], epoch=4000) as m, ThreadPoolExecutor(1) as ex:
    b = Ban(m); KD = {0: dc_kb(CBH), 1: 5 * ADA, 2: [1, cbor.Tag(24, cbor.ma(1764))]}; i = b.chuan_bi([[b.an, 10 * ADA]] * 3 + [KD] * 3); X = lambda n: tap([vao(f'{i}#{n}')]); KQ1 = m.d + '/dem'
    tx = lambda n, r, co: goi_kb({0: X(n + 3), 1: [[b.an, 4 * ADA]], 2: ADA, 13: X(n)}, [b.k], b.mh, {(0, 0): [r, DU]}, [CBH], hop_le=co)
    g = subprocess.Popen(['gdb', '-batch', '-x', G + '/dem_gdb.py', '-p', pid_nut(m)], stdout=open(m.d + '/gdb.log', 'w'), stderr=subprocess.STDOUT, env={**os.environ, 'HAM1': ham, 'KQ1': KQ1})
    while not os.path.exists(KQ1): time.sleep(.3)
    dem = lambda: open(KQ1).read().splitlines()[1:]
    cong = int(re.search(r'--port[ =]+(\d+)', open(f'/proc/{pid_nut(m)}/cmdline').read().replace('\0', ' '))[1]); xa = ex.submit(nop, cong, tx(2, 41, True))
    def do(ten, chay, j, mat):
        """mat: đầu vào mất khỏi tập UTXO khi giao dịch đã vào khối."""
        n = len(dem()); chay(); time.sleep(.3)
        while m.utxo(mat): time.sleep(.3)
        time.sleep(1.5); ds = dem()[n:]; ghi(f'{ten}: {len(ds)} lần'); [ghi('   ', ' < '.join(y[:-5] for y in x.split(' ', 1)[1].split(' < ')[:3])) for x in ds]
    A, B = tx(0, 42, True), tx(1, 41, False)
    do('Gửi qua ổ cắm cục bộ, kịch bản đạt, cờ = true', lambda: b.gui(A), ma_gd(A), f'{i}#3'); do('Gửi qua ổ cắm cục bộ, kịch bản hỏng, cờ = false', lambda: b.gui(B), ma_gd(B), f'{i}#1')
    do('Nhận từ nút lân cận, kịch bản hỏng, cờ = true', xa.result, None, f'{i}#2'); g.terminate()
ghi.luu()
