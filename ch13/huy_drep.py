#!/usr/bin/env python3
"""DRep đăng ký và bỏ phiếu trong cùng giao dịch; hủy đăng ký xóa phiếu và ủy quyền; đăng ký lại không khôi phục.
Chạy: python3 huy_drep.py <thư mục chưa tồn tại>  -> ket-qua/huy_drep.txt   (khoảng 25 giây)"""
from chung import *
os.environ['K'] = '3'; ghi = Ghi('huy_drep'); A1, R = Khoa('a1'), Khoa('hoan coc')
with Mang13(sys.argv[1], epoch=200) as m:
    m.gd(1, cc=[[7, R.cred, 2 * ADA]], khoa=[R], coc=2 * ADA); t = m.gd(1, dx=[de_xuat(THONG_TIN, R)])
    def xem(nhan):
        L = m.so_cai()['stateBefore']['esLState']; tk = L['delegationState']['dstate']['accounts'].get(A1.ten, {}); d = L['delegationState']['vstate']['dreps'].get(D1.ten)
        ghi(f'{nhan}: DRep D1 {"có" if d else "không"} trong sổ cái; tài khoản a1 chọn ' + ('D1' if D1.h.hex() in str(tk.get('drep')) else 'chưa chọn DRep') + f'; phiếu DRep của đề xuất: {list(L["utxoState"]["ppups"]["proposals"][0]["dRepVotes"].values())}; tiền cọc của sổ cái {so(int(L["utxoState"]["deposited"]))}')
    m.gd(1, cc=[dk_drep(D1)], ph=phieu(('drep', D1, (t, 0), CO)), khoa=[D1], coc=500 * ADA); xem('đăng ký và bỏ phiếu trong một giao dịch')
    m.gd(1, ra=[(A1.dc(), 300 * NGHIN)], cc=[dk_uy_phieu(A1, D1)], khoa=[A1], coc=2 * ADA); xem('a1 chọn D1')
    m.gd(1, cc=[huy_drep(D1)], khoa=[D1], coc=-500 * ADA); xem('D1 hủy đăng ký')
    m.gd(1, cc=[dk_drep(D1)], khoa=[D1], coc=500 * ADA); xem('D1 đăng ký lại')
ghi.luu()
