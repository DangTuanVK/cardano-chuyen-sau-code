use aiken/collection/list
use cardano/transaction.{OutputReference, Transaction}
use don.{
  ChoGiao, DaGiao, Don, Giao, HanhDong, HetKiem, Huy, KhieuNai, Nhan, PhanXu,
  TraLai, TranhChap,
}
use luat

/// Ký quỹ ba bên. Mỗi đơn hàng là một đầu ra; datum giữ trạng thái của đơn.
validator ky_quy {
  spend(
    so: Option<Don>,
    hanh_dong: HanhDong,
    minh: OutputReference,
    gd: Transaction,
  ) {
    expect Some(don) = so
    let Transaction { inputs, outputs, validity_range, extra_signatories, .. } = gd
    let vao = luat.dau_vao(inputs, minh)
    let ky = fn(ai) { list.has(extra_signatories, ai) }
    let tra = fn(ai) { luat.co_khoan_tra(outputs, ai, vao) }
    let sang = fn(moi) {
      luat.tiep_noi(inputs, outputs, vao, Don { ..don, trang_thai: moi })
    }

    when hanh_dong is {
      Giao -> {
        expect ChoGiao = don.trang_thai
        let t = luat.khong_muon_hon(validity_range)
        and {
          ky(don.ban)?,
          (t <= don.han_giao)?,
          sang(DaGiao { han_kiem: t + don.thoi_kiem })?,
        }
      }
      Nhan -> ky(don.mua)? && tra(don.ban)?
      TraLai -> ky(don.ban)? && tra(don.mua)?
      Huy -> {
        expect ChoGiao = don.trang_thai
        (luat.khong_som_hon(validity_range) > don.han_giao)? && tra(don.mua)?
      }
      KhieuNai -> {
        expect DaGiao { han_kiem } = don.trang_thai
        and {
          ky(don.mua)?,
          (luat.khong_muon_hon(validity_range) <= han_kiem)?,
          sang(TranhChap)?,
        }
      }
      HetKiem -> {
        expect DaGiao { han_kiem } = don.trang_thai
        (luat.khong_som_hon(validity_range) > han_kiem)? && tra(don.ban)?
      }
      PhanXu { cho_ban } -> {
        expect TranhChap = don.trang_thai
        ky(don.trong_tai)? && tra(
          if cho_ban {
            don.ban
          } else {
            don.mua
          },
        )?
      }
    }
  }

  else(_) {
    fail
  }
}
