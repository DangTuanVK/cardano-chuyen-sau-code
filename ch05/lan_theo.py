#!/usr/bin/env python3
"""Lần theo một kịch bản từ sổ cái tới máy CEK: ngăn xếp Haskell của nút khi kiểm giao dịch tiêu đầu ra khóa bằng ví dụ xuyên suốt.
Chạy: python3 lan_theo.py <thư mục chưa tồn tại>  -> ket-qua/ngan_xep.txt   (cần gdb có Python, nm)
Hàm được đón khi giao dịch tiêu tới nút; thứ tự gặp chịu ảnh hưởng của đánh giá lười."""
import json, os, re, subprocess, sys, time
G = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [G, G + '/../thuvien']
import cbor, uplc
from mang import Mang
from nut import KB
HAM = ['Cardano.Ledger.Plutus.Evaluate_$wrunPlutusScriptWithLogs', 'PlutusLedgerApi.Common.Eval_evaluateScriptRestricting', 'PlutusLedgerApi.Common.Eval_mkTermToEvaluate',
       'PlutusLedgerApi.Common.Eval_toMachineParameters', 'PlutusLedgerApi.Common.Eval_defaultCaserBuiltinFor', 'UntypedPlutusCore.Evaluation.Machine.Cek.Internal_$wrunCekDeBruijn', 'UntypedPlutusCore.Evaluation.Machine.Cek.Internal_dischargeCekValue']
KQ = G + '/ket-qua/ngan_xep.txt'
nut = subprocess.run(['which', 'cardano-node'], capture_output=True, text=True).stdout.strip()
ma = lambda t: t.replace('z', 'zz').replace('$', 'zd').replace('_', 'zu')
ds = [y for y in (l.split()[-1] for l in subprocess.run(['nm', nut], capture_output=True, text=True).stdout.splitlines()) if y.endswith('_info')]
duoi = ['_' + m.replace('.', 'zi') + '_' + ma(h) for m, h in (x.split('_', 1) for x in HAM)]
ky_hieu = [y for y in ds if re.search('(' + '|'.join(map(re.escape, duoi)) + r')\d*_info$', y)]
print('không thấy:', [x for x, d in zip(HAM, duoi) if not any(re.search(re.escape(d) + r'\d*_info$', y) for y in ky_hieu)])
if os.path.exists(KQ): os.unlink(KQ)
with Mang(sys.argv[1]) as m:
    d, an = m.d, m.vi[1]; open(d + '/ham', 'w').write('\n'.join(ky_hieu)); f = d + '/kb.plutus'
    json.dump({'type': 'PlutusScriptV3', 'description': '', 'cborHex': cbor.ma(cbor.ma(uplc.ma((1, 1, 0), uplc.doc_hang(KB[0][1])))).hex()}, open(f, 'w'))
    a = m.cli('address', 'build', '--payment-script-file', f); t = d + '/khoa'
    m.tx('build', '--tx-in', m.tien(1), '--tx-out', f'{an}+5000000', '--tx-out', f'{a}+5000000', '--change-address', an, '--out-file', t); tep, i = m.ky(t, 1); m.gui(tep, i); t = d + '/tieu'
    m.tx('build', '--tx-in', i + '#1', '--tx-in-script-file', f, '--tx-in-redeemer-value', '0', '--tx-in-collateral', i + '#0', '--change-address', an, '--out-file', t); tep, _ = m.ky(t, 1)
    pid = subprocess.run(['pgrep', '-f', 'cardano-node run .*' + re.escape(d)], capture_output=True, text=True).stdout.split()[0]
    g = subprocess.Popen(['gdb', '-batch', '-x', G + '/../ch03/vet.py', '-p', pid], stdout=open(d + '/gdb.log', 'w'), stderr=subprocess.STDOUT, env={**os.environ, 'HAM': d + '/ham', 'KQ': KQ})
    while not os.path.exists(KQ): time.sleep(.3)
    m.tx('submit', '--tx-file', tep); time.sleep(6); g.terminate()
print(open(KQ).read())
