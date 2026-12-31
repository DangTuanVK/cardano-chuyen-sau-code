"""Đọc nhật ký của các nút trong mạng cục bộ: slot trúng, khối đã tạo, đỉnh chuỗi theo thời gian; dựng cây khối."""
import json, os

GOC = 'genesis'

class Cay:
    """Cây khối ghép từ sự kiện ForgedBlock của mọi nút: khối[h] = (số khối, slot, nút tạo, khối cha)."""
    def __init__(s, d, n):
        s.d, s.n = d, n
        s.vt = [0] * n                      # vị trí đã đọc trong từng tệp nhật ký
        s.ai = {}                           # khối -> băm khóa người tạo
        s.khoi, s.trung = {}, {}            # trung[slot] = tập nút trúng quyền
        s.kiem = [set() for _ in range(n)]  # các slot mà nút đã kiểm quyền
        s.dinh = [[] for _ in range(n)]     # dinh[i] = [(khối, kiểu sự kiện, lý do, đỉnh cũ (số khối, slot, băm khóa người tạo))]
    def doc(s):
        for i in range(s.n):
            with open(f'{s.d}/logs/node{i+1}/stdout.log', 'rb') as f:
                f.seek(s.vt[i]); b = f.read()
            b = b[:b.rfind(b'\n') + 1]; s.vt[i] += len(b)
            for l in b.splitlines():
                if not (b'"Forge.Loop' in l or b'ToCurrentChain' in l or b'SwitchedToAFork' in l): continue
                try: e = json.loads(l)
                except ValueError: continue
                x, k = e['data'], e['ns'].rsplit('.', 1)[-1]
                if k == 'StartLeadershipCheck': s.kiem[i].add(x['slot'])
                elif k == 'NodeIsLeader': s.trung.setdefault(x['slot'], set()).add(i)
                elif k == 'ForgedBlock':
                    s.khoi[x['block']] = (x['blockNo'], x['slot'], i, x['blockPrev'])
                elif k in ('AddedToCurrentChain', 'SwitchedToAFork'):
                    c = x.get('oldSuffixSelectView') or {}
                    s.dinh[i].append((x['newtip'].split('@')[0], k, (x.get('reason') or {}).get('reason', ''), (c.get('blockNo'), c.get('slotNo'), c.get('issuerHash'))))
                    s.ai[x['newtip'].split('@')[0]] = (x.get('newSuffixSelectView') or {}).get('issuerHash')
        return s
    def chuoi(s, h):
        """Các khối từ h về gốc."""
        r = []
        while h in s.khoi: r.append(h); h = s.khoi[h][3]
        return r
    def tach(s, a, b):
        """Số khối của a và của b nằm sau khối chung cuối cùng, và số khối của khối chung đó."""
        A, B = s.chuoi(a), s.chuoi(b); tap = set(A); j = next((j for j, h in enumerate(B) if h in tap), len(B))
        i = A.index(B[j]) if j < len(B) else len(A)
        return i, j, (s.khoi[B[j]][0] if j < len(B) else None)
    def dinh_cuoi(s): return [x[-1][0] for x in s.dinh]
