"""Đường truyền có điều khiển giữa ba nút của mạng cục bộ: mỗi liên kết đi qua một bộ chuyển tiếp TCP giữ
từng gói `tre` giây, và có thể ngừng chuyển (chia cắt) và chuyển tiếp mọi thứ đang giữ khi nối lại."""
import json, os, queue, signal, socket, threading, time

class Lien:
    """Lắng nghe ở một cổng mới, chuyển tiếp tới cổng dich (số, hoặc hàm trả về số)."""
    def __init__(s, dich, tre=0):
        s.dich, s.tre, s.mo = dich, tre, threading.Event(); s.mo.set()
        s.sv = socket.create_server(('127.0.0.1', 0)); s.cong = s.sv.getsockname()[1]
        threading.Thread(target=s.nhan, daemon=True).start()
    def nhan(s):
        while True:
            a, _ = s.sv.accept()
            try: b = socket.create_connection(('127.0.0.1', s.dich() if callable(s.dich) else s.dich))
            except OSError: a.close(); continue
            for x, y in ((a, b), (b, a)):
                x.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1); h = queue.Queue()
                threading.Thread(target=s.doc, args=(x, h), daemon=True).start(); threading.Thread(target=s.viet, args=(y, h), daemon=True).start()
    def doc(s, x, h):
        while True:
            try: d = x.recv(65536)
            except OSError: d = b''
            h.put((time.time() + s.tre, d))
            if not d: return
    def viet(s, y, h):
        while True:
            t, d = h.get(); time.sleep(max(0, t - time.time())); s.mo.wait()
            try:
                if d: y.sendall(d)
                else: return y.shutdown(socket.SHUT_WR)
            except OSError: return

class DuongTruyen:
    """Thay mọi liên kết trực tiếp của mạng m (3 nút) bằng Lien: sửa topology.json, gửi SIGHUP."""
    def __init__(s, m, tre=0):
        tep = [f'{m.d}/node-data/node{i}/topology.json' for i in (1, 2, 3)]; g = [json.load(open(t)) for t in tep]
        cg = [{a['port'] for a in x['localRoots'][0]['accessPoints']} for x in g]
        cong = [(cg[(i + 1) % 3] & cg[(i + 2) % 3]).pop() for i in range(3)]      # cổng thật của nút i
        s.lien = {(i, j): Lien(cong[j], tre) for i in range(3) for j in range(3) if i != j}
        for i in range(3):
            g[i]['localRoots'][0]['accessPoints'] = [{'address': '127.0.0.1', 'port': s.lien[i, j].cong} for j in range(3) if j != i]
            json.dump(g[i], open(tep[i], 'w'))
        for i in (1, 2, 3): os.kill(int(open(f'{m.d}/logs/node{i}/node.pid').read()), signal.SIGHUP)
    @classmethod
    def truoc(cls, d, tre=0):
        """Đặt bộ chuyển tiếp trước khi mở mạng ở thư mục d (biến CONG của mang.sh): nút không bao giờ biết cổng thật của nhau.
        Nếu đổi topology.json khi nút đang chạy, nút vẫn nhớ cổng cũ và có thể tự nối lại, đi vòng qua chỗ cắt."""
        s = cls.__new__(cls); cong = lambda j: lambda: int(open(f'{d}/node-data/node{j+1}/port').read())
        s.lien = {(i, j): Lien(cong(j), tre) for i in range(3) for j in range(3) if i != j}
        os.environ['CONG'] = json.dumps({f'{i+1}-{j+1}': l.cong for (i, j), l in s.lien.items()}); return s
    def cat(s, i):
        """Ngừng chuyển dữ liệu giữa nút i và phần còn lại."""
        for c, l in s.lien.items(): l.mo.clear() if i in c else None
    def noi(s):
        for l in s.lien.values(): l.mo.set()
