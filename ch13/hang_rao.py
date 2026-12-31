#!/usr/bin/env python3
"""Hiến pháp có kịch bản hàng rào: nút chạy kịch bản khi nhận đề xuất đổi tham số và đề xuất chi ngân khố.
Chạy: python3 hang_rao.py <thư mục chưa tồn tại>  -> ket-qua/hang_rao.txt   (khoảng 20 giây; kịch bản ở hang-rao/, đã dịch sẵn)"""
from chung import *
from plutus import goi_kb, bam_kb
KB = 3, bytes.fromhex(json.load(open(G + '/hang-rao/plutus.json'))['validators'][0]['compiledCode']); RAO = bam_kb(KB)
dat_conway(constitution={'anchor': {'dataHash': '00' * 32, 'url': ''}, 'script': RAO.hex()}); ghi = Ghi('hang_rao'); R, S = Khoa('hoan coc'), Khoa('s'); DU = [2_000_000, 1_000_000_000]
with Mang13(sys.argv[1], epoch=200) as m:
    mh = m.cli('conway', 'query', 'protocol-parameters', js=True)['costModels']; ghi(f"Hiến pháp của mạng thử khai kịch bản {m.hoi('constitution')['script']}; kịch bản dài {len(KB[1])} byte, mã băm tính bằng Python {'khớp' if m.hoi('constitution')['script'] == RAO.hex() else 'LỆCH'}")
    m.gd(1, cc=[[7, k.cred, 2 * ADA] for k in (R, S)], khoa=[R, S], coc=4 * ADA)
    def thu(nhan, *hds, rdm=True):
        e, tc = m.tien(1), m.tien(2); A = m.utxo(e)[e]['value']['lovelace']; toi = bech32.giai(m.vi[1])[1]; dx = [de_xuat(h, R) for h in hds]
        than = {0: tap([vao(e)]), 1: [[toi, A - ADA - sum(d[0] for d in dx)]], 2: ADA, 13: tap([vao(tc)]), 20: tap(dx)}
        t = goi_kb(than, [hat(m.khoa(1)), hat(m.khoa(2))], mh, {(5, i): [0, DU] for i in range(len(dx))} if rdm else {}, [KB]); tep = ghi_tep(t, m.d + '/rao')
        try: m.gui(tep, ma_gd(t)); kq = 'CHẤP NHẬN'
        except Loi as x:
            g = gon(x); kq = 'kịch bản từ chối (pha 2)' if 'FailedUnexpectedly' in g else ' + '.join(dict.fromkeys(re.findall(r'(InvalidGuardrailsScriptHash|MissingRedeemers|ExtraRedeemers|ExtraneousScriptWitnessesUTXOW|MalformedProposal|PPViewHashesDontMatch|MissingScriptWitnessesUTXOW)', g))) or g[:200]
        ghi(f'  {nhan}: {kq}')
    thu('nOpt = 20, trong khoảng [5, 50]', doi_tham_so(None, RAO, nOpt=20))
    thu('nOpt = 60', doi_tham_so(None, RAO, nOpt=60)); thu('nOpt = 50, đúng biên', doi_tham_so(None, RAO, nOpt=50))
    thu('minPoolCost = 0, kịch bản không xét tham số này', doi_tham_so(None, RAO, minPoolCost=0))
    thu('nOpt = 20, không ghi mã băm hàng rào', doi_tham_so(None, None, nOpt=20)); thu('nOpt = 20, thiếu redeemer', doi_tham_so(None, RAO, nOpt=20), rdm=False)
    thu('chi 4000 ADA', rut_ngan_kho({R: 4000 * ADA}, RAO)); thu('chi 3000 + 3000 ADA trong một đề xuất', rut_ngan_kho({R: 3000 * ADA, S: 3000 * ADA}, RAO))
    thu('hai đề xuất, mỗi đề xuất 3000 ADA', rut_ngan_kho({R: 3000 * ADA}, RAO), rut_ngan_kho({S: 3000 * ADA}, RAO))
    m.gd(1, dx=[de_xuat(hien_phap(None, 'khong hang rao'), R), de_xuat(THONG_TIN, R)]); ghi('  hiến pháp mới bỏ kịch bản, và đề xuất thông tin, không kèm kịch bản: CHẤP NHẬN'); ghi(f"Số đề xuất đang mở: {len(m.quan_tri()['proposals'])}")
ghi.luu()
