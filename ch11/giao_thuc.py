"""Bộ ghép kênh và các giao thức nhỏ nút--nút của Cardano bằng Python thuần, đủ cho phía mở kết nối và phía nhận kết nối.
Khung tin: 4 byte giờ (micro giây), 1 bit chiều (1 = bên trả lời gửi), 15 bit số giao thức, 2 byte độ dài, tất cả big-endian."""
import hashlib, os, re, socket, struct, sys, time
G = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [G, G + '/../thuvien']
import cbor
BAT_TAY, CHUOI, KHOI, GD, SONG, CHIA = 0, 2, 3, 4, 8, 10
TEN = {CHUOI: ('RequestNext', 'AwaitReply', 'RollForward', 'RollBackward', 'FindIntersect', 'IntersectFound', 'IntersectNotFound', 'Done'),
       KHOI: ('RequestRange', 'ClientDone', 'StartBatch', 'NoBlocks', 'Block', 'BatchDone'),
       GD: ('RequestTxIds', 'ReplyTxIds', 'RequestTxs', 'ReplyTxs', 'Done', '', 'Init'),
       SONG: ('KeepAlive', 'KeepAliveResponse', 'Done'), CHIA: ('ShareRequest', 'SharePeers', 'Done'),
       BAT_TAY: ('ProposeVersions', 'AcceptVersion', 'Refuse', 'QueryReply')}
GOC = []                                                       # điểm genesis
H = lambda b: hashlib.blake2b(b, digest_size=32).digest()
class Dong(EOFError): pass

class Noi:
    """Một kết nối. ben=0: ta là bên mở kết nối (gửi với bit chiều 0); ben=1: ta là bên trả lời."""
    def __init__(s, o, ben=0):
        s.o, s.ben, s.dem, s.nk, s.t0 = o, ben, {}, [], time.monotonic()
        o.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
    @classmethod
    def toi(c, cong, may='127.0.0.1', cho=30): return c(socket.create_connection((may, cong), cho))
    def khung(s, so, b, ben=None):
        ben = s.ben if ben is None else ben
        gio = int(time.monotonic() * 1e6) & 0xffffffff
        s.o.sendall(struct.pack('>IHH', gio, so | ben << 15, len(b)) + b)
    def gui(s, so, x, ben=None):
        """Gửi một bản tin, cắt thành khung tối đa 12288 byte."""
        b = x if isinstance(x, bytes) else cbor.ma(x)
        for i in range(0, len(b), 12288): s.khung(so, b[i:i + 12288], ben)
    def _doc(s, n):
        b = b''
        while len(b) < n:
            try: x = s.o.recv(n - len(b))
            except (ConnectionResetError, BrokenPipeError): raise Dong('RST')
            if not x: raise Dong('FIN')
            b += x
        return b
    def doc_khung(s):
        """Đọc một khung -> (số giao thức, bit chiều, độ dài, giờ của bên gửi)."""
        t, p, n = struct.unpack('>IHH', s._doc(8)); d = s._doc(n); k = (p & 0x7fff, p >> 15)
        s.dem[k] = s.dem.get(k, b'') + d; s.nk.append((time.monotonic() - s.t0, *k, n)); return (*k, n, t)
    def co(s, so, ben=None):
        """Lấy một bản tin trọn vẹn đã có trong bộ đệm, không đọc ổ cắm -> (giá trị, byte gốc) hoặc None."""
        k = (so, 1 - s.ben if ben is None else ben); b = s.dem.get(k, b'')
        if b:
            try: v, n = cbor.giai(b); s.dem[k] = b[n:]; return v, b[:n]
            except (IndexError, ValueError): pass
    def nhan(s, so, ben=None, goc=False):
        while True:
            r = s.co(so, ben)
            if r: return r if goc else r[0]
            s.doc_khung()
    def bat_tay(s, bang=None, magic=42, mot_chieu=True, chia=0):
        s.gui(BAT_TAY, [0, bang or {v: [magic, mot_chieu, chia, False] for v in (14, 15)}]); return s.nhan(BAT_TAY)
    def dong(s): s.o.close()

def ten(so, m): return TEN[so][m[0]]
def diem_cua(h):
    """Header trong RollForward -> (điểm [slot, băm], số khối, băm khối cha, byte header)."""
    ky, g = h; b = g.gt; than = cbor.giai(b)[0][0]; return [than[1], H(b)], than[0], than[2], b
def cong_nut(m, i=1):
    pid = open(f'{m.d}/logs/node{i}/node.pid').read().strip()
    return int(re.search(r'--port[ =]+(\d+)', open(f'/proc/{pid}/cmdline').read().replace('\0', ' '))[1])

class Ghi:
    def __init__(s, t): s.t, s.d = t, []
    def __call__(s, *a): x = ' '.join(map(str, a)); print(x, flush=True); s.d.append(x)
    def luu(s): open(f'{G}/ket-qua/{s.t}.txt', 'w').write('\n'.join(s.d) + '\n')
