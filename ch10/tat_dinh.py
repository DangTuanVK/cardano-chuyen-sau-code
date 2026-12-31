#!/usr/bin/env python3
"""Ảnh chụp là hàm của chuỗi: so ảnh do nút ghi với ảnh do db-analyser dựng lại từ genesis; sau đó đo thời gian mở kho của nút theo số khối phải áp dụng lại.
Chạy: python3 tat_dinh.py <thư mục chưa tồn tại>  -> ket-qua/tat_dinh.txt"""
import collections, concurrent.futures as F, copy, glob, hashlib, os, re, shutil, subprocess, sys, time
from nut import Nut
from dinh_dang import chi_muc
G = os.path.dirname(os.path.abspath(__file__)); ra = open(G + '/ket-qua/tat_dinh.txt', 'w')
def in_(*a): print(*a); print(*a, file=ra, flush=True)
bam = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]
def chay(*a):
    t = time.time(); r = subprocess.run([str(x) for x in a], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True); return time.time() - t, r.stdout, r.returncode
with Nut(sys.argv[1], cong=4081, quy=1000, kho={'Backend': 'V2InMemory', 'Snapshots': {'Interval': 100, 'Offset': 0, 'RateLimit': 0, 'MinDelay': 0, 'MaxDelay': 0, 'NumOfDiskSnapshots': 5}}) as m:
    m.chay(); m.cho(lambda t: t.get('slot', 0) >= 320); m.dung(); L = m.db + '/ledger/'; C = m.d + '/configuration.yaml'
    in_('1. ảnh của nút và ảnh db-analyser dựng lại từ genesis (sha256 rút gọn)')
    for s in sorted(map(int, os.listdir(L))):
        d = f'{m.d}/db{s}'; shutil.copytree(m.db, d); shutil.rmtree(d + '/ledger'); t, o, ma = chay('db-analyser', '--db', d, '--config', C, '--in-mem', '--store-ledger', s)
        for x in os.listdir(d + '/ledger') if os.path.isdir(d + '/ledger') else []:
            for tep in ('state', 'tables'): a, b = bam(f'{L}{s}/{tep}'), bam(f'{d}/ledger/{x}/{tep}'); in_(f'   slot {s}, thư mục {x}, {tep:6}: nút {a}, dựng lại {b}, trùng: {a == b}')
        if ma: in_('   lỗi', o[-300:])
    K = m.d + '/pools-keys/pool1/'; in_('\n2. chuỗi do db-synthesizer tạo, không qua mạng; mở bằng nút hai lần')
    def mot(x):
        i, n = x; d = f'{m.d}/tong{n}'; w = copy.copy(m); w.d = f'{m.d}/w{i}'; os.mkdir(w.d); w.p = None; w.cong += 1 + i; w.db = d; w.lan = 0; kq = []
        for f in os.listdir(m.d):
            if os.path.isfile(f'{m.d}/{f}') or f in ('node-data', 'pools-keys'): os.symlink(f'{m.d}/{f}', f'{w.d}/{f}')
        t, o, ma = chay('db-synthesizer', '--config', C, '--db', d, '--shelley-kes-key', K + 'kes.skey', '--shelley-vrf-key', K + 'vrf.skey', '--shelley-operational-certificate', K + 'opcert.cert', '-s', n, '-f')
        shutil.copy(m.db + '/protocolMagicId', d); shutil.rmtree(d + '/ledger', ignore_errors=True)     # chỉ giữ chuỗi khối
        kq.append(f'   {n} slot: mã thoát {ma}, tạo trong {t:.1f} giây; ' + ' '.join(re.findall(r'forged and adopted \d+ blocks', o)))
        cac = [x[5] for c in sorted(glob.glob(d + '/immutable/*.chunk')) for x in chi_muc(c[:-6])[1]]; S = cac[len(cac) * 95 // 100]
        for nhan in ('từ genesis', 'từ ảnh chụp'):
            sau = len(cac)
            if nhan == 'từ ảnh chụp': t, o, ma = chay('db-analyser', '--db', d, '--config', C, '--in-mem', '--store-ledger', S); sau = sum(x > S for x in cac)
            open(d + '/clean', 'w').close(); w.chay(tao_khoi=False, cho=False); h = time.time() + 40
            while time.time() < h and not w.su_kien('ChainDB.OpenEvent.OpenedDB'): time.sleep(.1)
            g = {e[1].split('.')[-1]: e[0] for e in w.su_kien('ChainDB.OpenEvent')}; al = collections.Counter(e[1].split('.')[-1] for e in w.su_kien('ChainDB.LedgerEvent.Replay'))
            if 'OpenedDB' not in g: kq.append('      chưa mở xong sau 40 giây'); w.dung(); continue
            time.sleep(1.5); w.dung(); L = d + '/ledger'
            kq.append(f'      mở {nhan}, {sau} khối bất biến phải áp dụng lại: kho bất biến {g["OpenedImmutableDB"] - g["StartedOpeningImmutableDB"]:.3f} s, LedgerDB {g["OpenedLgrDB"] - g["StartedOpeningLgrDB"]:.3f} s, toàn bộ {g["OpenedDB"] - g["StartedOpeningDB"]:.3f} s; {dict(al)}; ảnh trên đĩa: {sorted(os.listdir(L)) if os.path.isdir(L) else []}')
        return kq
    with F.ThreadPoolExecutor(3) as x:
        for kq in x.map(mot, enumerate((2000, 8000, 24000))): [in_(l) for l in kq]
