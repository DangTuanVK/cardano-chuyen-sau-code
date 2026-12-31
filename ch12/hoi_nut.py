"""Hỏi nút qua socket cục bộ bằng giao thức LocalStateQuery: bắt tay, chọn trạng thái ở đỉnh, gửi một câu hỏi của kỷ nguyên Conway.
cardano-cli không có lệnh cho câu hỏi GetRewardInfoPools (mã 18 trong Shelley/Ledger/Query.hs của ouroboros-consensus)."""
import os, socket, struct, sys, time
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)) + '/../thuvien']
import cbor
def hoi(tep_socket, cau, magic=42, ky_nguyen=6):
    """cau: câu hỏi đã viết thành danh sách, ví dụ [18]. -> kết quả đã giải mã."""
    s = socket.socket(socket.AF_UNIX); s.settimeout(20); s.connect(tep_socket); dem = {}
    def gui(gt, x): b = cbor.ma(x); s.sendall(struct.pack('>IHH', int(time.monotonic() * 1e6) & 0xffffffff, gt, len(b)) + b)
    def nhan(n):
        b = b''
        while len(b) < n:
            c = s.recv(n - len(b))
            if not c: raise ConnectionError('nút đóng kết nối')
            b += c
        return b
    def doc(gt):
        while True:
            try: v, i = cbor.giai(dem.get(gt, b'')); dem[gt] = dem[gt][i:]; return v
            except (IndexError, ValueError, KeyError, struct.error): pass
            _, g, n = struct.unpack('>IHH', nhan(8)); dem[g & 0x7fff] = dem.get(g & 0x7fff, b'') + nhan(n)
    try:
        gui(0, [0, {0x8000 | v: [magic, False] for v in range(16, 24)}]); r = doc(0)
        if r[0] != 1: raise ConnectionError(f'bắt tay bị từ chối: {r}')
        gui(7, [8]); r = doc(7)                                 # MsgAcquire VolatileTip -> MsgAcquired
        if r[0] != 1: raise ConnectionError(f'không chọn được trạng thái: {r}')
        gui(7, [3, [0, [0, [ky_nguyen, cau]]]]); r = doc(7)     # MsgQuery(BlockQuery(QueryIfCurrent)) -> MsgResult
        gui(7, [5]); gui(7, [7]); return r[1]
    finally: s.close()
