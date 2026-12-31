#!/usr/bin/env python3
"""Lần theo các bản tin của một kết nối bên trong nút bằng nhật ký mức Debug: mỗi dòng là một sự kiện, kèm số luồng Haskell và thời điểm.
Chạy: python3 lan_theo.py <thư mục chưa tồn tại>  -> ket-qua/lan_theo.txt"""
import json
from giao_thuc import *
sys.path += [G + '/../ch10']
from nut import Nut
ghi = Ghi('lan_theo'); gon = lambda n: re.sub(r'\.(Remote|Serialised)(?=\.)', '', n)
if __name__ == '__main__':
    with Nut(sys.argv[1], k=200, epoch=4000, cong=4160) as m:
        def vet(c):
            T = c['Configuration']['HermodTracing']['TraceOptions']
            for x in list(T):
                if x.startswith(('Net', 'ChainSync', 'BlockFetch', 'TxSubmission', 'TxInbound', 'TxOutbound')): del T[x]
            for x in ('Net', 'ChainSync', 'BlockFetch', 'TxSubmission'): T[x] = {'severity': 'Debug', 'detail': 'DDetailed'}
        m.sua('configuration.yaml', vet); m.sua('configuration.yaml', lambda c: c['Configuration']['Network'].update(TxSubmissionInitDelay=0))
        m.chay(); m.cho(lambda t: t.get('block', 0) >= 5); moc = []; k = Noi.toi(m.cong); cong = k.o.getsockname()[1]
        def buoc(t, f): time.sleep(.3); moc.append((time.time(), t)); return f()
        buoc('mở kết nối và bắt tay', k.bat_tay)
        buoc('FindIntersect(gốc)', lambda: (k.gui(CHUOI, [4, [GOC]]), k.nhan(CHUOI)))
        buoc('RequestNext', lambda: (k.gui(CHUOI, [0]), k.nhan(CHUOI)))
        d = diem_cua(buoc('RequestNext', lambda: (k.gui(CHUOI, [0]), k.nhan(CHUOI)))[1][1])[0]
        buoc('RequestRange(một khối)', lambda: (k.gui(KHOI, [0, d, d]), [k.nhan(KHOI) for _ in range(3)]))
        buoc('KeepAlive', lambda: (k.gui(SONG, [0, 5]), k.nhan(SONG)))
        buoc('TxSubmission Init', lambda: (k.gui(GD, [6]), k.nhan(GD)))
        buoc('đóng ổ cắm', k.dong); time.sleep(1.5); moc.append((time.time(), None)); sk = []
        from datetime import datetime, timezone
        for l in open(m.nk):
            if l.startswith('{') and (f'127.0.0.1:{cong}' in l or f'"port":"{cong}"' in l):
                x = json.loads(l); sk.append((datetime.strptime(x['at'][:26].rstrip('Z'), '%Y-%m-%dT%H:%M:%S.%f').replace(tzinfo=timezone.utc).timestamp(), x['ns'], x['thread'], x['data']))
    BO = ('RecvStart', 'RecvEnd', 'RecvRaw', 'RecvHeaderStart', 'SendStart', 'State', 'RemoteState', 'Transition', 'ChannelSendStart', 'ChannelRecvStart', 'Counters', 'StartOnDemand', 'StartOnDemandAny', 'CannotRequestMoreTxs', 'ConnectionManagerCounters', 'InboundGovernorCounters', 'TraceEmitDeltaQ', 'RecvDeltaQObservation')
    for (t, n), (h, _) in zip(moc, moc[1:]):                                                     # bỏ các sự kiện chỉ lặp lại việc đọc từng phần của ổ cắm
        ghi('==', n)
        for a, ns, lu, dl in sk:
            if t - .002 <= a < h - .002 and ns.split('.')[-1] not in BO:
                e = dl.get('event', {}) if isinstance(dl, dict) else {}; e = e if isinstance(e, dict) else {}
                them = ' '.join(([f"giao thức {e['miniProtocolNum'].split()[-1]}"] if 'miniProtocolNum' in e else []) + ([f"{e['length']} byte"] if 'length' in e else []))
                ghi(f'{1000 * (a - t):8.2f} ms  luồng {lu:>3}  {gon(ns):<50} {them}'.rstrip())
    ghi.luu()
