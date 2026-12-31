//// Tám ca ở đúng biên của bốn phép so thời gian: mỗi phép so một ca được nhận và một ca bị từ chối.

use cardano/transaction.{InlineDatum, Input, Transaction}
use don.{
  DaGiao, Don, Giao, HanhDong, HetKiem, Huy, KhieuNai, TranhChap,
}
use ky_quy
use mau.{han_giao, han_kiem, thoi_kiem}

fn chay(hd: HanhDong, gd: Transaction) -> Bool {
  expect [Input { output_reference, output }] = gd.inputs
  expect InlineDatum(d) = output.datum
  expect o: Don = d
  ky_quy.ky_quy.spend(Some(o), hd, output_reference, gd)
}

fn giao(u: Int) -> Bool {
  chay(
    Giao,
    Transaction {
      ..mau.gd_dung(Giao),
      validity_range: mau.tu_den(700, u),
      outputs: [mau.khoa(mau.don(DaGiao { han_kiem: u + thoi_kiem }), 50)],
    },
  )
}

fn khieu_nai(u: Int) -> Bool {
  chay(
    KhieuNai,
    Transaction {
      ..mau.gd_dung(KhieuNai),
      validity_range: mau.tu_den(700, u),
      outputs: [mau.khoa(mau.don(TranhChap), 50)],
    },
  )
}

fn huy(l: Int) -> Bool {
  chay(
    Huy,
    Transaction { ..mau.gd_dung(Huy), validity_range: mau.tu_den(l, l + 100) },
  )
}

fn het_kiem(l: Int) -> Bool {
  chay(
    HetKiem,
    Transaction {
      ..mau.gd_dung(HetKiem),
      validity_range: mau.tu_den(l, l + 100),
    },
  )
}

test giao_dung_han() {
  giao(han_giao)
}

test giao_qua_han_1ms() fail {
  giao(han_giao + 1)
}

test huy_dung_han() fail {
  huy(han_giao)
}

test huy_qua_han_1ms() {
  huy(han_giao + 1)
}

test khieu_nai_dung_han() {
  khieu_nai(han_kiem)
}

test khieu_nai_qua_han_1ms() fail {
  khieu_nai(han_kiem + 1)
}

test het_kiem_dung_han() fail {
  het_kiem(han_kiem)
}

test het_kiem_qua_han_1ms() {
  het_kiem(han_kiem + 1)
}
