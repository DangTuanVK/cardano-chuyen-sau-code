//// Kiểm thử hợp đồng ký quỹ: ca mẫu, ca phải bị từ chối, và tính chất trên giao dịch ngẫu nhiên.

use aiken/collection/list
use cardano/address
use cardano/transaction.{InlineDatum, Input, Output, Transaction}
use don.{
  ChoGiao, DaGiao, Don, Giao, HanhDong, HetKiem, Huy, KhieuNai, Nhan, PhanXu,
  TraLai, TranhChap,
}
use ky_quy
use mau.{an, binh, chi}
use ngau_nhien.{duoi, map, va}

fn chay(hd: HanhDong, gd: Transaction) -> Bool {
  chay_o(hd, gd, 0)
}

/// Chạy nhánh spend cho đầu vào thứ i của giao dịch.
fn chay_o(hd: HanhDong, gd: Transaction, i: Int) -> Bool {
  expect Some(Input { output_reference, output }) = list.at(gd.inputs, i)
  expect InlineDatum(d) = output.datum
  expect o: Don = d
  ky_quy.ky_quy.spend(Some(o), hd, output_reference, gd)
}

// ---- Ca mẫu: một giao dịch đúng cho mỗi hành động

test giao() {
  chay(Giao, mau.gd_dung(Giao))
}

test nhan() {
  chay(Nhan, mau.gd_dung(Nhan))
}

test het_kiem() {
  chay(HetKiem, mau.gd_dung(HetKiem))
}

// ---- Ca phải bị từ chối

/// Hạn kiểm phải tính từ cận trên của khoảng hiệu lực, không phải cận dưới.
test giao_tinh_han_tu_can_duoi() fail {
  chay(
    Giao,
    Transaction {
      ..mau.gd_dung(Giao),
      outputs: [mau.khoa(mau.don(DaGiao { han_kiem: 700 + 500 }), 50)],
    },
  )
}

/// Hủy khi chỉ cận trên đã qua hạn giao.
test huy_khi_chua_chac_qua_han() fail {
  chay(
    Huy,
    Transaction { ..mau.gd_dung(Huy), validity_range: mau.tu_den(900, 1100) },
  )
}

fn hai_don(dau_ra: List<Output>) -> Transaction {
  Transaction {
    ..mau.gd_dung(Huy),
    inputs: [
      mau.vao(0, mau.khoa(mau.don(ChoGiao), 50)),
      mau.vao(1, mau.khoa(mau.don(ChoGiao), 50)),
    ],
    outputs: dau_ra,
  }
}

/// Hủy hai đơn giống nhau, chỉ trả một lần. Mọi kịch bản của giao dịch phải đạt.
test hai_don_mot_khoan_tra() fail {
  let gd = hai_don([mau.tra(an, 50, 0), mau.vi(chi, 50)])
  chay_o(Huy, gd, 0) && chay_o(Huy, gd, 1)
}

test hai_don_hai_khoan_tra() {
  let gd = hai_don([mau.tra(an, 50, 0), mau.tra(an, 50, 1)])
  chay_o(Huy, gd, 0) && chay_o(Huy, gd, 1)
}

/// Báo giao hai đơn giống nhau, chỉ tạo lại một đầu ra.
test hai_don_mot_dau_ra_tiep_noi() fail {
  let sau = mau.khoa(mau.don(DaGiao { han_kiem: mau.han_kiem }), 50)
  let gd = Transaction {
    ..hai_don([sau, mau.vi(binh, 50)]),
    validity_range: mau.tu_den(700, 800),
    extra_signatories: [binh],
  }
  chay_o(Giao, gd, 0) && chay_o(Giao, gd, 1)
}

// ---- Tính chất trên giao dịch ngẫu nhiên

fn hanh_dong() -> Fuzzer<HanhDong> {
  map(
    duoi(8),
    fn(n) {
      when n is {
        0 -> Giao
        1 -> Nhan
        2 -> TraLai
        3 -> Huy
        4 -> KhieuNai
        5 -> HetKiem
        6 -> PhanXu { cho_ban: True }
        _ -> PhanXu { cho_ban: False }
      }
    },
  )
}

/// Mọi hành động, chạy trên giao dịch đúng của chính nó, được nhận.
test dung_thi_nhan(hd via hanh_dong()) {
  chay(hd, mau.gd_dung(hd))
}

/// Một chỗ sửa làm giao dịch mất tính hợp lệ.
type Sua {
  BoChuKy
  GiaTri(Int)
  DiaChi(Int)
  DoiNhan(Int)
  UyThac(Int)
  KemKichBan
}

fn sua() -> Fuzzer<Sua> {
  map(
    va(duoi(6), duoi(50)),
    fn(x) {
      let (n, k) = x
      when n is {
        0 -> BoChuKy
        1 -> GiaTri(k)
        2 -> DiaChi(k)
        3 -> DoiNhan(k + 1)
        4 -> UyThac(k)
        _ -> KemKichBan
      }
    },
  )
}

fn ap(hd: HanhDong, s: Sua) -> Transaction {
  let gd = mau.gd_dung(hd)
  expect [o] = gd.outputs
  let con = fn(o2) { Transaction { ..gd, outputs: [o2, mau.vi(chi, 9)] } }
  when s is {
    BoChuKy -> Transaction { ..gd, extra_signatories: [] }
    GiaTri(k) -> con(Output { ..o, value: mau.gia_tri(k) })
    DiaChi(k) ->
      con(
        Output {
          ..o,
          address: address.from_verification_key(
            if k % 2 == 0 {
              chi
            } else {
              ""
            },
          ),
        },
      )
    DoiNhan(k) -> con(Output { ..o, datum: InlineDatum(mau.tham_chieu(k)) })
    UyThac(_) ->
      con(Output { ..o, address: address.with_delegation_key(o.address, chi) })
    KemKichBan -> con(Output { ..o, reference_script: Some(mau.ma_kich_ban) })
  }
}

/// Chỗ sửa có thật sự vi phạm quy tắc của hành động hay không.
fn vi_pham(hd: HanhDong, s: Sua) -> Bool {
  when s is {
    BoChuKy -> hd != Huy && hd != HetKiem
    KemKichBan -> hd == Giao || hd == KhieuNai
    _ -> True
  }
}

test sua_thi_tu_choi(x via va(hanh_dong(), sua())) {
  let (hd, s) = x
  let ket = chay_an_toan(hd, ap(hd, s))
  ket == !vi_pham(hd, s)
}

/// Các phép sửa của ap đều giữ đủ một đầu ra tiếp nối hoặc không, nên cần tính trước nhánh dừng của tiep_noi.
fn chay_an_toan(hd: HanhDong, gd: Transaction) -> Bool {
  let noi = address.from_script(mau.ma_kich_ban)
  let con_noi = list.any(gd.outputs, fn(o) { o.address == noi })
  if ( hd == Giao || hd == KhieuNai ) && !con_noi {
    False
  } else {
    chay(hd, gd)
  }
}

/// Ngoài trạng thái xuất phát, các hành động có điều kiện trạng thái đều bị từ chối.
test sai_trang_thai_huy() fail {
  chay(
    Huy,
    Transaction {
      ..mau.gd_dung(Huy),
      inputs: [mau.vao(0, mau.khoa(mau.don(TranhChap), 50))],
    },
  )
}

test sai_trang_thai_phan_xu() fail {
  chay(
    PhanXu { cho_ban: True },
    Transaction {
      ..mau.gd_dung(PhanXu { cho_ban: True }),
      inputs: [mau.vao(0, mau.khoa(mau.don(ChoGiao), 50))],
    },
  )
}

// ---- Hai ca bổ sung sau lượt kiểm thử đột biến thứ nhất

/// Khiếu nại khi chỉ cận dưới còn trong hạn kiểm.
test khieu_nai_khi_chua_chac_con_han() fail {
  chay(
    KhieuNai,
    Transaction {
      ..mau.gd_dung(KhieuNai),
      validity_range: mau.tu_den(1200, 1400),
    },
  )
}

/// Đầu ra tiếp nối giữ kịch bản nhưng gắn khóa ủy thác của người khác.
test chiem_quyen_uy_thac() fail {
  let gd = mau.gd_dung(Giao)
  expect [o] = gd.outputs
  chay(
    Giao,
    Transaction {
      ..gd,
      outputs: [
        Output { ..o, address: address.with_delegation_key(o.address, binh) },
      ],
    },
  )
}
