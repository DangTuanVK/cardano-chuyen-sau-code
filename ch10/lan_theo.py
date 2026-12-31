#!/usr/bin/env python3
"""Lần theo khối qua các kho và một lần chuyển kỷ nguyên: ngăn xếp Haskell tại các hàm của chương.
Chạy: python3 lan_theo.py <thư mục chưa tồn tại>  -> ket-qua/ngan_xep.txt   (cần gdb có Python, nm)
Nút bắt đầu ở Babbage và sang Conway ở epoch 3 (TestConwayHardForkAtEpoch) để gdb kịp gắn vào trước lúc chuyển."""
import os, re, subprocess, sys, time
G = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [G]
from nut import Nut
HAM = ['Impl.Background_copyToImmutableDB', 'Index.Primary_appendOffsets', 'Impl.Background_scheduleGC', 'V2.Forker_implForkerReadTables', 'V2.Forker_implForkerPush', 'V2.Forker_implForkerCommit',
       'V2.InMemory_$wnewInMemoryLedgerTablesHandle', 'V2.LedgerSeq_$wpruneToImmTipOnly', 'Snapshots_$wwriteExtLedgerState', 'Combinator.Ledger_$w$capplyChainTickLedgerResult', 'Combinator.State_$wextendToSlot',
       'Combinator.Ledger_$w$capplyBlockLedgerResultWithValidation', 'Conway.Translation_$w$ctranslateEra', 'Conway.Translation_$w$ctranslateEra1', 'Conway.Translation_$w$ctranslateEra3']
KQ = G + '/ket-qua/ngan_xep.txt'; z = lambda s: s.replace('$', 'zd').replace('_', 'zu').replace('.', 'zi')
nut = subprocess.run(['which', 'cardano-node'], capture_output=True, text=True).stdout.strip()
duoi = tuple('zi' + z(a) + '_' + z(h) + '_info' for a, h in (x.split('_', 1) for x in HAM))
ky = [l.split()[-1] for l in subprocess.run(['nm', nut], capture_output=True, text=True).stdout.splitlines() if l.endswith(duoi)]
print(len(ky), 'hàm', flush=True)
if os.path.exists(KQ): os.unlink(KQ)
T = {'ExperimentalHardForksEnabled': False, **{f'Test{x}HardForkAtEpoch': 0 for x in Nut.KY[:5]}, 'TestConwayHardForkAtEpoch': 3}
with Nut(sys.argv[1], ky_nguyen='Babbage', pv=8, cong=4041, them={'Testing': T}, kho={'Backend': 'V2InMemory', 'Snapshots': {'Interval': 100, 'Offset': 0, 'RateLimit': 0, 'MinDelay': 0, 'MaxDelay': 0, 'NumOfDiskSnapshots': 2}}) as m:
    m.chay(); open(m.d + '/ham', 'w').write('\n'.join(ky))
    g = subprocess.Popen(['gdb', '-batch', '-x', G + '/../ch03/vet.py', '-p', str(m.p.pid)], stdout=open(m.d + '/gdb.log', 'w'), stderr=subprocess.STDOUT, env={**os.environ, 'HAM': m.d + '/ham', 'KQ': KQ})
    h = time.time() + 75
    while time.time() < h and g.poll() is None and not (os.path.exists(KQ) and open(KQ).read().count('== ') == len(ky)): time.sleep(.5)
    g.terminate(); g.wait()
t = [l for l in open(KQ) if not re.search(r'plutus-core-|Telescope_\$WT|_con$|^ +\d+ (directory|containers|unordered-containers|text)-', l)]     # con trỏ dữ liệu, không phải khung gọi hàm
open(KQ, 'w').writelines(t); print(''.join(t))
