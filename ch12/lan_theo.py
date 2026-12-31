#!/usr/bin/env python3
"""Lần theo việc tính thưởng, áp dụng thưởng, chụp cổ phần và cho pool nghỉ hưu: ngăn xếp Haskell tại các hàm của chương.
Chạy: python3 lan_theo.py <thư mục chưa tồn tại>  -> ket-qua/ngan_xep.txt   (cần gdb có Python, nm; khoảng 80 giây)"""
import os, re, subprocess, sys, time
os.environ['NUT'] = '1'
from chung import *
HAM = ['PulsingReward_startStep', 'PulsingReward_pulseStep', 'PulsingReward_completeRupd', 'Rewards_mkPoolRewardInfo', 'Rewards_calcStakePoolOperatorReward', 'Rewards_calcStakePoolMemberReward', 'SnapShots_$wmaxPool',
       'RewardUpdate_$wrewardStakePoolMember', 'Rewards_$wrewardOnePoolMember', 'IncrementalStake_$wapplyRUpdFiltered', 'IncrementalStake_$wfilterAllRewards\'', 'SnapShots_$wcalculatePoolDistr\'']
KQ = G + '/ket-qua/ngan_xep.txt'; z = lambda s: s.replace('$', 'zd').replace('_', 'zu').replace('.', 'zi').replace("'", 'zq')
nut = subprocess.run(['which', 'cardano-node'], capture_output=True, text=True).stdout.strip()
duoi = tuple('zi' + a + '_' + z(h) + '_info' for a, h in (x.split('_', 1) for x in HAM))
ky = [l.split()[-1] for l in subprocess.run(['nm', nut], capture_output=True, text=True).stdout.splitlines() if l.endswith(duoi)]
print(len(ky), 'hàm', flush=True)
if os.path.exists(KQ): os.unlink(KQ)
with Mang12(sys.argv[1], epoch=100) as m:
    P1 = m.lanh(1); A = Khoa(1); Q1 = Khoa(20)
    m.gd(1, [(A.dc(), 10**12)], [dk_uy_thac(A, P1.h), dk_pool(Q1, H(b'vrf'), 0, 170 * ADA, 0, A.tk, [])], [A, Q1], coc=502 * ADA)
    m.gd(1, cc=[rut_pool(Q1, 1)], khoa=[Q1]); m.den(0, 96)
    pid = next(p for p in os.listdir('/proc') if p.isdigit() and os.path.exists(f'/proc/{p}/cmdline') and (c := open(f'/proc/{p}/cmdline', 'rb').read()).split(b'\0')[0].endswith(b'cardano-node') and os.path.basename(m.d).encode() in c + os.readlink(f'/proc/{p}/cwd').encode())
    open(m.d + '/ham', 'w').write('\n'.join(ky))
    g = subprocess.Popen(['gdb', '-batch', '-x', G + '/../ch03/vet.py', '-p', pid], stdout=open(m.d + '/gdb.log', 'w'), stderr=subprocess.STDOUT, env={**os.environ, 'HAM': m.d + '/ham', 'KQ': KQ})
    h = time.time() + 70
    while time.time() < h and g.poll() is None and not (os.path.exists(KQ) and open(KQ).read().count('== ') == len(ky)): time.sleep(.5)
    g.terminate(); g.wait()
t = [l for l in open(KQ) if not re.search(r'plutus-core-|Telescope_\$WT|_con$|^ +\d+ (directory|containers|unordered-containers|text)-', l)]     # con trỏ dữ liệu, không phải khung gọi hàm
gap = ''.join(t).split('== ')[1:]; thieu = [h.replace('_', '.') for h in HAM if not any(x.split('\n')[0].endswith('.' + h) for x in gap)]
t = t[1:] + [f'Không gặp trong thời gian chờ: {", ".join(thieu) or "không có"}\n']; open(KQ, 'w').writelines(t); print(''.join(t))
