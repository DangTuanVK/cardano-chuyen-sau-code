#!/usr/bin/env python3
"""Dừng nút bằng SIGKILL ở thời điểm ngẫu nhiên nhiều lần rồi mở lại: có mất khối không, kiểm bao nhiêu chunk, mở mất bao lâu.
Chạy: python3 giet.py <tiền tố thư mục chưa tồn tại>  -> ket-qua/giet.txt (8 nút độc lập song song, khoảng một phút)"""
import concurrent.futures as F, os, random, signal, sys, time
from nut import Nut
G = os.path.dirname(os.path.abspath(__file__)); NUT, LAN = 8, 4
so = lambda x: x['slot'] if isinstance(x, dict) else x
def mot(i):
    r = random.Random(i); kq = []
    with Nut(f'{sys.argv[1]}{i}', cong=4060 + i) as m:
        cu = None
        for lan in range(LAN + 1):
            m.chay(cho=False)
            if cu:
                while not m.su_kien('ChainDB.OpenEvent.OpenedDB'): time.sleep(.05)
                ev = m.su_kien('ChainDB.'); lay = lambda x: [e for e in ev if e[1][8:].startswith(x)]
                a, b = lay('OpenEvent.StartedOpeningDB')[0], lay('OpenEvent.OpenedDB')[0]
                kq.append((i, *cu, len(lay('ImmDbEvent.ChunkValidation.StartedValidatingChunk')), b[2]['immtip']['slot'], b[2]['tip']['slot'], 1000 * (b[0] - a[0]), len(lay('LastShutdownUnclean'))))
            if lan == LAN: break
            while len(m.su_kien('Forge.Loop.AdoptedBlock')) < 8: time.sleep(.05)
            time.sleep(2 * r.random()); m.dung(signal.SIGKILL)
            tam = [e[2]['block']['slot'] for e in m.su_kien('ChainDB.AddBlockEvent.AddedBlockToVolatileDB') if not e[2].get('risingEdge')]   # đã ghi xong vào kho tạm
            nhan = [e[2]['slot'] for e in m.su_kien('Forge.Loop.AdoptedBlock')]; chep = [so(e[2]['slot']) for e in m.su_kien('ChainDB.CopyToImmutableDBEvent.CopiedBlockToImmutableDB')]
            cu = tam[-1], nhan[-1], chep[-1]
    return kq
if __name__ == '__main__':
    with F.ThreadPoolExecutor(NUT) as x: kq = sorted(sum(x.map(mot, range(NUT)), []))
    ra = open(G + '/ket-qua/giet.txt', 'w')
    def in_(*a): print(*a); print(*a, file=ra, flush=True)
    N = len(kq); in_(f'{N} lần SIGKILL trên {NUT} nút, k = 5; các cột là slot, trừ số chunk và thời gian')
    in_('nút | ghi xong vào kho tạm  đã nhận vào chuỗi  đã chép || đỉnh bất biến khi mở  đỉnh chuỗi khi mở  chunk kiểm  mở kho (ms)')
    for i, v, d, b, c, b2, d2, ms, u in kq: in_(f'{i:3} | {v:8} {d:8} {b:8} || {b2:8} {d2:8} {c:4} {ms:8.0f}')
    in_('đỉnh khi mở không thấp hơn khối cuối đã ghi vào kho tạm:', sum(x[6] >= x[1] for x in kq), '; cao hơn khối cuối đã nhận vào chuỗi:', sum(x[6] > x[2] for x in kq), '; đỉnh bất biến khi mở không thấp hơn khối cuối đã chép:', sum(x[5] >= x[3] for x in kq), '; báo tắt không đúng cách:', sum(x[8] for x in kq), f'; trên {N}')
    in_('mở kho: nhỏ nhất %.0f ms, lớn nhất %.0f ms' % (min(x[7] for x in kq), max(x[7] for x in kq)))
