use aiken/collection/list
use aiken/crypto.{VerificationKeyHash}
use cardano/address
use cardano/assets
use cardano/transaction.{InlineDatum, OutputReference, Transaction}
use luat

/// Món hàng rao bán: ai trả đủ giá cho người bán thì lấy được đầu ra.
pub type Hang {
  nguoi_ban: VerificationKeyHash,
  gia: Int,
}

/// Chợ tối giản. Tham số gan_nhan chọn bản có hay không kiểm nhãn của khoản trả.
validator cho(gan_nhan: Bool) {
  spend(
    so: Option<Hang>,
    _hanh_dong: Data,
    minh: OutputReference,
    gd: Transaction,
  ) {
    expect Some(hang) = so
    let noi = luat.dau_vao(gd.inputs, minh).output.address
    // Mỗi giao dịch chỉ mua một món.
    expect [_] = list.filter(gd.inputs, fn(i) { i.output.address == noi })
    list.any(
      gd.outputs,
      fn(o) {
        and {
          o.address == address.from_verification_key(hang.nguoi_ban),
          assets.lovelace_of(o.value) >= hang.gia,
          !gan_nhan || o.datum == InlineDatum(minh),
        }
      },
    )
  }

  else(_) {
    fail
  }
}
