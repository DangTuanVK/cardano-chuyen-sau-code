//// Dữ liệu mẫu cho kiểm thử: đơn hàng, khóa và giao dịch đúng cho từng hành động.

use aiken/interval
use cardano/address
use cardano/assets
use cardano/transaction.{
  InlineDatum, Input, NoDatum, Output, OutputReference, Transaction, placeholder,
}
use don.{
  ChoGiao, DaGiao, Don, Giao, HanhDong, HetKiem, Huy, KhieuNai, Nhan, PhanXu,
  TraLai, TrangThai, TranhChap,
}

pub const an = #"aa000000000000000000000000000000000000000000000000000000"

pub const binh = #"bb000000000000000000000000000000000000000000000000000000"

pub const chi = #"cc000000000000000000000000000000000000000000000000000000"

pub const ma_kich_ban =
  #"5c000000000000000000000000000000000000000000000000000000"

pub const han_giao = 1000

pub const thoi_kiem = 500

pub const han_kiem = 1300

pub fn don(trang_thai: TrangThai) -> Don {
  Don { mua: an, ban: binh, trong_tai: chi, han_giao, thoi_kiem, trang_thai }
}

pub fn tham_chieu(i: Int) -> OutputReference {
  OutputReference {
    transaction_id: #"0101010101010101010101010101010101010101010101010101010101010101",
    output_index: i,
  }
}

pub fn gia_tri(n: Int) -> assets.Assets {
  assets.from_lovelace(n * 1_000_000)
}

pub fn khoa(o: Don, n: Int) -> Output {
  Output {
    address: address.from_script(ma_kich_ban),
    value: gia_tri(n),
    datum: InlineDatum(o),
    reference_script: None,
  }
}

pub fn vao(i: Int, o: Output) -> Input {
  Input { output_reference: tham_chieu(i), output: o }
}

/// Khoản trả cho khóa ai, gắn nhãn tham chiếu của đầu vào thứ i.
pub fn tra(ai: ByteArray, n: Int, i: Int) -> Output {
  Output {
    address: address.from_verification_key(ai),
    value: gia_tri(n),
    datum: InlineDatum(tham_chieu(i)),
    reference_script: None,
  }
}

/// Đầu ra thường của ví.
pub fn vi(ai: ByteArray, n: Int) -> Output {
  Output {
    address: address.from_verification_key(ai),
    value: gia_tri(n),
    datum: NoDatum,
    reference_script: None,
  }
}

/// Khoảng hiệu lực [a; b).
pub fn tu_den(a: Int, b: Int) -> transaction.ValidityRange {
  interval.intersection(interval.after(a), interval.entirely_before(b))
}

/// Trạng thái xuất phát hợp lệ của một hành động.
pub fn truoc(hd: HanhDong) -> TrangThai {
  when hd is {
    Giao | Huy | Nhan | TraLai -> ChoGiao
    KhieuNai | HetKiem -> DaGiao { han_kiem }
    PhanXu { .. } -> TranhChap
  }
}

/// Giao dịch đúng, thực hiện hành động hd trên đơn 50 ADA ở đầu vào 0.
pub fn gd_dung(hd: HanhDong) -> Transaction {
  let goc = Transaction {
    ..placeholder,
    inputs: [vao(0, khoa(don(truoc(hd)), 50))],
    validity_range: tu_den(700, 800),
  }
  when hd is {
    Giao ->
      Transaction {
        ..goc,
        extra_signatories: [binh],
        outputs: [khoa(don(DaGiao { han_kiem }), 50)],
      }
    Nhan ->
      Transaction {
        ..goc,
        extra_signatories: [an],
        outputs: [tra(binh, 50, 0)],
      }
    TraLai ->
      Transaction {
        ..goc,
        extra_signatories: [binh],
        outputs: [tra(an, 50, 0)],
      }
    Huy ->
      Transaction {
        ..goc,
        validity_range: tu_den(1001, 1100),
        outputs: [tra(an, 50, 0)],
      }
    KhieuNai ->
      Transaction {
        ..goc,
        extra_signatories: [an],
        outputs: [khoa(don(TranhChap), 50)],
      }
    HetKiem ->
      Transaction {
        ..goc,
        validity_range: tu_den(1301, 1400),
        outputs: [tra(binh, 50, 0)],
      }
    PhanXu { cho_ban } ->
      Transaction {
        ..goc,
        extra_signatories: [chi],
        outputs: [
          tra(
            if cho_ban {
              binh
            } else {
              an
            },
            50,
            0,
          ),
        ],
      }
  }
}
