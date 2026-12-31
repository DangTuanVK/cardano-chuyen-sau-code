#!/usr/bin/env python3
"""Tập khóa phải ký, đo bằng lỗi MissingVKeyWitnessesUTXOW của nút; tiền cọc và tiền hoàn khi nhiều chứng chỉ của một tài khoản nằm trong một giao dịch.
Chạy: python3 khoa_coc.py <thư mục chưa tồn tại>  -> ket-qua/khoa_coc.txt"""
import os, re, sys
G = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [G, G + '/../thuvien']
import bech32, ed25519 as ed
from gd import hat, tap, vao, goi, ma_gd, ghi_tep, gon, h224, H
from mang import Mang, Loi
out = []
def ghi(*a): s = ' '.join(map(str, a)); print(s, flush=True); out.append(s)
bk = lambda k: h224(ed.khoa_cong_khai(k)); mam = lambda i: bytes([i]) * 32

def tien_coc(certs, C, D, da_co):
    """Cộng dồn tiền cọc và tiền hoàn theo thứ tự chứng chỉ; da_co: tài khoản đã đăng ký trước giao dịch -> tiền đã nộp."""
    nop = hoan = 0; moi = set()
    for c in certs:
        k = c[1][1] if len(c) > 1 else None
        if c[0] in (0, 7, 12): nop += C; moi.add(k)
        elif c[0] in (1, 8):
            if k in moi: moi.remove(k); hoan += C
            elif k in da_co: hoan += da_co[k]
        elif c[0] == 16: nop += D
    return nop, hoan

if __name__ == '__main__':
  with Mang(sys.argv[1]) as m:
    d = m.d; an, k1 = bech32.giai(m.vi[1])[1], hat(m.khoa(1)); dem = [0]; F = 400000
    pp = m.cli('conway', 'query', 'protocol-parameters', js=True); C, D = pp['stakeAddressDeposit'], pp['dRepDeposit']; ghi('tiền cọc: tài khoản', C, ', DRep', D)
    def nop(tx, cho=True):
        dem[0] += 1; t = ghi_tep(tx, f'{d}/t{dem[0]}')
        try: m.gui(t, ma_gd(tx)) if cho else m.tx('submit', '--tx-file', t); return None
        except Loi as x: return re.sub(r'File error: \S+ ', '', gon(x))          # bỏ đường dẫn tệp
    def nguon(): e = m.tien(1); return vao(e), m.utxo(e)[e]['value']['lovelace']

    ghi('\n1. Tập khóa phải ký')
    # mỗi khóa một vai trò; đầu ra chuẩn bị trước cho thế chấp, tham chiếu; tài khoản của khóa 'rút' đăng ký trước
    K = {n: mam(16 + i) for i, n in enumerate(('đầu vào', 'thế chấp', 'tham chiếu', 'khóa 14', 'đăng ký kiểu 7', 'đăng ký kiểu 0', 'đăng ký DRep', 'rút thưởng', 'nhận tiền'))}
    dc = {n: b'\x60' + bk(k) for n, k in K.items()}; v, A = nguon()
    t = goi({0: tap([v]), 1: [[an, A - 60000000 - F - C], [dc['đầu vào'], 20000000], [dc['thế chấp'], 20000000], [dc['tham chiếu'], 20000000]], 2: F, 4: tap([[12, [0, bk(K['rút thưởng'])], [2], C]])}, [k1, K['rút thưởng']])
    ghi('  chuẩn bị:', nop(t) or 'vào khối'); h = bytes.fromhex(ma_gd(t))
    than = {0: tap([[h, 1]]), 1: [[dc['nhận tiền'], 20000000 - F - 2 * C - D]], 2: F, 4: tap([[7, [0, bk(K['đăng ký kiểu 7'])], C], [0, [0, bk(K['đăng ký kiểu 0'])]], [16, [0, bk(K['đăng ký DRep'])], D, None]]),
            5: {b'\xe0' + bk(K['rút thưởng']): 0}, 13: tap([[h, 2]]), 14: tap([bk(K['khóa 14'])]), 18: tap([[h, 3]])}
    loi = nop(goi(than), False); thieu = set(re.findall(r'unKeyHash = "([0-9a-f]{8})', loi)); ghi('  không chữ ký nào:', re.findall(r'\b(\w+(?:UTXOW|UTxO|DELEG))\b', loi), 'thiếu', len(thieu), 'khóa')
    for n, k in K.items(): ghi(f'    {n:<16}{"phải ký" if bk(k).hex()[:8] in thieu else "không cần"}')
    can = [k for n, k in K.items() if bk(k).hex()[:8] in thieu]; ghi('  ký thiếu một khóa bất kỳ:', [len(re.findall('unKeyHash', nop(goi(than, [x for x in can if x is not k]), False))) for k in can], 'khóa bị báo thiếu ở mỗi lần')
    t = goi(than, can); ghi('  đủ', len(can), 'chữ ký,', len(t), 'byte:', nop(t) or 'vào khối')

    ghi('\n2. Tiền cọc theo thứ tự chứng chỉ')
    def quy(): return m.cli('conway', 'query', 'ledger-state', '--output-json', js=True)['stateBefore']['esLState']['utxoState']['deposited']
    X, Y = mam(40), mam(41); cx, cy = [0, bk(X)], [0, bk(Y)]; co = {}
    def thu(ten, certs, khoa, sua=0, **them):
        """Dựng giao dịch cân bằng theo tien_coc (lệch thêm 'sua') và gửi."""
        n, r = tien_coc(certs, C, D, co); v, A = nguon(); q = quy(); t = goi({0: tap([v]), 1: [[an, A - F - n + r + sua]], 2: F, 4: tap(certs), **{int(k[1:]): x for k, x in them.items()}}, [k1, *khoa]); l = nop(t)
        ghi(f'  {ten}: nộp {n}, hoàn {r}:', 'từ chối ' + (', '.join(re.findall(r'\b([A-Z]\w+(?:UTXOW|UTxO|DELEG)|DelegAccountAlreadyRegistered)\b', l)) or l[:300]) if l else f'nhận; quỹ tiền cọc đổi {quy() - q:+}')
        return not l
    thu('a. đăng ký X, hủy X', [[7, cx, C], [8, cx, C]], [X])
    if thu('b. đăng ký X, hủy X, đăng ký lại X', [[7, cx, C], [8, cx, C], [0, cx]], [X]): co[bk(X)] = C
    thu('c. X đã có: hủy X, đăng ký X', [[8, cx, C], [7, cx, C]], [X])
    thu('d. X đã có: đăng ký X', [[7, cx, C]], [X])
    thu('e. hủy Y chưa đăng ký', [[8, cy, C]], [Y])
    thu('f. như e, nhưng tự cộng tiền hoàn vào đầu ra', [[8, cy, C]], [Y], sua=C)
    thu('g. X đã có: hủy X, khai hoàn thừa 1', [[8, cx, C + 1]], [X])
    thu('h. X đã có: hủy X hai lần (kiểu 8 và kiểu 1)', [[8, cx, C], [1, cx]], [X])
    thu('i. hai chứng chỉ giống hệt nhau', [[7, cy, C], [7, cy, C]], [Y])
    if thu('j. đăng ký Y kèm ủy quyền "luôn bỏ phiếu trắng"', [[12, cy, [2], C]], [Y]): co[bk(Y)] = C
    if thu('k. rút 0 từ Y và hủy Y', [[8, cy, C]], [Y], _5={b'\xe0' + bk(Y): 0}): co.pop(bk(Y))
    thu('l. X đã có: hủy X, đăng ký X, hủy X (kiểu 1), đăng ký Y', [[8, cx, C], [7, cx, C], [1, cx], [7, cy, C]], [X, Y])
  open(G + '/ket-qua/khoa_coc.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
