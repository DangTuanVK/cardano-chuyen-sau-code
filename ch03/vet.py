"""Đọc ngăn xếp Haskell của cardano-node tại các hàm của sổ cái. Chạy bên trong gdb, xem lan_theo.py.
Khác ch02/ngan_xep.py: điểm dừng đặt ở lối vào của chính hàm Haskell, nơi rbp là con trỏ ngăn xếp;
mỗi hàm in một lần theo thứ tự gặp, dừng khi hết hàm hoặc khi nút kết thúc."""
import os, re, gdb
exec(open(os.path.dirname(os.path.abspath(__file__)) + '/../ch02/ngan_xep.py').read().split("gdb.execute('set pagination")[0])
gdb.execute('set pagination off'); gdb.execute('handle SIGUSR1 SIGUSR2 SIGVTALRM SIGPIPE nostop noprint pass')
con = {}
for h in open(os.environ['HAM']).read().split():
    a = re.search(r'0x[0-9a-f]+', gdb.execute(f'info address {h}', to_string=True))[0]; con[int(a, 16)] = (h, gdb.Breakpoint('*' + a))
gon = lambda t: re.sub(r'-[0-9A-Za-z]{20,22}(?=[-_])', '', giai(t))[:-5]
ra = open(os.environ['KQ'], 'w'); ra.write('sẵn sàng\n'); ra.flush()
while con:
    try:
        gdb.execute('continue', to_string=True); pc = int(gdb.parse_and_eval('(unsigned long)$rip'))
    except gdb.error: break
    if pc not in con: continue
    h, b = con.pop(pc); b.delete(); sp = int(gdb.parse_and_eval('(unsigned long)$rbp')); truoc = None; ra.write(f'== {gon(h)}\n')
    for i in range(200):
        try: a = int(gdb.parse_and_eval(f'*(unsigned long*){sp + 8 * i}'))
        except gdb.error: break
        t = ten(a) if 0x400000 < a < 0x8000000 else None
        if not t or not t.endswith('_info') or t == truoc: continue
        truoc = t; t = gon(t)
        if not re.match(r'base_|stg_|ghc-|io-classes', t): ra.write(f'{8 * i:>5} {t}\n')
    ra.flush()
