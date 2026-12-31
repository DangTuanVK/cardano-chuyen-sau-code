//// Kiểu dữ liệu của hợp đồng ký quỹ: datum là đơn hàng, redeemer là hành động.

use aiken/crypto.{VerificationKeyHash}

pub type TrangThai {
  /// Bên mua đã nạp tiền, chờ bên bán giao hàng.
  ChoGiao
  /// Đã giao; bên mua được khiếu nại trước thời điểm han_kiem.
  DaGiao { han_kiem: Int }
  /// Đang tranh chấp, chờ trọng tài.
  TranhChap
}

/// Thời điểm tính bằng mili giây POSIX, khoảng thời gian tính bằng mili giây.
pub type Don {
  mua: VerificationKeyHash,
  ban: VerificationKeyHash,
  trong_tai: VerificationKeyHash,
  han_giao: Int,
  thoi_kiem: Int,
  trang_thai: TrangThai,
}

pub type HanhDong {
  /// Bên bán báo đã giao.
  Giao
  /// Bên mua chấp nhận, tiền về bên bán.
  Nhan
  /// Bên bán tự nguyện trả lại tiền.
  TraLai
  /// Quá hạn giao, tiền về bên mua.
  Huy
  /// Bên mua khiếu nại trong hạn kiểm hàng.
  KhieuNai
  /// Hết hạn kiểm hàng, tiền về bên bán.
  HetKiem
  /// Trọng tài quyết định bên nhận tiền.
  PhanXu { cho_ban: Bool }
}
