#!/usr/bin/env python3
"""Mô hình của phép đo tre.py: ba pool bằng nhau, f = 0,5, mỗi khối tới nút khác sau đúng D slot trọn (D = 0: trước slot kế tiếp),
người tạo thấy khối của mình ngay. In tỷ lệ khối trên chuỗi / slot hoạt động và tỷ lệ khối bị loại, cạnh 1/(1 + f D) của mệnh đề tăng trưởng.
Chạy: python3 tre_mo_hinh.py  -> ket-qua/tre_mo_hinh.txt"""
import os, random
G = os.path.dirname(os.path.abspath(__file__)); out = ['D   khối/slot hoạt động   bị loại   1/(1 + f D)']
phi = 1 - .5 ** (1 / 3); R = 1_000_000
for D in range(4):
    r = random.Random(8); cao = [0] * 3; cho = []; hd = tao = 0          # cao[i]: độ cao chuỗi của nút i; cho: (slot tạo, độ cao)
    for j in range(R):
        while cho and cho[0][0] + D < j: h = cho.pop(0)[1]; cao = [max(c, h) for c in cao]
        t = [i for i in range(3) if r.random() < phi]; hd += bool(t); tao += len(t)
        for i in t: cao[i] += 1; cho.append((j, cao[i]))
    out.append(f'{D}   {max(cao)/hd:.3f}                 {100*(1-max(cao)/tao):4.1f}%     {1/(1+.5*D):.3f}')
print('\n'.join(out)); open(G + '/ket-qua/tre_mo_hinh.txt', 'w').write('\n'.join(out) + '\n')
