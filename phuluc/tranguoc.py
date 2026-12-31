#!/usr/bin/env python3
"""Sinh bảng tra từ tệp mã nguồn về mục của sách (Phụ lục E). Chạy từ thư mục gốc của sách:

    python3 code/phuluc/tranguoc.py        # ghi chapters/phuluc-e/bang.tex, in số liệu

Nguồn của mỗi hàng: (1) mọi lệnh \\nguonma, \\nguonalg, \\nguondn, \\malk trong 14 chương, đổi số dòng thành khai báo
gần nhất phía trên; (2) mọi tên trong \\ma{} và \\texttt{} trùng với một khai báo ở mức mô-đun, khi tên đó có đúng một
định nghĩa trong các kho và chương có trích một tệp cùng gói, hoặc khi cùng chương đã trích đúng một trong các tệp định nghĩa.
Phương thức lớp kiểu, kiểu liên kết, hàm dựng và hàm cục bộ (viết thụt lề hoặc sau dấu =, |) cũng được tính là định nghĩa.
Mã kiểm thử, đo hiệu năng và nửa nhãn hình bị ngắt dòng không được xét. Tên trùng còn lại bị bỏ qua."""
import bisect, collections, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kho import REPOS, ROOTS, cac_muc, cac_ref, cac_tep, ngat

HS = [k for k in REPOS if k not in ("stdlib", "sach")]
KB = re.compile(r"^(?:(?:data|newtype|type|class)(?: family| instance)?\s+(?:\([^)]*\)\s*=>\s*|[A-Z]\w*(?: \w+)* =>\s*)?([A-Z]\w*)|pattern\s+([A-Z]\w*)|([a-z_][\w']*)\s*(?:::|$)|([a-z_][\w']*)[^=|]*\s=\s)")
TU_KHOA = {"module", "import", "where", "instance", "deriving", "infixl", "infixr", "infix", "foreign", "let", "in", "type", "data", "class", "newtype", "pattern", "default"}


def khai_bao(p):
    """[(dòng, tên)] các khai báo ở cột đầu của một tệp Haskell, mỗi tên lấy dòng đầu tiên."""
    ra, co = [], set()
    for n, d in enumerate(open(p, encoding="utf8", errors="replace"), 1):
        m = KB.match(d)
        if m:
            t = next(x for x in m.groups() if x)
            if t not in TU_KHOA and t not in co:
                co.add(t); ra.append((n, t))
    return ra


PHU = re.compile(r"^\s+(?:type|data)\s+(?:family\s+|instance\s+)?([A-Z]\w*)|^\s+(?:[{,]\s*)?([a-z_][\w']*)\s*::|(?:^|\s)[|=]\s*(?:forall [^.]*\.\s*)?([A-Z]\w*)\b|^\s+([A-Z]\w*)\s*::")
THU = re.compile(r"(?:^|/)(?:test|tests|testlib|tests-lib|bench|benchmark|benchmarks|demo|plutus-benchmark|[\w-]*-(?:test|tests|testlib|bench))(?:/|$)|(?:^|/)Test/")
GAN_VO = re.compile(r"\\(?:ma|texttt)\{(?:[^{}]|\\[{}])*\}\\\\\s*(?:\[[^\]]*\])?\s*(?:\\(?:ma|texttt)\{(?:[^{}]|\\[{}])*\}(?:\\\\)?\s*)+")


def phu(p):
    """Tên định nghĩa không ở cột đầu: phương thức, kiểu liên kết, trường, hàm dựng, hàm cục bộ."""
    return {x for d in open(p, encoding="utf8", errors="replace") if not d.lstrip().startswith("--") for m in PHU.finditer(d) for x in m.groups() if x}


def goi_ma(f):
    return re.split(r"/(?:src|lib|internal|app|api)/", f)[0]


dn, noi = {}, collections.defaultdict(list)  # (kho, tệp) -> khai báo; tên -> [(kho, tệp, dòng)]
for k in HS:
    for p, rel in cac_tep(k):
        dn[k, rel] = khai_bao(p)
        if THU.search(rel): continue
        for n, t in dn[k, rel]:
            noi[t].append((k, rel, n))
        for t in phu(p) - {t for _, t in dn[k, rel]}:
            noi[t].append((k, rel, None))
lenh = re.compile(r"\\(nguonma|nguonmatiep|nguonalg|nguondn|malk)\{(\w+)\}\{([^}]*)\}\{([^}]*)\}(?:\{(\d+)\})?")
bang = collections.defaultdict(dict)  # (kho, tệp) -> {tên: [dòng, [mục]]}


def them(k, f, ten, dong, muc):
    e = bang[k, f].setdefault(ten, [dong, []])
    if muc not in e[1]:
        e[1].append(muc)


theo_chuong = collections.defaultdict(set)
ds = list(cac_muc()); trich = 0
for c, muc, d, ma in ds:
    if ma:
        continue
    for l, k, f, a, b in lenh.findall(d):
        if k == "sach":
            continue
        f = f.replace("\\_", "_"); n = int(b if l in ("nguonalg", "nguondn") else a); trich += 1; theo_chuong[c].add((k, f))
        kb = dn.get((k, f)) or (khai_bao(f"{ROOTS[k]}/{f}") if f.endswith(".hs") else [])
        i = bisect.bisect_right([x for x, _ in kb], n) - 1
        if i + 1 < len(kb) and kb[i + 1][0] - n <= 2 and l in ("nguonma", "nguonalg", "nguondn"):
            i += 1                                                  # khối trích mở đầu bằng chú thích hay dòng trống
        if i >= 0: them(k, f, kb[i][1], kb[i][0], muc)
        else: them(k, f, "", n, muc)
trung = set()
for c, muc, d, ma in ds:
    if ma:
        continue
    d = GAN_VO.sub(" ", d); goi_trich = {(k, goi_ma(f)) for k, f in theo_chuong[c]}
    for raw in re.findall(r"\\ma\{([^}]*)\}|\\texttt\{((?:[^{}]|\\[{}])*)\}", d):
        t = (raw[0] or raw[1]).replace("\\_", "_").replace("\\allowbreak", "").replace("\\-", "").replace(" ", "").split("@")[0]
        if not re.fullmatch(r"[A-Za-z_][\w']{4,}", t) or t.islower() or t not in noi:
            continue
        x = [y for y in noi[t] if (y[0], goi_ma(y[1])) in goi_trich] if len(noi[t]) == 1 else [y for y in noi[t] if y[:2] in theo_chuong[c]]
        x = [y for y in x if y[2]] or x                             # ưu tiên khai báo ở cột đầu
        if len(x) == 1 and x[0][2]: them(x[0][0], x[0][1], t, x[0][2], muc)
        else: trung.add(t)

tt = {m: i for i, m in enumerate(dict.fromkeys(m for _, m, _, _ in ds))}  # thứ tự mục trong sách
for e in bang.values():
    for x in e.values(): x[1].sort(key=tt.get)

TEN = {"node": "cardano-node", "ledger": "cardano-ledger", "lmary": "cardano-ledger (gói mary)", "lprot": "cardano-ledger (gói cardano-protocol)", "cons": "ouroboros-consensus", "net": "ouroboros-network",
       "plutus": "plutus", "base": "cardano-base", "cli": "cardano-cli", "api": "cardano-api", "aiken": "aiken", "stdlib": "aiken-stdlib", "spec": "formal-ledger-specifications", "cips": "CIPs"}


def goi(f):
    """(phần gói in ở tiêu đề nhóm, phần còn lại in trong bảng)"""
    m = re.match(r"(.*?)/(?:src|lib|internal|app)/(.*)", f)
    if not m:
        return os.path.dirname(f), os.path.basename(f)
    g = m.group(1).replace("/impl", ""); r = m.group(2)
    m2 = re.search(r"(?:^|/)((?:Cardano|Ouroboros|Network|PlutusCore|PlutusLedgerApi|UntypedPlutusCore|Data|Control)/.*)", r)
    return g, m2.group(1) if m2 else r


nhom = collections.defaultdict(list)
for (k, f) in bang:
    g, r = goi(f); nhom[list(TEN).index(k), g].append((r, k, f))
ra = ["% Sinh tự động bởi code/phuluc/tranguoc.py; không sửa bằng tay."]; hang = 0
kho_truoc = None
for (ik, g), fs in sorted(nhom.items()):
    k = list(TEN)[ik]
    if k != kho_truoc:
        if kho_truoc: ra.append("\\end{longtable}")
        nk = len({f for (kk, f) in bang if kk == k})
        ra += ["\\CanCho{50mm}", f"\\section{{Kho \\texttt{{{TEN[k].split(' (')[0]}}}{(', ' + TEN[k].split(' (')[1][:-1]) if '(' in TEN[k] else ''}: {nk} tệp}}", "\\begin{longtable}{@{}>{\\raggedright\\arraybackslash}p{0.60\\textwidth}r>{\\raggedright\\arraybackslash}p{0.27\\textwidth}@{}}",
               "\\toprule Tệp và khai báo & Dòng & Mục \\\\ \\midrule \\endhead", "\\bottomrule \\endfoot"]
        kho_truoc = k; dau = True
    if not dau: ra.append("\\addlinespace[2pt]")
    dau = False
    if g: ra.append(f"\\multicolumn{{3}}{{@{{}}l}}{{\\textit{{Gói}} \\texttt{{{ngat(g)}}}}} \\\\*")
    for r, _, f in sorted(fs):
        es = sorted(bang[k, f].items(), key=lambda x: x[1][0])
        ra.append(f"\\quad\\malk{{{k}}}{{{f}}}{{1}}{{\\texttt{{{ngat(r)}}}}} & & {cac_ref(es[0][1][1]) if len(es) == 1 and not es[0][0] else ''} \\\\*")
        for i, (t, (n, ms)) in enumerate(es):
            if not t and len(es) == 1: hang += 1; continue
            ra.append(f"\\quad\\quad{{\\texttt{{{ngat(t) if t else 'đầu tệp'}}}}} & \\malk{{{k}}}{{{f}}}{{{n}}}{{{n}}} & {cac_ref(ms)} \\\\" + ("*" if i == 0 and len(es) > 1 else "")); hang += 1
ra.append("\\end{longtable}")
open("chapters/phuluc-e/bang.tex", "w", encoding="utf8").write("\n".join(ra) + "\n")
s = [f"{trich} lệnh trích nguồn trong 14 chương", f"{len(bang)} tệp, {hang} hàng khai báo", f"{len(trung - {t for e in bang.values() for t in e})} tên trong văn có nhiều định nghĩa, không đưa vào bảng",
     *[f"{TEN[k]}: {sum(kk == k for kk, _ in bang)} tệp" for k in TEN if any(kk == k for kk, _ in bang)]]
os.makedirs("code/phuluc/ket-qua", exist_ok=True); open("code/phuluc/ket-qua/tranguoc.txt", "w").write("\n".join(s) + "\n"); print("\n".join(s))
