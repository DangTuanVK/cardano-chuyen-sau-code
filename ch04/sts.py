#!/usr/bin/env python3
"""Sổ cái thu nhỏ: khung hệ chuyển trạng thái (STS) và bốn quy tắc MEMPOOL, LEDGER, UTXOW, UTXO chạy trên byte CBOR thật.
Lược bỏ: kịch bản, token, chứng chỉ, quản trị. Chạy: python3 sts.py  -> ket-qua/sts.txt"""
import os, re, sys
from collections import namedtuple
G = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [G, G + '/../thuvien']
import cbor, ed25519 as ed
from gd import H, h224, tap, goi, ma_gd, kich_thuoc, bu_phi
from phi import phi_toi_thieu
MoiTruong = namedtuple('MoiTruong', 'slot a b toi_da ngan_kho kinh_te')        # kinh_te: utxoCostPerByte
TrangThai = namedtuple('TrangThai', 'utxo phi tai_khoan')                      # utxo: (mã, chỉ số) -> (địa chỉ, lovelace); tai_khoan: khóa -> (số dư, có DRep)

class STS:
    """Một luật: ham(ngu_canh, env, st, tx) trả trạng thái mới. Lỗi được gom, phép tính vẫn đi tiếp."""
    def __init__(s, ten, ham): s.ten, s.ham = ten, ham
    def chay(s, env, st, tx, chinh_sach):
        c = NguCanh(chinh_sach); return s.ham(c, env, st, tx), c.loi
class NguCanh:
    def __init__(s, cs): s.cs, s.loi, s.dem = cs, [], 0
    def kiem(s, dat, loi, tinh=False):
        """runTest; tinh=True là runTestOnSignal: bỏ qua khi áp dụng lại giao dịch đã kiểm."""
        if s.cs == 'khong' or s.cs == 'bo tinh' and tinh: return
        if not dat(): s.loi.insert(0, loi() if callable(loi) else loi)
    def trans(s, luat, env, st, tx):
        """SubTrans: chạy luật con, bọc lỗi của luật con và đưa từng lỗi vào đầu danh sách."""
        st2, l = luat.chay(env, st, tx, s.cs)
        for x in l: s.loi.insert(0, x)
        return st2

class Gd:
    def __init__(s, tx):
        s.tx = tx; s.than, w = cbor.giai(tx)[0][:2]; i, j = cbor.cat(tx)[0]; s.bam = H(tx[i:j]); bo = lambda x: getattr(x, 'gt', x)
        s.vao = [(h, i) for h, i in bo(s.than[0])]; s.ra = [tuple(x) for x in s.than[1]]; s.phi = s.than[2]; s.rut = s.than.get(5, {}); s.kt = kich_thuoc(tx); s.ky = [tuple(x) for x in bo(w.get(0, []))]
def nhan(t): return t.hex()[:6]

def mempool(c, env, st, g):
    c.kiem(lambda: any(v in st.utxo for v in g.vao), 'MEMPOOL: mọi đầu vào đã tiêu')
    return st if c.loi else c.trans(LEDGER, env, st, g)                         # whenFailureFreeDefault
def ledger(c, env, st, g):
    c.kiem(lambda: g.than.get(21, env.ngan_kho) == env.ngan_kho, 'LEDGER: ConwayTreasuryValueMismatch')
    c.kiem(lambda: all(st.tai_khoan.get(k, (0, 0))[1] for k in g.rut), 'LEDGER: ConwayWdrlNotDelegatedToDRep')
    c.kiem(lambda: all(k in st.tai_khoan for k in g.rut), 'LEDGER: ConwayWithdrawalsMissingAccounts')
    c.kiem(lambda: all(st.tai_khoan[k][0] == n for k, n in g.rut.items() if k in st.tai_khoan), 'LEDGER: ConwayIncompleteWithdrawals')
    tk = {k: (0 if k in g.rut else n, d) for k, (n, d) in st.tai_khoan.items()}
    return c.trans(UTXOW, env, st, g)._replace(tai_khoan=tk)                    # UTXOW nhận trạng thái tài khoản cũ
def utxow(c, env, st, g):
    can = {st.utxo[v][0][1:29] for v in g.vao if v in st.utxo} | {k[1:] for k in g.rut}
    c.kiem(lambda: all(ed.kiem(vk, g.bam, s) for vk, s in g.ky), 'UTXOW: InvalidWitnessesUTXOW', tinh=True)
    c.kiem(lambda: can <= {h224(vk) for vk, _ in g.ky}, lambda: f'UTXOW: MissingVKeyWitnessesUTXOW')
    return c.trans(UTXO, env, st, g)
def utxo(c, env, st, g):
    U = st.utxo; duoi, tren = g.than.get(8, 0), g.than.get(3, 2**64); phi = phi_toi_thieu(g.kt, env.a, env.b)
    tieu = sum(U[v][1] for v in g.vao if v in U) + sum(g.rut.values()); tao = sum(x[1] for x in g.ra) + g.phi
    c.kiem(lambda: duoi <= env.slot < tren, f'UTXO: OutsideValidityIntervalUTxO')
    c.kiem(lambda: g.vao, 'UTXO: InputSetEmptyUTxO', tinh=True)
    c.kiem(lambda: g.phi >= phi, f'UTXO: FeeTooSmallUTxO (có {g.phi}, cần {phi})')
    c.kiem(lambda: all(v in U for v in g.vao), 'UTXO: BadInputsUTxO')
    c.kiem(lambda: tieu == tao, f'UTXO: ValueNotConservedUTxO (tiêu {tieu}, tạo {tao})')
    c.kiem(lambda: all(n >= env.kinh_te * (160 + len(cbor.ma([d, n]))) for d, n in g.ra), 'UTXO: BabbageOutputTooSmallUTxO')
    c.kiem(lambda: g.kt <= env.toi_da, 'UTXO: MaxTxSizeUTxO')
    return st._replace(utxo={**{v: o for v, o in U.items() if v not in g.vao}, **{(g.bam, i): o for i, o in enumerate(g.ra)}}, phi=st.phi + g.phi)
MEMPOOL, LEDGER, UTXOW, UTXO = STS('MEMPOOL', mempool), STS('LEDGER', ledger), STS('UTXOW', utxow), STS('UTXO', utxo)

def ap_dung(env, st, g, luat=MEMPOOL, cs='tat ca'):
    """applySTSOptsEither: có lỗi thì trả danh sách lỗi và giữ nguyên trạng thái cũ."""
    st2, loi = luat.chay(env, st, g, cs); return (st, loi) if loi else (st2, [])
def tong(st): return sum(n for _, n in st.utxo.values()) + st.phi + sum(n for n, _ in st.tai_khoan.values())

# ví dụ xuyên suốt của chương, tham số phí của mạng chính
kA, kB = b'\x01' * 32, b'\x02' * 32; cA, cB = (h224(ed.khoa_cong_khai(k)) for k in (kA, kB)); AN, BINH, TK = b'\x61' + cA, b'\x61' + cB, b'\xe1' + cA
ENV = MoiTruong(100, 44, 155381, 16384, 5000, 4310); G0 = (H(b'goc'), 0)
S0 = TrangThai({G0: (AN, 10000000)}, 0, {TK: (2000000, True)})
def t1(f, **k): return goi({0: tap([list(G0)]), 1: [[BINH, 3000000], [AN, 7000000 - f]], 2: f, 3: 120}, [kA], **k)
if __name__ == '__main__':
    out = []
    def ghi(*a): s = ' '.join(map(str, a)); print(s); out.append(s)
    def ve(st): return ', '.join(f'{nhan(h)}#{i} -> ({"An" if d == AN else "Bình"}, {n})' for (h, i), (d, n) in st.utxo.items()) + f' | phí {st.phi} | tài khoản An {st.tai_khoan[TK][0]} | tổng {tong(st)}'
    f, buoc = bu_phi(t1, ENV.a, ENV.b); ghi('phí tìm được:', f, '; các bước (phí, kích thước, mức cần):', buoc); T1 = Gd(t1(f)); ghi('T1:', T1.kt, 'byte, mã', nhan(T1.bam))
    ghi('s0:', ve(S0)); s1, l = ap_dung(ENV, S0, T1); ghi('s1:', ve(s1), l)
    ghi('T1 lần hai:', ap_dung(ENV, s1, T1)[1])
    t2 = lambda f: goi({0: tap([[T1.bam, 1]]), 1: [[AN, 7000000 - T1.phi + 2000000 - f]], 2: f, 5: {TK: 2000000}}, [kA]); f2, _ = bu_phi(t2, ENV.a, ENV.b); T2 = Gd(t2(f2))
    s2, l = ap_dung(ENV, s1, T2); ghi('s2 (T2 rút 2000000 lovelace tiền thưởng):', ve(s2), l)
    ghi('T2 trên s0:', ap_dung(ENV, S0, T2)[1]); ghi('T2 trên s0, gọi thẳng LEDGER:', ap_dung(ENV, S0, T2, LEDGER)[1])
    # bài toán có lời giải: T2 thêm một đầu vào của Bình, giữ chữ ký cũ, trên trạng thái chưa có T1
    G1 = (H(b'them'), 0); S0b = S0._replace(utxo={**S0.utxo, G1: (BINH, 1000000)})
    th = cbor.ma({0: tap([[T1.bam, 1], list(G1)]), 1: [[AN, 9000000 - T1.phi - f2]], 2: f2, 5: {TK: 2000000}})
    ghi('T2 thêm đầu vào, chữ ký cũ:', ap_dung(ENV, S0b, Gd(b'\x84' + th + cbor.ma({0: tap([[ed.khoa_cong_khai(kA), ed.ky(kA, T2.bam)]])}) + b'\xf5\xf6'))[1])
    sai = Gd(goi({0: tap([list(G0)]), 1: [[BINH, 1], [AN, 10000000]], 2: 0, 3: 100}, [kB])); ghi('nhiều lỗi:', ''.join('\n    ' + x for x in ap_dung(ENV, S0, sai)[1]))
    ghi('kiểm lại không có lỗi tĩnh, T1 trên s0:', ap_dung(ENV, S0, T1, cs='bo tinh')[1], '; slot 120:', ap_dung(ENV._replace(slot=120), S0, T1, cs='bo tinh')[1])
    # đối chiếu thứ tự lỗi với nút (ket-qua/loi.txt, trường hợp n1, n2)
    nut = open(G + '/ket-qua/loi.txt', encoding='utf-8').read(); la = b'\xe1' + h224(b'la')
    n2 = Gd(goi({0: tap([list(G0)]), 1: [[BINH, 3000000], [AN, 7000000 - 200000]], 2: 200000, 21: 1, 5: {la: 0}}, [kB]))
    for t, g in (('n1', sai), ('n2', n2)):
        d = re.search(rf'^{t} .*\n(.*)', nut, re.M)[1]; ten = [x.split(': ')[1].split()[0] for x in ap_dung(ENV, S0, g)[1]]
        vt = [d.index(x) for x in ten]; ghi(f'{t}: thứ tự lỗi trùng với nút:', vt == sorted(vt) and d.count('Conway') >= 1, ten)
    open(G + '/ket-qua/sts.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
