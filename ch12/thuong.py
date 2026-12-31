"""Công thức thưởng của sổ cái Shelley tới Conway, tính bằng phân số chính xác và làm tròn xuống ở đúng những chỗ mã Haskell làm tròn.
Dùng chung cho các chương trình của chương 12; tham chiếu: Rewards.hs, PulsingReward.hs, SnapShots.hs của cardano-ledger."""
from fractions import Fraction as Q
from math import floor

def cap_phat(du_tru, phi, khoi, khoi_ky_vong, rho, tau):
    """Bước đầu của startStep -> (dr1, dt1, R): lượng rút từ dự trữ, phần cho ngân khố, phần chia cho pool."""
    eta = Q(khoi, khoi_ky_vong)
    dr1 = floor(min(Q(1), eta) * rho * du_tru)
    quy = phi + dr1; dt1 = floor(tau * quy)
    return dr1, dt1, quy - dt1

def max_pool(a0, n_opt, R, sigma, s):
    """maxPool': thưởng tối đa của pool có cổ phần sigma và cam kết s (tính trên tổng cổ phần)."""
    z0 = Q(1, n_opt); x, p = min(sigma, z0), min(s, z0)
    return floor(R / (1 + a0) * (x + p * a0 * (x - p * (z0 - x) / z0) / z0))

def nguoi_dieu_hanh(f, c, m, s, sigma):
    """calcStakePoolOperatorReward; s là cổ phần của các chủ pool thật sự ủy thác vào pool."""
    return f if f <= c else c + floor((f - c) * (m + (1 - m) * s / sigma))

def thanh_vien(f, c, m, t, sigma):
    """calcStakePoolMemberReward."""
    return 0 if f <= c else floor((f - c) * (1 - m) * t / sigma)

def mot_pool(p, R, T, Ta, N, a0, n_opt):
    """p: dict có co_phan, cam_ket, chu (cổ phần của chủ pool), khoi, phi, bien. -> (thưởng tối đa, thưởng của pool, phần người điều hành)."""
    sigma, sa = Q(p['co_phan'], T), Q(p['co_phan'], Ta)
    toi_da = max_pool(a0, n_opt, R, sigma, Q(p['cam_ket'], T)) if p['cam_ket'] <= p['chu'] else 0
    f = floor(Q(p['khoi'], max(1, N)) / sa * toi_da) if sigma else 0
    return toi_da, f, nguoi_dieu_hanh(f, p['phi'], p['bien'], Q(p['chu'], T), sigma)
