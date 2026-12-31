#!/usr/bin/env python3
"""Bộ nhớ chờ trên mạng cục bộ: chuỗi giao dịch phụ thuộc, tranh chấp đầu ra, slot dùng để kiểm, dung lượng.
Chạy: python3 bo_nho_cho.py <thư mục chưa tồn tại>  -> ket-qua/bo_nho_cho.txt
Mã băm, slot, thời gian khác nhau giữa các lần chạy."""
import calendar, glob, json, os, sys, time
G = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [G, G + '/../thuvien']
import bech32, cbor
from gd import hat, tap, vao, goi, ma_gd, ghi_tep, gon
from mang import Mang, Loi
out = []
def ghi(*a): s = ' '.join(map(str, a)); print(s, flush=True); out.append(s)
F, dem = 20000, [0]
with Mang(sys.argv[1]) as m:
    d = m.d; an, binh = bech32.giai(m.vi[1])[1], bech32.giai(m.vi[2])[1]; k1, k2 = hat(m.khoa(1)), hat(m.khoa(2))
    def tep(tx): dem[0] += 1; return ghi_tep(tx, f'{d}/t{dem[0]}')
    def gui(ten, tx):
        t0 = time.time()
        try: m.tx('submit', '--tx-file', tep(tx)); kq = 'nhận'
        except Loi as x: kq = 'từ chối: ' + gon(x)
        if ten: ghi(f'  {ten}: {kq}')
        return kq == 'nhận', time.time() - t0
    def info(): return m.cli('conway', 'query', 'tx-mempool', 'info', js=True)
    def gd(v, so_du, khoa=k1, ve=an, tra=None, **them):
        """Tiêu một đầu ra của ví, trả lại phần còn lại ở chỉ số 0."""
        r = [[ve, so_du - F - (tra or 0)]] + ([[binh, tra]] if tra else []); phu = them.pop('phu', None)
        t = {0: tap([v]), 1: r, 2: F, **{int(k[1:]): x for k, x in them.items()}}
        return goi(t, [khoa], phu=phu), so_du - F - (tra or 0)
    def con(tx): return [bytes.fromhex(ma_gd(tx)), 0]
    def cho(tx):
        for _ in range(240):
            if m.utxo(ma_gd(tx) + '#0'): return
            time.sleep(.25)
        raise Loi('không vào khối')
    def khoi_moi():
        x = m.cli('query', 'tip', js=True)['block']
        while m.cli('query', 'tip', js=True)['block'] == x: time.sleep(.05)

    ghi('1. Chuỗi A -> B -> C và tranh chấp'); e = m.tien(1); A = m.utxo(e)[e]['value']['lovelace']
    a, sa = gd(vao(e), A, tra=5000000); b, sb = gd(con(a), sa, tra=5000000); c, sc = gd(con(b), sb, tra=5000000); a2, _ = gd(vao(e), A, tra=6000000)
    khoi_moi(); gui('B gửi trước A', b); gui('A', a); gui('B', b); gui('C', c); gui('A2 cùng tiêu đầu vào của A', a2); gui('A gửi lại', a)
    i = info(); ghi('  bộ nhớ chờ:', {k: i[k] for k in ('capacityInBytes', 'sizeInBytes', 'numberOfTxs')}, '| kích thước A, B, C:', len(a), len(b), len(c))
    ten = {ma_gd(x): n for n, x in (('A', a), ('B', b), ('C', c), ('A2', a2))}; cho(c)

    ghi('\n2. Slot dùng khi kiểm khoảng hiệu lực'); u = m.tien(2); U = m.utxo(u)[u]['value']['lovelace']
    st = json.load(open(d + '/shelley-genesis.json'))['systemStart']; goc = calendar.timegm(time.strptime(st[:19], '%Y-%m-%dT%H:%M:%S')) + float('0.' + st[20:-1] if '.' in st else 0)
    dong_ho = lambda: int((time.time() - goc) * 10)
    while True:
        dinh = m.cli('query', 'tip', js=True)['slot']; w = dong_ho()
        if w - dinh < 15: time.sleep(.1); continue
        x1, _ = gd(vao(u), U, k2, binh, _8=w - 2); x2, _ = gd(vao(u), U, k2, binh, _3=dinh + 3); n = len(out)
        gui(f'X hiệu lực từ slot {w - 2}', x1); r = gui(f'Y hiệu lực tới trước slot {dinh + 3}', x2)[0]; s2 = m.cli('query', 'tip', js=True)['slot']
        if r and s2 == dinh: break
        del out[n:]
    ghi(f'  lúc gửi: đỉnh chuỗi ở slot {dinh}, đồng hồ ở slot {w}; bộ nhớ chờ có', info()['numberOfTxs'], 'giao dịch'); khoi_moi(); time.sleep(.5)
    ten[ma_gd(x1)], ten[ma_gd(x2)] = 'X', 'Y'
    ghi('  sau khối kế tiếp: bộ nhớ chờ có', info()['numberOfTxs'], 'giao dịch; Y tạo đầu ra:', bool(m.utxo(ma_gd(x2) + '#0')))

    ghi('\n3. Đầy bộ nhớ chờ: chuỗi 14 giao dịch khoảng 15 KB'); v, s = vao(m.tien(1)), None; e = m.tien(1); s = m.utxo(e)[e]['value']['lovelace']; ds = []
    from gd import H
    for j in range(14):
        phu = cbor.ma({1: [j] + ['x' * 60] * 242}); t, s = gd(v, s, _7=H(phu), phu=phu); v = con(t); ds.append(t); ten[ma_gd(t)] = f'G{j + 1}'
    ghi('  mỗi giao dịch', len(ds[0]), 'đến', max(map(len, ds)), 'byte'); khoi_moi(); t0 = time.time()
    for j, t in enumerate(ds):
        ok, dt = gui(None, t); i = info(); ghi(f'  G{j + 1:<3} {"nhận" if ok else "TỪ CHỐI"} sau {dt:5.2f} s, lúc {time.time() - t0:5.2f} s; đang chứa {i["numberOfTxs"]:>2} giao dịch, {i["sizeInBytes"]:>6} byte')
    cho(ds[-1]); time.sleep(.5)
ghi('\nNhật ký của nút')
L = []
for f in glob.glob(d + '/logs/node1/*'):
    for l in open(f, errors='replace'):
        if l.startswith('{'):
            try: L.append(json.loads(l))
            except ValueError: pass
L.sort(key=lambda x: x['at']); json.dump([x for x in L if x['ns'].startswith('Mempool') or 'AddedToCurrentChain' in x['ns'] or 'Forge.Loop.ForgedBlock' in x['ns']], open(d + '/nk.json', 'w'), indent=1)
def tim(x):
    """Tên các giao dịch xuất hiện trong một sự kiện."""
    s = json.dumps(x['data']); return sorted({n for h, n in ten.items() if h[:16] in s or h[:8] in s}, key=lambda n: (n[0], len(n), n))
for x in L:
    if x['ns'].startswith('Mempool') and 'SyncNotNeeded' not in x['ns'] or 'AddedToCurrentChain' in x['ns'] and x['at'] > min((y['at'] for y in L if 'AddedTx' in y['ns']), default=''):
        ghi(' ', x['at'][11:23], x['ns'], ' '.join(tim(x)), json.dumps(x['data'].get('mempoolSize', x['data'].get('newtip', '')))[:90])
open(G + '/ket-qua/bo_nho_cho.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
