#!/usr/bin/env python3
"""Các cách vi phạm giao thức: nút trả lời gì, đóng kết nối sau bao lâu, và nhật ký ghi lý do nào.
Nút không tạo khối nên chuỗi rỗng và mọi RequestNext đều phải chờ. Các kịch bản chạy song song, mỗi kịch bản một kết nối.
Chạy: python3 sai.py <thư mục chưa tồn tại>       -> ket-qua/sai.txt      (khoảng 45 giây)
      python3 sai.py <thư mục chưa tồn tại> lau   -> ket-qua/sai_lau.txt  (khoảng 105 giây: thời hạn 97 giây của keep-alive)"""
import json
from concurrent.futures import ThreadPoolExecutor
from giao_thuc import *
sys.path += [G + '/../ch10']
from nut import Nut
LAU = 'lau' in sys.argv; CHO = 115 if LAU else 40; ghi = Ghi('sai_lau' if LAU else 'sai')
def dong_sau(k, t):
    """Đọc tới khi nút đóng kết nối -> số giây kể từ t."""
    k.o.settimeout(CHO)
    try:
        while True: k.doc_khung()
    except Dong as e: return time.monotonic() - t, str(e)
    except socket.timeout: return None, 'còn mở'
def noi(m, tay=True, **a):
    k = Noi.toi(m.cong); k.cong = k.o.getsockname()[1]
    if tay: k.bat_tay(**a)
    return k
def cho_moi(k):
    """Hỏi tới khi nút trả lời AwaitReply và giữ lượt gửi."""
    k.gui(CHUOI, [0])
    while k.nhan(CHUOI) != [1]: k.gui(CHUOI, [0])
def kb_magic(m): k = noi(m, False); return k, k.bat_tay(magic=764824073)
def kb_phien_ban(m): k = noi(m, False); return k, k.bat_tay({v: [42, True, 0, False] for v in (11, 12, 13)})
def kb_hoi(m): k = noi(m, False); r = k.bat_tay({15: [42, True, 0, True]}); return k, [ten(BAT_TAY, r), r[1]]
def kb_im(m): return noi(m, False), None
def kb_ranh(m): return noi(m), None
def kb_sai_luot(m): k = noi(m); k.gui(CHUOI, [1]); return k, None
def kb_so_la(m): k = noi(m); k.gui(7, [0]); return k, None
def kb_to(m): k = noi(m); k.gui(CHUOI, [4, [[i, bytes(32)] for i in range(1900)]]); return k, None
def kb_khung_do(m): k = noi(m); k.o.sendall(struct.pack('>IHH', 0, CHUOI, 100) + b'\x81'); return k, None
def kb_doan(m): k = noi(m); k.gui(KHOI, [0, [9, bytes(32)], [3, bytes(32)]]); return k, None
def kb_song(m): k = noi(m); k.gui(SONG, [0, 7]); return k, k.nhan(SONG)
def don(m, n):
    k = noi(m); cho_moi(k); k.o.sendall((struct.pack('>IHH', 0, CHUOI, 2) + b'\x81\x00') * n); return k, None
def kb_xin_gd(k): r = k.nhan(GD); assert r[0] == 0; return r
def kb_du(m):
    k = noi(m); k.gui(GD, [6]); r = kb_xin_gd(k); k.gui(GD, b'\x82\x01\x9f' + b''.join(cbor.ma([[6, bytes([i]) * 32], 300]) for i in range(r[3] + 1)) + b'\xff'); return k, f'nút xin {r[3]} mã, ta gửi {r[3] + 1}'
KB = [('sai số hiệu mạng', kb_magic), ('chỉ đề nghị phiên bản 11, 12, 13', kb_phien_ban), ('cờ query', kb_hoi), ('mở TCP, không bắt tay', kb_im), ('bắt tay xong, không gửi gì', kb_ranh),
      ('gửi AwaitReply ở StIdle', kb_sai_luot), ('số giao thức 7', kb_so_la), ('FindIntersect 1900 điểm', kb_to), ('khung hứa 100 byte, gửi 1 byte', kb_khung_do),
      ('RequestRange có hai đầu ngược thứ tự', kb_doan), ('dồn 7214 RequestNext', lambda m: don(m, 7214)), ('dồn 7215 RequestNext', lambda m: don(m, 7215)), ('trả lời thừa một mã giao dịch', kb_du)]
if LAU: KB = [('một KeepAlive, sau đó im lặng', kb_song)]
def ly_do(nk, cong):
    """Lý do đóng kết nối mà nút ghi cho cổng của kịch bản, rút gọn tên kiểu Haskell."""
    ra = []
    for l in nk:
        if f'"port":"{cong}"' not in l or 'ConnectionHandler' not in l: continue
        c = json.loads(l)['data']['connectionHandler']; r = c.get('reason')
        if c['kind'] == 'HandshakeQuery': r = 'HandshakeQuery'
        if isinstance(r, dict): r = r.get('reason') or f"{r['kind']} {r['handshakeProtocolLimit']}"
        if r: ra.append(re.sub(r'0{40,}', '0..0', re.sub(r"\(SerialisedHeader HardForkBlock.*\)\)\)\)\)\)\)\)\)\)\)?", '(..)', r))[:260])
    return dict.fromkeys(ra)
def mot(a):
    ten_kb, f, m = a; t0 = time.time(); k, r = f(m); t = time.monotonic(); return ten_kb, r, *dong_sau(k, t), k.cong
if __name__ == '__main__':
    with Nut(sys.argv[1], cong=4121 if LAU else 4120) as m:
        m.sua('configuration.yaml', lambda c: (c['Configuration']['Network'].update(TxSubmissionInitDelay=0), c['Configuration']['HermodTracing']['TraceOptions'].update({'Net': {'severity': 'Debug'}})))
        m.chay(tao_khoi=False); print('nút chạy', flush=True)
        with ThreadPoolExecutor(len(KB)) as ex: kq = list(ex.map(mot, [(a, b, m) for a, b in KB]))
        nk = open(m.nk).read().splitlines()
    for t, r, s, kieu, cong in kq:
        ghi(f'{t:<36} ' + (f'đóng sau {s:6.2f} s ({kieu})' if s is not None else f'còn mở sau {CHO} s'))
        if r is not None: ghi('    trả lời:', r)
        for l in ly_do(nk, cong): ghi('    nhật ký:', l)
    ghi.luu()
