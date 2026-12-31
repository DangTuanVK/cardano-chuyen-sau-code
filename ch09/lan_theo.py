#!/usr/bin/env python3
"""Lần theo một vòng tạo khối và một lần nhận khối: ngăn xếp Haskell tại các hàm của chương.
Chạy: python3 lan_theo.py <thư mục chưa tồn tại>  -> ket-qua/ngan_xep.txt   (cần gdb có Python, nm)
Mạng có hai nút tạo khối; gdb gắn vào nút 1, in ngăn xếp lần gặp đầu tiên của mỗi hàm."""
import os, re, subprocess, sys, time
G = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [G, G + '/../thuvien']
os.environ.update(NUT='2', HESO='0.5')
from mang import Mang
HAM = ['Protocol.Praos_$w$ctickChainDepState', 'Protocol.Praos_$w$cupdateChainDepState', 'Protocol.Praos_$wdoValidateKESSignature', 'Protocol.Praos_$w$creupdateChainDepState',
       'Praos.Common_$wcomparePraos', 'Protocol.Praos_$w$cmkHeader', 'Protocol.Praos_$w$cenvelopeChecks', 'Ledger.Forge_$wforgeShelleyBlock',
       'HeaderStateHistory_validateHeader', 'Protocol.Praos_$w$ccheckIsLeader', 'Impl.ChainSel_$waddBlockAsync', 'Util.AnchoredFragment_preferAnchoredCandidate']
KQ = G + '/ket-qua/ngan_xep.txt'; z = lambda s: s.replace('$', 'zd').replace('_', 'zu').replace('.', 'zi')
nut = subprocess.run(['which', 'cardano-node'], capture_output=True, text=True).stdout.strip()
duoi = tuple('zi' + z(a) + '_' + z(h) + '_info' for a, h in (x.split('_', 1) for x in HAM))
ky = [l.split()[-1] for l in subprocess.run(['nm', nut], capture_output=True, text=True).stdout.splitlines() if l.endswith(duoi)]
print(len(ky), *ky, sep='\n', flush=True)
if os.path.exists(KQ): os.unlink(KQ)
with Mang(sys.argv[1]) as m:
    open(m.d + '/ham', 'w').write('\n'.join(ky)); pid = open(m.d + '/logs/node1/node.pid').read().strip()
    g = subprocess.Popen(['gdb', '-batch', '-x', G + '/../ch03/vet.py', '-p', pid], stdout=open(m.d + '/gdb.log', 'w'), stderr=subprocess.STDOUT, env={**os.environ, 'HAM': m.d + '/ham', 'KQ': KQ})
    for _ in range(100):
        time.sleep(.5)
        if g.poll() is not None or os.path.exists(KQ) and open(KQ).read().count('== ') == len(ky): break
    g.terminate()
t = [l for l in open(KQ) if 'plutus-core-' not in l and 'Telescope_$WT' not in l]     # con trỏ dữ liệu, không phải khung gọi hàm
open(KQ, 'w').writelines(t); print(''.join(t))
