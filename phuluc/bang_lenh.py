#!/usr/bin/env python3
"""Sinh bảng lệnh cardano-cli của Phụ lục F từ các lệnh mà chương trình của sách đã chạy. Chạy từ thư mục gốc của sách:

    GHI_LENH=1 python3 code/phuluc/chay_lai.py <thư mục>   # ghi phuluc/ket-qua/lenh.txt
    python3 code/phuluc/bang_lenh.py                       # ghi chapters/cmdref/lenh-*.tex, tuychon.tex

Mỗi lệnh và mỗi tùy chọn được kiểm bằng `cardano-cli <lệnh> --help`; chương trình dừng nếu có lệnh hay tùy chọn chưa mô tả,
hoặc mô tả không còn dùng tới. Tên kỷ nguyên ở đầu lệnh (conway, dijkstra, latest) được lược và các hàng trùng được gộp."""
import os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
F, RA = "code/phuluc/ket-qua/lenh.txt", "chapters/cmdref/"
NHAN = {1: "tong-quan", 2: "mat-ma", 3: "eutxo", 4: "so-cai", 5: "plutus-core", 6: "kich-ban", 7: "aiken", 8: "praos", 9: "praos-ma", 10: "luu-tru", 11: "mang", 12: "phan-thuong", 13: "quan-tri", 14: "huong-phat-trien"}
LENH = {  # nhóm -> [(lệnh, tác dụng)]
 "hoi": [("query tip", "Đỉnh chuỗi: số khối, slot, epoch, kỷ nguyên"),
  ("query utxo", "Các đầu ra chưa tiêu theo địa chỉ hoặc theo tham chiếu"),
  ("query protocol-parameters", "Tham số giao thức hiện hành"),
  ("query ledger-state", "Toàn bộ trạng thái sổ cái; chỉ nên dùng trên mạng nhỏ"),
  ("query protocol-state", "Trạng thái Praos: các nonce và bộ đếm chứng chỉ vận hành"),
  ("query era-history", "Bản tóm tắt lịch sử kỷ nguyên, dùng để đổi slot sang giờ"),
  ("query tx-mempool info", "Dung lượng, số byte và số giao dịch của mempool"),
  ("query stake-snapshot", "Cổ phần của từng pool ở ba ảnh chụp"),
  ("query stake-address-info", "Số dư thưởng, ủy thác và tiền cọc của một tài khoản"),
  ("query leadership-schedule", "Các slot một pool được quyền tạo khối trong epoch"),
  ("query gov-state", "Trạng thái quản trị: đề xuất, ủy ban, hiến pháp"),
  ("query constitution", "Hiến pháp hiện hành và kịch bản hàng rào"),
  ("query drep-stake-distribution", "Cổ phần bỏ phiếu của các DRep")],
 "gd": [("transaction build", "Dựng thân giao dịch; hỏi nút để tính phí và tiền thừa"),
  ("transaction build-raw", "Dựng thân giao dịch không cần nút; phí và tiền thừa do người dùng ghi"),
  ("transaction sign", "Ký thân giao dịch bằng một hoặc nhiều khóa"),
  ("transaction submit", "Gửi giao dịch đã ký cho nút"),
  ("transaction txid", "In mã giao dịch"),
  ("transaction policyid", "Tính băm của kịch bản, tức mã chính sách"),
  ("transaction calculate-min-required-utxo", "Số ADA tối thiểu của một đầu ra"),
  ("transaction calculate-plutus-script-cost online", "Chạy các kịch bản của giao dịch với dữ liệu của nút, in đơn vị thực thi"),
  ("debug transaction view", "In nội dung một giao dịch ở dạng đọc được")],
 "khoa": [("address key-gen", "Sinh cặp khóa thanh toán"),
  ("address key-hash", "Băm của khóa công khai"),
  ("address build", "Dựng địa chỉ từ khóa hoặc kịch bản"),
  ("key derive-from-mnemonic", "Dẫn xuất khóa từ câu ghi nhớ theo CIP-1852"),
  ("node key-gen-KES", "Sinh cặp khóa KES"),
  ("node new-counter", "Tạo tệp bộ đếm chứng chỉ vận hành với giá trị cho trước"),
  ("node issue-op-cert", "Cấp chứng chỉ vận hành cho khóa KES"),
  ("stake-pool id", "Mã pool từ khóa lạnh")],
 "qt": [("governance action create-protocol-parameters-update", "Tạo đề xuất đổi tham số"),
  ("governance vote create", "Tạo tệp phiếu cho một đề xuất"),
  ("hash anchor-data", "Băm của tài liệu kèm theo đề xuất hoặc phiếu"),
  ("hash genesis-file", "Băm của tệp genesis từ Shelley trở đi"),
  ("byron genesis print-genesis-hash", "Băm của tệp genesis Byron"),
  ("compatible babbage governance action create-protocol-parameters-update", "Đề xuất đổi phiên bản giao thức theo cơ chế trước Conway"),
  ("compatible babbage transaction signed-transaction", "Dựng và ký giao dịch mang đề xuất kiểu cũ")]}
TUY = {  # tùy chọn -> ý nghĩa
 "--tx-in": "Đầu vào, dạng \\texttt{mã\\#chỉ số}; lặp lại cho nhiều đầu vào", "--tx-out": "Đầu ra, dạng \\texttt{địa chỉ+lovelace}, có thể cộng tài sản",
 "--change-address": "Địa chỉ nhận tiền thừa", "--fee": "Phí, lovelace", "--invalid-hereafter": "Cận trên của khoảng hiệu lực (slot)",
 "--mint": "Tài sản đúc (dương) hoặc đốt (âm)", "--mint-script-file": "Kịch bản của chính sách đúc", "--mint-redeemer-value": "Redeemer của phép đúc, dạng JSON",
 "--witness-override": "Số chữ ký dùng khi ước lượng phí", "--tx-in-script-file": "Kịch bản khóa của đầu vào đứng trước", "--tx-in-redeemer-value": "Redeemer của đầu vào đứng trước",
 "--tx-in-inline-datum-present": "Datum nằm sẵn trong đầu ra đang tiêu", "--tx-in-execution-units": "Đơn vị thực thi \\texttt{(bước, bộ nhớ)}; \\texttt{build} tự tính nên không có tùy chọn này",
 "--tx-in-collateral": "Đầu vào thế chấp", "--tx-out-inline-datum-value": "Datum đặt trong đầu ra đứng trước", "--tx-out-datum-hash": "Băm datum của đầu ra đứng trước",
 "--tx-out-reference-script-file": "Kịch bản tham chiếu đặt trong đầu ra đứng trước", "--read-only-tx-in-reference": "Đầu vào tham chiếu, không bị tiêu",
 "--spending-tx-in-reference": "Đầu ra chứa kịch bản tham chiếu dùng cho đầu vào", "--spending-plutus-script-v3": "Kịch bản tham chiếu là PlutusV3",
 "--spending-reference-tx-in-inline-datum-present": "Như \\texttt{--tx-in-inline-datum-present}, với kịch bản tham chiếu", "--spending-reference-tx-in-redeemer-value": "Như \\texttt{--tx-in-redeemer-value}, với kịch bản tham chiếu",
 "--proposal-file": "Đính kèm đề xuất quản trị", "--vote-file": "Đính kèm tệp phiếu", "--protocol-params-file": "Tệp tham số giao thức dạng JSON",
 "--tx-file": "Tệp giao dịch", "--tx-body-file": "Tệp thân giao dịch chưa ký", "--signing-key-file": "Tệp khóa bí mật", "--verification-key-file": "Tệp khóa công khai",
 "--script-file": "Tệp kịch bản", "--out-file": "Tệp đầu ra", "--output-json": "In kết quả dạng JSON", "--output-text": "In kết quả dạng văn bản", "--output-hex": "In kết quả dạng hệ 16",
 "--address": "Địa chỉ cần hỏi", "--whole-utxo": "Lấy cả tập UTXO", "--all-stake-pools": "Mọi pool", "--all-dreps": "Mọi DRep", "--stake-pool-id": "Mã pool",
 "--genesis": "Tệp genesis Shelley", "--vrf-signing-key-file": "Khóa VRF bí mật của pool", "--current": "Epoch hiện tại; \\texttt{--next} cho epoch sau",
 "--payment-verification-key-file": "Khóa thanh toán công khai", "--payment-script-file": "Kịch bản ở phần thanh toán", "--stake-verification-key-file": "Khóa cổ phần công khai",
 "--mnemonic-from-file": "Tệp chứa câu ghi nhớ", "--account-number": "Số tài khoản trong đường dẫn CIP-1852", "--payment-key-with-number": "Khóa thanh toán có chỉ số cho trước", "--stake-key-with-number": "Khóa cổ phần có chỉ số cho trước",
 "--drep-key": "Khóa DRep", "--cc-cold-key": "Khóa lạnh của thành viên ủy ban", "--cc-hot-key": "Khóa nóng của thành viên ủy ban", "--key-output-bech32": "Ghi khóa dạng Bech32",
 "--cold-verification-key-file": "Khóa lạnh công khai của pool", "--cold-signing-key-file": "Khóa lạnh bí mật của pool", "--counter-value": "Giá trị bộ đếm", "--operational-certificate-issue-counter-file": "Tệp bộ đếm chứng chỉ vận hành",
 "--kes-verification-key-file": "Khóa KES công khai", "--kes-period": "Chu kỳ KES bắt đầu hiệu lực", "--mainnet": "Mạng chính", "--testnet": "Mạng thử",
 "--governance-action-deposit": "Tiền cọc của đề xuất", "--deposit-return-stake-key-hash": "Tài khoản nhận lại cọc", "--anchor-url": "Địa chỉ tài liệu kèm theo", "--anchor-data-hash": "Băm của tài liệu kèm theo", "--number-of-pools": "Giá trị mới của $n_{\\mathrm{opt}}$, số pool mục tiêu",
 "--governance-action-tx-id": "Mã giao dịch chứa đề xuất", "--governance-action-index": "Chỉ số của đề xuất trong giao dịch", "--yes": "Phiếu thuận", "--no": "Phiếu chống", "--cc-hot-key-hash": "Băm khóa nóng của ủy ban", "--drep-key-hash": "Băm khóa DRep",
 "--file-text": "Tệp văn bản cần băm", "--genesis-json": "Tệp genesis Byron", "--epoch": "Epoch áp dụng", "--genesis-verification-key-file": "Khóa genesis tham gia đề xuất", "--protocol-major-version": "Số chính của phiên bản giao thức", "--protocol-minor-version": "Số phụ của phiên bản giao thức", "--update-proposal-file": "Tệp đề xuất kiểu cũ"}
CO = [("Thành phần của giao dịch", ["--tx-in", "--tx-out", "--change-address", "--fee", "--invalid-hereafter", "--read-only-tx-in-reference", "--mint", "--mint-script-file", "--mint-redeemer-value", "--proposal-file", "--vote-file", "--witness-override"]),
 ("Kịch bản Plutus", ["--tx-in-script-file", "--tx-in-redeemer-value", "--tx-in-inline-datum-present", "--tx-in-execution-units", "--tx-in-collateral", "--tx-out-inline-datum-value", "--tx-out-datum-hash", "--tx-out-reference-script-file", "--spending-tx-in-reference", "--spending-plutus-script-v3", "--spending-reference-tx-in-inline-datum-present", "--spending-reference-tx-in-redeemer-value", "--protocol-params-file"]),
 ("Tệp vào và dạng đầu ra", ["--tx-file", "--tx-body-file", "--signing-key-file", "--verification-key-file", "--script-file", "--out-file", "--output-json", "--output-text", "--output-hex"])]
ke = lambda s: s.replace("_", "\\_")
cac = lambda ch: ", ".join(f"\\ref{{ch:{NHAN[c]}}}" for c in sorted(ch))
def rut(l): return re.sub(r"^(conway|dijkstra|latest) ", "", l)

def main():
    so = {}
    for d in open(F, encoding="utf8"):
        l, n, ch, op = d.rstrip("\n").split("\t"); e = so.setdefault(rut(l), [0, set(), set(), l]); e[0] += int(n)
        e[1] |= {int(c[2:]) for c in ch.split()}; e[2] |= set(op.split())
    co = {l: t for ds in LENH.values() for l, t in ds}
    loi = [f"lệnh chưa mô tả: {l}" for l in so if l not in co] + [f"lệnh không dùng: {l}" for l in co if l not in so]
    dung = {o for e in so.values() for o in e[2]}
    loi += [f"tùy chọn chưa mô tả: {o}" for o in sorted(dung - set(TUY))] + [f"tùy chọn không dùng: {o}" for o in sorted(set(TUY) - dung)]
    def giup(l):
        r = subprocess.run(["cardano-cli", *so[l][3].split(), "--help"], capture_output=True, text=True); s = r.stdout + r.stderr
        return [f"--help lỗi: {l}"] * bool(r.returncode or "Usage:" not in s) + [f"{l}: --help không có {o}" for o in so[l][2] if not re.search(re.escape(o) + r"(?![\w-])", s)]
    with ThreadPoolExecutor(16) as ex: loi += [x for k in ex.map(giup, [l for l in so if l in co]) for x in k]
    if loi: sys.exit("\n".join(loi))
    dau = "% Sinh tự động bởi code/phuluc/bang_lenh.py; không sửa bằng tay.\n"; chung = {o for _, ds in CO for o in ds}
    for nh, ds in LENH.items():
        with open(f"{RA}lenh-{nh}.tex", "w", encoding="utf8") as f:
            f.write(dau)
            for l, t in ds:
                n, ch, op, _ = so[l]; ten = " ".join(f"\\mbox{{{ke(x)}}}" if len(x) < 22 else ke(x).replace("-", "-\\allowbreak ") for x in l.split())
                f.write(f"\\texttt{{{ten}}} & {t} & {cac(ch)} \\\\\n")
    hang = lambda o, t: f"\\texttt{{{o.replace('-', '-' + chr(92) + 'allowbreak ') if len(o) > 32 else o}}} & {t} \\\\\n"
    with open(RA + "tuychon.tex", "w", encoding="utf8") as f:
        f.write(dau)
        for i, (ten, ds) in enumerate(CO):
            f.write(("\\midrule\n" if i else "") + f"\\multicolumn{{2}}{{@{{}}l}}{{\\textit{{{ten}}}}} \\\\*\n" + "".join(hang(o, TUY[o]) for o in ds))
        f.write("\\midrule\n\\multicolumn{2}{@{}l}{\\textit{Truy vấn}} \\\\*\n"); cl = [o for o in TUY if o not in chung]
        i = cl.index("--payment-verification-key-file"); j = cl.index("--governance-action-deposit")
        f.write("".join(hang(o, TUY[o]) for o in cl[:i]) + "\\midrule\n\\multicolumn{2}{@{}l}{\\textit{Khóa, địa chỉ và pool}} \\\\*\n" + "".join(hang(o, TUY[o]) for o in cl[i:j]))
        f.write("\\midrule\n\\multicolumn{2}{@{}l}{\\textit{Quản trị và tệp genesis}} \\\\*\n" + "".join(hang(o, TUY[o]) for o in cl[j:]))
    kq = f"{len(so)} lệnh, {len(dung)} tùy chọn, {sum(e[0] for e in so.values())} lần gọi; mọi lệnh và tùy chọn có trong --help\n"
    open("code/phuluc/ket-qua/bang_lenh.txt", "w").write(kq + "".join(f"{e[0]:>6} {l}\n" for l, e in sorted(so.items(), key=lambda x: -x[1][0]))); print(kq, end="")
if __name__ == "__main__": main()
