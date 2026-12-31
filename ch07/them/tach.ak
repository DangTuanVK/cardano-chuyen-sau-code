use aiken/collection/pairs
use aiken/crypto.{ScriptHash}
use cardano/address.{Credential, Script}
use cardano/transaction.{
  InlineDatum, Input, Output, OutputReference, Transaction,
}
use don.{ChoGiao, DaGiao, Don, TranhChap}
use luat

/// Kịch bản khóa: chỉ kiểm rằng kịch bản duyệt có mã băm `ma` chạy trong giao dịch.
validator khoa(ma: ScriptHash) {
  spend(
    _so: Option<Data>,
    _hanh_dong: Data,
    _minh: OutputReference,
    gd: Transaction,
  ) {
    pairs.has_key(gd.withdrawals, Script(ma))
  }

  else(_) {
    fail
  }
}

/// Duyệt mọi đầu vào khóa bằng kịch bản, bất kể kịch bản nào.
validator duyet_het {
  withdraw(_hanh_dong: Data, _minh: Credential, gd: Transaction) {
    let t = luat.khong_som_hon(gd.validity_range)
    duyet(
      gd.inputs,
      gd.outputs,
      fn(c) {
        when c is {
          Script(_) -> True
          _ -> False
        }
      },
      t,
    )
  }

  else(_) {
    fail
  }
}

/// Bản HỞ: chỉ duyệt đầu vào của kịch bản ghi trong redeemer.
validator duyet_chon {
  withdraw(chon: Credential, _minh: Credential, gd: Transaction) {
    let t = luat.khong_som_hon(gd.validity_range)
    duyet(gd.inputs, gd.outputs, fn(c) { c == chon }, t)
  }

  else(_) {
    fail
  }
}

fn duyet(
  vao: List<Input>,
  ra: List<Output>,
  xet: fn(Credential) -> Bool,
  t: Int,
) -> Bool {
  when vao is {
    [] -> True
    [i, ..vao_con] ->
      if xet(i.output.address.payment_credential) {
        expect InlineDatum(d) = i.output.datum
        expect don: Don = d
        let (han, ai) = when don.trang_thai is {
          ChoGiao -> (don.han_giao, don.mua)
          DaGiao { han_kiem } -> (han_kiem, don.ban)
          TranhChap -> fail
        }
        expect [o, ..ra_con] = ra
        and {
          t > han,
          luat.co_khoan_tra([o], ai, i),
          duyet(vao_con, ra_con, xet, t),
        }
      } else {
        duyet(vao_con, ra, xet, t)
      }
  }
}
