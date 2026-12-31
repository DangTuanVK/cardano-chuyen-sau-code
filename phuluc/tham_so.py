#!/usr/bin/env python3
"""Tham số giao thức đầy đủ của mạng chính ở epoch 677 (đọc qua Koios) và bảng của Phụ lục D. Chạy từ thư mục gốc của sách:

    python3 code/phuluc/tham_so.py         # ghi chapters/phuluc-d/thamso.tex
    python3 code/phuluc/tham_so.py tai     # tải lại phuluc/ket-qua/tham_so.json trước khi ghi

Số hiệu và nhóm của từng tham số đọc từ mã đã ghim: PParam của các kỷ nguyên và khai báo ConwayPParams."""
import json, os, re, sys, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kho import ROOTS, cac_ref, ngat
F = "code/phuluc/ket-qua/tham_so.json"
if "tai" in sys.argv or not os.path.exists(F):
    r = urllib.request.Request("https://api.koios.rest/api/v1/epoch_params?_epoch_no=677", headers={"User-Agent": "python-urllib", "accept": "application/json"})
    p = json.load(urllib.request.urlopen(r, timeout=30))[0]; p.pop("cost_models"); json.dump(p, open(F, "w"), indent=1)
p = json.load(open(F)); E = ROOTS["ledger"] + "/eras/"
so = {}  # tên trong JSON -> số hiệu; kỷ nguyên sau ghi đè kỷ nguyên trước
for k, t in (("shelley", "Shelley"), ("alonzo", "Alonzo"), ("babbage", "Babbage"), ("conway", "Conway")):
    s = open(f"{E}{k}/impl/src/Cardano/Ledger/{t}/PParams.hs", encoding="utf8").read()
    for m in re.finditer(r'\{ ppName = "(\w+)"\n[^}]*?ppUpdate = (Nothing|Just \$ PParamUpdate (\d+))', s): so[m[1]] = m[3]
CP = open(f"{E}conway/impl/src/Cardano/Ledger/Conway/PParams.hs", encoding="utf8").read()
TRUONG = {m[1]: (m[2], m[3] == "SecurityGroup", CP[:m.start(1)].count("\n") + 1) for m in re.finditer(r"(cpp\w+) ::\s+!\(THKD \('PPGroups '(\w+) '(\w+)\)", CP)}
NH = {"NetworkGroup": "mạng", "EconomicGroup": "kinh tế", "TechnicalGroup": "kỹ thuật", "GovGroup": "quản trị"}
n = lambda k: f"{p[k]:,}".replace(",", "\\,") if isinstance(p[k], int) else str(p[k]).replace(".", "{,}")
ada = lambda k: f"{int(p[k]) // 10**6:,} ADA".replace(",", "\\,").replace(" ", "~")
nguyen = lambda k: f"{int(p[k]):,}".replace(",", "\\,")
# (tên JSON, trường của ConwayPParams, giá trị, ý nghĩa, mục)
B = [("txFeePerByte", "cppTxFeePerByte", nguyen("min_fee_a"), "Lovelace cho mỗi byte giao dịch, $a$", "sec:ch4-phi sec:ch4-dt-phi"),
 ("txFeeFixed", "cppTxFeeFixed", nguyen("min_fee_b"), "Phần phí cố định, lovelace, $b$", "sec:ch4-phi sec:ch4-dt-phi"),
 ("maxBlockBodySize", "cppMaxBBSize", nguyen("max_block_size"), "Kích thước thân khối tối đa, byte", "sec:ch4-mn-mempool"),
 ("maxTxSize", "cppMaxTxSize", nguyen("max_tx_size"), "Kích thước giao dịch tối đa, byte", "sec:ch4-dt-utxo"),
 ("maxBlockHeaderSize", "cppMaxBHSize", nguyen("max_bh_size"), "Kích thước header tối đa, byte", "sec:ch9-trang-thai"),
 ("stakeAddressDeposit", "cppKeyDeposit", ada("key_deposit"), "Tiền cọc của một tài khoản thưởng", "sec:ch12-uy-thac"),
 ("stakePoolDeposit", "cppPoolDeposit", ada("pool_deposit"), "Tiền cọc của một pool", "sec:ch12-uy-thac"),
 ("poolRetireMaxEpoch", "cppEMax", nguyen("max_epoch"), "Số epoch tối đa báo trước khi nghỉ hưu, $e_{\\max}$", "sec:ch12-dt-chung-chi"),
 ("stakePoolTargetNum", "cppNOpt", nguyen("optimal_pool_count"), "Số pool mục tiêu, $n_{\\mathrm{opt}}$", "sec:ch12-ham-thuong"),
 ("poolPledgeInfluence", "cppA0", n("influence"), "Ảnh hưởng của cam kết, $a_0$", "sec:ch12-ham-thuong"),
 ("monetaryExpansion", "cppRho", n("monetary_expand_rate"), "Tỷ lệ phát hành mỗi epoch, $\\rho$", "sec:ch12-quy"),
 ("treasuryCut", "cppTau", n("treasury_growth_rate"), "Phần vào ngân khố, $\\tau$", "sec:ch12-quy"),
 ("minPoolCost", "cppMinPoolCost", ada("min_pool_cost"), "Chi phí cố định tối thiểu của pool", "sec:ch12-dt-chung-chi"),
 ("utxoCostPerByte", "cppCoinsPerUTxOByte", nguyen("coins_per_utxo_size"), "Lovelace mỗi byte của đầu ra", "sec:ch3-dt-min-utxo"),
 ("costModels", "cppCostModels", "ba bảng", "Mô hình chi phí của PlutusV1, V2, V3", "sec:ch5-chi-phi-lt sec:ch5-mn-chi-phi"),
 ("executionUnitPrices", "cppPrices", f"{n('price_mem')}; {{MU}}", "Giá một đơn vị bộ nhớ; một bước", "sec:ch5-chi-phi-lt"),
 ("maxTxExecutionUnits", "cppMaxTxExUnits", f"{nguyen('max_tx_ex_mem')}; {{TX}}", "Bộ nhớ; bước của một giao dịch", "sec:ch5-chi-phi-lt"),
 ("maxBlockExecutionUnits", "cppMaxBlockExUnits", f"{nguyen('max_block_ex_mem')}; {{BL}}", "Bộ nhớ; bước của một khối", "sec:ch6-the-chap-lt"),
 ("maxValueSize", "cppMaxValSize", nguyen("max_val_size"), "Kích thước giá trị của một đầu ra, byte", "sec:ch3-dt-min-utxo"),
 ("collateralPercentage", "cppCollateralPercentage", nguyen("collateral_percent") + "\\%", "Thế chấp tối thiểu theo phí", "sec:ch6-the-chap-lt"),
 ("maxCollateralInputs", "cppMaxCollateralInputs", nguyen("max_collateral_inputs"), "Số đầu vào thế chấp tối đa", "sec:ch6-dt-the-chap"),
 ("poolVotingThresholds", "cppPoolVotingThresholds", "năm ngưỡng", "Ngưỡng phiếu của pool", "sec:ch13-hanh-dong"),
 ("dRepVotingThresholds", "cppDRepVotingThresholds", "mười ngưỡng", "Ngưỡng phiếu của DRep", "sec:ch13-hanh-dong"),
 ("committeeMinSize", "cppCommitteeMinSize", nguyen("committee_min_size"), "Số ủy viên tối thiểu", "sec:ch13-dt-ratify"),
 ("committeeMaxTermLength", "cppCommitteeMaxTermLength", nguyen("committee_max_term_length") + " epoch", "Nhiệm kỳ ủy viên tối đa", "sec:ch13-dt-ratify"),
 ("govActionLifetime", "cppGovActionLifetime", nguyen("gov_action_lifetime") + " epoch", "Thời hạn của một đề xuất, $L$", "sec:ch13-vong-doi"),
 ("govActionDeposit", "cppGovActionDeposit", ada("gov_action_deposit"), "Tiền cọc của một đề xuất", "sec:ch13-vong-doi"),
 ("dRepDeposit", "cppDRepDeposit", ada("drep_deposit"), "Tiền cọc của một DRep", "sec:ch13-ba-co-quan"),
 ("dRepActivity", "cppDRepActivity", nguyen("drep_activity") + " epoch", "Thời hạn hoạt động của DRep", "sec:ch13-dt-han"),
 ("minFeeRefScriptCostPerByte", "cppMinFeeRefScriptCostPerByte", n("min_fee_ref_script_cost_per_byte"), "Lovelace mỗi byte kịch bản tham chiếu, bậc đầu", "sec:ch4-dt-phi")]
MU = lambda x: f"${x:.2e}".split("e")[0].replace(".", "{,}") + "\\cdot 10^{" + str(int(f"{x:.2e}".split("e")[1])) + "}$"
nhan = {x for t in [open(f"chapters/ch{c}/main.tex", encoding="utf8").read() for c in range(1, 15)] for x in re.findall(r"\\label\{([^}]*)\}", t)}
assert set(TRUONG) == {b[1] for b in B}, set(TRUONG) ^ {b[1] for b in B}
ra = ["% Sinh tự động bởi code/phuluc/tham_so.py; không sửa bằng tay."]
for t, tr, gt, y, ms in B:
    gt = gt.replace("{MU}", MU(p["price_step"])).replace("{TX}", MU(int(p["max_tx_ex_steps"]))).replace("{BL}", MU(int(p["max_block_ex_steps"])))
    for m in ms.split():
        if m not in nhan: print("THIẾU NHÃN", t, m)
    g, a, d = TRUONG[tr]; ra.append(f"{so[t]} & \\malk{{ledger}}{{eras/conway/impl/src/Cardano/Ledger/Conway/PParams.hs}}{{{d}}}{{\\texttt{{{ngat(t)}}}}} & {gt} & {NH[g]}{'*' if a else ''} & {y} & {cac_ref(ms.split()) or '--'} \\\\")
open("chapters/phuluc-d/thamso.tex", "w", encoding="utf8").write("\n".join(ra) + "\n"); print(len(B), "tham số; không cập nhật được:", [k for k, v in so.items() if v is None])
