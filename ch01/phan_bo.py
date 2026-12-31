#!/usr/bin/env python3
"""Phân bố khoảng cách slot của 1000 khối mạng chính (khoang_cach_slot.json) so với phân bố hình học f = 0,05."""
import json, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
d = json.load(open('ket-qua/khoang_cach_slot.json')); d = d if isinstance(d, list) else next(v for v in d.values() if isinstance(v, list))
n = len(d); out = [f'{n} khoảng cách, tổng {sum(d)} slot, tỷ lệ slot có khối {n / sum(d):.5f}', 'khoảng   đo được   mô hình']
for a in range(1, 121, 10):
    out.append(f'{a:3}-{a+9:3} {sum(a <= x < a + 10 for x in d):8} {n * (.95 ** (a - 1) - .95 ** (a + 9)):9.1f}')
out.append(f'  >120 {sum(x > 120 for x in d):8} {n * .95 ** 120:9.1f}')
out.append(f'  >20  {sum(x > 20 for x in d):8} {n * .95 ** 20:9.1f}')
print('\n'.join(out)); open('ket-qua/phan_bo.txt', 'w').write('\n'.join(out) + '\n')
