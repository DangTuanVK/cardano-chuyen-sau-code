#!/usr/bin/env python3
"""Dựng ScriptContext V1, V2, V3 từ byte giao dịch và tập UTXO, so với ngữ cảnh do nút tạo ra.
Chạy: python3 ngu_canh.py <thư mục chưa tồn tại>  -> ket-qua/ngu_canh.txt   (khoảng 30 giây)
Cách lấy ngữ cảnh của nút: chạy kịch bản luôn hỏng rồi đọc các đối số trong thông báo lỗi."""
import datetime, sys
from fractions import Fraction as Q
from chung import *
I, B = lambda n: ('I', n), lambda b: ('B', b)
C = lambda t, *x: ('Constr', t, list(x)); L = lambda x: ('List', list(x)); M = lambda x: ('Map', list(x))
co = lambda x: C(1) if x is None else C(0, x)                                   # Maybe: Just là nhánh 0, Nothing là nhánh 1
chua = lambda b: uplc.giai_data(b)
def bang(x): return list(x.items()) if isinstance(x, dict) else list(getattr(x, 'gt', x) or [])

def uy_quyen(loai, b): return C(loai, B(b))                                     # 0: khóa, 1: kịch bản
def dia_chi(a):
    """Địa chỉ Shelley: 4 bit đầu cho loại phần thanh toán (bit 0) và phần ủy quyền (bit 1; >= 6 là không có)."""
    l = a[0] >> 4; return C(0, uy_quyen(l & 1, a[1:29]), co(C(0, uy_quyen(l >> 1 & 1, a[29:57])) if l < 4 else None))
def gia(v, ada=True):
    c, t = (v, {}) if isinstance(v, int) else v
    return M(([(B(b''), M([(B(b''), I(c))]))] if ada else []) + [(B(p), M((B(n), I(x)) for n, x in sorted(m.items()))) for p, m in sorted(t.items())])
def ra(o, nn):
    """TxOut: 3 trường ở V1; 4 trường ở V2 và V3, có datum gắn trực tiếp và mã băm kịch bản đính kèm."""
    if isinstance(o, list): o = {0: o[0], 1: o[1], **({2: [0, o[2]]} if len(o) > 2 else {})}
    d, chinh = o.get(2), [dia_chi(o[0]), gia(o[1])]
    if nn == 1:
        if d and d[0] == 1: raise ValueError('InlineDatumsNotSupported')
        return C(0, *chinh, co(B(d[1]) if d else None))
    dt = C(0) if d is None else C(1, B(d[1])) if d[0] == 0 else C(2, chua(d[1].gt))
    kbd = B(bam_kb(cbor.giai(o[3].gt)[0])) if 3 in o else None
    return C(0, *chinh, dt, co(kbd))
def tham_chieu(v, nn):
    """TxOutRef; V3 bỏ lớp bọc của TxId."""
    return C(0, B(v[0]) if nn == 3 else C(0, B(v[0])), I(v[1]))
def khoang(t, gio):
    """Khóa 8 là cận dưới, thuộc khoảng; khóa 3 là cận trên, không thuộc khoảng; vô hạn ghi là thuộc."""
    def can(slot, vo_han, thuoc):
        if slot is None: return C(0, C(vo_han), C(1))
        return C(0, C(1, I(gio(slot))), C(thuoc))
    return C(0, can(t.get(8), 0, 1), can(t.get(3), 2, 0))
def chung_chi(c, nn):
    if c[0] not in (0, 7): raise ValueError('chứng chỉ ngoài phạm vi ví dụ')
    u = uy_quyen(*c[1]); return C(0, u, co(I(c[2]) if c[0] == 7 else None)) if nn == 3 else C(0, C(0, u))
def muc_dich(k, t, nn):
    """ScriptPurpose của con trỏ redeemer k = (loại, chỉ số); chỉ số đếm trên tập đã sắp xếp."""
    l, i = k
    if l == 0: return C(1, tham_chieu(sorted(bang(t[0]))[i], nn))
    if l == 1: return C(0, B(sorted(t[9])[i]))
    raise ValueError('mục đích ngoài phạm vi ví dụ')
def tx_info(t, w, utxo, nn, gio, ma):
    """t: thân; w: nhân chứng; utxo: {(mã, chỉ số): đầu ra}; gio: slot -> mili giây POSIX; ma: mã giao dịch."""
    vao_ = lambda ds: L(C(0, tham_chieu(v, nn), ra(utxo[tuple(v)], nn)) for v in sorted(bang(ds)))
    rut = [(uy_quyen(a[0] >> 4 & 1, a[1:]), I(n)) for a, n in sorted(t.get(5, {}).items(), key=lambda x: (not x[0][0] >> 4 & 1, x[0]))]
    dat = sorted((H(uplc.ma_data(d)), d) for d in w.get('datum', [])); ky = L(B(x) for x in sorted(bang(t.get(14))))
    duc = gia([0, t.get(9, {})], ada=nn < 3); ma = B(ma) if nn == 3 else C(0, B(ma)); cc = L(chung_chi(c, nn) for c in bang(t.get(4)))
    dau = [vao_(t[0])] + ([vao_(t.get(18))] if nn > 1 else []) + [L(ra(o, nn) for o in t[1]), I(t[2]) if nn == 3 else gia(t[2]), duc, cc]
    if nn == 1: return C(0, *dau, L(C(0, C(0, u), n) for u, n in rut), khoang(t, gio), ky, L(C(0, B(h), d) for h, d in dat), ma)
    rd = M((muc_dich(k, t, nn), chua(cbor.ma(v[0]))) for k, v in sorted(w['redeemer'].items()))
    r = [*dau, M((u if nn == 3 else C(0, u), n) for u, n in rut), khoang(t, gio), ky, rd, M((B(h), d) for h, d in dat), ma]
    return C(0, *r, M([]), L([]), co(I(t[21]) if 21 in t else None), co(I(t[22]) if 22 in t else None)) if nn == 3 else C(0, *r)
def datum_cua(o, w):
    """Datum của đầu ra bị tiêu: gắn trực tiếp, hoặc tra trong nhân chứng theo mã băm; None nếu không có."""
    d = o.get(2) if isinstance(o, dict) else [0, o[2]] if len(o) > 2 else None
    if d is None: return None
    return chua(d[1].gt) if d[0] else next(x for x in w['datum'] if H(uplc.ma_data(x)) == d[1])
def doi_so_kb(k, t, w, utxo, nn, gio, ma):
    """Đối số của kịch bản có con trỏ redeemer k = (loại, chỉ số)."""
    ti, md = tx_info(t, w, utxo, nn, gio, ma), muc_dich(k, t, nn)
    r, tieu = chua(cbor.ma(w['redeemer'][k][0])), k[0] == 0
    d = datum_cua(utxo[tuple(sorted(bang(t[0]))[k[1]])], w) if tieu else None
    if nn < 3: return ([d] if tieu else []) + [r, C(0, ti, md)]
    info = C(md[1], *md[2], *([co(d)] if tieu else []))
    return [C(0, ti, r, info)]

TRUONG = {1: 'inputs outputs fee mint dcert wdrl validRange signatories data id'.split()}
TRUONG[2] = ['inputs', 'referenceInputs', *TRUONG[1][1:8], 'redeemers', 'data', 'id']
TRUONG[3] = ['inputs', 'referenceInputs', 'outputs', 'fee', 'mint', 'txCerts', *TRUONG[2][6:], 'votes', 'proposalProcedures', 'currentTreasuryAmount', 'treasuryDonation']
def hien(d, sau=0):
    """Dạng ngắn của một giá trị Data."""
    l = d[0]
    if l == 'I': return str(d[1])
    if l == 'B': return '#' + (d[1].hex() if len(d[1]) < 9 else d[1].hex()[:8] + '…')
    if l == 'List': return '[' + ', '.join(map(hien, d[1])) + ']'
    if l == 'Map': return '{' + ', '.join(f'{hien(a)}: {hien(b)}' for a, b in d[1]) + '}'
    return f'{d[1]}(' + ', '.join(map(hien, d[2])) + ')'

if __name__ == '__main__':
    ghi = Ghi('ngu_canh')
    with Mang(sys.argv[1], epoch=4000) as m:
        b = Ban(m); an = b.an; g = json.load(open(m.d + '/shelley-genesis.json')); s0 = datetime.datetime.fromisoformat(g['systemStart'].split('.')[0].rstrip('Z') + '+00:00')
        le = Q('0.' + (g['systemStart'].split('.') + ['0'])[1].rstrip('Z')); gio = lambda s: int((int(s0.timestamp()) + le + s * Q(str(g['slotLength']))) * 1000)   # cắt phần lẻ mili giây như sổ cái
        HONG = {n: kb('(lam d (lam r (lam c (error))))' if n < 3 else '(lam c (error))', nn=n) for n in (1, 2, 3)}; P = bam_kb(CBH); k2 = b'\x06' * 32
        import ed25519 as ed; KH = h224(ed.khoa_cong_khai(k2)); CK = h224(ed.khoa_cong_khai(b.k)); TK = b'\xe0' + KH
        HD = H(cbor.ma(1764)); D = [1, cbor.Tag(24, cbor.ma(1764))]
        cbi = [[an, 10 * ADA]] + [{0: dc_kb(HONG[n]), 1: 5 * ADA, 2: [0, HD]} for n in (1, 2, 3)] * 2 + [{0: an, 1: 2 * ADA, 2: D, 3: cbor.Tag(24, cbor.ma(list(CBH)))}, [an, 9 * ADA]]
        i = b.chuan_bi(cbi); utxo = {(bytes.fromhex(i), j): o for j, o in enumerate(cbi)}; X = lambda *n: tap([vao(f'{i}#{j}') for j in n])
        coc = b.pp['stakeAddressDeposit']; e = m.tien(1); A = m.utxo(e)[e]['value']['lovelace']
        t = goi({0: tap([vao(e)]), 1: [[an, A - ADA - coc]], 2: ADA, 4: tap([[12, [0, KH], [2], coc]])}, [b.k, k2]); m.gui(ghi_tep(t, m.d + '/dk'), ma_gd(t))
        s = m.cli('query', 'tip', js=True)['slot']
        def thu(ten, n, than, rdm, kbs, khoa):
            t = goi_kb(than, khoa, b.mh, rdm, kbs, dat=[1764], nn=sorted({k[0] for k in kbs} | ({3} if 9 in than else set())))
            e = b.gui(t); j = bytes.fromhex(ma_gd(t))
            try: cua_nut = doi_so(e)
            except IndexError: ghi('   ', ten, gon(e)); return
            toi = doi_so_kb((0, 0), than, {'redeemer': rdm, 'datum': [chua(cbor.ma(1764))]}, utxo, n, gio, j); ctx = cua_nut[-1]; ti = ctx[2][0]
            lech = [a for a, x, y in zip(TRUONG[n], ti[2], toi[-1][2][0][2]) if x != y]
            ghi(f'{ten}: {len(cua_nut)} đối số; TxInfo {len(ti[2])} trường; ngữ cảnh {len(uplc.ma_data(ctx))} byte CBOR;', 'trùng với ngữ cảnh tự dựng' if toi == cua_nut else f'LỆCH {lech}'); return ctx
        ghi('[1] Cùng một dạng giao dịch, kịch bản thuộc ba phiên bản'); r = {(0, 0): [42, DU]}; giu = {}
        for n in (1, 2, 3): giu[n] = thu(f'    V{n}', n, {0: X(n), 1: [[an, 4 * ADA]], 2: ADA, 3: s + 1500, 8: s - 1, 13: X(0)}, r, [HONG[n]], [b.k])
        for n in (1, 2, 3):
            ghi(f'\n    V{n}: ' + ('purpose = ' + hien(giu[n][2][1]) if n < 3 else 'redeemer = ' + hien(giu[n][2][1]) + ', scriptInfo = ' + hien(giu[n][2][2])))
            for a, x in zip(TRUONG[n], giu[n][2][0][2]): ghi(f'        {a:<22}{hien(x)}')
        ghi('\n[2] Giao dịch có thêm: đúc token, chứng chỉ, rút thưởng, chữ ký bắt buộc, đầu vào tham chiếu, đầu ra có datum gắn trực tiếp')
        for n in (2, 3):
            than = {0: X(n + 3), 1: [{0: an, 1: [2 * ADA, {P: {b'can': 7, b'a': 1}}], 2: D}, [an, 2 * ADA - coc - (1000 if n == 3 else 0)]], 2: ADA, 3: s + 1500, 4: tap([[7, [0, h224(ed.khoa_cong_khai(b'\x09' * 32))], coc]]), 5: {TK: 0}, 8: s, 9: {P: {b'can': 7, b'a': 1}}, 13: X(0), 14: tap([CK, KH]), 18: X(7), **({22: 1000} if n == 3 else {})}
            thu(f'    V{n}', n, than, {(0, 0): [42, DU], (1, 0): [3, DU]}, [HONG[n]], [b.k, k2, b'\x09' * 32])
    ghi.luu()
