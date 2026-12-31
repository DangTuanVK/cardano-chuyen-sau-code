use aiken/collection/pairs
use cardano/address.{Credential}
use cardano/transaction.{
  InlineDatum, Input, Output, OutputReference, Transaction,
}
use don.{ChoGiao, DaGiao, Don, TranhChap}
use luat

/// Trả hàng loạt các đơn đã quá hạn. Nhánh spend chỉ kiểm rằng nhánh withdraw của cùng kịch bản
/// có chạy trong giao dịch; nhánh withdraw duyệt mọi đơn đúng một lần.
validator gom {
  spend(
    _so: Option<Data>,
    _hanh_dong: Data,
    minh: OutputReference,
    gd: Transaction,
  ) {
    let vao = luat.dau_vao(gd.inputs, minh)
    pairs.has_key(gd.withdrawals, vao.output.address.payment_credential)
  }

  withdraw(_hanh_dong: Data, minh: Credential, gd: Transaction) {
    duyet(gd.inputs, gd.outputs, minh, luat.khong_som_hon(gd.validity_range))
  }

  else(_) {
    fail
  }
}

/// Đơn thứ i trong danh sách đầu vào ứng với đầu ra thứ i.
fn duyet(vao: List<Input>, ra: List<Output>, minh: Credential, t: Int) -> Bool {
  when vao is {
    [] -> True
    [i, ..vao_con] ->
      if i.output.address.payment_credential == minh {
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
          duyet(vao_con, ra_con, minh, t),
        }
      } else {
        duyet(vao_con, ra, minh, t)
      }
  }
}
