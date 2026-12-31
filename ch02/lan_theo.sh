#!/bin/bash
# Lần theo mật mã trong một nút đang tạo khối: in ngăn xếp Haskell khi nút tạo và khi nút kiểm chứng minh VRF.
# Dùng: lan_theo.sh <thư mục mạng do code/mang/mang.sh mở>   -> ket-qua/ngan_xep.txt
# Cần gdb có Python. Nút bị dừng trong lúc gdb đọc ngăn xếp.
set -e
G=$(cd "$(dirname "$0")" && pwd); KQ=$G/ket-qua/ngan_xep.txt; rm -f "$KQ"
PID=$(pgrep -f "cardano-node run .*$1" | head -1)
HAM=crypto_vrf_ietfdraft03_prove,crypto_vrf_ietfdraft03_verify KQ=$KQ gdb -batch -x "$G/ngan_xep.py" -p "$PID" > /dev/null
cat "$KQ"
