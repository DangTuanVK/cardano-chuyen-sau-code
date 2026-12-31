"""Ngăn xếp Rust của aiken tại các hàm trong HAM. Chạy bên trong gdb, xem lan_theo.py; mỗi hàm in ở lần gặp đầu tiên."""
import os, re, gdb
gdb.execute('set pagination off'); gdb.execute('set print address off'); gdb.execute('set breakpoint pending off'); gdb.execute('handle SIGPIPE SIGSEGV nostop noprint pass')
gdb.execute('starti', to_string=True)
def gon(t): return re.sub(r'<[^<>]*(?:<[^<>]*>[^<>]*)*>', '', re.sub(r'::h[0-9a-f]{16}|\.llvm\.\d+', '', t)).replace('::::', '::')
con = {}
for h in open(os.environ['HAM']).read().split():
    p = gdb.Breakpoint('*' + re.search(r'0x[0-9a-f]+', gdb.execute(f'info address {h}', to_string=True))[0]); con[p.number] = p
ra = open(os.environ['KQ'], 'a'); ra.write('### ' + os.environ['TEN'] + '\n')
while con:
    try: gdb.execute('continue', to_string=True)
    except gdb.error: break
    if not gdb.selected_inferior().pid: break
    pc = int(gdb.parse_and_eval('(unsigned long)$pc')); n = [k for k, p in con.items() if p.is_valid() and int(p.location[1:], 16) == pc]
    if not n: continue
    con.pop(n[0]).delete(); f = gdb.newest_frame(); ds = []
    while f is not None and len(ds) < 60:
        t = gon(f.name() or '?'); f = f.older()
        if re.match(r'(aiken|uplc)', t) and (not ds or ds[-1] != t): ds.append(t)
    ra.write('== ' + ds[0] + '\n' + ''.join(f'    {x}\n' for x in ds[1:9])); ra.flush()
