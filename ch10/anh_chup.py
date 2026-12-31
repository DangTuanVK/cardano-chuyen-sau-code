#!/usr/bin/env python3
"""Ảnh chụp trạng thái sổ cái, khởi động lại từ ảnh chụp, và bộ nhớ của backend InMemory theo số UTXO; thử mở backend LSM.
Chạy: python3 anh_chup.py <tiền tố thư mục chưa tồn tại> [số UTXO]  -> ket-qua/anh_chup.txt   (ba nút InMemory song song)"""
import json, os, re, sys, time
from concurrent.futures import ThreadPoolExecutor
from nut import Nut
G = os.path.dirname(os.path.abspath(__file__)); ra = open(G + '/ket-qua/anh_chup.txt', 'w'); N = int(sys.argv[2]) if len(sys.argv) > 2 else 400000
def co(d): return sum(os.path.getsize(os.path.join(a, f)) for a, _, c in os.walk(d) for f in c)
def nho(p): return int(re.search(r'VmRSS:\s+(\d+)', open(f'/proc/{p}/status').read())[1]) // 1024
def cay(d): return sorted((os.path.relpath(os.path.join(a, f), d), os.path.getsize(os.path.join(a, f))) for a, _, c in os.walk(d) for f in c)
def mot(be, n, cong):
    r = []; in_ = lambda *a: r.append(' '.join(map(str, a)))
    with Nut(f'{sys.argv[1]}{be[2:4]}{n}', cong=cong, quy=n, kho={'Backend': be, 'Snapshots': {'Interval': 100, 'Offset': 0, 'RateLimit': 0, 'MinDelay': 0, 'MaxDelay': 0, 'NumOfDiskSnapshots': 2}}) as m:
        m.chay(); m.cho(lambda t: t.get('slot', 0) >= 330); b = nho(m.p.pid); t = m.dinh(); m.dung()
        in_(f'\n== {be}, {n} UTXO thêm ở genesis: dừng ở khối {t["block"]}, slot {t["slot"]}; RSS {b} MiB')
        for t, ns, d in m.su_kien('ChainDB.LedgerEvent.Snapshot'):
            if ns.endswith('TookSnapshot') and isinstance(d['enclosedTime']['edge'], float): in_(f'  {t:6.2f} s  TookSnapshot, slot {re.search("SlotNo ([0-9]+)", d["tip"])[1]}, ghi trong {1000 * d["enclosedTime"]["edge"]:.1f} ms')
            if ns.endswith('DeletedSnapshot'): in_(f'  {t:6.2f} s  DeletedSnapshot')
        in_('  thư mục ledger:', sorted(os.listdir(m.db + '/ledger')))
        d = m.db + '/ledger/' + max((x for x in os.listdir(m.db + '/ledger') if x.isdigit()), key=int)
        for a, c in cay(d): in_(f'    {a:12} {c:>10} byte')
        in_('    meta:', open(d + '/meta').read()[:400] if os.path.exists(d + '/meta') else '-')
        m.chay(tao_khoi=False); time.sleep(1); b = nho(m.p.pid); m.dung(); mo = {ns.split('.')[-1]: t for t, ns, _ in m.su_kien('ChainDB.OpenEvent')}
        for t, ns, d in m.su_kien('ChainDB.LedgerEvent.Replay'): in_(f'  mở lại: {ns.split(".")[-1]}', re.search('SlotNo ([0-9]+)', str(d))[0], '; số khối áp lại:', len(m.su_kien('ChainDB.ReplayBlock')))
        in_(f'  mở lại: StartedOpeningLgrDB -> OpenedLgrDB {mo["OpenedLgrDB"] - mo["StartedOpeningLgrDB"]:.3f} giây; RSS {b} MiB')
    return '\n'.join(r)
with ThreadPoolExecutor(3) as x:
    for t in x.map(lambda a: mot(*a), [('V2InMemory', 0, 4011), ('V2InMemory', N // 2, 4012), ('V2InMemory', N, 4013)]): print(t); print(t, file=ra, flush=True)
with Nut(sys.argv[1] + 'LS', cong=4014, kho={'Backend': 'V2LSM'}) as m:
    m.chay(cho=False); m.p.wait(30); t = [l for l in open(m.nk) if l.startswith('cardano-node: ')]
    t = f'\n== V2LSM: nút dừng, mã {m.p.returncode}: ' + ' '.join(t).strip() + f'\nnhân Linux {os.uname().release}'; print(t); print(t, file=ra)
