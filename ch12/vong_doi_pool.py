#!/usr/bin/env python3
"""Vòng đời của pool và tài khoản: từng lỗi của quy tắc DELEG, POOL và phép rút thưởng; pool nghỉ hưu, hoàn cọc, quyền tạo khối còn lại.
Chạy: python3 vong_doi_pool.py <thư mục chưa tồn tại>  -> ket-qua/vong_doi_pool.txt   (khoảng 70 giây)"""
import json, os, sys
os.environ['NUT'] = '1'
from chung import *
out = []
def ghi(*a): s = ' '.join(map(str, a)); print(s, flush=True); out.append(s)
A, B, C, X, Y = map(Khoa, range(1, 6)); Q1, Q2, Q3, Q4 = map(Khoa, range(20, 24)); vrf = lambda n: H(b'vrf %d' % n)
with Mang12(sys.argv[1], epoch=100) as m:
    P1 = m.lanh(1); G1 = Khoa(tep=f'{m.d}/stake-delegators/delegator1/staking.skey'); ten = {Q1.h.hex(): 'Q1', Q2.h.hex(): 'Q2', Q3.h.hex(): 'Q3', P1.h.hex(): 'P1'}
    def thu(nhan, **k):
        try: m.gd(2, cho=False, **k); kq = 'CHẤP NHẬN'
        except Loi as e: kq = gon(e)
        ghi(f'  {nhan}: {kq}')
    dk = lambda q, v, phi=170 * ADA, tk=A.tk: dk_pool(q, v, 0, phi, 0, tk, [])
    m.gd(1, [(B.dc(), 10**12), (X.dc(), 10**12)], [dang_ky(A), dk(Q1, vrf(1)), dk(Q2, vrf(2), tk=C.tk), dk(Q3, vrf(3)), dk_uy_thac(B, Q1.h), dang_ky(X), uy_thac(X, P1.h)], [A, Q1, Q2, Q3, B, X], coc=1506 * ADA)
    m.gd(1, cc=[rut_pool(Q1, 2), rut_pool(Q2, 2), rut_pool(Q3, 2)], khoa=[Q1, Q2, Q3])
    t = m.dinh(); ghi(f'Epoch {t["epoch"]}, slot {t["slotInEpoch"]}: đã đăng ký Q1, Q2, Q3; cả ba xin nghỉ hưu ở epoch 2. Tài khoản nhận thưởng của Q1, Q3 là A (đã đăng ký), của Q2 là C (chưa đăng ký)')
    m.gd(1, cc=[dk(Q3, vrf(3))], khoa=[Q3]); L = m.so_cai()
    ghi('Q3 đăng ký lại; danh sách chờ nghỉ hưu:', {ten[k]: v for k, v in L['stateBefore']['esLState']['delegationState']['pstate']['retiring'].items()})
    ep = m.dinh()['epoch']; ghi(f'\nLỗi của quy tắc POOL và DELEG (epoch {ep})')
    thu('phí cố định 169 ADA, tối thiểu 170 ADA', cc=[dk(Q4, vrf(4), 169 * ADA)], khoa=[Q4], coc=500 * ADA)
    thu('khóa VRF đã thuộc pool Q1', cc=[dk(Q4, vrf(1))], khoa=[Q4], coc=500 * ADA)
    thu('tài khoản nhận thưởng của mạng chính', cc=[dk(Q4, vrf(4), tk=b'\xe1' + A.h)], khoa=[Q4], coc=500 * ADA)
    thu(f'nghỉ hưu ngay ở epoch {ep}', cc=[rut_pool(Q3, ep)], khoa=[Q3])
    thu(f'nghỉ hưu ở epoch {ep + 19}, eMax = 18', cc=[rut_pool(Q3, ep + 19)], khoa=[Q3])
    thu('nghỉ hưu một pool không tồn tại', cc=[rut_pool(Q4, ep + 2)], khoa=[Q4])
    thu('ủy thác vào pool không tồn tại', cc=[uy_thac(A, Q4.h)], khoa=[A])
    thu('ủy thác từ tài khoản chưa đăng ký', cc=[uy_thac(Y, P1.h)], khoa=[Y])
    thu('đăng ký tài khoản hai lần', cc=[dang_ky(A)], khoa=[A], coc=2 * ADA)
    thu('nộp cọc 1 ADA thay vì 2 ADA', cc=[dang_ky(Y, ADA)], khoa=[Y], coc=ADA)
    ghi('\nQua các ranh giới epoch: pool đã đăng ký; phân bố dùng để bốc thăm (nesPd); pool trong mark, set, go; pool mà B ủy thác; số dư A; ngân khố trừ phần deltaT')
    dT = 0
    for e in range(1, 6):
        m.den(e, 84); L = m.so_cai(); s = L['stateBefore']; assert L['lastEpoch'] == e; anh = s['esSnapshots']; tk = tai_khoan(L)
        co = lambda x: ','.join(sorted(ten[h] for h, p in x['snapShot']['stakePoolsSnapShot'].items() if p['numDelegators'])) or '-'
        ghi(f"  epoch {e}: {','.join(sorted(ten[h] for h in s['esLState']['delegationState']['pstate']['stakePools']))}; {','.join(sorted(ten[h] for h in L['stakeDistrib']['unPoolDistr']))}; {co(anh['pstakeMark'])} | {co(anh['pstakeSet'])} | {co(anh['pstakeGo'])}; {ten.get(tk[B.ten].get('spool'), '-')}; {tk[A.ten]['balance']}; {s['esChainAccountState']['treasury'] - dT}")
        dT += cua_nut(L)[0]
    tx = tk[X.ten]['balance']; tg = tk[G1.ten]['balance']; ghi(f'\nRút thưởng ở epoch {m.dinh()["epoch"]}: X có {tx} và chưa chọn DRep; G1 có {tg} và đã chọn DRep')
    thu('G1 rút thiếu 1 lovelace', khoa=[G1], rut={G1.tk: tg - 1})
    thu('X rút đủ', khoa=[X], rut={X.tk: tx})
    thu('X hủy đăng ký khi còn thưởng', cc=[huy(X)], khoa=[X], coc=-2 * ADA)
    thu('X chọn DRep và rút trong cùng giao dịch', cc=[[9, X.cred, KHONG_PHIEU]], khoa=[X], rut={X.tk: tx})
    thu('G1 rút đủ', khoa=[G1], rut={G1.tk: tg})
open(G + '/ket-qua/vong_doi_pool.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
