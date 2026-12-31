use aiken/collection/pairs
use cardano/governance.{
  ProposalProcedure, ProtocolParameters, TreasuryWithdrawal,
}
use cardano/governance/protocol_parameters.{desired_number_of_stake_pools}

const n_opt_min = 5

const n_opt_max = 50

/// 5000 ADA cho mỗi đề xuất
const chi_max = 5_000_000_000

validator hang_rao {
  propose(_redeemer: Data, de_xuat: ProposalProcedure, _self: Data) {
    when de_xuat.governance_action is {
      ProtocolParameters { new_parameters, .. } ->
        when desired_number_of_stake_pools(new_parameters) is {
          Some(n) -> n_opt_min <= n && n <= n_opt_max
          None -> True
        }
      TreasuryWithdrawal { beneficiaries, .. } ->
        pairs.foldr(beneficiaries, 0, fn(_, so_tien, tong) { so_tien + tong }) <= chi_max
      _ -> False
    }
  }

  else(_) {
    fail
  }
}
