#!/usr/bin/env python3
"""Làm hỏng kho của một nút đã dừng rồi mở lại: nút phát hiện gì, cắt tới đâu, lấy lại khối từ đâu.
Chạy: python3 phuc_hoi.py <thư mục chưa tồn tại>  -> ket-qua/phuc_hoi.txt"""
import collections, glob, os, shutil, signal, sys, time
from nut import Nut, Loi
G = os.path.dirname(os.path.abspath(__file__))
from dinh_dang import chi_muc
ra = open(G + '/ket-qua/phuc_hoi.txt', 'w')
def in_(*a): print(*a); print(*a, file=ra, flush=True)
def slot(x): return x.get('slot', 'gốc') if isinstance(x, dict) else x
with Nut(sys.argv[1], cong=4002) as m:
    m.chay(); m.cho(lambda t: t.get('block', 0) >= 62); m.dung(); goc = m.db
    C = sorted(glob.glob(goc + '/immutable/*.chunk')); cuoi = [os.path.basename(x)[:-6] for x in C if os.path.getsize(x)][-1]; p, s = chi_muc(f'{goc}/immutable/{cuoi}'); n0 = sum(len(chi_muc(x[:-6])[1]) for x in C)
    s0 = chi_muc(C[0][:-6])[1]; in_(f'Kho gốc: {n0} khối bất biến trong {len(C)} chunk, khối bất biến cuối ở slot {s[-1][5]}; tắt đúng cách, có tệp clean: {os.path.exists(goc + "/clean")}')
    def ghi(tep, vt, f):
        b = bytearray(open(tep, 'rb').read()); f(b, vt); open(tep, 'wb').write(b)
    lat = lambda b, i: b.__setitem__(i, b[i] ^ 1)
    vt = s0[5][0] + s0[5][1] + 400                                    # một byte trong header của khối thứ 6
    def catcuoi(d): t = f'{d}/immutable/{cuoi}.chunk'; os.truncate(t, os.path.getsize(t) - 200)
    def mat(d): [os.unlink(f'{d}/immutable/{cuoi}.{x}') for x in ('primary', 'secondary')]
    def lat0(d): ghi(d + '/immutable/00000.chunk', vt, lat)
    def ban(d): os.unlink(d + '/clean')
    def tam(d): shutil.rmtree(d + '/volatile'); os.mkdir(d + '/volatile')
    KB = [('A. mở lại, không sửa gì', []), ('B. cắt 200 byte cuối của chunk cuối', [catcuoi]), ('C. xóa hai chỉ mục của chunk cuối', [mat]), (f'D. lật một bit trong khối thứ 6 (slot {s0[5][5]}), còn tệp clean', [lat0]),
          ('E. như D, xóa tệp clean', [lat0, ban]), ('F. như E, xóa cả kho tạm', [lat0, ban, tam]), ('G. chỉ xóa kho tạm', [tam])]
    KB.insert(4, ('D2. mở lại thêm một lần sau D', None))
    for n, (ten, viec) in enumerate(KB):
        if viec is not None: d = f'{m.d}/kb{n}'; shutil.copytree(goc, d); [f(d) for f in viec]
        m.db = d; loi = ''; in_('\n' + ten); in_('  có tệp clean lúc mở:', os.path.exists(d + '/clean'))
        try: m.chay(tao_khoi=False); time.sleep(1); t = m.dinh()
        except Loi as e: t, loi = {}, [l for l in str(e).splitlines() if l.startswith('cardano-node: ')][-1][14:]
        ma = m.dung(); ev = m.su_kien('ChainDB.')
        lay = lambda *x: [e for e in ev if e[1][8:].startswith(x)]
        mo = lay('OpenEvent.OpenedImmutableDB'); ket = collections.Counter(e[1].split('.')[-1] for e in lay('ImmDbEvent', 'VolatileDbEvent', 'LastShutdownUnclean') if not e[1].endswith(('DBClosed', 'StartedValidatingChunk', 'ValidatedChunk')) and 'CacheEvent' not in e[1])
        in_('  sự kiện:', ', '.join(f'{a} x{b}' if b > 1 else a for a, b in ket.items()) or 'không có'); in_('  số chunk được kiểm:', len(lay('ImmDbEvent.ChunkValidation.StartedValidatingChunk')))
        in_('  đỉnh bất biến khi mở: slot', slot(mo[0][2]['immtip']) if mo else '?', '; chép lại từ kho tạm:', len(lay('CopyToImmutableDBEvent')), 'khối')
        in_('  đỉnh chuỗi sau khi mở: khối', t.get('block'), 'slot', t.get('slot'), loi and '; LỖI ' + loi)
