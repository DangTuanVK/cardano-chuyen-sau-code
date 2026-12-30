# Phiên bản mã nguồn dùng cho sách

Ghi ngày 31/12/2026. Mốc của sách: `cardano-node` **11.2.4** (bản ổn định 14/12/2026), kỷ nguyên **Conway**, **giao thức 11** (van Rossem). Mọi trích dẫn mã và số dòng lấy theo các commit dưới đây.

| Repo (thư mục) | Nhánh/thẻ | Commit | Ngày commit |
|---|---|---|---|
| cardano-node | `11.2.4` | `206291115de9cc2c6661827e60748468062f421b` | 14/12/2026 |
| cardano-ledger | conway 1.24.0.2 | `8af7a3a915a28ddfb091948dadc90b5609376a07` | 23/11/2026 |
| cardano-ledger-mary | mary 1.11.1.1 (worktree) | `29a7d65663f476909981d2757da2b07f16d21040` | 05/11/2026 |
| cardano-ledger-protocol | cardano-protocol 0.2.0.3 (worktree) | `526942ec923cff341ade0560740e5f2834e582ee` | 03/12/2026 |
| ouroboros-consensus | 5.5.0.0 | `88ae3dbc203891130b77247d9efd0f5606da1533` | 25/11/2026 |
| ouroboros-network | 2.1.1.0 | `f4bf3dd066553e48695800a4df0c5b0870060400` | 03/12/2026 |
| plutus | 1.71.0.0 | `261766ad1d582bce8c86bad1af7a3b0e5355b21c` | 29/09/2026 |
| cardano-base | crypto-class 2.6.0.1 | `c42ce806b7be04108982de6b9cedbbd70caab6c2` | 23/11/2026 |
| cardano-cli | 11.7.0.0 | `24c05829e854f9b2f56dcb9422bff5ff3ff60f77` | 05/11/2026 |
| cardano-api | 11.12.0.0 | `c727cd63bd4753d59fef75efc864876f182eb1a8` | 05/11/2026 |
| CIPs | nhánh chính | `f5edbd86a704225b7782cf172bec9e90e385dd11` | 21/12/2026 |
| formal-ledger-specifications | nhánh chính | `15b60af624de190ad6c27841377a31dd227d0ec6` | 18/12/2026 |
| aiken | `v1.1.24` | `bacbeb35fbc9f1db93cd2e1e93fb1d93053acb4a` | 26/09/2026 |
| aiken-stdlib | `v4.0.0` | `dfdf5ffc4fa28896c075f06faf2bf6709a11cc5e` | 26/09/2026 |

Commit của từng gói lấy từ bảng gói trong ghi chú phát hành 11.2.4 (bản lưu: `refs/txt/cardano-node-11.2.4-release-notes.md`).

**Kho `cardano-ledger` phát hành từng gói từ nhiều commit.** So thư mục `src/` của 14 gói với commit phát hành: ở `8af7a3a`, mọi gói khớp trừ hai gói, nên hai gói này có worktree riêng:
- `eras/mary/impl` (`Value.hs`): đọc ở `cardano-ledger-mary`, macro `lmary`;
- `libs/cardano-protocol`: đọc ở `cardano-ledger-protocol`, macro `lprot`.

Chưa so `eras/byron`. `cardano-base` cũng phát hành từ nhiều commit và chưa so: khi trích `cardano-crypto-praos` (commit `060819b59c18`) hay `cardano-slotting` (`b6559d4a1eb6`) phải kiểm trước.

## Lấy lại đúng các phiên bản này

```bash
git clone https://github.com/<org>/<repo>.git && git -C <repo> checkout <commit>
git -C cardano-ledger worktree add --detach ../cardano-ledger-mary 29a7d65663f4
git -C cardano-ledger worktree add --detach ../cardano-ledger-protocol 526942ec923c
```

`<org>` là `IntersectMBO`, trừ `cardano-foundation/CIPs`, `aiken-lang/aiken` và `aiken-lang/stdlib` (thư mục `aiken-stdlib`). Không `git pull`: số dòng trích dẫn sẽ lệch.
