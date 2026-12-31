/// Một kịch bản cho hai mục đích, theo CIP-0069.
validator can_bac_hai {
  spend(so: Option<Int>, can: Int, _vao: Data, _gd: Data) {
    when so is {
      Some(n) -> can * can == n
      // Đầu ra gửi tới mà quên datum: vẫn lấy lại được bằng redeemer 0.
      None -> can == 0
    }
  }

  mint(can: Int, _chinh_sach: Data, _gd: Data) {
    can > 0
  }

  else(_) {
    fail
  }
}
