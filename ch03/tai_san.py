#!/usr/bin/env python3
"""Vòng đời một tài sản gốc trên mạng cục bộ: đúc, chuyển, đốt; các giao dịch cố ý sai và lỗi của nút.
Chạy: python3 tai_san.py <thư mục chưa tồn tại>  -> ket-qua/tai_san.txt, tham_so.json
Mã băm, slot khác nhau giữa các lần chạy; số lượng, tên lỗi thì không."""
import json, os, re, sys
G = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [G, G + '/../thuvien']
import cbor
from mang import Mang, Loi
from gia_tri import GiaTri
out = []
def ghi(*a): s = ' '.join(map(str, a)); print(s, flush=True); out.append(s)
XU, NHAN = b'XU'.hex(), b'NHAN'.hex()

def doc(x):
    """Phần tử CBOR của một giá trị -> GiaTri."""
    return GiaTri(x) if isinstance(x, int) else GiaTri(x[0], {p: dict(m) for p, m in x[1].items()})
def tu_json(v): return GiaTri(v.get('lovelace', 0), {bytes.fromhex(p): {bytes.fromhex(t): n for t, n in m.items()} for p, m in v.items() if p != 'lovelace'})
def can_bang(m, tep):
    """Tính hai vế của quy tắc bảo toàn từ byte của giao dịch và tập UTXO do nút trả về."""
    b = cbor.giai(bytes.fromhex(json.load(open(tep))['cborHex']))[0][0]
    vao = b[0].gt if isinstance(b[0], cbor.Tag) else b[0]; duc = b.get(9, {})
    tieu, tao = GiaTri(), GiaTri(b[2])                                        # phí nằm ở vế tạo ra
    for v in m.utxo(*[f'{h.hex()}#{i}' for h, i in vao]).values(): tieu += tu_json(v['value'])
    for r in b[1]: tao += doc(r[1])
    d = GiaTri(0, {p: {t: n for t, n in x.items() if n > 0} for p, x in duc.items()}); o = GiaTri(0, {p: {t: -n for t, n in x.items() if n < 0} for p, x in duc.items()})
    ghi('  đầu vào  ', tieu); ghi('  đúc      ', d, ' đốt', o); ghi('  đầu ra + phí', tao, ' phí', b[2])
    ghi('  tiêu thụ = tạo ra:', tieu + d == tao + o, '| nén:', tieu + d)
def loi(m, ten, tep):
    try: m.tx('submit', '--tx-file', tep); ghi(f'{ten}: ĐƯỢC NHẬN')
    except Loi as e:
        s = re.sub(r'\s+', ' ', str(e)).split(' CallStack')[0].split('(ConwayApplyTxError ')[-1]
        ghi(f'{ten}:\n   ', re.sub(r'([0-9a-f]{8})[0-9a-f]{20,}', r'\1…', s))

with Mang(sys.argv[1]) as m:
    d = m.d; an, binh = m.vi[1], m.vi[2]
    pp = m.cli('conway', 'query', 'protocol-parameters', js=True); json.dump(pp, open(G + '/tham_so.json', 'w'), indent=1, sort_keys=True)
    ghi('tham số: utxoCostPerByte', pp['utxoCostPerByte'], ', maxValueSize', pp['maxValueSize'], ', phiên bản', pp['protocolVersion'])
    slot = m.cli('query', 'tip', js=True)['slot']; han = slot + 700
    kh = m.cli('address', 'key-hash', '--payment-verification-key-file', d + '/utxo-keys/utxo1/utxo.vkey')
    json.dump({'type': 'all', 'scripts': [{'type': 'sig', 'keyHash': kh}, {'type': 'before', 'slot': han}]}, open(d + '/cs.json', 'w'))
    P = m.tx('policyid', '--script-file', d + '/cs.json'); ghi('chính sách P =', P, '| hạn đúc: slot', han)

    ghi('\n1. Đúc 1000 XU và 1 NHAN')
    t = d + '/duc'; vao = m.tien(1); duc = f'1000 {P}.{XU} + 1 {P}.{NHAN}'
    m.tx('build', '--tx-in', vao, '--tx-out', f'{an}+3000000+{duc}', '--mint', duc, '--mint-script-file', d + '/cs.json', '--invalid-hereafter', han, '--change-address', an, '--out-file', t)
    tep, i1 = m.ky(t, 1); can_bang(m, tep); m.gui(tep, i1); ghi('  vào khối, kích thước', len(json.load(open(tep))['cborHex']) // 2, 'byte')
    than = cbor.giai(bytes.fromhex(json.load(open(tep))['cborHex']))[0][0]; ghi('  khóa của thân giao dịch:', sorted(than), '| trường đúc:', cbor.ma(than[9]).hex())

    ghi('\n2. An chuyển 250 XU cho Bình, 750 XU và NHAN trở về An')
    t = d + '/chuyen'
    m.tx('build', '--tx-in', i1 + '#0', '--tx-in', m.tien(1), '--tx-out', f'{binh}+1500000+250 {P}.{XU}', '--tx-out', f'{an}+3000000+750 {P}.{XU} + 1 {P}.{NHAN}', '--change-address', an, '--out-file', t)
    tep, i2 = m.ky(t, 1); can_bang(m, tep); m.gui(tep, i2)

    ghi('\n3. An đốt 100 XU')
    t = d + '/dot'
    m.tx('build', '--tx-in', i2 + '#1', '--tx-in', m.tien(1), '--tx-out', f'{an}+3000000+650 {P}.{XU} + 1 {P}.{NHAN}', '--mint', f'-100 {P}.{XU}', '--mint-script-file', d + '/cs.json', '--invalid-hereafter', han, '--change-address', an, '--out-file', t)
    tep, i3 = m.ky(t, 1); can_bang(m, tep); m.gui(tep, i3)
    tong = GiaTri()
    for v in {**m.utxo(dia_chi=an), **m.utxo(dia_chi=binh)}.values(): tong += tu_json(v['value'])
    ghi('  tổng cung còn lại trong UTXO:', tong)

    ghi('\n4. Giao dịch cố ý sai (build-raw, phí 300000)')
    e = m.tien(1); A = m.utxo(e)[e]['value']['lovelace']; F = 300000
    def tho(ten, vao, ra, *them, ky=(1,)):
        t = f'{d}/{ten}'
        m.tx('build-raw', *[x for v in vao for x in ('--tx-in', v)], *[x for r in ra for x in ('--tx-out', r)], '--fee', F, *them, '--out-file', t); return m.ky(t, *ky)[0]
    loi(m, 'a. đầu ra thừa 1 lovelace', tho('a', [e], [f'{an}+{A - F + 1}']))
    loi(m, 'b. đầu ra có 1 XU không rõ nguồn', tho('b', [e], [f'{an}+{A - F}+1 {P}.{XU}']))
    loi(m, 'c. đầu ra 800000 lovelace', tho('c', [e], [f'{binh}+800000', f'{an}+{A - F - 800000}']))
    loi(m, 'd. tiêu lại đầu vào đã tiêu', tho('d', [i1 + '#0'], [f'{an}+2700000+1000 {P}.{XU} + 1 {P}.{NHAN}']))
    loi(m, 'd2. một đầu vào đã tiêu, một đầu vào còn', tho('d2', [i1 + '#0', e], [f'{an}+{A - F + 3000000}+1000 {P}.{XU} + 1 {P}.{NHAN}']))
    loi(m, 'e. đúc 5 XU chỉ có chữ ký của Bình', tho('e', [m.tien(2)], [f'{binh}+{m.utxo(m.tien(2))[m.tien(2)]["value"]["lovelace"] - F}+5 {P}.{XU}'], '--mint', f'5 {P}.{XU}', '--mint-script-file', d + '/cs.json', '--invalid-hereafter', han, ky=(2,)))
    loi(m, 'f. đúc 5 XU, khoảng hiệu lực vượt hạn', tho('f', [e], [f'{an}+{A - F}+5 {P}.{XU}'], '--mint', f'5 {P}.{XU}', '--mint-script-file', d + '/cs.json', '--invalid-hereafter', han + 1))
    loi(m, 'g. đúc 5 XU, không đặt cận trên', tho('g', [e], [f'{an}+{A - F}+5 {P}.{XU}'], '--mint', f'5 {P}.{XU}', '--mint-script-file', d + '/cs.json'))
open(G + '/ket-qua/tai_san.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
