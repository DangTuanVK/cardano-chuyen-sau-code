#!/usr/bin/env python3
"""Lần theo phép bốc thăm: ngăn xếp Haskell của nút tạo khối và của nút nhận khối tại checkLeaderNatValue và các hàm lân cận.
Chạy: python3 lan_theo.py <thư mục chưa tồn tại>  -> ket-qua/ngan_xep.txt   (cần gdb có Python, nm)
Mạng có hai nút tạo khối; gdb gắn vào nút 1, in ngăn xếp lần gặp đầu tiên của mỗi hàm."""
import os, re, subprocess, sys, time
G = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [G, G + '/../thuvien']
os.environ.update(NUT='2', HESO='0.5')
from mang import Mang
HAM = ['Protocol.Praos_$fConsensusProtocolPraos_$ccheckIsLeader', 'Protocol.Praos_doValidateVRFSignature', 'TPraos.BlockHeader_$wcheckLeaderNatValue',
       'Ledger.NonIntegral_taylorExpCmp', 'Protocol.Praos_$fConsensusProtocolPraos_$cupdateChainDepState']
KQ = G + '/ket-qua/ngan_xep.txt'; z = lambda s: s.replace('$', 'zd').replace('_', 'zu').replace('.', 'zi')
nut = subprocess.run(['which', 'cardano-node'], capture_output=True, text=True).stdout.strip()
duoi = tuple('zi' + z(m) + '_' + z(h) + '_info' for m, h in (x.split('_', 1) for x in HAM))
ky = [l.split()[-1] for l in subprocess.run(['nm', nut], capture_output=True, text=True).stdout.splitlines() if l.endswith(duoi)]
print(len(ky), *ky, sep='\n', flush=True)
if os.path.exists(KQ): os.unlink(KQ)
with Mang(sys.argv[1]) as m:
    open(m.d + '/ham', 'w').write('\n'.join(ky)); pid = None
    for p in subprocess.run(['pgrep', '-f', 'cardano-node run .*' + re.escape(m.d)], capture_output=True, text=True).stdout.split():
        if 'node1' in open(f'/proc/{p}/cmdline').read(): pid = p; break
    g = subprocess.Popen(['gdb', '-batch', '-x', G + '/../ch03/vet.py', '-p', pid], stdout=open(m.d + '/gdb.log', 'w'), stderr=subprocess.STDOUT, env={**os.environ, 'HAM': m.d + '/ham', 'KQ': KQ})
    for _ in range(80):
        time.sleep(.5)
        if g.poll() is not None or os.path.exists(KQ) and open(KQ).read().count('== ') == len(ky): break
    g.terminate()
print(open(KQ).read())
