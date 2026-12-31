#!/usr/bin/env python3
"""In ngăn xếp Haskell của nút ở lần đầu mỗi hàm được chạy, khi nút kiểm một giao dịch gửi 5 ADA trên mạng cục bộ.
Chạy: python3 phuluc/vet.py --tim <tên> ...                          chỉ liệt kê ký hiệu của tệp chạy có tên đó
      python3 phuluc/vet.py <thư mục chưa tồn tại> <tên hoặc Mô-đun.tên> ...   -> phuluc/ket-qua/vet.txt
Cần gdb có Python và nm. Dùng lại code/ch03/vet.py; hàm bị GHC nhúng vào nơi gọi không có ký hiệu và không dừng được."""
import os, re, subprocess, sys, time
G = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [G + '/../thuvien']
from mang import Mang
Z = {'.': 'zi', '_': 'zu', '-': 'zm', '$': 'zd', "'": 'zq', 'z': 'zz', 'Z': 'ZZ'}
Zn = {v: k for k, v in Z.items()}
ma = lambda s: ''.join(Z.get(c, c) for c in s)
giai = lambda s: re.sub('|'.join(Zn), lambda m: Zn[m[0]], s)

def tim(ten):
    """Ký hiệu lối vào của mọi hàm mang tên này. GHC thêm $w (bản nhận đối số đã mở hộp), $s (bản chuyên biệt) ở đầu và chữ số ở cuối."""
    mo, _, t = ten.rpartition('.')
    mau = re.compile(r'(?:\S*?)' + (re.escape(ma(mo)) if mo else r'\w*?') + r'_(?:zd[ws]|zds)*' + re.escape(ma(t)) + r'\d*_info$')
    return [s for s in SO if mau.fullmatch(s)]
gon = lambda s: re.sub(r'-[0-9A-Za-z]{20,22}(?=[-_])', '', giai(s))[:-5]

if __name__ == '__main__':
    if len(sys.argv) < 3: sys.exit(__doc__)
    nut = subprocess.run(['which', 'cardano-node'], capture_output=True, text=True).stdout.strip()
    SO = [l.split()[-1] for l in subprocess.run(['nm', nut], capture_output=True, text=True).stdout.splitlines() if l.endswith('_info')]
    kq = {t: tim(t) for t in sys.argv[2:]}
    for t, ds in kq.items():
        print(f'{t}: {len(ds)} ký hiệu'); [print('   ', gon(s)) for s in ds[:12]]
    if sys.argv[1] == '--tim': sys.exit()
    KQ = G + '/ket-qua/vet.txt'; os.makedirs(G + '/ket-qua', exist_ok=True); os.path.exists(KQ) and os.unlink(KQ)
    with Mang(sys.argv[1]) as m:
        open(m.d + '/ham', 'w').write('\n'.join(s for ds in kq.values() for s in ds)); t = m.d + '/t'
        m.tx('build', '--tx-in', m.tien(1), '--tx-out', m.vi[2] + '+5000000', '--change-address', m.vi[1], '--out-file', t); tep, _ = m.ky(t, 1)
        pid = subprocess.run(['pgrep', '-f', 'cardano-node run .*' + re.escape(m.d)], capture_output=True, text=True).stdout.split()[0]
        g = subprocess.Popen(['gdb', '-batch', '-x', G + '/../ch03/vet.py', '-p', pid], stdout=open(m.d + '/gdb.log', 'w'), stderr=subprocess.STDOUT, env={**os.environ, 'HAM': m.d + '/ham', 'KQ': KQ})
        while not os.path.exists(KQ): time.sleep(.3)
        m.tx('submit', '--tx-file', tep); time.sleep(6); g.terminate()
    print(open(KQ).read())
