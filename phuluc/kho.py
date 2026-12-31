"""Bảng kho mã dùng chung cho nguonma.py, kiemtrich.py và kiemalg.py.

Tên kho (khóa) trùng với macro \\nguonma@<kho> trong preamble.tex; phiên bản từng kho ghi ở
code-cardano/VERSIONS.md. Mọi script chạy từ thư mục gốc của sách."""
import glob

E = "code-cardano"
BO = ("test/", "testlib/", "bench/", "benchmarks/", "golden/", "test-suite/")
SRC = ["**/src/**/*.hs", "**/internal/**/*.hs"]
# kho -> (thư mục gốc, mẫu tệp, các đoạn đường dẫn bỏ qua)
REPOS = {
    "node": (f"{E}/cardano-node", SRC, BO),
    "ledger": (f"{E}/cardano-ledger", SRC, BO + ("eras/mary/", "libs/cardano-protocol/")),
    "lmary": (f"{E}/cardano-ledger-mary", ["eras/mary/**/src/**/*.hs"], BO),
    "lprot": (f"{E}/cardano-ledger-protocol", ["libs/cardano-protocol/**/src/**/*.hs"], BO),
    "cons": (f"{E}/ouroboros-consensus", SRC, BO),
    "net": (f"{E}/ouroboros-network", ["**/*.hs"], BO),
    "plutus": (f"{E}/plutus", SRC, BO),
    "base": (f"{E}/cardano-base", SRC, BO),
    "cli": (f"{E}/cardano-cli", SRC, BO),
    "api": (f"{E}/cardano-api", SRC, BO),
    "stdlib": (f"{E}/aiken-stdlib", ["lib/**/*.ak"], (".test.",)),
    "sach": ("code", ["**/*.py", "**/*.ak"], ("phuluc/", "build/")),
}
# Các kho chỉ dùng qua bảng TAY, \\nguonalg hoặc \\nguondn, không dò tự động.
KHAC = {"cips": f"{E}/CIPs", "spec": f"{E}/formal-ledger-specifications", "aiken": f"{E}/aiken"}
ROOTS = {k: v[0] for k, v in REPOS.items()}
ROOTS.update(KHAC)
# ngôn ngữ của khối minted -> các kho được dò, theo thứ tự ưu tiên
LANG_REPOS = {
    "haskell": ("cons", "ledger", "lmary", "lprot", "node", "net", "plutus", "base", "cli", "api"),
    "rust": ("stdlib", "sach"),      # Aiken in bằng bộ tô màu của Rust
    "python": ("sach",),
    "agda": (),                      # chỉ qua bảng TAY của nguonma.py
}
DAU = {"python": "#", "haskell": "--", "rust": "//", "agda": "--"}  # dấu mở chú thích dòng
SO_CHUONG = 14
PHU_LUC = ["appendix", "phuluc-b", "phuluc-c", "phuluc-d", "phuluc-e", "cmdref"]  # phụ lục A tới F
TEP = {**{c: f"chapters/ch{c}/main.tex" for c in range(1, SO_CHUONG + 1)}, **{t: f"chapters/{t}/main.tex" for t in PHU_LUC}}
TEP_TRICH = list(TEP.values())


def ngon_ngu(duong_dan):
    return {"py": "python", "hs": "haskell"}.get(duong_dan.rsplit(".", 1)[-1], "rust")


def cac_tep(kho):
    """Liệt kê (đường dẫn đầy đủ, đường dẫn trong kho) của các tệp được dò trong một kho."""
    goc, mau, bo = REPOS[kho]
    for m in mau:
        for p in sorted(glob.glob(f"{goc}/{m}", recursive=True)):
            rel = p[len(goc) + 1:]
            if not any(b in "/" + rel for b in bo):
                yield p, rel


def cac_muc():
    """Duyệt 14 chương: (chương, nhãn sec: gần nhất, dòng, nằm trong khối minted hay không)."""
    import re
    for c in range(1, SO_CHUONG + 1):
        nhan, ma = None, False
        for dong in open(TEP[c], encoding="utf8"):
            if "\\begin{minted}" in dong:
                ma = True
            m = re.search(r"\\label\{(sec:[^}]+)\}", dong)
            if m:
                nhan = m.group(1)
            if nhan:
                yield c, nhan, dong, ma
            if "\\end{minted}" in dong:
                ma = False


def ngat(s):
    """Tên hoặc đường dẫn trong bảng: thoát gạch dưới, cho ngắt dòng sau / . _ và trước chữ hoa."""
    import re
    s = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", "\0", s).replace("\\", "\\textbackslash ").replace("#", "\\#").replace("$", "\\$").replace("&", "\\&").replace("%", "\\%")
    return s.replace("_", "\\_\\allowbreak ").replace("/", "/\\allowbreak ").replace(".", ".\\allowbreak ").replace("\0", "\\allowbreak ")


def cac_ref(ds, toi_da=6):
    return ", ".join(f"\\ref{{{n}}}" for n in ds[:toi_da]) + (", \\ldots" if len(ds) > toi_da else "")
