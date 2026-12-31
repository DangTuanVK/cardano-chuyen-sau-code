#!/usr/bin/env python3
"""Lần theo một lô (một giao dịch con chạy PlutusV4, guard, gửi thẳng vào tài khoản): ngăn xếp Haskell tại các quy tắc Dijkstra.
Chạy: python3 lan_theo.py <thư mục chưa tồn tại>  -> ket-qua/ngan_xep.txt   (cần gdb có Python, nm; khoảng 50 giây)"""
import subprocess
from chung import *
HAM = ['Ledger_$w$ctransitionRules', 'SubLedgers_$w$ctransitionRules', 'SubLedger_$w$ctransitionRules', 'SubEntities_$w$ctransitionRules', 'SubGov_$w$ctransitionRules', 'SubUtxow_$w$ctransitionRules', 'SubUtxo_$w$ctransitionRules', 'Entities_$w$ctransitionRules',
       'Entities_validateAccountBalanceIntervals', 'Gov_$w$ctransitionRules', 'Utxow_$w$ctransitionRules', 'Utxow_validateGuardDatums', 'Utxo_$w$ctransitionRules', 'UTxO_$w$slocalProducedValue', 'Bbody_$w$ctransitionRules', 'Snap_$w$ctransitionRules', 'Snap_$fSTSSNAP_$ctransitionRules', 'LeiosCommittee_$wselectLeiosCommittee',
       'Weight_$wweightBoostOfFragment', 'Weight_takeVolatileSuffix', 'SelectView_weightedSelectView', 'View_mkPerasVotingView']
KQ = G + '/ket-qua/ngan_xep.txt'; z = lambda s: s.replace('$', 'zd').replace('_', 'zu').replace('.', 'zi').replace("'", 'zq').replace('Z', 'ZZ')
nut = subprocess.run(['which', 'cardano-node'], capture_output=True, text=True).stdout.strip()
def ten(x): a, h = x.split('_', 1); return z(a) + '_' + z(h) + '_info'
duoi = {ten(h): h for h in HAM}; bang = {}
for l in subprocess.run(['nm', nut], capture_output=True, text=True).stdout.splitlines():
    s = l.split()[-1]
    for d, h in duoi.items():
        if s.endswith('zi' + d) and ('Dijkstra' in s or 'State' in s or 'Peras' in s): bang[s] = h
print(len(bang), 'hàm trên', len(HAM), sorted(set(HAM) - set(bang.values())), flush=True)
if os.path.exists(KQ): os.unlink(KQ)
AN, BINH = Khoa('an'), Khoa('binh'); DUNG = kb('(lam c (con unit ()))', nn=4); EX = [1000000, 500000000]
def pid(m): return subprocess.run(['pgrep', '-f', f'cardano-node.*{m.d}'], capture_output=True, text=True).stdout.split()[0]
with Mang14(sys.argv[1], epoch=150) as m:
    M = m.vi_dau([(BINH.dc, 100 * ADA)] * 4 + [(dc_kb(DUNG), 100 * ADA)], cc=[[7, AN.cred, 2 * ADA]], khoa=[AN], coc=2 * ADA); MH = m.mo_hinh(); I = lambda k: vao(f'{M}#{k}')
    open(m.d + '/ham', 'w').write('\n'.join(bang)); import glob
    p = [x for x in pid(m).split()][0]
    g = subprocess.Popen(['gdb', '-batch', '-x', G + '/../ch03/vet.py', '-p', p], stdout=open(m.d + '/gdb.log', 'w'), stderr=subprocess.STDOUT, env={**os.environ, 'HAM': m.d + '/ham', 'KQ': KQ}); h = time.time() + 45
    while not os.path.exists(KQ) and time.time() < h: time.sleep(.2)
    w, tv = nc_kb({(0, 0): [7, EX]}, MH, [DUNG]); c = con({VAO: tap([I(5)]), RA: [[BINH.dc, 100 * ADA]], 11: tv, GUARD_CAN: {tuple(BINH.cred): None}}, [], w)
    try: m.gui14(goi({VAO: tap([I(1)]), RA: [[BINH.dc, 89 * ADA]], PHI: ADA, 13: tap([I(2)]), GUARD: tap([BINH.cred]), CON: tap([c]), GUI: {AN.tk: 10 * ADA}, KHOANG: {AN.tk: 0}}, [BINH.hat]), cho=False); print('đã gửi lô ở slot', m.dinh()['slot'], flush=True)
    except Loi as e: print('LỖI', gon(e)[:300])
    while time.time() < h and g.poll() is None and open(KQ).read().count('== ') < len(bang): time.sleep(.5)
    g.terminate(); g.wait()
t = [l for l in open(KQ) if not re.search(r'plutus-core-|Telescope_\$WT|_con$|^ +\d+ (directory|containers|unordered-containers|text)-', l)]     # con trỏ dữ liệu, không phải khung gọi hàm
gap = [x.split('\n')[0] for x in ''.join(t).split('== ')[1:]]; thieu = [h for h in HAM if not any(x.endswith(h) for x in gap)]
t = t[1:] + [f'Không gặp trong thời gian chờ: {", ".join(thieu) or "không có"}\n']; open(KQ, 'w').writelines(t); print(''.join(t))
