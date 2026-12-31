#!/usr/bin/env python3
"""Sinh bảng mã lỗi của Phụ lục D. Chạy từ thư mục gốc của sách:

    python3 code/phuluc/bang_loi.py        # ghi chapters/phuluc-d/loi-<quy tắc>.tex, in số liệu

Tên lỗi, thứ tự và số hiệu CBOR đọc từ khai báo data và thể hiện EncCBOR trong mã đã ghim; nghĩa viết tay ở NGHIA sau khi
đọc nơi phát ra lỗi. Dấu * : lỗi có xuất hiện trong một tệp ket-qua/ của sách. Dừng nếu một lỗi trong mã chưa có nghĩa."""
import glob, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kho import ROOTS, cac_muc, cac_ref, ngat
C = "eras/conway/impl/src/Cardano/Ledger/Conway/Rules/"
P = "ouroboros-consensus-protocol/src/ouroboros-consensus-protocol/Ouroboros/Consensus/Protocol/Praos.hs"
# khóa -> (kho, tệp, kiểu lỗi)
QT = {"LEDGER": ("ledger", C + "Ledger.hs", "ConwayLedgerPredFailure"), "UTXOW": ("ledger", C + "Utxow.hs", "ConwayUtxowPredFailure"),
      "UTXO": ("ledger", C + "Utxo.hs", "ConwayUtxoPredFailure"), "UTXOS": ("ledger", C + "Utxos.hs", "ConwayUtxosPredFailure"),
      "CERT": ("ledger", C + "Cert.hs", "ConwayCertPredFailure"), "DELEG": ("ledger", C + "Deleg.hs", "ConwayDelegPredFailure"),
      "POOL": ("ledger", "eras/shelley/impl/src/Cardano/Ledger/Shelley/Rules/Pool.hs", "ShelleyPoolPredFailure"),
      "GOVCERT": ("ledger", C + "GovCert.hs", "ConwayGovCertPredFailure"), "GOV": ("ledger", C + "Gov.hs", "ConwayGovPredFailure"),
      "BBODY": ("ledger", C + "Bbody.hs", "ConwayBbodyPredFailure"), "PRAOS": ("cons", P, "PraosValidationErr")}
BOC = "Bọc lỗi của quy tắc "
NGHIA = {
 "ConwayUtxowFailure": BOC + "\\texttt{UTXOW}", "ConwayCertsFailure": BOC + "\\texttt{CERTS}", "ConwayGovFailure": BOC + "\\texttt{GOV}",
 "ConwayWdrlNotDelegatedToDRep": "Rút thưởng từ tài khoản khóa công khai chưa ủy quyền cho DRep",
 "ConwayTreasuryValueMismatch": "Số dư ngân khố khai trong thân khác giá trị của sổ cái",
 "ConwayTxRefScriptsSizeTooBig": "Tổng kịch bản tham chiếu của giao dịch vượt 200~KiB",
 "ConwayMempoolFailure": "Lỗi riêng của mempool; ở giao thức 11 là khi mọi đầu vào đã tiêu",
 "ConwayWithdrawalsMissingAccounts": "Rút thưởng từ tài khoản chưa đăng ký", "ConwayIncompleteWithdrawals": "Số tiền rút khác số dư tài khoản",
 "UtxoFailure": BOC + "\\texttt{UTXO}", "InvalidWitnessesUTXOW": "Có chữ ký không kiểm được",
 "MissingVKeyWitnessesUTXOW": "Thiếu chữ ký của một khóa bắt buộc", "MissingScriptWitnessesUTXOW": "Thiếu kịch bản mà giao dịch cần",
 "ScriptWitnessNotValidatingUTXOW": "Kịch bản gốc cần dùng cho kết quả sai", "MissingTxBodyMetadataHash": "Có dữ liệu phụ, thân thiếu mã băm của dữ liệu phụ",
 "MissingTxMetadata": "Thân có mã băm, giao dịch thiếu dữ liệu phụ", "ConflictingMetadataHash": "Mã băm dữ liệu phụ trong thân sai",
 "InvalidMetadata": "Dữ liệu phụ sai khuôn dạng", "ExtraneousScriptWitnessesUTXOW": "Đính kèm kịch bản không cần tới hoặc đã có trong đầu ra được tham chiếu",
 "MissingRedeemers": "Thiếu redeemer cho một kịch bản Plutus", "MissingRequiredDatums": "Thiếu datum ứng với một mã băm datum của đầu vào",
 "NotAllowedSupplementalDatums": "Đính kèm datum không ứng với đầu vào, đầu ra hay đầu vào tham chiếu",
 "PPViewHashesDontMatch": "Mã toàn vẹn kịch bản sai, trước giao thức 11", "UnspendableUTxONoDatumHash": "Đầu vào khóa bằng kịch bản cần datum nhưng không có",
 "ExtraRedeemers": "Thừa redeemer", "MalformedScriptWitnesses": "Kịch bản Plutus đính kèm không giải mã được",
 "MalformedReferenceScripts": "Kịch bản đặt trong đầu ra mới không giải mã được", "ScriptIntegrityHashMismatch": "Mã toàn vẹn kịch bản sai, từ giao thức 11",
 "UtxosFailure": BOC + "\\texttt{UTXOS}", "BadInputsUTxO": "Đầu vào, đầu vào tham chiếu hoặc thế chấp không có trong tập UTXO",
 "OutsideValidityIntervalUTxO": "Slot hiện tại ngoài khoảng hiệu lực", "MaxTxSizeUTxO": "Giao dịch vượt \\texttt{maxTxSize}",
 "InputSetEmptyUTxO": "Tập đầu vào rỗng", "FeeTooSmallUTxO": "Phí nhỏ hơn mức tối thiểu", "ValueNotConservedUTxO": "Hai vế của phép bảo toàn giá trị khác nhau",
 "WrongNetwork": "Địa chỉ của đầu ra thuộc mạng khác", "WrongNetworkWithdrawal": "Tài khoản rút thưởng thuộc mạng khác",
 "OutputTooSmallUTxO": "Đầu ra nhỏ hơn min-UTXO; Conway phát lỗi 21 thay cho lỗi này", "OutputBootAddrAttrsTooBig": "Thuộc tính của địa chỉ Byron dài hơn 64~byte",
 "OutputTooBigUTxO": "Giá trị của đầu ra vượt \\texttt{maxValueSize}", "InsufficientCollateral": "Thế chấp nhỏ hơn tỷ lệ yêu cầu của phí",
 "ScriptsNotPaidUTxO": "Đầu vào thế chấp khóa bằng kịch bản", "ExUnitsTooBigUTxO": "Tổng đơn vị thực thi vượt giới hạn của giao dịch",
 "CollateralContainsNonADA": "Phần thế chấp bị thu có token khác ADA", "WrongNetworkInTxBody": "Trường 15 của thân ghi số hiệu mạng khác",
 "OutsideForecast": "Giao dịch có redeemer và cận trên của khoảng hiệu lực không đổi được sang giờ", "TooManyCollateralInputs": "Quá \\texttt{maxCollateralInputs} đầu vào thế chấp",
 "NoCollateralInputs": "Có redeemer nhưng không có thế chấp", "IncorrectTotalCollateralField": "Trường 17 khác số thế chấp tính được",
 "BabbageOutputTooSmallUTxO": "Đầu ra nhỏ hơn min-UTXO, kèm mức tối thiểu", "BabbageNonDisjointRefInputs": "Một đầu ra vừa bị tiêu vừa được tham chiếu; chỉ kiểm ở giao thức 9 và 10",
 "ValidationTagMismatch": "Cờ hợp lệ khác kết quả chạy kịch bản", "CollectErrors": "Không gom được đối số cho kịch bản: thiếu redeemer, kịch bản, mô hình chi phí, hoặc không dựng được ngữ cảnh",
 "DelegFailure": BOC + "\\texttt{DELEG}", "PoolFailure": BOC + "\\texttt{POOL}", "GovCertFailure": BOC + "\\texttt{GOVCERT}",
 "IncorrectDepositDELEG": "Tiền cọc hoặc tiền hoàn sai, trước giao thức 11", "DelegAccountAlreadyRegistered": "Tài khoản đã đăng ký",
 "StakeKeyNotRegisteredDELEG": "Hủy đăng ký hoặc ủy thác từ tài khoản chưa đăng ký", "StakeKeyHasNonZeroAccountBalanceDELEG": "Hủy đăng ký khi tài khoản còn số dư",
 "DelegateeDRepNotRegisteredDELEG": "Ủy quyền cho DRep chưa đăng ký", "DelegateeStakePoolNotRegisteredDELEG": "Ủy thác cho pool chưa đăng ký",
 "DepositIncorrectDELEG": "Tiền cọc khác \\texttt{stakeAddressDeposit}, từ giao thức 11", "RefundIncorrectDELEG": "Tiền hoàn khác khoản cọc đã nộp, từ giao thức 11",
 "StakePoolNotRegisteredOnKeyPOOL": "Cho nghỉ hưu một pool chưa đăng ký", "StakePoolRetirementWrongEpochPOOL": "Epoch nghỉ hưu ngoài khoảng cho phép",
 "StakePoolCostTooLowPOOL": "Chi phí cố định nhỏ hơn \\texttt{minPoolCost}", "WrongNetworkPOOL": "Tài khoản thưởng của pool thuộc mạng khác",
 "PoolMedataHashTooBig": "Mã băm mô tả pool dài hơn 32~byte", "VRFKeyHashAlreadyRegistered": "Khóa VRF đã được một pool đăng ký",
 "ConwayDRepAlreadyRegistered": "DRep đã đăng ký", "ConwayDRepNotRegistered": "Hủy hoặc cập nhật DRep chưa đăng ký", "ConwayDRepIncorrectDeposit": "Tiền cọc khác \\texttt{dRepDeposit}",
 "ConwayCommitteeHasPreviouslyResigned": "Ủy viên đã từ chức", "ConwayDRepIncorrectRefund": "Tiền hoàn khác khoản cọc đã nộp",
 "ConwayCommitteeIsUnknown": "Khóa lạnh không thuộc ủy ban hiện tại hay một đề xuất đổi ủy ban đang chờ",
 "GovActionsDoNotExist": "Bỏ phiếu cho đề xuất không có trong danh sách", "MalformedProposal": "Bản cập nhật tham số rỗng hoặc đặt giá trị bị cấm",
 "ProposalProcedureNetworkIdMismatch": "Tài khoản hoàn cọc thuộc mạng khác", "TreasuryWithdrawalsNetworkIdMismatch": "Tài khoản nhận tiền ngân khố thuộc mạng khác",
 "ProposalDepositIncorrect": "Tiền cọc khác \\texttt{govActionDeposit}", "DisallowedVoters": "Nhóm bỏ phiếu không có quyền với loại đề xuất",
 "ConflictingCommitteeUpdate": "Một ủy viên vừa bị loại vừa được thêm", "ExpirationEpochTooSmall": "Nhiệm kỳ của ủy viên mới đã hết",
 "InvalidPrevGovActionId": "Đề xuất trước cùng loại được chỉ tới không hợp lệ", "VotingOnExpiredGovAction": "Bỏ phiếu cho đề xuất hết hạn",
 "ProposalCantFollow": "Phiên bản giao thức đề xuất không nối tiếp phiên bản trước", "InvalidGuardrailsScriptHash": "Mã băm kịch bản hàng rào khác hiến pháp",
 "DisallowedProposalDuringBootstrap": "Loại đề xuất chưa được phép ở giao thức 9", "DisallowedVotesDuringBootstrap": "Phiếu chưa được phép ở giao thức 9",
 "VotersDoNotExist": "Người bỏ phiếu chưa đăng ký", "ZeroTreasuryWithdrawals": "Tổng tiền xin chi bằng 0",
 "ProposalReturnAccountDoesNotExist": "Tài khoản hoàn cọc chưa đăng ký", "TreasuryWithdrawalReturnAccountsDoNotExist": "Tài khoản nhận tiền ngân khố chưa đăng ký",
 "UnelectedCommitteeVoters": "Khóa nóng bỏ phiếu không ứng với thành viên nào trong danh sách ủy ban hiện hành",
 "WrongBlockBodySizeBBODY": "Kích thước thân khối khác số ghi trong header", "InvalidBodyHashBBODY": "Mã băm thân khối khác số ghi trong header",
 "LedgersFailure": BOC + "\\texttt{LEDGERS}", "TooManyExUnits": "Tổng đơn vị thực thi vượt giới hạn của khối",
 "BodyRefScriptsSizeTooBig": "Tổng kịch bản tham chiếu của khối vượt 1~MiB", "HeaderProtVerTooHigh": "Phiên bản giao thức trong header cao hơn phiên bản kế tiếp; chỉ kiểm trên mạng chính",
 "VRFKeyUnknown": "Bên tạo khối không có trong phân bố cổ phần", "VRFKeyWrongVRFKey": "Khóa VRF khác khóa pool đã đăng ký", "VRFKeyBadProof": "Chứng minh VRF sai",
 "VRFLeaderValueTooBig": "Giá trị VRF không dưới ngưỡng trúng quyền", "KESBeforeStartOCERT": "Chu kỳ KES hiện tại trước chu kỳ bắt đầu của chứng chỉ",
 "KESAfterEndOCERT": "Chứng chỉ vận hành hết hạn", "CounterTooSmallOCERT": "Bộ đếm chứng chỉ nhỏ hơn số đã thấy", "CounterOverIncrementedOCERT": "Bộ đếm chứng chỉ tăng quá 1",
 "InvalidSignatureOCERT": "Chữ ký của khóa lạnh trên chứng chỉ sai", "InvalidKesSignatureOCERT": "Chữ ký KES trên header sai", "NoCounterForKeyHashOCERT": "Bên tạo khối không có bộ đếm và không có trong phân bố cổ phần"}


def khai_bao(kho, tep, kieu):
    """[(tên, dòng, số hiệu)] các phương án của kiểu lỗi, theo thứ tự khai báo."""
    L = open(f"{ROOTS[kho]}/{tep}", encoding="utf8").read().split("\n")
    i = next(n for n, d in enumerate(L) if d.startswith(f"data {kieu} ")); ra, moi = [], False
    for n in range(i + 1, len(L)):
        d = re.sub(r"--.*", "", L[n])
        if re.match(r"\s*deriving", d) or (d and not d[0].isspace()): break
        m = re.match(r"\s*[=|]\s*([A-Z]\w*)?", d)
        if m and m[1]: ra.append((m[1], n + 1)); moi = False
        elif m: moi = True                                     # dấu | đứng riêng, tên ở dòng sau phần chú thích
        elif moi and re.match(r"\s+[A-Z]\w*", d): ra.append((d.split()[0], n + 1)); moi = False
    s = "\n".join(L); so = {}
    for t, _ in ra:
        m = re.search(rf"Sum \(?{t}\b[^\n]*?\)?\s+(\d+)\b(?! ::)", s) or re.search(rf"^\s+{t}\b[^\n]*->\s*\n\s*encodeListLen \d+\s*<> encCBOR \((\d+) :: Word8\)", s, re.M)
        so[t] = m[1] if m else None
    return [(t, n, so[t]) for t, n in ra]


ds = [(m, d) for _, m, d, ma in cac_muc() if not ma]
kq = {p: open(p, encoding="utf8", errors="replace").read() for p in glob.glob("code/ch*/ket-qua/*.txt")}
tong = thay = nhac = 0; os.makedirs("chapters/phuluc-d", exist_ok=True)
for q, (kho, tep, kieu) in QT.items():
    ra = ["% Sinh tự động bởi code/phuluc/bang_loi.py; không sửa bằng tay."]
    for t, n, so in khai_bao(kho, tep, kieu):
        if t not in NGHIA: sys.exit(f"chưa có nghĩa: {q} {t}")
        if so is None and q != "PRAOS": sys.exit(f"không thấy số hiệu: {q} {t}")
        mau = re.compile(rf"(?<![A-Za-z]){t}(?![A-Za-z])")
        ms = list(dict.fromkeys(m for m, d in ds if mau.search(d.replace("\\allowbreak", "").replace(" ", " "))))
        co = any(mau.search(x) for x in kq.values()); tong += 1; thay += co; nhac += bool(ms)
        ra.append(f"{so or '--'} & \\malk{{{kho}}}{{{tep}}}{{{n}}}{{\\texttt{{{ngat(t)}}}}}{'*' if co else ''} & {NGHIA[t]} & {cac_ref(ms, 4) or '--'} \\\\")
    open(f"chapters/phuluc-d/loi-{q.lower()}.tex", "w", encoding="utf8").write("\n".join(ra) + "\n"); print(q, len(ra) - 1)
thua = set(NGHIA) - {t for q in QT.values() for t, _, _ in khai_bao(*q)}
s = f"{tong} lỗi; {thay} lỗi xuất hiện trong ket-qua/; {nhac} lỗi được nhắc tới trong các chương; tên thừa: {sorted(thua)}"
os.makedirs("code/phuluc/ket-qua", exist_ok=True); open("code/phuluc/ket-qua/bang_loi.txt", "w").write(s + "\n"); print(s)
