use aiken/builtin
use aiken/cbor
use aiken/collection/dict
use aiken/collection/list
use aiken/crypto
use cardano/address.{Script}
use cardano/assets.{PolicyId}
use cardano/transaction.{
  InlineDatum, Input, Output, OutputReference, Transaction,
}
use don.{
  ChoGiao, DaGiao, Don, Giao, HanhDong, HetKiem, Huy, KhieuNai, Nhan, PhanXu,
  TraLai, TranhChap,
}
use luat

pub type DucDot {
  /// Mở một đơn, tiêu đầu ra hạt giống `hat`.
  Mo { hat: OutputReference }
  /// Đốt token của các đơn kết thúc trong giao dịch.
  Dong
}

/// Điều kiện của một đơn mới, kiểm một lần khi đúc token.
fn moi_hop_le(o: Output) -> Bool {
  expect InlineDatum(d) = o.datum
  expect don: Don = d
  let la_khoa = fn(k) { builtin.length_of_bytearray(k) == 28 }
  and {
    don.trang_thai == ChoGiao,
    don.thoi_kiem > 0,
    la_khoa(don.mua),
    la_khoa(don.ban),
    la_khoa(don.trong_tai),
    don.trong_tai != don.mua,
    don.trong_tai != don.ban,
    list.length(assets.policies(o.value)) == 2,
    o.reference_script == None,
  }
}

/// Ký quỹ có token chứng nhận: mint kiểm trạng thái đầu, spend giữ token đi cùng đơn cho tới khi đốt.
validator chung_nhan {
  mint(viec: DucDot, minh: PolicyId, gd: Transaction) {
    let doi = dict.to_pairs(assets.tokens(gd.mint, minh))
    when viec is {
      Mo { hat } -> {
        let ten = crypto.blake2b_256(cbor.serialise(hat))
        expect
          list.any(gd.inputs, fn(i: Input) { i.output_reference == hat })
        expect [o] =
          list.filter(
            gd.outputs,
            fn(o) { o.address.payment_credential == Script(minh) },
          )
        and {
          doi == [Pair(ten, 1)],
          assets.quantity_of(o.value, minh, ten) == 1,
          moi_hop_le(o),
        }
      }
      Dong -> list.all(doi, fn(p) { p.2nd < 0 })
    }
  }

  spend(
    so: Option<Don>,
    hanh_dong: HanhDong,
    minh: OutputReference,
    gd: Transaction,
  ) {
    expect Some(don) = so
    let Transaction { inputs, outputs, validity_range, extra_signatories, .. } = gd
    let vao = luat.dau_vao(inputs, minh)
    expect Script(ma) = vao.output.address.payment_credential
    expect [Pair(ten, 1)] = dict.to_pairs(assets.tokens(vao.output.value, ma))
    let ky = fn(ai) { list.has(extra_signatories, ai) }
    // Kết thúc: đốt token, trả phần còn lại của giá trị.
    let tra =
      fn(ai) {
        let con_lai = assets.add(vao.output.value, ma, ten, -1)
        and {
          assets.quantity_of(gd.mint, ma, ten) == -1,
          luat.co_khoan_tra(
            outputs,
            ai,
            Input { ..vao, output: Output { ..vao.output, value: con_lai } },
          ),
        }
      }
    let sang =
      fn(moi) {
        luat.tiep_noi(inputs, outputs, vao, Don { ..don, trang_thai: moi })
      }

    when hanh_dong is {
      Giao -> {
        expect ChoGiao = don.trang_thai
        let t = luat.khong_muon_hon(validity_range)
        and {
          ky(don.ban),
          t <= don.han_giao,
          sang(DaGiao { han_kiem: t + don.thoi_kiem }),
        }
      }
      Nhan -> ky(don.mua) && tra(don.ban)
      TraLai -> ky(don.ban) && tra(don.mua)
      Huy -> {
        expect ChoGiao = don.trang_thai
        luat.khong_som_hon(validity_range) > don.han_giao && tra(don.mua)
      }
      KhieuNai -> {
        expect DaGiao { han_kiem } = don.trang_thai
        and {
          ky(don.mua),
          luat.khong_muon_hon(validity_range) <= han_kiem,
          sang(TranhChap),
        }
      }
      HetKiem -> {
        expect DaGiao { han_kiem } = don.trang_thai
        luat.khong_som_hon(validity_range) > han_kiem && tra(don.ban)
      }
      PhanXu { cho_ban } -> {
        expect TranhChap = don.trang_thai
        ky(don.trong_tai) && tra(
          if cho_ban {
            don.ban
          } else {
            don.mua
          },
        )
      }
    }
  }

  else(_) {
    fail
  }
}
