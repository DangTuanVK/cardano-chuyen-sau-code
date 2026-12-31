"""Phần dùng chung của các chương trình chương 6: kịch bản căn bậc hai đã biên dịch, đầu ra để thử, gửi giao dịch và đọc trả lời của nút."""
import json, os, re, sys
G = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [G, G + '/../thuvien', G + '/../ch05']
import bech32, cbor, uplc
from gd import H, h224, hat, tap, vao, goi, ma_gd, ghi_tep, gon
from plutus import kb, bam_kb, dc_kb, goi_kb, toan_ven, phi_kb, tai_dung, doi_so
from mang import Mang, Loi

CBH = (3, bytes.fromhex(json.load(open(G + '/kich-ban/plutus.json'))['validators'][0]['compiledCode']))   # kich-ban/validators/can_bac_hai.ak
DU = [200000, 100000000]                                                       # đơn vị thực thi khai báo: [mem, cpu]
ADA = 1000000

TEN_LOI = """InsufficientCollateral NoCollateralInputs BadInputsUTxO TooManyCollateralInputs ScriptsNotPaidUTxO CollateralContainsNonADA IncorrectTotalCollateralField BabbageOutputTooSmallUTxO
ExUnitsTooBigUTxO FeeTooSmallUTxO ValueNotConservedUTxO OutsideForecast MissingRequiredDatums UnspendableUTxONoDatumHash NotAllowedSupplementalDatums MissingRedeemers ExtraRedeemers MissingScriptWitnessesUTXOW ScriptIntegrityHashMismatch
MalformedReferenceScripts MalformedScriptWitnesses ValidationTagMismatch PassedUnexpectedly FailedUnexpectedly CollectErrors NoRedeemer NoCostModel BadTranslation InlineDatumsNotSupported
RedeemerPointerPointsToNothing TreasuryDonationFieldNotSupported ReferenceInputsNotDisjointFromInputs TimeTranslationPastHorizon""".split()
def ten_loi(e):
    """Tên các lỗi trong trả lời của nút, theo thứ tự xuất hiện; bỏ phần diễn giải của máy Plutus."""
    e = re.sub(r'"(\\.|[^"\\])*"', '""', str(e)); return ' + '.join(dict.fromkeys(x for x in re.findall(r'[A-Z]\w+', e) if x in TEN_LOI)).replace('CollectErrors + ', 'CollectErrors: ').replace('BadTranslation + ', 'BadTranslation ').replace('ValidationTagMismatch + ', 'ValidationTagMismatch ')
def so_lieu(e, ten):
    """Phần số liệu đi kèm một lỗi."""
    t = gon(e).split(ten, 1); return re.sub(r'[()]|Mismatch |supplied: |:\| \[.*', '', t[1])[:70].strip() if len(t) > 1 else ''

class Ghi:
    """In ra màn hình và gom lại để ghi vào ket-qua/<tên>.txt."""
    def __init__(s, ten): s.ten, s.ds = ten, []
    def __call__(s, *a): x = ' '.join(map(str, a)); print(x, flush=True); s.ds.append(x)
    def luu(s): open(f'{G}/ket-qua/{s.ten}.txt', 'w', encoding='utf-8').write('\n'.join(s.ds) + '\n')

class Ban:
    """Mạng cục bộ kèm địa chỉ, khóa, mô hình chi phí và một giao dịch chuẩn bị sẵn các đầu ra."""
    def __init__(s, m):
        s.m, s.an, s.k = m, bech32.giai(m.vi[1])[1], hat(m.khoa(1)); s.pp = m.cli('conway', 'query', 'protocol-parameters', js=True); s.mh = s.pp['costModels']
    def chuan_bi(s, ra):
        e = s.m.tien(1); A = s.m.utxo(e)[e]['value']['lovelace']; F = 400000
        tong = sum(o[1] if isinstance(o[1], int) else o[1][0] for o in ra)
        t = goi({0: tap([vao(e)]), 1: ra + [[s.an, A - tong - F]], 2: F}, [s.k]); s.m.gui(ghi_tep(t, s.m.d + '/chuan-bi'), ma_gd(t)); return ma_gd(t)
    def gui(s, t, cho=False):
        """Gửi; trả về None nếu bộ nhớ chờ nhận, chuỗi lỗi đầy đủ nếu từ chối."""
        f = ghi_tep(t, s.m.d + '/thu')
        try: s.m.gui(f, ma_gd(t)) if cho else s.m.tx('submit', '--tx-file', f)
        except Loi as e: return str(e)

def pid_nut(m):
    """PID của cardano-node thuộc đúng mạng m."""
    import subprocess; return subprocess.run(['pgrep', '-f', 'cardano-node run .*' + re.escape(m.d)], capture_output=True, text=True).stdout.split()[0]
