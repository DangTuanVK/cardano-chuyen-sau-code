#!/usr/bin/env python3
"""Kiểm thử đột biến: mỗi biến thể bỏ hoặc đổi đúng một phép kiểm của hợp đồng, biên dịch, và xem ca kiểm thử nào phát hiện.
Chạy: python3 bien_the.py  -> ket-qua/bien_the.txt, bien_the.json (mã biên dịch, dùng cho tan_cong.py)   (khoảng 30 giây; cần aiken 1.1.24)"""
import json, os, shutil, subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor
G = os.path.dirname(os.path.abspath(__file__)); D = G + '/ky-quy'
L, V = 'lib/luat.ak', 'validators/ky_quy.ak'
# tên, tệp, đoạn cũ, đoạn mới, mô tả
BT = [
    ('goc', L, '', '', 'bản gốc'),
    ('khong-nhan', L, 'o.datum == nhan && ', '', 'khoản trả không cần nhãn'),
    ('nhieu-vao', L, 'expect [_] = list.filter(cac_vao, fn(i) { i.output.address == noi })', '', 'không đếm đầu vào khi tiếp nối'),
    ('bo-dia-chi-tra', L, ' && o.address == dich', '', 'không kiểm địa chỉ khoản trả'),
    ('bo-gia-tri-tra', L, ' && o.value == vao.output.value', '', 'không kiểm giá trị khoản trả'),
    ('bo-gia-tri-noi', L, 'o.value == vao.output.value,', '', 'không kiểm giá trị đầu ra tiếp nối'),
    ('bo-datum', L, 'o.datum == InlineDatum(moi),', '', 'không kiểm datum mới'),
    ('uy-thac', L, 'fn(o) { o.address == noi }', 'fn(o) { o.address.payment_credential == noi.payment_credential }', 'chỉ so phần thanh toán của địa chỉ'),
    ('bo-kich-ban', L, 'o.reference_script == None,', '', 'cho đính kèm kịch bản'),
    ('giao-can-duoi', V, 'let t = luat.khong_muon_hon(validity_range)', 'let t = luat.khong_som_hon(validity_range)', 'Giao tính hạn từ cận dưới'),
    ('huy-can-tren', V, '(luat.khong_som_hon(validity_range) > don.han_giao)?', '(luat.khong_muon_hon(validity_range) > don.han_giao)?', 'Huy so cận trên'),
    ('khieu-nai-can-duoi', V, '(luat.khong_muon_hon(validity_range) <= han_kiem)?', '(luat.khong_som_hon(validity_range) <= han_kiem)?', 'KhieuNai so cận dưới'),
    ('nhan-khong-ky', V, 'Nhan -> ky(don.mua)? && ', 'Nhan -> ', 'Nhan không cần chữ ký'),
    ('huy-moi-luc', V, 'Huy -> {\n        expect ChoGiao = don.trang_thai', 'Huy -> {', 'Huy ở mọi trạng thái'),
    ('phan-xu-moi-luc', V, 'expect TranhChap = don.trang_thai', '', 'PhanXu ở mọi trạng thái'),
    ('mot-vao', L, 'o.datum == nhan && ', '', 'thay nhãn bằng đếm đầu vào'),
]
BO_SUNG = ('khieu_nai_khi_chua_chac_con_han', 'chiem_quyen_uy_thac')                       # hai ca viết sau lượt thứ nhất
MOT_VAO = ('let tra = fn(ai) { luat.co_khoan_tra(outputs, ai, vao) }', 'let tra =\n      fn(ai) {\n        expect [_] = list.filter(inputs, fn(i) { i.output.address == vao.output.address })\n        luat.co_khoan_tra(outputs, ai, vao)\n      }')
EP_KIEU = [('so: Option<Don>,', 'so: Option<Data>,'), ('expect Some(don) = so', 'expect Some(d) = so\n    expect don: Don = d')]   # không phải lỗ hổng: datum được kiểm sâu, xem datum_hong.py
def dich_ep_kieu():
    with tempfile.TemporaryDirectory() as t:
        d = t + '/k'; shutil.copytree(D, d); os.unlink(f'{d}/validators/ky_quy.test.ak'); nd = open(f'{d}/{V}').read()
        for a, b in EP_KIEU: assert nd.count(a) == 1; nd = nd.replace(a, b)
        open(f'{d}/{V}', 'w').write(nd); subprocess.run(['aiken', 'build', d], check=True, capture_output=True); return next(v for v in json.load(open(d + '/plutus.json'))['validators'] if v['title'].startswith('ky_quy'))['compiledCode']
def chay(bt):
    ten, tep, cu, moi, _ = bt
    with tempfile.TemporaryDirectory() as t:
        d = t + '/k'; shutil.copytree(D, d); nd = open(f'{d}/{tep}').read(); assert nd.count(cu) == 1 or not cu, ten
        open(f'{d}/{tep}', 'w').write(nd.replace(cu, moi) if cu else nd)
        if ten == 'mot-vao': nd = open(f'{d}/{V}').read(); assert MOT_VAO[0] in nd; open(f'{d}/{V}', 'w').write(nd.replace(*MOT_VAO))
        moi_truong = {**os.environ, 'RAYON_NUM_THREADS': '1'}
        b = subprocess.run(['aiken', 'build', d], capture_output=True, text=True, env=moi_truong); assert not b.returncode, (ten, b.stderr)
        v = next(v for v in json.load(open(d + '/plutus.json'))['validators'] if v['title'] == 'ky_quy.ky_quy.spend')
        k = json.loads(subprocess.run(['aiken', 'check', '--seed', '1', d], capture_output=True, text=True, env=moi_truong).stdout)
        return v, [x for m in k['modules'] for x in m['tests'] if x['status'] != 'pass']
if __name__ == '__main__':
    with ThreadPoolExecutor(8) as p: kq = list(p.map(chay, BT))
    ten_ca = lambda ds: ', '.join(x['title'] + (f' (sau {x["iterations"]} lần)' if 'iterations' in x else '') for x in ds) or 'không ca nào hỏng'
    dong = []
    for (ten, *_, mo_ta), (v, hong) in zip(BT, kq):
        cu, bs = [x for x in hong if x['title'] not in BO_SUNG], [x for x in hong if x['title'] in BO_SUNG]
        dong.append(f'{ten:<20}{len(v["compiledCode"]) // 2:>5} byte  {mo_ta}\n    lượt 1: {ten_ca(cu)}\n    ca bổ sung: {ten_ca(bs)}')
    print('\n'.join(dong)); open(G + '/ket-qua/bien_the.txt', 'w').write('Biến thể và các ca kiểm thử hỏng (aiken check --seed 1)\n\n' + '\n'.join(dong) + '\n')
    json.dump({**{b[0]: v['compiledCode'] for b, (v, _) in zip(BT, kq)}, 'ep-kieu': dich_ep_kieu()}, open(G + '/bien_the.json', 'w'), indent=1)
