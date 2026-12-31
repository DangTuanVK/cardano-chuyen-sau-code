#!/usr/bin/env python3
"""Lần theo quy tắc MEMPOOL -> LEDGER -> UTXOW -> UTXO: ngăn xếp Haskell của nút khi kiểm một giao dịch gửi 5 ADA.
Chạy: python3 lan_theo.py <thư mục chưa tồn tại>  -> ket-qua/ngan_xep.txt   (cần gdb có Python, nm)
Thứ tự gặp các hàm là thứ tự tính toán thật, chịu ảnh hưởng của đánh giá lười."""
import os, re, subprocess, sys, time
G = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [G, G + '/../thuvien']
from mang import Mang
HAM = ['Ouroboros.Consensus.Mempool.Update_implAddTx1', 'Ouroboros.Consensus.Shelley.Eras_$fShelleyBasedEraConwayEra6', 'Cardano.Ledger.Conway.Rules.Ledger_conwayLedgerTransition1', 'Cardano.Ledger.Conway.Rules.Ledger_validateWithdrawalsDelegated',
       'Cardano.Ledger.Conway.Rules.Gov_conwayGovTransition1', 'Cardano.Ledger.Babbage.Rules.Utxow_babbageUtxowTransition1', 'Cardano.Ledger.Shelley.Rules.Utxow_validateVerifiedWits',
       'Cardano.Ledger.Babbage.Rules.Utxo_babbageUtxoValidation1', 'Cardano.Ledger.Allegra.Rules.Utxo_validateOutsideValidityIntervalUTxO', 'Cardano.Ledger.Conway.Tx_$wtierRefScriptFee', 'Cardano.Ledger.Conway.Tx_getConwayMinFeeTx2', 'Cardano.Ledger.Babbage.Rules.Utxo_updateUTxOState']
KQ = G + '/ket-qua/ngan_xep.txt'
nut = subprocess.run(['which', 'cardano-node'], capture_output=True, text=True).stdout.strip()
ma = lambda t: t.replace('z', 'zz').replace('$', 'zd').replace('_', 'zu')
duoi = tuple('_' + m.replace('.', 'zi') + '_' + ma(h) + '_info' for m, h in (x.split('_', 1) for x in HAM))
ky_hieu = [y for y in (l.split()[-1] for l in subprocess.run(['nm', nut], capture_output=True, text=True).stdout.splitlines()) if y.endswith(duoi)]
print('không thấy:', [x for x, d in zip(HAM, duoi) if not any(y.endswith(d) for y in ky_hieu)])
if os.path.exists(KQ): os.unlink(KQ)
with Mang(sys.argv[1]) as m:
    open(m.d + '/ham', 'w').write('\n'.join(ky_hieu)); t = m.d + '/t'
    m.tx('build', '--tx-in', m.tien(1), '--tx-out', m.vi[2] + '+5000000', '--change-address', m.vi[1], '--out-file', t); tep, _ = m.ky(t, 1)
    pid = subprocess.run(['pgrep', '-f', 'cardano-node run .*' + re.escape(m.d)], capture_output=True, text=True).stdout.split()[0]
    g = subprocess.Popen(['gdb', '-batch', '-x', G + '/../ch03/vet.py', '-p', pid], stdout=open(m.d + '/gdb.log', 'w'), stderr=subprocess.STDOUT, env={**os.environ, 'HAM': m.d + '/ham', 'KQ': KQ})
    while not os.path.exists(KQ): time.sleep(.3)
    m.tx('submit', '--tx-file', tep); time.sleep(6); g.terminate()
print(open(KQ).read())
