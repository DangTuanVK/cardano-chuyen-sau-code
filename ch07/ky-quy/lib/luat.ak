//// Các phép kiểm dùng lại được: chữ ký, thời gian, khoản trả và đầu ra tiếp nối.

use aiken/collection/list
use aiken/crypto.{VerificationKeyHash}
use aiken/interval.{Finite}
use cardano/address
use cardano/transaction.{
  InlineDatum, Input, Output, OutputReference, ValidityRange,
}

/// Mốc thời gian mà giao dịch chắc chắn chưa vượt qua: cận trên của khoảng hiệu lực.
pub fn khong_muon_hon(khoang: ValidityRange) -> Int {
  expect Finite(t) = khoang.upper_bound.bound_type
  t
}

/// Mốc thời gian mà giao dịch chắc chắn đã đạt tới: cận dưới của khoảng hiệu lực.
pub fn khong_som_hon(khoang: ValidityRange) -> Int {
  expect Finite(t) = khoang.lower_bound.bound_type
  t
}

/// Có đầu ra trả toàn bộ giá trị của đầu vào `vao` cho khóa `ai`, gắn nhãn là tham chiếu của chính đầu vào đó.
pub fn co_khoan_tra(
  ra: List<Output>,
  ai: VerificationKeyHash,
  vao: Input,
) -> Bool {
  let dich = address.from_verification_key(ai)
  let nhan = InlineDatum(vao.output_reference)
  list.any(
    ra,
    fn(o) {
      o.datum == nhan && o.address == dich && o.value == vao.output.value
    },
  )
}

/// Đầu vào `vao` là đầu vào duy nhất ở địa chỉ này, và có đúng một đầu ra trở lại đó,
/// mang nguyên giá trị cùng datum `moi`.
pub fn tiep_noi(
  cac_vao: List<Input>,
  ra: List<Output>,
  vao: Input,
  moi: Data,
) -> Bool {
  let noi = vao.output.address
  expect [_] = list.filter(cac_vao, fn(i) { i.output.address == noi })
  expect [o] = list.filter(ra, fn(o) { o.address == noi })
  and {
    o.value == vao.output.value,
    o.datum == InlineDatum(moi),
    o.reference_script == None,
  }
}

/// Đầu vào có tham chiếu cho trước.
pub fn dau_vao(cac_vao: List<Input>, minh: OutputReference) -> Input {
  expect Some(vao) = transaction.find_input(cac_vao, minh)
  vao
}
