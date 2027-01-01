#!/usr/bin/env python3
"""Chạy lại các chương trình của sách trong một bản sao của kho mã và so kết quả với ket-qua/ đã lưu.
Chạy: python3 phuluc/chay_lai.py <thư mục chưa tồn tại, đường dẫn ngắn> [tinh|koios|mang|gdb|chNN ...]
      -> phuluc/ket-qua/chay_lai.txt
Nhóm: tinh (chỉ cần Python, vài chương trình cần cardano-cli hoặc aiken), koios (đọc mạng chính, dùng dữ liệu
đã tải nếu có), mang (tự mở mạng cục bộ), gdb (thêm gdb có Python, nm). Không nêu nhóm: chạy cả bốn.
Tệp chay_lai.txt chỉ được ghi khi chạy đủ bốn nhóm của mọi chương. Đặt GHI_LENH=1 để ghi thêm mọi lệnh cardano-cli mà các chương trình đã chạy vào phuluc/ket-qua/lenh.txt (dùng cho Phụ lục F).
Các chương chạy song song (biến SONG, mặc định 5), chương trình trong một chương chạy lần lượt.
Cột cuối: 'trùng' = giống từng byte; 'trùng dạng' = giống sau khi che số và mã băm; còn lại là số dòng khác dạng."""
import difflib, glob, os, re, shutil, ssl, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# chương -> [(nhóm, tệp, tham số)]; @ là thư mục mạng riêng của chương trình, @x là thư mục của chương trình trước đó, tham số khác giữ nguyên
DS = {
 'ch01': 'tinh thoi_gian|tinh phan_bo|mang vong_doi @',
 'ch02': 'tinh bam_ky|tinh duong_cong_nho|tinh tien_hoa_kes|tinh vi_hd|tinh dia_chi|tinh giao_dich|koios mang_chinh|tinh khoi',
 'ch03': 'tinh gia_tri|mang tai_san @|mang bo_dem @|gdb lan_theo @|koios mang_chinh',
 'ch04': 'koios phi|mang loi @|tinh sts|mang phi_kich_ban @|mang bao_toan @|mang bo_nho_cho @|mang khoa_coc @|mang cat_khoi @|tinh bien_phi|gdb lan_theo @',
 'ch05': 'tinh vi_du|tinh hop_chuan|tinh chi_phi|tinh bo_sung|koios mo_hinh|koios mang_chinh|koios moi_truong|mang nut @|mang nut_them @|gdb lan_theo @',
 'ch06': 'mang the_chap @|mang loi_pha_1 @|mang ngu_canh @|mang tu_xa @|gdb dem_chay @|gdb lan_theo @|koios mang_chinh|tinh bai_toan|mang muc_dich @|mang phien_ban @|mang tham_chieu @|mang khoi @',
 'ch07': 'tinh bien_the|tinh kiem_thu|tinh rut_gon|mang vong_doi @|mang may @|mang tan_cong @|mang datum_hong @|mang gom_chi_phi @|tinh them|mang chung_nhan @|mang gom_tach @|mang vet @|gdb lan_theo|koios mang_chinh|tinh bai_toan',
 'ch08': 'koios mang_chinh|tinh nguong|tinh xau|tinh chot|tinh mo_phong|tinh rao_can|tinh toi_uu|tinh tre_mo_hinh|mang ba_pool @|mang tre @|mang chia_cat @|mang doi_chung @|mang doi_chung @ 3 hai_k|mang chi_hai_lan @|gdb lan_theo @|tinh bai_toan|mang gui_lai @',
 'ch09': 'mang nonce @|mang boc_tham @|mang kiem_dau @boc_tham|mang chung_chi @|tinh so_chuoi|mang hoa @|tinh chon_chuoi|gdb lan_theo @|koios mang_chinh|tinh bai_toan|tinh bai_toan_nonce|mang nghien @|mang nhip @',
 'ch10': 'mang dinh_dang @|mang chuyen_kho @|mang phuc_hoi @|mang anh_chup @|mang hieu @|mang ky_nguyen @|mang chan_troi @|gdb lan_theo @|koios moc_mainnet|tinh bai_toan|tinh cay|mang doc_dai @|mang giet @|mang tat_dinh @|mang sau_ky_nguyen @',
 'ch11': 'mang chuoi @|mang tre_khoi @|mang sai @|mang giao_dich @|mang ngang_hang @|mang lan_theo @|koios mang_chinh|tinh bai_toan|mang lui @|mang chon_tai @|mang hai_chieu @|tinh lan_mang',
 'ch12': 'mang mang_thuong @|mang vong_doi_pool @|mang nhip @|tinh can_bang|koios mang_chinh|gdb lan_theo @|tinh bai_toan|tinh xep_hang|tinh tach_pool|koios dao_dong|mang don @',
 'ch13': 'mang phan_quyet @|mang doi_tham_so @|mang loi @|mang drep_han @|mang hang_rao @|mang uy_ban @|mang nguong_luot @|mang ngan_kho @|mang huy_drep @|gdb lan_theo @|koios mang_chinh|koios chuoi_goc|tinh bai_toan',
 'ch14': 'mang long @|mang tai_khoan @|mang kich_ban @|mang chuyen @|gdb lan_theo @|tinh peras|tinh leios|tinh mithril|tinh hydra|mang bai_toan @'}
NHOM = ('tinh', 'koios', 'mang', 'gdb')

def che(s): return re.sub(r'\d+', '0', re.sub(r'\b(?=[0-9a-f]*\d)[0-9a-f]{6,}', 'H', s))
def so(moi, cu):
    if moi == cu: return 'trùng'
    a, b = che(cu).splitlines(), che(moi).splitlines()
    if a == b: return 'trùng dạng'
    n = sum(max(i2 - i1, j2 - j1) for t, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, False).get_opcodes() if t != 'equal')
    return f'{n}/{max(len(a), len(b))} dòng khác dạng'
def doc(d): return {os.path.basename(p): (os.stat(p).st_mtime_ns, open(p, encoding='utf8', errors='replace').read()) for p in glob.glob(d + '/ket-qua/*.txt')}

def chuong(c, nhom, T):
    ra, d = [], f'{T}/code/{c}'
    for i, x in enumerate(DS[c].split('|')):
        n, ten, *ts = x.split()
        if n not in nhom: continue
        rieng = {ten: f'{T}/{c[2:]}{i}'}; ts = [rieng[ten] if t == '@' else t if t[0] != '@' else f'{T}/{c[2:]}{[y.split()[1] for y in DS[c].split("|")].index(t[1:])}' for t in ts]
        truoc = doc(d); t0 = time.time()
        try: r = subprocess.run([sys.executable, ten + '.py', *ts], cwd=d, capture_output=True, text=True, errors='replace', timeout=1500); ma = r.returncode
        except subprocess.TimeoutExpired: r, ma = None, 'quá giờ'
        t = time.time() - t0; sau = doc(d); goc = doc(f'{G}/{c}')
        ss = '; '.join(f'{k}: {so(v[1], goc[k][1]) if k in goc else "mới"}' for k, v in sorted(sau.items()) if k not in truoc or v[0] != truoc[k][0]) or '(không ghi tệp)'
        if ma: ss = f'LỖI {ma}: ' + (r.stderr.strip().splitlines() or ['?'])[-1][:120] if r else 'LỖI quá giờ'
        ra.append((c, n, ten, t, ss)); print(f'{c} {n:<6}{ten:<17}{t:7.1f} giây  {ss}', flush=True)
    return ra

def main():
    if len(sys.argv) < 2 or os.path.exists(sys.argv[1]): sys.exit(__doc__)
    if not ssl.create_default_context().cert_store_stats()['x509_ca'] and 'SSL_CERT_FILE' not in os.environ:   # Python không thấy kho chứng chỉ của hệ thống
        for f in ('/etc/pki/tls/cert.pem', '/etc/ssl/certs/ca-certificates.crt', '/etc/ssl/cert.pem'):
            if os.path.exists(f): os.environ['SSL_CERT_FILE'] = f; break
    T0 = time.time(); T = os.path.abspath(sys.argv[1]); chon = sys.argv[2:]; nhom = [x for x in chon if x in NHOM] or NHOM; cs = [x for x in chon if x in DS] or list(DS)
    os.makedirs(T); shutil.copytree(G, T + '/code', ignore=shutil.ignore_patterns('.git', '__pycache__')); os.environ.setdefault('KHO_PLUTUS', G + '/../code-cardano/plutus')
    if os.path.isdir(G + '/../code-cardano'): os.symlink(os.path.realpath(G + '/../code-cardano'), T + '/code-cardano')
    if os.environ.get('GHI_LENH'):                             # cardano-cli giả: ghi thư mục và tham số bằng một lần ghi, sau đó gọi bản thật
        os.makedirs(T + '/bin'); f = T + '/bin/cardano-cli'
        open(f, 'w').write(f'#!/bin/bash\nprintf -v d "\\t%s" "${{@//$\'\\n\'/ }}"; echo "${{PWD##*/}}$d" >> {T}/lenh.log\nexec {shutil.which("cardano-cli")} "$@"\n'); os.chmod(f, 0o755)
        os.environ['PATH'] = T + '/bin:' + os.environ['PATH']
    with ThreadPoolExecutor(int(os.environ.get('SONG', 5))) as ex: kq = [x for r in ex.map(lambda c: chuong(c, nhom, T), cs) for x in r]
    dong = [f'{c} {n:<6}{ten:<17}{t:7.1f} giây  {s}' for c, n, ten, t, s in kq]
    dong.append(f'\n{os.environ.get("SONG", 5)} chương song song, máy {os.cpu_count()} lõi, hết {(time.time() - T0) / 60:.1f} phút')
    dong.append(f'{len(kq)} chương trình, {sum("LỖI" in x[4] for x in kq)} lỗi; tổng thời gian của các chương trình {sum(x[3] for x in kq) / 60:.1f} phút')
    for n in nhom:
        k = [x for x in kq if x[1] == n]; dong.append(f'{n:<6}{len(k):>3} chương trình {sum(x[3] for x in k) / 60:6.1f} phút, {sum("LỖI" in x[4] for x in k)} lỗi')
    os.makedirs(G + '/phuluc/ket-qua', exist_ok=True)
    if os.path.exists(T + '/lenh.log'):
        L = {}
        for d in open(T + '/lenh.log', errors='replace'):
            c, *a = d.rstrip('\n').split('\t')
            if c not in DS: continue
            i = next((i for i, x in enumerate(a) if x.startswith('-')), len(a)); e = L.setdefault(' '.join(a[:i]), [set(), set(), 0]); e[0].add(c); e[1] |= {x for x in a[i:] if re.fullmatch(r'--[a-z][a-zA-Z0-9-]+', x)}; e[2] += 1
        open(G + '/phuluc/ket-qua/lenh.txt', 'w').write(''.join(f'{k}\t{v[2]}\t{" ".join(sorted(v[0]))}\t{" ".join(sorted(v[1]))}\n' for k, v in sorted(L.items())))
        print(f'{len(L)} lệnh cardano-cli, {sum(v[2] for v in L.values())} lần gọi')
    if set(nhom) == set(NHOM) and len(cs) == len(DS): open(G + '/phuluc/ket-qua/chay_lai.txt', 'w').write('\n'.join(dong) + '\n')
    print('\n'.join(dong[len(kq):]))
if __name__ == '__main__': main()
