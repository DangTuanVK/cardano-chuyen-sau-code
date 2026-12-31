#!/usr/bin/env python3
"""Lần theo trình biên dịch Aiken: ngăn xếp Rust khi dịch hợp đồng ký quỹ và khi rút gọn phản ví dụ của một biến thể hở.
Chạy: python3 lan_theo.py  -> ket-qua/ngan_xep.txt   (khoảng 30 giây; cần gdb có Python, nm)"""
import os, re, shutil, subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor
from bien_the import BT, D, G
A = subprocess.run(['which', 'aiken'], capture_output=True, text=True).stdout.strip()
DICH = ['blueprint::Blueprint::new', 'Validator<()>::create_validator_blueprint', 'CodeGenerator::generate', '::into_script_context_handler', 'CodeGenerator::build', 'CodeGenerator::expect_type_assign',
        'builder::wrap_validator_condition', 'CodeGenerator::hoist_functions_to_validator', 'CodeGenerator::uplc_code_gen', 'builder::cast_validator_args', 'optimize::aiken_optimize_and_intern']
THU = ['Project<T>::run_runnables', 'test_framework::Test::from_function_definition', 'PropertyTest::run', 'PropertyTest::run_n_times', 'Prng::from_seed', 'Prng::sample', 'PropertyTest::eval', 'Counterexample::simplify', 'Prng::from_choices', 'PropertyTestResult<pallas_primitives::plutus_data::PlutusData>::reify']
goc = [l.split()[-1] for l in subprocess.run(['nm', A], capture_output=True, text=True).stdout.splitlines()]
def tim(ten): return [g for g, k in zip(goc, KY) if k.endswith(ten) or k.endswith(ten + ' ')]
KY = [l[2] if len(l) > 2 else '' for l in [x.split(None, 2) for x in subprocess.run(['nm', '-C', A], capture_output=True, text=True).stdout.splitlines()]]
KQ = G + '/ket-qua/ngan_xep.txt'
def chay(ten, ham, lenh, thu_muc, bt=None):
    d = f'{thu_muc}/{ten[:4].strip()}'; shutil.copytree(D, d)
    if bt: p = f'{d}/{bt[1]}'; s = open(p).read(); open(p, 'w').write(s.replace(bt[2], bt[3]))
    ds = [x for h in ham for x in tim(h)]; thieu = [h for h in ham if not tim(h)]; open(d + '/ham', 'w').write('\n'.join(ds))
    subprocess.run(['gdb', '-batch', '-x', G + '/vet_rust.py', '--args', A, *lenh, d], stdout=open(d + '/gdb.log', 'w'), stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
                   env={**os.environ, 'HAM': d + '/ham', 'KQ': d + '/kq', 'TEN': ten, 'RAYON_NUM_THREADS': '1'}, timeout=100)
    return f'{open(d + "/kq").read()}(không có ký hiệu: {", ".join(thieu) or "không"})\n'
if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as t, ThreadPoolExecutor(2) as p:
        a = p.submit(chay, 'dịch: aiken build', DICH, ['build'], t)
        b = p.submit(chay, 'thử: aiken check --seed 1 -m sua_thi_tu_choi, biến thể khong-nhan', THU, ['check', '--seed', '1', '-m', 'sua_thi_tu_choi'], t, BT[1])
        open(KQ, 'w').write(a.result() + b.result())
    print(open(KQ).read())
