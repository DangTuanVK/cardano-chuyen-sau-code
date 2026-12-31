#!/usr/bin/env python3
"""Lần theo quy tắc UTXO: in ngăn xếp Haskell của nút khi kiểm một giao dịch gửi 5 ADA trên mạng cục bộ.
Chạy: python3 lan_theo.py <thư mục chưa tồn tại>  -> ket-qua/ngan_xep.txt   (cần gdb có Python, nm)
Thứ tự gặp các hàm là thứ tự tính toán thật, chịu ảnh hưởng của đánh giá lười."""
import os, re, subprocess, sys, time
G = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [G, G + '/../thuvien']
from mang import Mang
HAM = ['Babbage.Rules.Utxo_babbageUtxoValidation1', 'Shelley.Rules.Utxo_validateBadInputsUTxO', 'Shelley.Rules.Utxo_validateValueNotConservedUTxO',
       'Mary.UTxO_$wgetConsumedMaryValue', 'Conway.UTxO_$w$sconwayProducedValue', 'Mary.UTxO_$wgetProducedMaryValue', 'Shelley.UTxO_shelleyProducedValue',
       'Babbage.Rules.Utxo_validateOutputTooSmallUTxO', 'Conway.TxOut_$fEraTxOutConwayEra_$sbabbageMinUTxOValue', 'Shelley.Rules.Utxo_updateUTxOAndInstantStake1']
KQ = G + '/ket-qua/ngan_xep.txt'
nut = subprocess.run(['which', 'cardano-node'], capture_output=True, text=True).stdout.strip()
duoi = tuple('CardanoziLedgerzi' + m.replace('.', 'zi') + '_' + h.replace('$', 'zd').replace('_', 'zu') + '_info' for m, h in (x.split('_', 1) for x in HAM))
ky_hieu = [l.split()[-1] for l in subprocess.run(['nm', nut], capture_output=True, text=True).stdout.splitlines() if l.endswith(duoi)]
assert len(ky_hieu) == len(HAM), ky_hieu
if os.path.exists(KQ): os.unlink(KQ)
with Mang(sys.argv[1]) as m:
    open(m.d + '/ham', 'w').write('\n'.join(ky_hieu)); t = m.d + '/t'
    m.tx('build', '--tx-in', m.tien(1), '--tx-out', m.vi[2] + '+5000000', '--change-address', m.vi[1], '--out-file', t); tep, _ = m.ky(t, 1)
    pid = subprocess.run(['pgrep', '-f', 'cardano-node run .*' + re.escape(m.d)], capture_output=True, text=True).stdout.split()[0]
    g = subprocess.Popen(['gdb', '-batch', '-x', G + '/vet.py', '-p', pid], stdout=open(m.d + '/gdb.log', 'w'), stderr=subprocess.STDOUT, env={**os.environ, 'HAM': m.d + '/ham', 'KQ': KQ})
    while not os.path.exists(KQ): time.sleep(.3)
    m.tx('submit', '--tx-file', tep); time.sleep(6); g.terminate()
print(open(KQ).read())
