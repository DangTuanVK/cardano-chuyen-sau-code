#!/bin/bash
# Mạng cục bộ ở kỷ nguyên Conway, giao thức 11 (mốc của sách).
# cardano-testnet 11.2.4 mặc định khởi động ở Dijkstra, giao thức 12; script đổi lại cấu hình.
# Dùng: mang.sh chay <thư mục trống> [số slot mỗi epoch]   (Ctrl+C để dừng)
# Biến KES=<số slot> rút ngắn một chu kỳ KES (mặc định của genesis: 129600 slot).
# Biến TIENHOA=<số chu kỳ KES một chứng chỉ được dùng> (mặc định của genesis: 60).
# Biến NUT=<số nút tạo khối> (mặc định 1) và HESO=<hệ số slot hoạt động> (mặc định 0.05).
# Biến K=<tham số an toàn> (mặc định 5); theo thiết kế mỗi epoch dài 10k/f slot, mặc định ở đây ngắn hơn.
# Biến KBYRON=<số> cho genesis Byron một giá trị k khác K (chỉ để thử nghiệm: nút dùng giá trị này).
# Biến THAMSO=<JSON> ghi đè protocolParams của genesis Shelley, ví dụ {"rho": 0.02, "nOpt": 4}.
# Biến CONWAY=<JSON> ghi đè genesis Conway (khóa có giá trị null bị xóa), ví dụ {"govActionLifetime": 3, "extraConfig": null}.
# Biến DIJKSTRA=1 giữ kỷ nguyên mặc định của cardano-testnet: Dijkstra, giao thức 12 (chương 14);
# DIJKSTRA=2 khởi động ở Conway, giao thức 11, và cho phép chuyển sang Dijkstra bằng đề xuất.
# Biến CONG=<JSON> đổi cổng của từng liên kết trong topology.json trước khi nút chạy: {"3-1": cổng} nghĩa là nút 3 nối tới nút 1 qua cổng này.
# Biến NHATKY=<các nhánh sự kiện, cách nhau bằng dấu phẩy> ghi các nhánh này ở mức Debug, ví dụ "ChainDB,ChainSync.Client".
# Cần cardano-testnet, cardano-node, cardano-cli và Python >= 3.7 (biến PY) trên PATH.
set -e
[ "$1" = chay ] && [ -n "$2" ] || { sed -n 2,17p "$0"; exit 1; }
D=$2; E=${3:-500}
[ -e "$D" ] && { echo "LỖI: $D đã tồn tại"; exit 1; }
cardano-testnet create-env --num-pool-nodes "${NUT:-1}" --active-slots-coeff "${HESO:-0.05}" --epoch-length "$E" --output "$D"
${PY:-python3} - "$D" "$KES" "$K" "$TIENHOA" "$THAMSO" "$CONWAY" "$DIJKSTRA" "$CONG" "${KBYRON:-$K}" "$NHATKY" <<'P'
import json, sys
d = sys.argv[1]
p = d + '/configuration.yaml'
c = json.load(open(p)); C = c['Configuration']
dij = sys.argv[7] in ('1', '2')
if not dij:
    C['Network']['ExperimentalProtocolsEnabled'] = False
    C['Testing']['ExperimentalHardForksEnabled'] = False
    for k in [k for k in C['Testing'] if 'Dijkstra' in k]:
        del C['Testing'][k]
if sys.argv[7] == '2': del C['Testing']['TestDijkstraHardForkAtEpoch']
if sys.argv[10]:
    ds = tuple(sys.argv[10].split(',')); T = C['HermodTracing']['TraceOptions']
    for x in [x for x in T if x and x.startswith(ds)]: del T[x]     # bỏ thiết lập và giới hạn tần suất của nhánh con
    T.update({x: {'severity': 'Debug'} for x in ds})
C['Protocol'].pop('ShelleyGenesisHash', None)   # genesis Shelley được sửa ngay dưới đây
json.dump(c, open(p, 'w'), indent=2)
p = d + '/shelley-genesis.json'
g = json.load(open(p)); g['protocolParams']['protocolVersion'] = {'major': 12 if sys.argv[7] == '1' else 11, 'minor': 0}
if sys.argv[2]: g['slotsPerKESPeriod'] = int(sys.argv[2])
if sys.argv[4]: g['maxKESEvolutions'] = int(sys.argv[4])
if sys.argv[3]:                                 # nút lấy k ở genesis Byron và giả định hai genesis ghi cùng giá trị
    g['securityParam'] = int(sys.argv[3])
    b = json.load(open(d + '/byron-genesis.json')); b['protocolConsts']['k'] = int(sys.argv[9]); json.dump(b, open(d + '/byron-genesis.json', 'w'), indent=2)
    c['Configuration']['Protocol'].pop('ByronGenesisHash', None); json.dump(c, open(d + '/configuration.yaml', 'w'), indent=2)
if sys.argv[5]: g['protocolParams'].update(json.loads(sys.argv[5]))
json.dump(g, open(p, 'w'), indent=2)
if sys.argv[6]:
    p = d + '/conway-genesis.json'; g = json.load(open(p))
    for k, v in json.loads(sys.argv[6]).items():
        g.pop(k, None) if v is None else g.__setitem__(k, v)
    json.dump(g, open(p, 'w'), indent=2)
    c['Configuration']['Protocol'].pop('ConwayGenesisHash', None); json.dump(c, open(d + '/configuration.yaml', 'w'), indent=2)
if sys.argv[8]:
    cong = json.loads(sys.argv[8])
    for i in {k.split('-')[0] for k in cong}:
        p = f'{d}/node-data/node{i}/topology.json'; g = json.load(open(p))
        g['localRoots'][0]['accessPoints'] = [{'address': '127.0.0.1', 'port': v} for k, v in cong.items() if k.split('-')[0] == i]
        json.dump(g, open(p, 'w'))
P
echo "Socket: $D/socket/node1/sock, magic 42"
exec cardano-testnet cardano --node-env "$D"
