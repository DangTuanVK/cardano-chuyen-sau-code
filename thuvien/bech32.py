"""Bech32 (BIP-173), không giới hạn 90 ký tự như CIP-0019 cho phép."""
CHU = 'qpzry9x8gf2tvdw0s3jn54khce6mua7l'
def polymod(v):
    c = 1
    for x in v:
        t = c >> 25; c = (c & 0x1ffffff) << 5 ^ x
        for i, g in enumerate((0x3b6a57b2, 0x26508e6d, 0x1ea119fa, 0x3d4233dd, 0x2a1462b3)):
            if t >> i & 1: c ^= g
    return c
def _hrp(h): return [ord(c) >> 5 for c in h] + [0] + [ord(c) & 31 for c in h]
def doi(ds, tu, den, dem):
    a = n = 0; ra = []
    for x in ds:
        a = a << tu | x; n += tu
        while n >= den: n -= den; ra.append(a >> n & (1 << den) - 1)
    if dem and n: ra.append(a << den - n & (1 << den) - 1)
    elif not dem and (n >= tu or a & (1 << n) - 1): raise ValueError('bit đệm sai')
    return ra
def ma(hrp, b):
    d = doi(b, 8, 5, True); c = polymod(_hrp(hrp) + d + [0] * 6) ^ 1
    return hrp + '1' + ''.join(CHU[x] for x in d + [c >> 5 * (5 - i) & 31 for i in range(6)])
def giai(s):
    if s.lower() != s and s.upper() != s: raise ValueError('trộn chữ hoa và chữ thường')
    s = s.lower(); i = s.rindex('1'); h = s[:i]; d = [CHU.index(c) for c in s[i + 1:]]
    if polymod(_hrp(h) + d) != 1: raise ValueError('tổng kiểm sai')
    return h, bytes(doi(d[:-6], 5, 8, False))
