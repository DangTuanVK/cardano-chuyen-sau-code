#!/usr/bin/env python3
"""Conway -> Dijkstra bằng hành động HardForkInitiation thật, trên mạng cho phép kỷ nguyên thử nghiệm (DIJKSTRA=2).
Chạy: python3 chuyen.py <thư mục chưa tồn tại>  -> ket-qua/chuyen.txt   (khoảng 45 giây, mỗi epoch 10 giây)"""
import importlib.util, os, sys
G14 = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, G14 + '/../ch13')
from chung import *                                                    # phần dùng chung của chương 13: ủy ban, DRep, đề xuất, phiếu
s = importlib.util.spec_from_file_location('chung14', G14 + '/chung.py'); c14 = importlib.util.module_from_spec(s); s.loader.exec_module(c14)
os.environ['THAMSO'] = json.dumps(THAMSO); os.environ['DIJKSTRA'] = '2'; ghi = c14.Ghi('chuyen'); R, BINH = Khoa('hoan coc'), c14.Khoa('binh')
def xem(m, nhan):
    t = m.dinh(); era = t['era'].lower(); p = m.cli('conway' if era == 'conway' else 'dijkstra', 'query', 'protocol-parameters', js=True); mp = m.cli('query', 'tx-mempool', 'info', js=True)
    ghi(f'{nhan}: epoch {t["epoch"]}, slot {t["slot"]}, {t["era"]}, giao thức {p["protocolVersion"]["major"]}.{p["protocolVersion"]["minor"]}, {len(p)} tham số, sức chứa mempool {mp["capacityInBytes"]} byte'); return p
with Mang13(sys.argv[1], epoch=100) as m:
    p0 = xem(m, 'Khởi động'); P1 = m.lanh()
    m.gd(1, cc=[cho_nong(l, n) for l, n in zip(LANH, NONG)] + [dk_drep(D1), dk_uy_phieu(R, D1)], khoa=LANH + [D1, R], coc=502 * ADA); M = m.gd(1, ra=[(R.dc(), 10**12)] + [(BINH.dc, 100 * ADA)] * 2)
    I = lambda k: vao(f'{M}#{k}'); con = c14.con({0: tap([I(3)]), 1: [[BINH.dc, 100 * ADA]]}, [BINH]); lo = goi({0: tap([I(2)]), 1: [[BINH.dc, 100 * ADA - 400000]], 2: 400000, 23: tap([con])}, [BINH.hat])
    def gui(nhan, loai):
        json.dump({'type': f'Tx {loai}Era', 'description': '', 'cborHex': lo.hex()}, open(m.d + '/lo.tx', 'w'))
        try: m.cli(loai.lower(), 'transaction', 'submit', '--tx-file', m.d + '/lo.tx'); ghi(f'  {nhan}: NHẬN')
        except Loi as e: ghi(f'  {nhan}: ' + (c14.ten_loi(e) or [''])[0] if 'DeserialiseFailure' in str(e) else f'  {nhan}: ' + re.sub(r'\s+', ' ', str(e)).split(' CallStack')[0].split('Shelley Tx')[-1].split('Error: ')[-1].strip(' "')[:200])
    gui('lô có một giao dịch con, gửi ở kỷ nguyên Conway', 'Conway'); gui('cùng byte, khai là giao dịch Dijkstra', 'Dijkstra')
    m.den(1); A = m.gd(1, dx=[de_xuat(hard_fork(None, 12, 0), R)]); m.gd(1, ph=phieu(('drep', D1, (A, 0), CO), ('pool', P1, (A, 0), CO), *[('uyban', x, (A, 0), CO) for x in NONG]), khoa=[D1, P1] + NONG)
    ghi(f'Gửi đề xuất nâng giao thức 11 -> 12 và phiếu của DRep, pool, ủy ban ở epoch {m.dinh()["epoch"]}')
    m.den(2, 3); xem(m, 'Trong epoch phê chuẩn'); m.den(3, 3); p1 = xem(m, 'Sau ranh giới')
    ghi('Tham số có thêm:', ', '.join(sorted(set(p1) - set(p0)))); ghi('Tham số mất đi:', ', '.join(sorted(set(p0) - set(p1))) or 'không có')
    ghi('Tham số đổi giá trị:', ', '.join(f'{k}' for k in sorted(set(p0) & set(p1)) if p0[k] != p1[k]) or 'không có'); ghi('Ngôn ngữ có mô hình chi phí:', ', '.join(sorted(p0['costModels'])), '->', ', '.join(sorted(p1['costModels'])))
    ghi('Đầu ra tạo ở kỷ nguyên Conway còn trong UTXO:', len(m.utxo(f'{M}#2', f'{M}#3')), 'trên 2'); gui('gửi lại đúng các byte của lô', 'Dijkstra'); time.sleep(4)
    ghi('Đầu ra của giao dịch con trong UTXO:', len(m.utxo(c14.ma_con(con) + '#0')), '; đầu ra cũ còn lại:', len(m.utxo(f'{M}#2', f'{M}#3'))); xem(m, 'Kết thúc')
    def tim(x, duong=''):
        if isinstance(x, dict):
            for k, v in x.items():
                if isinstance(v, list) and v and isinstance(v[0], dict) and 'seatWeight' in v[0]: yield duong + '/' + k, v
                else: yield from tim(v, duong + '/' + k)
    m.den(4, 3); L = json.loads(m.cli('dijkstra', 'query', 'ledger-state', '--output-json')); uy = list(tim(L))
    ghi(f'Epoch {m.dinh()["epoch"]}, ủy ban Leios trong trạng thái sổ cái:'); [ghi(f'  {d.split("/")[-2]}.{d.split("/")[-1]}: {len(v)} ghế, có khóa BLS: {sum(x["seatVKey"] not in (None, "Nothing") for x in v)}, trọng số {[float(x["seatWeight"]) if not isinstance(x["seatWeight"], dict) else x["seatWeight"] for x in v]}') for d, v in uy]
    p = m.d + '/eh'; m.cli('query', 'era-history', '--out-file', p); x = cbor.giai(bytes.fromhex(json.load(open(p))['cborHex']))[0]
    for t, e in list(zip(['Conway', 'Dijkstra'], x[-2:])): ghi(f'era-history, {t}: epoch dài {e[2][0]} slot, slot {e[2][1]} ms, {len(e[2])} trường' + (f', vòng Peras {e[2][4]} slot' if len(e[2]) > 4 else ''))
ghi.f.close()
