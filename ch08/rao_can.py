#!/usr/bin/env python3
"""Rào cản và xác suất chưa chốt.
  1. bước đi của một xâu ngắn và các rào cản;  2. Pr[không có rào cản trong k slot] bằng quy hoạch động, so với mô phỏng;
  3. chuỗi riêng, giá trị đúng (chot.py) và xác suất không có rào cản;  4. tốc độ giảm lấy từ chứng minh (nghiệm của K(z) = 1);
  5. chất lượng chuỗi khi đối thủ thay khối trung thực bằng khối giữ kín, so với cận 1 - p_A/g.
Chạy: python3 rao_can.py  -> ket-qua/rao_can.txt"""
import math, os, random
from multiprocessing import Pool
from chot import sai_so
G = os.path.dirname(os.path.abspath(__file__)); out = []
def ghi(*a): s = ' '.join(map(str, a)); print(s, flush=True); out.append(s)

def rao_can(w):
    """Các slot rào cản (đếm từ 1) của xâu hữu hạn w: S vượt mọi giá trị trước và về sau không xuống dưới mức này."""
    S = [0]
    for c in w: S.append(S[-1] + (-1 if c == 'A' else 1))
    return S, [t for t in range(1, len(w) + 1) if w[t-1] == 'h' and S[t] > max(S[:t]) and min(S[t:]) >= S[t]]

def khong_rao(KS, q, h):
    """Pr[xâu xy không có rào cản nào trong y], |y| = k, |x| -> vô hạn, với mọi k trong KS.
    D[d]: chưa có ứng viên, d = giá trị lớn nhất đã qua trừ giá trị hiện tại;
    U[r, d]: ứng viên thấp nhất nằm dưới giá trị hiện tại r đơn vị."""
    n = max(KS) + 60; H = 1 - q - h; p = 1 - q; b = q / p; kq = {}
    D = [(1 - b) * b ** d for d in range(n)]; U = [[0.] * n for _ in range(n)]
    for k in range(1, max(KS) + 1):
        D2 = [0.] * n; U2 = [[0.] * n for _ in range(n)]
        for d, x in enumerate(D[:-1]):
            D2[d+1] += q * x                                                      # A
            if d: D2[d-1] += p * x                                                # trung thực, chưa vượt mức lớn nhất
        D2[0] += H * D[0]; U2[0][0] += h * D[0]                                   # vượt mức lớn nhất: H chỉ nâng mức, h thành ứng viên
        for r in range(min(k, n - 1)):
            for d, x in enumerate(U[r][:-1]):
                if not x: continue
                if r: U2[r-1][d+1] += q * x
                else: D2[d+1] += q * x                                            # A khi r = 0: ứng viên bị loại
                U2[r+1][max(d - 1, 0)] += p * x
        D, U = D2, U2
        if k in KS: kq[k] = sum(D)
    return kq

def rieng(k, q):
    """Chuỗi riêng tách ngay trước slot cần chốt, có sẵn tầm với phân bố hình học: Pr[rho + a - (k - a) >= 0]."""
    b = q / (1 - q); r = 0.
    for a in range(k + 1): r += math.comb(k, a) * q ** a * (1 - q) ** (k - a) * b ** max(k - 2 * a, 0)
    return r

def thu(x):
    """Mô phỏng: số lần không có rào cản trong 40 slot cuối của xâu dài 440."""
    q, h, n, hat = x; r = random.Random(hat); dem = 0
    for _ in range(n):
        w = [('A' if u < q else 'h' if u < q + h else 'H') for u in (r.random() for _ in range(440))]
        S = 0; cao = 0; uv = []
        for t, c in enumerate(w):
            if c == 'A':
                S -= 1
                while uv and uv[-1][0] > S: uv.pop()
            else:
                S += 1
                if S > cao:
                    cao = S
                    if c == 'h': uv.append((S, t))
        dem += not (uv and uv[-1][1] >= 400)
    return dem

def toc_do(q, h):
    """Nghiệm z > 1 của K(z) = 1 trong chứng minh; G, F: hàm sinh của thời gian lên +1 và xuống -1."""
    p = 1 - q; can = lambda z: math.sqrt(1 - 4 * p * q * z * z)
    Gz = lambda z: (1 - can(z)) / (2 * q * z); F = lambda z: (1 - can(z)) / (2 * p * z)
    def K(z):
        if 2 * math.sqrt(p * q) * z >= 1: return 9
        u = z * Gz(z)
        return 9 if 2 * math.sqrt(p * q) * u >= 1 else Gz(z) * ((p - h) + h * F(u)) / p
    a, c = 1., 1 / (2 * math.sqrt(p * q))
    for _ in range(200):
        m = (a + c) / 2; a, c = (m, c) if K(m) < 1 else (a, m)
    return K(1.), a

def thay_khoi(x):
    """Đối thủ giữ kín khối của mình; mỗi khi có khối trung thực, phát một khối cùng độ cao và thắng khi hòa.
    a, b: xác suất đối thủ và phía trung thực trúng trong một slot, độc lập; chỉ duyệt slot hoạt động."""
    a, b, n, hat = x; r = random.Random(hat); giu = dt = dai = 0; f = a + b - a * b
    for _ in range(n):
        u = r.random() * f
        if u < a: giu += 1
        if u < a * b or u >= a:                                 # phía trung thực trúng: chuỗi dài thêm một khối
            dai += 1
            if giu: giu -= 1; dt += 1
    return dt / dai

if __name__ == '__main__':
    w = 'hAhhHAhhAAhhhAhh'; S, R = rao_can(w)
    ghi('1. w =', w); ghi('   S =', S); ghi('   rào cản ở slot', R); ghi('   ví dụ mười slot, hHAhAAh:', rao_can('hHAhAAh'))
    f = .05; ca = []
    for aA, D in ((.1, 1), (.2, 1), (.3, 0), (.3, 1)):
        pA = 1 - (1 - f) ** aA; g = (1 - f) ** D; ca.append((aA, D, 1 - (f - pA) / f * g, -math.log(1 - f) * (1 - aA) * (1 - f) / f * g))
    KS = (10, 20, 40, 60, 80, 120, 160)
    with Pool(24) as P:
        kr = P.starmap(khong_rao, [(KS, q, h) for *_, q, h in ca])
        dung = P.starmap(sai_so, [(k, q, h) for *_, q, h in ca for k in KS], 1)
        ghi('\n2. Pr[không có rào cản trong 40 slot]: quy hoạch động; mô phỏng 240000 xâu')
        for (aA, D, q, h), v in zip(ca, kr): m = sum(P.map(thu, [(q, h, 10000, i) for i in range(24)])) / 240000; ghi(f'   aA = {aA}, D = {D}: {v[40]:.5f}; {m:.5f}')
        ghi('\n3. f = 0,05; mỗi ô: chuỗi riêng / đúng / không có rào cản')
        ghi('   aA   D  q_A    ' + ''.join(f'k={k:<28}' for k in KS))
        for i, (aA, D, q, h) in enumerate(ca):
            ghi(f'   {aA}  {D}  {q:.4f} ' + ''.join(f'{rieng(k, q):.2E}/{dung[7*i+j]:.2E}/{kr[i][k]:.2E}'.ljust(30) for j, k in enumerate(KS)))
        ghi('   số slot hoạt động để giảm mười lần, tính từ k = 80 và k = 160: chuỗi riêng / đúng / không rào cản / chứng minh; giới hạn của chuỗi riêng, 1/lg(1/(2 sqrt(pq)))')
        for i, (aA, D, q, h) in enumerate(ca):
            t = lambda a, b: 80 / math.log10(a / b); K1, z = toc_do(q, h)
            ghi(f'   aA = {aA}, D = {D}: {t(rieng(80, q), rieng(160, q)):.1f} / {t(dung[7*i+4], dung[7*i+6]):.1f} / {t(kr[i][80], kr[i][160]):.1f} / {1/math.log10(z):.0f}  (K(1) = {K1:.4f}, z = {z:.6f}); {-1/math.log10(2*math.sqrt(q*(1-q))):.1f}')
        ghi('\n4. Chất lượng chuỗi, f = 0,05: tỷ lệ khối của đối thủ, cận p_A(1/p_H + D); mô phỏng thay khối 2000000 slot hoạt động (D = 0)')
        for aA in (.1, .2, .3, .4):
            pA = 1 - (1 - f) ** aA; pH = 1 - (1 - f) ** (1 - aA); c = [pA * (1 / pH + D) for D in (0, 1, 5)]
            m = sum(P.map(thay_khoi, [(pA, pH, 250000, i) for i in range(8)])) / 8
            ghi(f'   aA = {aA}: ' + '; '.join(f'D = {D}: {x:.4f}' for D, x in zip((0, 1, 5), c)) + f'; mô phỏng {m:.4f}')
        ghi('\n5. Số slot hoạt động ít nhất để rủi ro không quá 1/10^m, D = 1: chuỗi riêng / đúng')
        viec = []
        for aA, D, q, h in ca:
            if D == 1: viec.append((q, h, {.1: 100, .2: 180, .3: 400}[aA], aA))
        for (q, h, N, aA), v in zip(viec, P.starmap(khong_rao, [(range(1, N + 1), q, h) for q, h, N, _ in viec])):
            it = lambda F, e: next((k for k in range(1, N + 1) if F(k) <= e), f'> {N}')
            ghi(f'   aA = {aA}: ' + '; '.join(f'10^-{m}: {it(lambda k: rieng(k, q), 10 ** -m)} / {it(lambda k: v[k], 10 ** -m)}' for m in (2, 3, 4, 6)))
            k = it(lambda k: rieng(k, q), 1e-3); ghi(f'      nếu dừng ở k = {k} (chuỗi riêng, 10^-3), rủi ro đúng là {v[k]:.2E}')
        ghi('\n6. Tính sống, k = 2160: u = (3k - 1)/tau + D + 1 với tau bằng tốc độ g(p_H, D); và trường hợp trung bình 1/f + k/f')
        for aA, D in ((0, 0), (.1, 1), (.3, 5)):
            pH = 1 - (1 - f) ** (1 - aA); g = pH / (1 + pH * D); u = (3 * 2160 - 1) / g + D + 1; ghi(f'   aA = {aA}, D = {D}: g = {g:.5f}, u = {u:.0f} slot = {u/3600:.1f} giờ')
        ghi(f'   trung bình: {2161/f:.0f} slot = {2161/f/3600:.1f} giờ')
    open(G + '/ket-qua/rao_can.txt', 'w').write('\n'.join(out) + '\n')
