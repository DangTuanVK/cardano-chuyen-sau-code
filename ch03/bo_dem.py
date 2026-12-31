#!/usr/bin/env python3
"""Bộ đếm Aiken trên mạng cục bộ: datum giữ trạng thái, redeemer, đầu vào và kịch bản tham chiếu, tranh chấp đầu ra.
Chạy: (cd bo-dem && aiken build) và python3 bo_dem.py <thư mục chưa tồn tại>  -> ket-qua/bo_dem.txt"""
import json, os, re, subprocess, sys
G = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [G, G + '/../thuvien']
import cbor
from mang import Mang, Loi
out = []
def ghi(*a): s = ' '.join(map(str, a)); print(s, flush=True); out.append(s)
TEN = b'DEM'.hex()
def dai(tep): return len(json.load(open(tep))['cborHex']) // 2
def gon(e): return re.sub(r'([0-9a-f]{8})[0-9a-f]{20,}', r'\1…', re.sub(r'\s+', ' ', str(e)).split(' CallStack')[0].split('(ConwayApplyTxError ')[-1].split(' Script hash')[0])

with Mang(sys.argv[1]) as m:
    d, an = m.d, m.vi[1]
    def dung(ten, *a, ky=(1,), gui=True, ve=1):
        t = f'{d}/{ten}'; m.tx('build', *a, '--change-address', m.vi[ve], '--out-file', t); tep, i = m.ky(t, *ky)
        if gui: m.gui(tep, i)
        return tep, i
    # chia ví thành ba đầu ra: hạt giống, tài sản thế chấp, tiền trả phí
    _, i0 = dung('chia', '--tx-in', m.tien(1), '--tx-out', f'{an}+10000000', '--tx-out', f'{an}+5000000')
    hat, the_chap = i0 + '#0', i0 + '#1'
    ts = cbor.ma(cbor.Tag(121, [bytes.fromhex(i0), 0])).hex()                 # OutputReference {transaction_id, output_index}
    subprocess.run(['aiken', 'blueprint', 'apply', '-m', 'bo_dem', '-v', 'bo_dem', '-o', d + '/bp.json', ts], cwd=G + '/bo-dem', check=True, capture_output=True)
    ma = bytes.fromhex(json.load(open(d + '/bp.json'))['validators'][0]['compiledCode'])
    json.dump({'type': 'PlutusScriptV3', 'description': '', 'cborHex': cbor.ma(ma).hex()}, open(d + '/kb.plutus', 'w'))
    P = m.tx('policyid', '--script-file', d + '/kb.plutus'); D = m.cli('address', 'build', '--payment-script-file', d + '/kb.plutus')
    ghi('kịch bản đã áp tham số:', len(ma), 'byte; băm =', P); ghi('địa chỉ:', D)
    TK = f'1 {P}.{TEN}'; V = f'{D}+2000000+{TK}'; TC = ['--tx-in-collateral', the_chap]
    def ra(n, dc=V): return ['--tx-out', dc, '--tx-out-inline-datum-value', n]

    ghi('\n1. Đúc token DEM và đặt trạng thái 0')
    try: dung('sai0', '--tx-in', hat, '--tx-in', m.tien(1), *TC, *ra(5), '--mint', TK, '--mint-script-file', d + '/kb.plutus', '--mint-redeemer-value', '0'); ghi('trạng thái đầu 5: ĐƯỢC NHẬN')
    except Loi as e: ghi('trạng thái đầu 5, lệnh build dừng:', gon(e))
    tep, i1 = dung('duc', '--tx-in', hat, '--tx-in', m.tien(1), *TC, *ra(0), '--mint', TK, '--mint-script-file', d + '/kb.plutus', '--mint-redeemer-value', '0')
    ghi('giao dịch đúc:', dai(tep), 'byte'); u = m.utxo(i1 + '#0')[i1 + '#0']; ghi('đầu ra:', u['value']['lovelace'], 'lovelace, token', list(u['value'][P].items()), ', datum', u['inlineDatum'])
    wit = cbor.giai(bytes.fromhex(json.load(open(tep))['cborHex']))[0]; ghi('redeemer (khóa 5 của nhân chứng):', wit[1][5])

    ghi('\n2. Tăng bộ đếm, kịch bản nằm trong giao dịch')
    def tang(ten, vao, n, them=None, gui=True, von=None):
        tieu = ['--tx-in', vao] + (them or ['--tx-in-script-file', d + '/kb.plutus', '--tx-in-inline-datum-present', '--tx-in-redeemer-value', '0'])
        return dung(ten, *tieu, '--tx-in', von or m.tien(1), *TC, *ra(n), gui=gui)
    tep, i2 = tang('t1', i1 + '#0', 1); ghi('0 -> 1:', dai(tep), 'byte, datum mới', m.utxo(i2 + '#0')[i2 + '#0']['inlineDatum'])
    try: tang('sai', i2 + '#0', 3)
    except Loi as e: ghi('1 -> 3, lệnh build dừng:', gon(e))

    ghi('\n3. Kịch bản tham chiếu (CIP-0033)')
    _, k = dung('kb', '--tx-in', m.tien(1), '--tx-out', f'{an}+20000000', '--tx-out-reference-script-file', d + '/kb.plutus')
    r = m.utxo(k + '#0')[k + '#0']; mt = m.tx('calculate-min-required-utxo', '--protocol-params-file', G + '/tham_so.json', '--tx-out', f'{an}+20000000', '--tx-out-reference-script-file', d + '/kb.plutus')
    ghi('đầu ra chứa kịch bản cần tối thiểu', mt.split()[-1], 'lovelace')
    tc = ['--spending-tx-in-reference', k + '#0', '--spending-plutus-script-v3', '--spending-reference-tx-in-inline-datum-present', '--spending-reference-tx-in-redeemer-value', '0']
    tep, i3 = tang('t2', i2 + '#0', 2, tc); ghi('1 -> 2:', dai(tep), 'byte')
    than = cbor.giai(bytes.fromhex(json.load(open(tep))['cborHex']))[0]; ghi('khóa của thân:', sorted(than[0]), '; khóa của nhân chứng:', sorted(than[1]))
    ghi('phần tử 13 (thế chấp), 16 (trả lại), 17 (tổng thế chấp):', len(getattr(than[0][13], 'gt', than[0][13])), 16 in than[0], than[0].get(17))

    ghi('\n4. Hai giao dịch cùng tiêu một đầu ra')
    v2 = m.tien(1)
    x, ix = tang('x', i3 + '#0', 3, tc, gui=False, von=v2)
    _, tm = dung('von', '--tx-in', m.tien(2), '--tx-out', f'{an}+30000000', ky=(2,), ve=2); y, iy = tang('y', i3 + '#0', 3, tc, gui=False, von=tm + '#0')
    m.gui(x, ix); ghi('giao dịch thứ nhất vào khối')
    try: m.tx('submit', '--tx-file', y); ghi('giao dịch thứ hai: ĐƯỢC NHẬN')
    except Loi as e: ghi('giao dịch thứ hai:', gon(e)[:700])

    ghi('\n5. Đọc trạng thái bằng đầu vào tham chiếu (CIP-0031)')
    ds = []
    for j in (1, 2): ds.append(dung(f'doc{j}', '--tx-in', m.tien(j), '--read-only-tx-in-reference', ix + '#0', '--tx-out', f'{m.vi[j]}+1000000', ky=(j,), ve=j))
    ghi('hai giao dịch cùng tham chiếu bộ đếm: đều vào khối; bộ đếm còn trong UTXO:', bool(m.utxo(ix + '#0')))
    vua = f'{d}/vua'
    v = m.tien(1); A = m.utxo(v)[v]['value']['lovelace']
    m.tx('build-raw', '--tx-in', v, '--read-only-tx-in-reference', v, '--tx-out', f'{an}+{A - 300000}', '--fee', 300000, '--out-file', vua); tep, iv = m.ky(vua, 1)
    try: m.gui(tep, iv); ghi('một đầu ra vừa tiêu vừa tham chiếu (giao thức 11): được nhận')
    except Loi as e: ghi('một đầu ra vừa tiêu vừa tham chiếu:', gon(e)[:300])

    ghi('\n6. Đầu ra giả ở cùng địa chỉ, không có token')
    _, g = dung('gia', '--tx-in', m.tien(1), *ra(100, f'{D}+2000000')); ghi('datum 100 không qua bước đúc: vào khối; datum', m.utxo(g + '#0')[g + '#0']['inlineDatum'])
    try: dung('gia2', '--tx-in', g + '#0', *tc, '--tx-in', m.tien(1), *TC, *ra(101, f'{D}+2000000')); ghi('100 -> 101: ĐƯỢC NHẬN')
    except Loi as e: ghi('100 -> 101, lệnh build dừng:', gon(e))
    ghi('đầu ra ở địa chỉ kịch bản:', [(v['inlineDatum'], P in v['value']) for v in m.utxo(dia_chi=D).values()])
open(G + '/ket-qua/bo_dem.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
