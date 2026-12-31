use aiken/collection/dict
use aiken/collection/list
use cardano/address.{Script}
use cardano/assets.{PolicyId}
use cardano/transaction.{
  InlineDatum, Input, OutputReference, Transaction, find_input,
}

/// Tên của token nhận diện bộ đếm.
const ten = "DEM"

validator bo_dem(hat_giong: OutputReference) {
  mint(_redeemer: Data, chinh_sach: PolicyId, tx: Transaction) {
    // Tiêu đầu ra hat_giong: điều kiện chỉ thỏa được một lần trên cả chuỗi.
    expect
      list.any(tx.inputs, fn(i: Input) { i.output_reference == hat_giong })
    // Đúng một token, nằm ở địa chỉ của chính kịch bản, trạng thái đầu bằng 0.
    expect
      dict.to_pairs(assets.tokens(tx.mint, chinh_sach)) == [Pair(ten, 1)]
    expect [ra] =
      list.filter(
        tx.outputs,
        fn(o) { o.address.payment_credential == Script(chinh_sach) },
      )
    and {
      assets.quantity_of(ra.value, chinh_sach, ten) == 1,
      ra.datum == InlineDatum(0),
    }
  }

  spend(
    trang_thai: Option<Int>,
    _redeemer: Data,
    vao: OutputReference,
    tx: Transaction,
  ) {
    expect Some(n) = trang_thai
    expect Some(i) = find_input(tx.inputs, vao)
    // Tính liên tục: đúng một đầu ra trở lại cùng địa chỉ, giữ nguyên giá trị.
    expect [ra] =
      list.filter(tx.outputs, fn(o) { o.address == i.output.address })
    expect Script(chinh_sach) = i.output.address.payment_credential
    and {
      assets.quantity_of(i.output.value, chinh_sach, ten) == 1,
      ra.value == i.output.value,
      ra.datum == InlineDatum(n + 1),
    }
  }

  else(_) {
    fail
  }
}
