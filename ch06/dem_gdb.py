"""Ghi mọi lần cardano-node chạy một kịch bản Plutus, kèm lối gọi đọc từ ngăn xếp. Chạy bên trong gdb, xem dem_chay.py."""
import os, re, time, gdb
exec(open(os.path.dirname(os.path.abspath(__file__)) + '/../ch02/ngan_xep.py').read().split("gdb.execute('set pagination")[0])
gdb.execute('set pagination off'); gdb.execute('handle SIGUSR1 SIGUSR2 SIGVTALRM SIGPIPE nostop noprint pass')
a = re.search(r'0x[0-9a-f]+', gdb.execute('info address ' + os.environ['HAM1'], to_string=True))[0]; gdb.Breakpoint('*' + a)
ra = open(os.environ['KQ1'], 'w'); ra.write('sẵn sàng\n'); ra.flush()
while True:
    try: gdb.execute('continue', to_string=True); sp = int(gdb.parse_and_eval('(unsigned long)$rbp'))
    except gdb.error: break
    lo = []
    for i in range(2500):
        try: a = int(gdb.parse_and_eval(f'*(unsigned long*){sp + 8 * i}'))
        except gdb.error: break
        t = ten(a) if 0x400000 < a < 0x8000000 else None
        if t and t.endswith('_info') and not t.endswith('_con_info') and re.search('Mempool|Ledgerzi.*ziRulesziBbody|Rulesz.*Ledgersz|LedgerDB|Forg|ChainSel|applyBlock|Consensus', t):
            t = giai(t); t = t.split('_', 1)[1] if '_' in t else t
            if t not in lo: lo.append(t)
    ra.write(f'{time.time():.2f} ' + ' < '.join(lo) + '\n'); ra.flush()
