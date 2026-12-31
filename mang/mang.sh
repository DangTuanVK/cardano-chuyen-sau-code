#!/bin/bash
# Mạng cục bộ một nút ở kỷ nguyên Conway, giao thức 11 (mốc của sách).
# cardano-testnet 11.2.4 mặc định khởi động ở Dijkstra, giao thức 12; script đổi lại cấu hình.
# Dùng: mang.sh chay <thư mục trống> [số slot mỗi epoch]   (Ctrl+C để dừng)
# Biến KES=<số slot> rút ngắn một chu kỳ KES (mặc định của genesis: 129600 slot).
# Cần cardano-testnet, cardano-node, cardano-cli và Python >= 3.7 (biến PY) trên PATH.
set -e
[ "$1" = chay ] && [ -n "$2" ] || { sed -n 2,7p "$0"; exit 1; }
D=$2; E=${3:-500}
[ -e "$D" ] && { echo "LỖI: $D đã tồn tại"; exit 1; }
cardano-testnet create-env --num-pool-nodes 1 --epoch-length "$E" --output "$D"
${PY:-python3} - "$D" $KES <<'P'
import json, sys
d = sys.argv[1]
p = d + '/configuration.yaml'
c = json.load(open(p)); C = c['Configuration']
C['Network']['ExperimentalProtocolsEnabled'] = False
C['Testing']['ExperimentalHardForksEnabled'] = False
for k in [k for k in C['Testing'] if 'Dijkstra' in k]:
    del C['Testing'][k]
C['Protocol'].pop('ShelleyGenesisHash', None)   # genesis Shelley được sửa ngay dưới đây
json.dump(c, open(p, 'w'), indent=2)
p = d + '/shelley-genesis.json'
g = json.load(open(p)); g['protocolParams']['protocolVersion'] = {'major': 11, 'minor': 0}
if len(sys.argv) > 2: g['slotsPerKESPeriod'] = int(sys.argv[2])
json.dump(g, open(p, 'w'), indent=2)
P
echo "Socket: $D/socket/node1/sock, magic 42"
exec cardano-testnet cardano --node-env "$D"
