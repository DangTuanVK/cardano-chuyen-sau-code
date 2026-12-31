"""Đọc ngăn xếp Haskell của cardano-node tại một hàm C. Chạy bên trong gdb:
  HAM=crypto_vrf_ietfdraft03_verify KQ=vet.txt gdb -batch -x ngan_xep.py -p <PID>   (xem lan_theo.sh)
Cơ sở: mã do GHC sinh trên x86-64 giữ con trỏ ngăn xếp Haskell trong rbp; mỗi khung bắt đầu bằng địa chỉ
của một khối mã có ký hiệu kết thúc bằng _info. Khi mã Haskell gọi hàm C kiểu 'unsafe', rbp còn nguyên ở lối vào hàm C."""
import os, re, gdb
Z = {'zi': '.', 'zu': '_', 'zm': '-', 'zd': '$', 'zq': "'", 'ZC': ':', 'zz': 'z', 'ZZ': 'Z', 'ze': '=', 'zg': '>', 'zl': '<', 'zh': '#', 'zt': '*', 'zp': '+', 'zs': '/', 'za': '&', 'zb': '|', 'ZT': '()'}
def giai(s): return re.sub(r'z[iumdqzeglhtpsab]|Z[CZT]', lambda m: Z[m[0]], re.sub(r'Z\dT', '()', s))
def ten(a):
    m = re.match(r'(\S+?)(?: \+ (\d+))? in section', gdb.execute(f'info symbol {a}', to_string=True))
    return m and m[1]
gdb.execute('set pagination off'); gdb.execute('handle SIGUSR1 SIGUSR2 SIGVTALRM SIGPIPE nostop noprint pass')
ra = open(os.environ['KQ'], 'a')
for h in os.environ['HAM'].split(','):
    # đặt điểm dừng đúng ở lệnh đầu tiên, trước khi hàm C ghi đè rbp
    a = re.search(r'0x[0-9a-f]+', gdb.execute(f'info address {h}', to_string=True))[0]
    gdb.Breakpoint('*' + a, temporary=True); gdb.execute('continue')
    sp = int(gdb.parse_and_eval('(unsigned long)$rbp')); ra.write(f'== {giai(h)}\n'); truoc = None
    for i in range(400):
        try: a = int(gdb.parse_and_eval(f'*(unsigned long*){sp + 8 * i}'))
        except gdb.error: break
        if not 0x400000 < a < 0x8000000: continue
        t = ten(a)
        if not t or not t.endswith('_info') or t == truoc: continue
        truoc = t; t = re.sub(r'-[0-9A-Za-z]{20,22}(?=[-_])', '', giai(t))      # bỏ mã gói của cabal
        if 'finally1' in t: break                                          # hết phần của một lượt lặp
        if not re.match(r'base_|stg_|ghc-|io-classes', t): ra.write(f'{8 * i:>5} {t[:-5]}\n')
    ra.flush()
gdb.execute('detach')
