#!/usr/bin/env python3
"""Lần theo một đề xuất và các phiếu của nó: ngăn xếp Haskell tại các hàm nhận phiếu, đếm phiếu, phê chuẩn và thi hành.
Chạy: python3 lan_theo.py <thư mục chưa tồn tại>  -> ket-qua/ngan_xep.txt   (cần gdb có Python, nm; khoảng 70 giây)"""
import subprocess
from chung import *
HAM = ['Certs_updateVotingDRepExpiries1', 'Certs_updateDormantDRepExpiries1', 'Gov_conwayGovTransition1', 'Gov_checkGuardrailsScriptHash', 'Proposals_$wproposalsAddVote', 'DRepPulser_pulseDRepPulsingState', 'DRepPulser_$wcomputeDRepDistr', 'DRepPulser_$wfinishDRepPulser',
       'Internal_reorderActions', 'Ratify_$wcommitteeAccepted', 'Ratify_$wspoAccepted', 'Ratify_$wdRepAccepted', 'Proposals_$wproposalsApplyEnactment', 'Epoch_returnProposalDeposits1', 'Epoch_updateCommitteeState1', 'Governance_setFreshDRepPulsingState1']
KQ = G + '/ket-qua/ngan_xep.txt'; z = lambda s: s.replace('$', 'zd').replace('_', 'zu').replace('.', 'zi').replace("'", 'zq')
nut = subprocess.run(['which', 'cardano-node'], capture_output=True, text=True).stdout.strip(); duoi = tuple('zi' + a + '_' + z(h) + '_info' for a, h in (x.split('_', 1) for x in HAM))
ky = [l.split()[-1] for l in subprocess.run(['nm', nut], capture_output=True, text=True).stdout.splitlines() if l.endswith(duoi)]; print(len(ky), 'hàm', flush=True)
if os.path.exists(KQ): os.unlink(KQ)
os.environ['K'] = '3'; R = Khoa('hoan coc')
with Mang13(sys.argv[1], epoch=100) as m:
    m.gd(1, cc=[cho_nong(l, n) for l, n in zip(LANH, NONG)] + [dk_drep(D1), dk_uy_phieu(R, D1)], khoa=LANH + [D1, R], coc=502 * ADA); m.gd(1, ra=[(R.dc(), 10**12)])
    open(m.d + '/ham', 'w').write('\n'.join(ky)); m.den(1)
    g = subprocess.Popen(['gdb', '-batch', '-x', G + '/../ch03/vet.py', '-p', pid_nut(m)], stdout=open(m.d + '/gdb.log', 'w'), stderr=subprocess.STDOUT, env={**os.environ, 'HAM': m.d + '/ham', 'KQ': KQ}); h = time.time() + 75
    while not os.path.exists(KQ) and time.time() < h: time.sleep(.2)
    try: A = m.gd(1, dx=[de_xuat(doi_tham_so(None, nOpt=20), R)]); m.gd(1, ph=phieu(('drep', D1, (A, 0), CO), *[('uyban', x, (A, 0), CO) for x in NONG]), khoa=[D1] + NONG); print('đã gửi đề xuất và phiếu ở epoch', m.dinh()['epoch'], flush=True)
    except Loi as e: print('LỖI', gon(e)[:300])
    while time.time() < h and g.poll() is None and open(KQ).read().count('== ') < len(ky): time.sleep(.5)
    g.terminate(); g.wait()
t = [l for l in open(KQ) if not re.search(r'plutus-core-|Telescope_\$WT|_con$|^ +\d+ (directory|containers|unordered-containers|text)-', l)]     # con trỏ dữ liệu, không phải khung gọi hàm
gap = ''.join(t).split('== ')[1:]; thieu = [h.replace('_', '.') for h in HAM if not any(x.split('\n')[0].endswith('.' + h) or x.split('\n')[0].endswith(h) for x in gap)]
t = t[1:] + [f'Không gặp trong thời gian chờ: {", ".join(thieu) or "không có"}\n']; open(KQ, 'w').writelines(t); print(''.join(t))
