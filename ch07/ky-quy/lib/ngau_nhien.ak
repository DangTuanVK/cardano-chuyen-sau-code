//// Bộ sinh ngẫu nhiên tối thiểu cho kiểm thử theo tính chất.
//// Fuzzer<a> = fn(PRNG) -> Option<(PRNG, a)>; mỗi lựa chọn là một byte.

use aiken/builtin
use aiken/crypto

/// Một byte: lấy từ hạt giống khi sinh mới, đọc lại từ dãy lựa chọn khi rút gọn.
pub fn byte() -> Fuzzer<Int> {
  fn(prng) {
    when prng is {
      Seeded { seed, choices } -> {
        let b = builtin.index_bytearray(seed, 0)
        Some(
          (
            Seeded {
              seed: crypto.blake2b_256(seed),
              choices: builtin.cons_bytearray(b, choices),
            },
            b,
          ),
        )
      }
      Replayed { cursor, choices } ->
        if cursor >= 1 {
          let cursor = cursor - 1
          Some(
            (
              Replayed { cursor, choices },
              builtin.index_bytearray(choices, cursor),
            ),
          )
        } else {
          None
        }
    }
  }
}

pub fn map(f: Fuzzer<a>, g: fn(a) -> b) -> Fuzzer<b> {
  fn(prng) {
    when f(prng) is {
      Some((p, a)) -> Some((p, g(a)))
      None -> None
    }
  }
}

pub fn va(f: Fuzzer<a>, g: Fuzzer<b>) -> Fuzzer<(a, b)> {
  fn(prng) {
    when f(prng) is {
      Some((p, a)) ->
        when g(p) is {
          Some((q, b)) -> Some((q, (a, b)))
          None -> None
        }
      None -> None
    }
  }
}

/// Số nguyên trong [0; n), n <= 256.
pub fn duoi(n: Int) -> Fuzzer<Int> {
  map(byte(), fn(b) { b % n })
}
