#!/usr/bin/env python3
"""Các phép thử thêm trên nút thật: hàm thiếu tham số chi phí, bình phương liên tiếp, giá trị dùng chung, byte thừa và mã flat không ngắn nhất.
Chạy: python3 nut_them.py <thư mục chưa tồn tại>  -> ket-qua/nut_them.txt"""
import json, os, re, sys
G = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [G, G + '/../thuvien']
import cbor, cek, uplc
from bo_sung import binh_phuong, tang, I, H2
from mang import Mang, Loi
out = []
def ghi(*a): s = ' '.join(map(str, a)); print(s, flush=True); out.append(s)
def gon(e):
    s = re.sub(r'\s+', ' ', str(e)).split(' CallStack')[0]; i = max(s.find('Script evaluation error:'), 0)
    s = re.split(r' Script base64|\\n?Base64|; note that|Negative numbers|Caused by', s[i:])[0]; return re.sub(r'([0-9a-f]{8})[0-9a-f]{20,}', r'\1…', re.sub(r'Script debugging logs:.*?(?=Script|$)', '', s))[:420]
BO = lambda h: f'(lam ctx [(lam r (con unit ())) {h}])'
NHO = ('lam', 'ctx', ('app', ('lam', 'r', ('con', 'unit', None)), tang(64)))
def flat(vb): return uplc.ma((1, 1, 0), uplc.doc_hang(vb) if isinstance(vb, str) else vb)
def dai():
    """λctx. (λr. r) () với chỉ số của r ghi bằng hai nhóm 7 bit."""
    g = uplc.Ghi(); [g.tu_nhien(x) for x in (1, 1, 0)]
    g.bit(2, 4); g.bit(3, 4); g.bit(2, 4); g.bit(0, 4); g.bit(0b10000001, 8); g.bit(0, 8); g.hang(('con', 'unit', None)); g.dem()
    s = ''.join(map(str, g.b)); return bytes(int(s[i:i + 8], 2) for i in range(0, len(s), 8))
NGAN = '(lam ctx [(lam r r) (con unit ())])'; V2 = '(lam d (lam r (lam ctx (con unit ()))))'; C = lambda b: cbor.ma(b)
KB = [('readBit (lô 5), mạng không có tham số chi phí', 3, C(flat(BO(f'[(builtin readBit) (con bytestring #ff) {I(0)}]'))), None),
      ('expModInteger (lô 6), mạng không có tham số chi phí', 3, C(flat(BO(f'[(builtin expModInteger) {I(2)} {I(10)} {I(17)}]'))), None),
      ('readBit chưa đủ đối số', 3, C(flat(BO('[(builtin readBit) (con bytestring #ff)]'))), None),
      *[(f'bình phương {k} lần', 3, C(flat(BO(binh_phuong(k)))), BO(binh_phuong(k))) for k in (17, 18, 19)],
      ('bình phương 18 lần, cộng thêm 0', 3, C(flat(BO(binh_phuong(18, H2('addInteger', 'x', I(0)))))), BO(binh_phuong(18, H2('addInteger', 'x', I(0))))),
      ('64 tầng constr dùng chung', 3, C(flat(NHO)), NHO),
      ('chỉ số ghi ngắn nhất', 3, C(flat(NGAN)), NGAN), ('chỉ số ghi hai nhóm', 3, C(dai()), NGAN),
      ('PlutusV3, thừa một byte sau chuỗi CBOR', 3, C(flat(NGAN)) + b'\0', None), ('PlutusV2, không thừa', 2, C(flat(V2)), None), ('PlutusV2, thừa một byte sau chuỗi CBOR', 2, C(flat(V2)) + b'\0', None)]
if __name__ == '__main__':
  with Mang(sys.argv[1]) as m:
    d, an = m.d, m.vi[1]; pp = m.cli('query', 'protocol-parameters', js=True); han = (pp['maxTxExecutionUnits']['steps'], pp['maxTxExecutionUnits']['memory'])
    ghi('giao thức', pp['protocolVersion']['major'], '| số tham số chi phí V3:', len(pp['costModels']['PlutusV3']), '| hạn mức', han)
    dc, them, n = [], [], 0
    for i, (ten, nn, b, _) in enumerate(KB):
        f = f'{d}/kb{i}.plutus'; json.dump({'type': f'PlutusScriptV{nn}', 'description': '', 'cborHex': cbor.ma(b).hex()}, open(f, 'w'))
        try: a = m.cli('address', 'build', '--payment-script-file', f); h = m.cli('conway', 'transaction', 'policyid', '--script-file', f)
        except Loi as e: dc.append((f, None, 'cardano-cli từ chối khi đọc: ' + gon(e), '')); continue
        n += 1; dc.append((f, n, '', h)); them += ['--tx-out', f'{a}+5000000'] + (['--tx-out-inline-datum-value', '0'] if nn == 2 else [])
    t = d + '/chia'; m.tx('build', '--tx-in', m.tien(1), '--tx-out', f'{an}+5000000', *them, '--change-address', an, '--out-file', t); tep, i0 = m.ky(t, 1); m.gui(tep, i0); cho = []
    for i, (ten, nn, b, vb) in enumerate(KB):
        f, vt, kq, h = dc[i]; ghi(f'\n{ten} ({len(b)} byte, băm {h[:12]})')
        if vb is not None:
            may = cek.May(han=han)
            try: may.chay(('app', uplc.doc_hang(vb) if isinstance(vb, str) else vb, ('con', 'data', ('I', 0)))); ghi(f'  cek.py: cpu {may.cpu}, mem {may.mem}, {sum(may.dem.values())} bước')
            except cek.LoiChay as e: ghi(f'  cek.py: {type(e).__name__}: {e}')
        if vt is None: ghi('  ' + kq); continue
        t = f'{d}/tieu{i}'
        try:
            m.tx('build', '--tx-in', f'{i0}#{vt}', '--tx-in-script-file', f, *(['--tx-in-inline-datum-present'] if nn == 2 else []), '--tx-in-redeemer-value', '0', '--tx-in-collateral', f'{i0}#0', '--change-address', an, '--out-file', t)
            tep, ma = m.ky(t, 1); w = cbor.giai(bytes.fromhex(json.load(open(tep))['cborHex']))[0][1]; r = w[5]; r = list(r.values())[0] if isinstance(r, dict) else r[0]; k = w[6 if nn == 2 else 7]; k = getattr(k, 'gt', k)
            m.tx('submit', '--tx-file', tep); cho.append(ma); ghi(f'  nút: cpu {r[-1][1]}, mem {r[-1][0]}; nút nhận; byte kịch bản trong giao dịch giữ nguyên: {k[0] == b}')
        except Loi as e: ghi('  nút: ' + gon(e))
    import time
    for _ in range(100):
        if all(m.utxo(x + '#0') for x in cho): break
        time.sleep(.5)
    ghi('\ngiao dịch đã vào khối:', sum(bool(m.utxo(x + '#0')) for x in cho), 'trên', len(cho))
  open(G + '/ket-qua/nut_them.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
