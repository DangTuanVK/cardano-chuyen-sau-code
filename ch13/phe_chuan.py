"""Quy tắc RATIFY và ENACT của Conway viết lại bằng Python, theo Ratify.hs, Enact.hs, Governance/Internal.hs, Governance/DRepPulser.hs và Governance/Proposals.hs.
Đầu vào là trạng thái sổ cái (cardano-cli conway query ledger-state) đọc ngay sau ranh giới epoch, khi chưa có giao dịch nào của epoch mới; không dùng trường nextRatifyState."""
from fractions import Fraction as Q
UU_TIEN = ['NoConfidence', 'UpdateCommittee', 'NewConstitution', 'HardForkInitiation', 'ParameterChange', 'TreasuryWithdrawals', 'InfoAction']
HOAN = set(UU_TIEN[:4])                                                              # delayingAction
MUC_DICH = dict(NoConfidence='ủy ban', UpdateCommittee='ủy ban', NewConstitution='hiến pháp', HardForkInitiation='hard fork', ParameterChange='tham số')
# nhóm DRep của từng tham số và tập tham số liên quan an ninh (PParams.hs, data ConwayPParams)
NHOM = {**dict.fromkeys('maxBlockBodySize maxTxSize maxBlockHeaderSize maxValueSize maxTxExecutionUnits maxBlockExecutionUnits maxCollateralInputs'.split(), 'ppNetworkGroup'),
        **dict.fromkeys('txFeePerByte txFeeFixed stakeAddressDeposit stakePoolDeposit monetaryExpansion treasuryCut minPoolCost utxoCostPerByte executionUnitPrices minFeeRefScriptCostPerByte'.split(), 'ppEconomicGroup'),
        **dict.fromkeys('poolPledgeInfluence poolRetireMaxEpoch stakePoolTargetNum costModels collateralPercentage'.split(), 'ppTechnicalGroup'),
        **dict.fromkeys('poolVotingThresholds dRepVotingThresholds committeeMinSize committeeMaxTermLength govActionLifetime govActionDeposit dRepDeposit dRepActivity'.split(), 'ppGovGroup')}
AN_NINH = set('maxBlockBodySize maxTxSize maxBlockHeaderSize maxValueSize maxBlockExecutionUnits txFeePerByte txFeeFixed utxoCostPerByte govActionDeposit minFeeRefScriptCostPerByte'.split())
CO, KHONG, TRANG = 'VoteYes', 'VoteNo', 'Abstain'
KHONG_THE = None                                                                     # NoVotingThreshold: không ngưỡng nào đạt được

def phan(x): return x if isinstance(x, (int, Q)) else Q(x['numerator'], x['denominator']) if isinstance(x, dict) else Q(str(x))
def ty_le(a, b): return Q(a, b) if b else Q(0)                                       # %?

class Vao:
    """Phần của trạng thái sổ cái mà RATIFY đọc (RatifyEnv và EnactState ban đầu)."""
    def __init__(s, L, goc):
        t = L['stateBefore']; ls = t['esLState']; g = ls['utxoState']['ppups']; d = ls['delegationState']; v = d['vstate']; s.epoch = L['lastEpoch']
        s.hd = [doc(x) for x in g['proposals']]; s.goc = dict(goc); s.pp = g['currentPParams']; s.uy_ban = g['committee']; s.ngan_kho = int(t['esChainAccountState']['treasury'])
        s.nong = v['committeeState']['csCommitteeCreds']; s.han = {c: x['expiry'] for c, x in v['dreps'].items()}
        s.drep, s.pool, s.mac_dinh = phan_bo(L)

def doc(x):
    a = x['proposalProcedure']['govAction']; c = a.get('contents'); loai = a['tag']; truoc = None
    if loai in MUC_DICH: p = c if loai == 'NoConfidence' else c[0]; truoc = p and (p['txId'], p['govActionIx'])
    return dict(id=(x['actionId']['txId'], x['actionId']['govActionIx']), loai=loai, truoc=truoc, nd=c, uyban=x['committeeVotes'], drep=x['dRepVotes'], pool=x['stakePoolVotes'], han=x['expiresAfter'], tu=x['proposedIn'], coc=int(x['proposalProcedure']['deposit']), tra='keyHash-' + x['proposalProcedure']['returnAddr']['credential'].get('keyHash', ''))

def phan_bo(L):
    """computeDRepDistr: cổ phần theo DRep gồm đầu ra, số dư thưởng và cọc đề xuất; cổ phần theo pool là ảnh mark cộng cọc đề xuất. Kèm phiếu mặc định của pool."""
    t = L['stateBefore']; ls = t['esLState']; g = ls['utxoState']['ppups']; tk = ls['delegationState']['dstate']['accounts']; dreps = ls['delegationState']['vstate']['dreps']; ngay = ls['utxoState']['stake']['credentials']
    coc = {}
    for x in map(doc, g['proposals']): coc[x['tra']] = coc.get(x['tra'], 0) + x['coc']
    theo_drep, theo_pool = {}, {}
    for h, p in t['esSnapshots']['pstakeMark']['snapShot']['stakePoolsSnapShot'].items(): theo_pool[h] = int(p['stake'])
    for c, a in tk.items():
        d = ten_drep(a.get('drep'))
        if d and (d in ('abstain', 'noConfidence') or d in dreps): theo_drep[d] = theo_drep.get(d, 0) + int(ngay.get(c, 0)) + int(a['balance']) + coc.get(c, 0)
        if a.get('spool') in theo_pool: theo_pool[a['spool']] += coc.get(c, 0)
    md = {}
    for h, p in ls['delegationState']['pstate']['stakePools'].items():
        a = tk.get('keyHash-' + p['spsAccountId']['keyHash']); md[h] = ten_drep(a.get('drep')) if a else None
    return theo_drep, theo_pool, md
def ten_drep(d): return None if not d else {'drep-alwaysAbstain': 'abstain', 'drep-alwaysNoConfidence': 'noConfidence'}.get(d, d.replace('drep-', '', 1))

def dem_uy_ban(v, uy_ban, a):
    """committeeAcceptedRatio -> (có, mẫu số)"""
    co = mau = 0
    for lanh, han in uy_ban['members'].items():
        x = v.nong.get(lanh)
        if v.epoch > han or not x or x['tag'] != 'CommitteeHotCredential': continue
        p = a['uyban'].get(khoa_nong(x)); co += p == CO; mau += p != TRANG
    return co, mau
def khoa_nong(x): c = x['contents']; return c if isinstance(c, str) else next(k + '-' + h for k, h in c.items())
def hoat_dong(v, uy_ban): return sum(v.epoch <= han and v.nong.get(l, {}).get('tag') == 'CommitteeHotCredential' for l, han in uy_ban['members'].items())
def dem_drep(v, a):
    """dRepAcceptedRatio -> (có, mẫu số)"""
    co = mau = 0
    for d, n in v.drep.items():
        if d == 'abstain': continue
        if d == 'noConfidence': mau += n; co += n * (a['loai'] == 'NoConfidence'); continue
        if v.epoch > v.han[d]: continue
        p = a['drep'].get(d); co += n * (p == CO); mau += n * (p != TRANG)
    return co, mau
def dem_pool(v, a):
    """spoAcceptedRatio (sau giai đoạn khởi đầu) -> (có, mẫu số)"""
    co = trang = 0
    for h, n in v.pool.items():
        p = a['pool'].get(h)
        if p is None and a['loai'] != 'HardForkInitiation':
            p = {'abstain': TRANG, 'noConfidence': CO if a['loai'] == 'NoConfidence' else KHONG}.get(v.mac_dinh.get(h))
        co += n * (p == CO); trang += n * (p == TRANG)
    return co, sum(v.pool.values()) - trang

def nguong(v, a, uy_ban, pp):
    """(ngưỡng ủy ban, DRep, pool); 0: nhóm không bỏ phiếu, KHONG_THE: không thể đạt."""
    l = a['loai']; d, p = pp['dRepVotingThresholds'], pp['poolVotingThresholds']
    ub = 0 if l in ('NoConfidence', 'UpdateCommittee') else KHONG_THE if l == 'InfoAction' or uy_ban is None or hoat_dong(v, uy_ban) < pp['committeeMinSize'] else uy_ban['threshold']
    if l == 'InfoAction': dr, po = KHONG_THE, KHONG_THE
    elif l == 'NoConfidence': dr, po = d['motionNoConfidence'], p['motionNoConfidence']
    elif l == 'UpdateCommittee': k = 'committeeNormal' if uy_ban is not None else 'committeeNoConfidence'; dr, po = d[k], p[k]
    elif l == 'NewConstitution': dr, po = d['updateToConstitution'], 0
    elif l == 'HardForkInitiation': dr, po = d['hardForkInitiation'], p['hardForkInitiation']
    elif l == 'TreasuryWithdrawals': dr, po = d['treasuryWithdrawal'], 0
    else: ten = a['nd'][1]; dr = max(phan(d[NHOM[k]]) for k in ten); po = p['ppSecurityGroup'] if AN_NINH & set(ten) else 0
    return tuple(x if x is None else phan(x) for x in (ub, dr, po))

def phe_chuan(v):
    """RATIFY -> dict(duyet=[mã], het_han={mã}, hoan=bool, goc, uy_ban, pp, bang={mã: (tỷ lệ ba nhóm, ngưỡng ba nhóm, lý do không duyệt)})"""
    goc, uy_ban, pp, quy = dict(v.goc), v.uy_ban, dict(v.pp), v.ngan_kho; duyet, het, hoan, bang = [], set(), False, {}
    for a in sorted(v.hd, key=lambda a: UU_TIEN.index(a['loai'])):                   # reorderActions: sắp ổn định theo mức ưu tiên
        l = a['loai']; dem = (dem_uy_ban(v, uy_ban, a) if uy_ban else (0, 0), dem_drep(v, a), dem_pool(v, a)); ng = nguong(v, a, uy_ban, pp); tl = [ty_le(*x) for x in dem]; vi = []
        if l in MUC_DICH and a['truoc'] != goc.get(MUC_DICH[l]): vi.append('không nối vào gốc')
        if l == 'UpdateCommittee' and any(e > v.epoch + pp['committeeMaxTermLength'] for e in them_uy_ban(a).values()): vi.append('nhiệm kỳ quá dài')
        if hoan: vi.append('bị hoãn')
        if l == 'TreasuryWithdrawals' and tong_rut(a) > quy: vi.append('ngân khố không đủ')
        vi += [f'thiếu phiếu {n}' for n, t, x in zip(('ủy ban', 'DRep', 'pool'), tl, ng) if x is KHONG_THE or (x and t < x)]
        bang[a['id']] = (dem, ng, vi)
        if vi:
            if a['han'] < v.epoch: het.add(a['id'])
            continue
        duyet.append(a['id']); hoan = l in HOAN
        if l in MUC_DICH: goc[MUC_DICH[l]] = a['id']                                 # từ đây là ENACT
        if l == 'NoConfidence': uy_ban = None
        elif l == 'UpdateCommittee':
            cu = {k: e for k, e in (uy_ban or {'members': {}})['members'].items() if k not in {'keyHash-' + c['keyHash'] for c in a['nd'][1]}}; uy_ban = dict(members={**cu, **them_uy_ban(a)}, threshold=a['nd'][3])
        elif l == 'ParameterChange': pp.update(a['nd'][1])
        elif l == 'HardForkInitiation': pp['protocolVersion'] = a['nd'][1]
        elif l == 'TreasuryWithdrawals': quy -= tong_rut(a)
    return dict(duyet=duyet, het_han=het, hoan=hoan, goc=goc, uy_ban=uy_ban, pp=pp, bang=bang)
def them_uy_ban(a): return a['nd'][2]
def tong_rut(a): return sum(n for _, n in a['nd'][0])

def sau_ranh_gioi(hd, kq):
    """proposalsApplyEnactment: các đề xuất còn lại sau khi bỏ hành động hết hạn cùng hậu duệ, hành động được duyệt, và anh em cùng hậu duệ của chúng. -> (còn, {mã: lý do rời})"""
    con = {a['id']: a for a in hd}; roi = {}
    def bo(i, ly):
        if i in con: a = con.pop(i); roi[i] = ly; [bo(j, ly) for j, b in list(con.items()) if b['truoc'] == i and cung(a, b)]
    for i in kq['het_han']: bo(i, 'hết hạn')
    for i in kq['duyet']:
        a = con.pop(i); roi[i] = 'thi hành'
        if a['loai'] in MUC_DICH: [bo(j, 'bị thay') for j, b in list(con.items()) if cung(a, b) and b['truoc'] == a['truoc']]
    return list(con), roi
def cung(a, b): return a['loai'] in MUC_DICH and MUC_DICH[a['loai']] == MUC_DICH.get(b['loai'])
