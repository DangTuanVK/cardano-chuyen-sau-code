#!/usr/bin/env python3
"""Cắt đôi mạng ba pool một lần, nối lại khi nhánh ngắn hơn có đủ N khối; so (k, N) = (5, 3), (5, 7) và (40, 7).
Bộ chuyển tiếp được đặt trước khi nút chạy nên hai phần không có đường vòng.
Chạy: python3 doi_chung.py <thư mục chưa tồn tại> [số mạng mỗi trường hợp]  -> ket-qua/doi_chung.txt   (khoảng 1 phút, mọi mạng chạy cùng lúc)
      python3 doi_chung.py <thư mục> [số mạng] hai_k  -> ket-qua/hai_k.txt: genesis Shelley ghi k = 40, genesis Byron ghi k = 5, N = 7"""
import os, subprocess, sys, time
G = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [G, G + '/../thuvien']
CHO = 12

def mot(d, k, N):
    os.environ.update(NUT='3', HESO='0.2', K=str(k))
    from mang import Mang
    from cay import Cay
    from duong_truyen import DuongTruyen
    dt = DuongTruyen.truoc(d)
    with Mang(d) as m:
        c = Cay(m.d, 3); time.sleep(3)
        nhanh = lambda: (c.doc(), c.dinh_cuoi())[1]
        while len(set(nhanh())) > 1: time.sleep(.02)
        dt.cat(2); t0 = time.time()
        while True:
            a, _, b = nhanh(); x, y, g = c.tach(a, b)
            if min(x, y) >= N: break
            if time.time() - t0 > 30: print(f'k = {k:>2}, N = {N}: bỏ, sau 30 giây hai nhánh mới có {x} và {y} khối', flush=True); return
            time.sleep(.02)
        cu = c.dinh_cuoi(); dt.noi(); t1 = time.time(); bo = 0
        while time.time() - t1 < CHO:
            moi = nhanh(); bo = max(c.tach(cu[i], moi[i])[0] for i in range(3))
            if bo: break
            time.sleep(.02)
        s = f'k = {k:>2}, N = {N}: cắt {t1-t0:4.1f} giây, tách sau khối {g}, hai nhánh {x} và {y} khối; '
        if bo: s += f'nối lại {time.time()-t1:.2f} giây thì nhánh ngắn bị bỏ {bo} khối'
        else: x, y, _ = c.tach(moi[0], moi[2]); s += f'nối lại {CHO} giây: không nút nào bỏ khối, hai nhánh {x} và {y} khối'
        print(s, flush=True)

if __name__ == '__main__':
    if len(sys.argv) > 4:
        if len(sys.argv) > 5: os.environ['KBYRON'] = sys.argv[5]
        mot(sys.argv[1], int(sys.argv[3]), int(sys.argv[4])); sys.exit()
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 3; hai_k = sys.argv[3:] == ['hai_k']
    ps = [subprocess.Popen([sys.executable, __file__, f'{sys.argv[1]}-{k}{N}{i}', '1', str(k), str(N), *(['5'] if hai_k else [])], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True) for k, N in (((40, 7),) if hai_k else ((5, 3), (5, 7), (40, 7))) for i in range(n)]
    out = ['Ba pool cổ phần bằng nhau, f = 0,2, slot 0,1 giây; cắt nút 3 khỏi nút 1 và 2, nối lại khi nhánh ngắn hơn có N khối' + '; k ghi ở genesis Shelley, genesis Byron ghi 5' * hai_k] + [p.communicate()[0].strip().splitlines()[-1] for p in ps]
    print('\n'.join(out)); open(G + '/ket-qua/' + ('hai_k.txt' if hai_k else 'doi_chung.txt'), 'w').write('\n'.join(out) + '\n')
