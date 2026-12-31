#!/usr/bin/env python3
"""Lần theo hai pha: ngăn xếp Haskell của nút khi kiểm một giao dịch tiêu đầu ra khóa bằng kịch bản căn bậc hai.
Chạy: python3 lan_theo.py <thư mục chưa tồn tại>  -> ket-qua/ngan_xep.txt   (khoảng 40 giây; cần gdb có Python, nm)
Thứ tự gặp các hàm là thứ tự tính toán thật, chịu ảnh hưởng của đánh giá lười."""
import subprocess, sys, time
from chung import *
HAM = ['Alonzo.UTxO_resolveNeededPlutusScriptsWithPurpose', 'Conway.UTxO_getConwayScriptsNeeded', 'Babbage.Rules.Utxow_babbageUtxowTransition',
       'Babbage.Rules.Utxo_feesOK', 'Babbage.Collateral_collAdaBalance', 'Alonzo.Rules.Utxow_checkScriptIntegrityHash', 'Babbage.Rules.Utxos_expectScriptsToPass',
       'Alonzo.Plutus.Evaluate_collectPlutusScriptsWithContext', 'Alonzo.Plutus.Evaluate_scriptsWithContextFromLedgerTxInfoWithResult', 'Alonzo.Plutus.TxInfo_mkPlutusWithContext', 'Conway.TxInfo_toPlutusV3Args', 'Alonzo.Plutus.Evaluate_evalPlutusScripts',
       'Alonzo.Plutus.Evaluate_evalPlutusScriptsWithLogs', 'Plutus.Evaluate_$wrunPlutusScriptWithLogs', 'Babbage.Rules.Utxo_updateUTxOState']
KQ = G + '/ket-qua/ngan_xep.txt'; nut = subprocess.run(['which', 'cardano-node'], capture_output=True, text=True).stdout.strip()
ds = [y for y in (l.split()[-1] for l in subprocess.run(['nm', nut], capture_output=True, text=True).stdout.splitlines()) if y.endswith('_info')]
ma = lambda t: t.replace('z', 'zz').replace('$', 'zd').replace('_', 'zu')
mau = ['CardanoziLedgerzi' + x.split('_', 1)[0].replace('z', 'zz').replace('.', 'zi') + '_' + '(zdw)?(zds)?' + ma(x.split('_', 1)[1]) for x in HAM]
ky_hieu = [y for y in ds if any(re.search('_' + p + r'\d*_info$', y) for p in mau)]
print('không thấy:', [h for h, p in zip(HAM, mau) if not any(re.search(p + r'\d*_info$', y) for y in ds)], '| đặt điểm dừng:', len(ky_hieu))
if os.path.exists(KQ): os.unlink(KQ)
with Mang(sys.argv[1], epoch=4000) as m:
    b = Ban(m); open(m.d + '/ham', 'w').write('\n'.join(ky_hieu)); i = b.chuan_bi([[b.an, 10 * ADA], {0: dc_kb(CBH), 1: 5 * ADA, 2: [1, cbor.Tag(24, cbor.ma(1764))]}])
    t = goi_kb({0: tap([vao(i + '#1')]), 1: [[b.an, 4 * ADA]], 2: ADA, 13: tap([vao(i + '#0')])}, [b.k], b.mh, {(0, 0): [42, DU]}, [CBH])
    g = subprocess.Popen(['gdb', '-batch', '-x', G + '/../ch03/vet.py', '-p', pid_nut(m)], stdout=open(m.d + '/gdb.log', 'w'), stderr=subprocess.STDOUT, env={**os.environ, 'HAM': m.d + '/ham', 'KQ': KQ})
    while not os.path.exists(KQ): time.sleep(.3)
    print('gửi:', b.gui(t) or 'nhận'); time.sleep(6); g.terminate()
print(open(KQ).read()[:200])
