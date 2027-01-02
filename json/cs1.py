# -*- coding: utf-8 -*-
"""Siyuan4K（csp_Lcom/github/catvod/spider/Siyuan4K;）—— 由 jarscan 自动生成

    来源      spider-20261117c.jar#classes.dex
    族        form-plain
    置信度    paths 100% / fields 0% / crypto 0% / classes 90% / filters 85% / map 80%
    待核      没找到 RSA 公钥：如果源要发加密包，得手工补；没找到 RSA 私钥：回包若是加密的，解不开；playerContent 有 2 个请求，字段归属按路径归段，需人核一次；域名取自 dex 常量（内部类客户端宿主优先）：https://323433ssdfd.top, http://122.228.193.199:30399, http://122.228.193.211:18008

怎么改：
    协议全部在下面的 SPEC 里，路径 / 字段 / 常量都直接改字符串；
    Spider 是通用解释器，不要动。改完先跑 python -c "import 本文件" 看有没有语法错。
生成时间 2027-01-02 19:20
"""

# ====================================================================
# 运行时（AES / RSA / hex / http / jsonpath，纯标准库）
# ====================================================================
# -*- coding: utf-8 -*-
import base64
import hashlib
import json
import random
import re
import time
# ── 顶层依赖刻意压到最小 ────────────────────────────────────────────────
# 影视仓/TVBox 的 Python 运行时是精简过的，不一定提供 urllib.request / urllib.parse /
# urllib.error / ssl / hmac / uuid。这些东西只要在顶层 import，产物就会在「加载期」
# 直接 ModuleNotFoundError，连 class Spider 都建不起来 —— 界面表现就是栏目一片空白、
# 一个分类都不显示，而且看不到任何错误（因为还没进到 homeContent）。
# 所以：只在真正用到它们的函数内部惰性导入。见 crypto 段 / http() / head_ok()。

UA = 'okhttp/3.12.0'
_ALNUM = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'


# ------------------------------------------------------------------ 编码

def b64e(data):
    # Android 的 Base64.DEFAULT 带换行，NO_WRAP 不带；这里默认不带换行
    return base64.b64encode(_tob(data)).decode()


def b64e_nowrap(data):
    return b64e(data)


def b64d(s):
    s = str(s or '').strip().replace('\n', '').replace('\r', '')
    pad = '=' * (-len(s) % 4)
    return base64.b64decode(s + pad)


def _tob(x):
    if isinstance(x, bytes):
        return x
    if isinstance(x, bytearray):
        return bytes(x)
    return str(x).encode('utf-8')


def hex_up(data):
    # Gz360 的 b([B)：字母表就是 0123456789ABCDEF，等价于大写十六进制
    return _tob(data).hex().upper()


def hex_lo(data):
    return _tob(data).hex()


def md5_hex(s):
    return hashlib.md5(_tob(s)).hexdigest()


def sha1_hex(s):
    return hashlib.sha1(_tob(s)).hexdigest()


def sha1_hex_up(s):
    return hashlib.sha1(_tob(s)).hexdigest().upper()


def hmac_sha1_b64(key, msg):
    import hmac   # 惰性导入：壳里不保证有 hmac，放顶层会让源加载崩
    return base64.b64encode(
        hmac.new(_tob(key), _tob(msg), hashlib.sha1).digest()).decode()


def hmac_sha1_hex(key, msg):
    import hmac   # 惰性导入：同上
    return hmac.new(_tob(key), _tob(msg), hashlib.sha1).hexdigest()


def randstr(n, alphabet=_ALNUM):
    return ''.join(random.choice(alphabet) for _ in range(n or 16))


def int32(n):
    # Java 的 DataOutputStream 风格：4 字节大端
    n = int(n) & 0xffffffff
    return bytes([(n >> 24) & 255, (n >> 16) & 255, (n >> 8) & 255, n & 255])


def jhash(s):
    # Java String.hashCode()，签名里常拿它的 int 值当盐
    h = 0
    for ch in str(s or ''):
        h = (31 * h + ord(ch)) & 0xffffffff
    if h >= 0x80000000:
        h -= 0x100000000
    return h


# ------------------------------------------------------------------ AES

_SBOX = bytes.fromhex(
    '637c777bf26b6fc53001672bfed7ab76'
    'ca82c97dfa5947f0add4a2af9ca472c0'
    'b7fd9326363ff7cc34a5e5f171d83115'
    '04c723c31896059a071280e2eb27b275'
    '09832c1a1b6e5aa0523bd6b329e32f84'
    '53d100ed20fcb15b6acbbe394a4c58cf'
    'd0efaafb434d338545f9027f503c9fa8'
    '51a3408f929d38f5bcb6da2110fff3d2'
    'cd0c13ec5f974417c4a77e3d645d1973'
    '60814fdc222a908846eeb814de5e0bdb'
    'e0323a0a4906245cc2d3ac629195e479'
    'e7c8376d8dd54ea96c56f4ea657aae08'
    'ba78252e1ca6b4c6e8dd741f4bbd8b8a'
    '703eb5664803f60e613557b986c11d9e'
    'e1f8981169d98e949b1e87e9ce5528df'
    '8ca1890dbfe6426841992d0fb054bb16')
_INV = [0] * 256
for _i, _v in enumerate(_SBOX):
    _INV[_v] = _i
_INV = bytes(_INV)


def _xtime(a):
    a <<= 1
    if a & 0x100:
        a = (a ^ 0x1b) & 0xff
    return a


def _mul(a, b):
    r = 0
    while b:
        if b & 1:
            r ^= a
        a = _xtime(a)
        b >>= 1
    return r


def _expand(key):
    nk = len(key) // 4
    if nk not in (4, 6, 8):
        raise ValueError('AES key 必须是 16/24/32 字节，实际 %d' % len(key))
    nr = nk + 6
    w = [list(key[4 * i:4 * i + 4]) for i in range(nk)]
    rcon = 1
    for i in range(nk, 4 * (nr + 1)):
        t = list(w[i - 1])
        if i % nk == 0:
            t = t[1:] + t[:1]
            t = [_SBOX[x] for x in t]
            t[0] ^= rcon
            rcon = _xtime(rcon)
        elif nk > 6 and i % nk == 4:
            t = [_SBOX[x] for x in t]
        w.append([w[i - nk][j] ^ t[j] for j in range(4)])
    return w, nr


def _ark(s, w, r):
    for c in range(4):
        for j in range(4):
            s[4 * c + j] ^= w[r * 4 + c][j]


def _shift(s):
    t = list(s)
    for r in range(1, 4):
        for c in range(4):
            s[4 * c + r] = t[4 * ((c + r) % 4) + r]


def _shift_inv(s):
    t = list(s)
    for r in range(1, 4):
        for c in range(4):
            s[4 * ((c + r) % 4) + r] = t[4 * c + r]


def _mix(s):
    for c in range(4):
        a = s[4 * c:4 * c + 4]
        s[4 * c + 0] = _mul(a[0], 2) ^ _mul(a[1], 3) ^ a[2] ^ a[3]
        s[4 * c + 1] = a[0] ^ _mul(a[1], 2) ^ _mul(a[2], 3) ^ a[3]
        s[4 * c + 2] = a[0] ^ a[1] ^ _mul(a[2], 2) ^ _mul(a[3], 3)
        s[4 * c + 3] = _mul(a[0], 3) ^ a[1] ^ a[2] ^ _mul(a[3], 2)


def _mix_inv(s):
    for c in range(4):
        a = s[4 * c:4 * c + 4]
        s[4 * c + 0] = _mul(a[0], 14) ^ _mul(a[1], 11) ^ _mul(a[2], 13) ^ _mul(a[3], 9)
        s[4 * c + 1] = _mul(a[0], 9) ^ _mul(a[1], 14) ^ _mul(a[2], 11) ^ _mul(a[3], 13)
        s[4 * c + 2] = _mul(a[0], 13) ^ _mul(a[1], 9) ^ _mul(a[2], 14) ^ _mul(a[3], 11)
        s[4 * c + 3] = _mul(a[0], 11) ^ _mul(a[1], 13) ^ _mul(a[2], 9) ^ _mul(a[3], 14)


def _enc_block(w, nr, blk):
    s = list(blk)
    _ark(s, w, 0)
    for r in range(1, nr):
        s = [_SBOX[x] for x in s]
        _shift(s)
        _mix(s)
        _ark(s, w, r)
    s = [_SBOX[x] for x in s]
    _shift(s)
    _ark(s, w, nr)
    return bytes(s)


def _dec_block(w, nr, blk):
    s = list(blk)
    _ark(s, w, nr)
    for r in range(nr - 1, 0, -1):
        _shift_inv(s)
        s = [_INV[x] for x in s]
        _ark(s, w, r)
        _mix_inv(s)
    _shift_inv(s)
    s = [_INV[x] for x in s]
    _ark(s, w, 0)
    return bytes(s)


def _pkcs7(data):
    n = 16 - (len(data) % 16)
    return data + bytes([n]) * n


def aes_cbc_enc(key, iv, data):
    key, iv, data = _tob(key), _tob(iv), _tob(data)
    if len(iv) != 16:
        raise ValueError('IV 必须 16 字节，实际 %d' % len(iv))
    w, nr = _expand(key)
    data = _pkcs7(data)
    out = bytearray()
    prev = iv
    for i in range(0, len(data), 16):
        blk = bytes(x ^ y for x, y in zip(data[i:i + 16], prev))
        prev = _enc_block(w, nr, blk)
        out += prev
    return bytes(out)


def aes_ecb_enc(key, data):
    """AES/ECB/PKCS5 —— 和 jar 里 `Cipher.getInstance("AES/ECB/PKCS5Padding")` 等价。

    ECB 没有 IV，但 PKCS5 与 PKCS7 在 AES 上完全一样（块 16），直接复用 _pkcs7。
    """
    key, data = _tob(key), _tob(data)
    w, nr = _expand(key)
    data = _pkcs7(data)
    return b''.join(_enc_block(w, nr, data[i:i + 16]) for i in range(0, len(data), 16))


def aes_ecb_dec(key, data):
    key, data = _tob(key), _tob(data)
    if len(data) % 16:
        raise ValueError('密文长度不是 16 的倍数（%d）' % len(data))
    w, nr = _expand(key)
    out = b''.join(_dec_block(w, nr, data[i:i + 16]) for i in range(0, len(data), 16))
    if out and 1 <= out[-1] <= 16:
        out = out[:-out[-1]]
    return out


def aes_cbc_dec(key, iv, data):
    key, iv, data = _tob(key), _tob(iv), _tob(data)
    if len(data) % 16:
        raise ValueError('密文长度不是 16 的倍数（%d）' % len(data))
    w, nr = _expand(key)
    out = bytearray()
    prev = iv
    for i in range(0, len(data), 16):
        blk = data[i:i + 16]
        plain = _dec_block(w, nr, blk)
        out += bytes(x ^ y for x, y in zip(plain, prev))
        prev = blk
    if out and 1 <= out[-1] <= 16:
        out = out[:-out[-1]]
    return bytes(out)


# ------------------------------------------------------------------ RSA

def _der_ints(der, out=None):
    # 递归抠出所有 INTEGER，够取 n/e/d 用了，不引入 asn1 库
    if out is None:
        out = []
    i = 0
    while i < len(der):
        tag = der[i]
        i += 1
        if i >= len(der):
            break
        ln = der[i]
        i += 1
        if ln & 0x80:
            n = ln & 0x7f
            ln = int.from_bytes(der[i:i + n], 'big')
            i += n
        body = der[i:i + ln]
        i += ln
        if tag == 0x02:
            out.append(int.from_bytes(body, 'big'))
        elif tag in (0x30, 0x31, 0xa0, 0x03, 0x04):
            if tag == 0x03 and body[:1] == b'\x00':
                body = body[1:]
            _der_ints(body, out)
    return out


def _rsa_pub(pem_b64):
    der = b64d(pem_b64)
    ints =[x for x in _der_ints(der) if x > 1]
    if not ints:
        raise ValueError('公钥里没有 INTEGER')
    n = max(ints)
    e = [x for x in ints if x != n and x < (1 << 32)]
    e = e[0] if e else 65537
    return n, e


def _rsa_priv(pem_b64):
    der = b64d(pem_b64)
    ints = _der_ints(der)
    big = [x for x in ints if x > (1 << 255)]
    if len(big) >= 2:
        # PKCS#8 顺序是 n,e,d,p,q...；取最大的当 n，剩下的大数第一个当 d
        n = max(big)
        d = [x for x in big if x != n][0]
        for x in big:
            if x != n and x.bit_length() == n.bit_length():
                d = x
                break
        return n, d
    if len(ints) >= 3:
        return ints[1], ints[2]
    raise ValueError('私钥解析失败')


def rsa_enc_b64(pub_b64, data):
    n, e = _rsa_pub(pub_b64)
    k = (n.bit_length() + 7) // 8
    msg = _tob(data)
    if len(msg) > k - 11:
        raise ValueError('待加密内容过长：%d > %d' % (len(msg), k - 11))
    ps = bytes(random.randint(1, 255) for _ in range(k - 3 - len(msg)))
    eb = b'\x00\x02' + ps + b'\x00' + msg
    return base64.b64encode(pow(int.from_bytes(eb, 'big'), e, n).to_bytes(k, 'big')).decode()


def rsa_dec(pub_b64, data):
    n, d = _rsa_priv(pub_b64)
    k = (n.bit_length() + 7) // 8
    raw = pow(int.from_bytes(b64d(data), 'big'), d, n).to_bytes(k, 'big')
    if raw[:2] != b'\x00\x02':
        return raw
    idx = raw.find(b'\x00', 2)
    return raw[idx + 1:]


def rsa_dec_str(pub_b64, data):
    return rsa_dec(pub_b64, data).decode('utf-8', 'ignore')


def hexish(s):
    # 344 个字母是全大写十六进制（172 字节，正好是 1024 位 RSA 块），
    # 但同样是合法 base64 字符，必须先判 hex，否则会解出一堆乱码
    s = str(s or '')
    if len(s) < 2 or len(s) % 2:
        return False
    return all(c in '0123456789abcdefABCDEF' for c in s)


def raw_any(s):
    return bytes.fromhex(s) if hexish(s) else b64d(s)


def rsa_dec_raw(pem_b64, raw):
    n, d = _rsa_priv(pem_b64)
    k = (n.bit_length() + 7) // 8
    return pow(int.from_bytes(raw, 'big'), d, n).to_bytes(k, 'big')


def _unpad00(blk):
    if blk[:2] == b'\x00\x02':
        return blk[blk.find(b'\x00', 2) + 1:]
    return blk


def _maybe_hex(s):
    s = str(s or '')
    return bytes.fromhex(s) if hexish(s) else s.encode()


def unwrap_obj(priv_b64, obj):
    # 回包是 {code, msg, data:{response_key, keys}}，两种角色都试：
    #   ① keys = base64 的 RSA 密文（里面 {"key","iv"}），response_key = hex 密文
    #      ← 现行服务端是这个；key/iv 是 16 个可见字符，直接当 ASCII 用
    #   ② response_key = RSA 密文，keys = base64 密文 ← jar 里 f() 的老写法
    data = obj.get('data') if isinstance(obj, dict) else None
    if not isinstance(data, dict):
        return data
    rk, ks = data.get('response_key'), data.get('keys')
    if not rk or not ks:
        return data
    err = []
    for wrap, ct in ((ks, rk), (rk, ks)):
        try:
            j = json.loads(_unpad00(rsa_dec_raw(priv_b64, raw_any(wrap))).decode('utf-8', 'ignore'))
        except Exception as e:
            err.append('rsa:%s' % str(e)[:60])
            continue
        pairs = [(_maybe_hex(j.get('key')), _maybe_hex(j.get('iv')))]
        try:
            pairs.append((str(j.get('key')).encode(), str(j.get('iv')).encode()))
        except Exception:
            pass
        for kb, ib in pairs:
            if len(kb) not in (16, 24, 32) or len(ib) != 16:
                continue
            try:
                return json.loads(aes_cbc_dec(kb, ib, raw_any(ct)))
            except Exception as e:
                err.append('aes:%s' % str(e)[:60])
    raise ValueError('响应解不开：%s' % '; '.join(err)[:240])


# ------------------------------------------------------------------ HTTP

def http(url, method='POST', data=None, headers=None, timeout=12, ua=None, tries=2):
    # 惰性导入：见文件头说明（壳里不一定有 urllib.request / urllib.parse /
    # urllib.error / ssl，放顶层会让整个源在加载期就崩）
    import ssl
    import urllib.error
    import urllib.parse
    import urllib.request
    method = (method or 'POST').upper()
    body = None
    if method == 'POST':
        if isinstance(data, (bytes, bytearray)):
            body = bytes(data)
        else:
            body = urllib.parse.urlencode(data or {}).encode()
    hs = {'User-Agent': ua or UA, 'Accept': '*/*'}
    if body is not None:
        hs.setdefault('Content-Type', 'application/x-www-form-urlencoded; charset=UTF-8')
    for k, v in (headers or {}).items():
        if v is not None:
            hs[k] = str(v)
    last = ''
    ctx = ssl._create_unverified_context()
    for _ in range(max(1, tries)):
        try:
            rq = urllib.request.Request(url, data=body, headers=hs, method=method)
            r = urllib.request.urlopen(rq, timeout=timeout, context=ctx)
            return r.getcode(), r.read().decode('utf-8', 'ignore')
        except urllib.error.HTTPError as e:
            try:
                return e.code, e.read().decode('utf-8', 'ignore')
            except Exception:
                return e.code, ''
        except Exception as e:
            last = '%s: %s' % (type(e).__name__, str(e)[:120])
    raise IOError('请求失败 %s %s → %s' % (method, url, last))


def http_json(url, method='POST', data=None, headers=None, **kw):
    st, tx = http(url, method, data, headers, **kw)
    try:
        return json.loads(tx)
    except ValueError:
        raise IOError('返回不是 JSON（HTTP %s，%d 字节）：%s'
                      % (st, len(tx), tx[:120].replace('\n', ' ')))


# ------------------------------------------------------------------ JSON

def jget(obj, path, default=None):
    if not path:
        return obj
    p = path[2:] if path.startswith('$.') else path.lstrip('$.')
    if not p:
        return obj
    cur = obj
    for seg in p.split('.'):
        if seg == '':
            continue
        if isinstance(cur, list):
            try:
                cur = cur[int(seg)]
            except Exception:
                return default
            continue
        if not isinstance(cur, dict):
            return default
        if seg not in cur:
            return default
        cur = cur[seg]
    return cur


def jlist(obj, path):
    # 'a.b[]' 表示「取 a.b 这个数组」，'a.b' 也当数组取
    p = path or ''
    if p.endswith('[]'):
        p = p[:-2]
    v = jget(obj, p)
    return v if isinstance(v, list) else []


# ------------------------------------------------------------------ 站点

def head_ok(url, timeout=5):
    # 惰性导入：见文件头说明
    import ssl
    import urllib.error
    import urllib.request
    try:
        rq = urllib.request.Request(url, method='HEAD', headers={'User-Agent': UA})
        r = urllib.request.urlopen(rq, timeout=timeout,
                                   context=ssl._create_unverified_context())
        return 200 <= r.getcode() < 500
    except urllib.error.HTTPError as e:
        return 200 <= e.code < 500
    except Exception:
        return False


def pick_base(ext, spec=None):
    # ext.site 可能是列表，也可能是一行纯文本；逐个 HEAD，第一个通的用
    spec = spec or {}
    cands = []
    v = (ext or {}).get('site')
    if isinstance(v, str):
        cands.append(v)
    elif isinstance(v, (list, tuple)):
        cands = [x for x in v if x]
    if not cands:
        cands = list(spec.get('bases') or [])
    cands = [c.rstrip('/') for c in cands
             if isinstance(c, str) and c.startswith('http')]
    if not cands:
        return ''
    if spec.get('no_check'):
        return cands[0]
    for c in cands:
        if head_ok(c):
            return c
    return cands[0]
# ------------------------------------------------------------------ protobuf / 二进制 POST

def pb_varint(n):
    n = int(n)
    out = b''
    while True:
        b = n & 0x7f
        n >>= 7
        out += bytes([b | 0x80]) if n else bytes([b])
        if not n:
            return out


def pb_bytes(num, s):
    b = s.encode('utf-8') if isinstance(s, str) else bytes(s)
    return pb_varint(num << 3 | 2) + pb_varint(len(b)) + b


def pb_int(num, v):
    return pb_varint(num << 3) + pb_varint(int(v))


def _pb_varint(raw, i):
    r = s = 0
    while i < len(raw):
        b = raw[i]
        i += 1
        r |= (b & 0x7f) << s
        if not b & 0x80:
            return r, i
        s += 7
        if s > 63:
            break
    return None, i


def pb_parse(raw):
    out, i, n = [], 0, len(raw or b'')
    while i < n:
        tag, i = _pb_varint(raw, i)
        if tag is None:
            break
        num, wire = tag >> 3, tag & 7
        if wire == 0:
            v, i = _pb_varint(raw, i)
            out.append((num, wire, v))
        elif wire == 2:
            ln, i = _pb_varint(raw, i)
            out.append((num, wire, raw[i:i + ln]))
            i += ln
        elif wire == 5:
            i += 4
        elif wire == 1:
            i += 8
        else:
            break
    return out


def pb_code(raw):
    for num, wire, v in pb_parse(raw or b''):
        if num == 1 and wire == 0:
            return v
    return -1


def pb_data(raw):
    for num, wire, v in pb_parse(raw or b''):
        if num == 3 and wire == 2:
            return v
    return b''


def http_bytes(url, method='POST', data=None, headers=None, timeout=15, ua=None):
    """要回二进制（protobuf）时用；`http` 会把 body 按 utf-8 解码，二进制会烂掉。"""
    import ssl
    import urllib.error
    import urllib.request
    method = (method or 'POST').upper()
    body = bytes(data) if isinstance(data, (bytes, bytearray)) else data
    hs = {'User-Agent': ua or UA}
    for k, v in (headers or {}).items():
        if v is not None:
            hs[k] = str(v)
    ctx = ssl._create_unverified_context()
    try:
        rq = urllib.request.Request(url, data=body, headers=hs, method=method)
        r = urllib.request.urlopen(rq, timeout=timeout, context=ctx)
        return r.getcode(), r.read()
    except urllib.error.HTTPError as e:
        try:
            return e.code, e.read()
        except Exception:
            return e.code, b''


# ====================================================================
# 协议（改这里就够了；里面是标准 JSON，注释写在外面）
# ====================================================================
SPEC = json.loads('{\n "name": "Siyuan4K",\n "cls": "Lcom/github/catvod/spider/Siyuan4K;",\n "family": "form-plain",\n "ua": "",\n "base_from": "dex.host",\n "auth": {},\n "crypto": {\n  "cipher": "",\n  "mode": "",\n  "pad": "",\n  "rsa": "",\n  "digest": "",\n  "pub": "",\n  "priv": "",\n  "salt": "",\n  "hex_upper": false\n },\n "header": {\n  "lang": "zh_cn",\n  "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",\n  "Accept": "application/json",\n  "X-Client": "8f3d2a1c7b6e5d4c9a0b1f2e3d4c5b6a",\n  "web-sign": "ddtvf65f3a83d6d9ad6f"\n },\n "entries": {\n  "homeContent": {\n   "static": true,\n   "resp": [\n    "class",\n    "filters",\n    "list"\n   ],\n   "classes": [\n    [\n     "20",\n     "电影"\n    ],\n    [\n     "21",\n     "剧集"\n    ],\n    [\n     "22",\n     "综艺"\n    ],\n    [\n     "23",\n     "动漫"\n    ],\n    [\n     "24",\n     "短剧"\n    ],\n    [\n     "26",\n     "漫剧"\n    ]\n   ],\n   "filters": {\n    "20": [\n     {\n      "key": "class",\n      "name": "类型",\n      "value": [\n       {\n        "n": "喜剧",\n        "v": "喜剧"\n       },\n       {\n        "n": "爱情",\n        "v": "爱情"\n       },\n       {\n        "n": "恐怖",\n        "v": "恐怖"\n       },\n       {\n        "n": "动作",\n        "v": "动作"\n       },\n       {\n        "n": "科幻",\n        "v": "科幻"\n       },\n       {\n        "n": "剧情",\n        "v": "剧情"\n       },\n       {\n        "n": "战争",\n        "v": "战争"\n       },\n       {\n        "n": "警匪",\n        "v": "警匪"\n       },\n       {\n        "n": "犯罪",\n        "v": "犯罪"\n       },\n       {\n        "n": "动画",\n        "v": "动画"\n       },\n       {\n        "n": "奇幻",\n        "v": "奇幻"\n       },\n       {\n        "n": "武侠",\n        "v": "武侠"\n       },\n       {\n        "n": "冒险",\n        "v": "冒险"\n       },\n       {\n        "n": "枪战",\n        "v": "枪战"\n       },\n       {\n        "n": "悬疑",\n        "v": "悬疑"\n       },\n       {\n        "n": "惊悚",\n        "v": "惊悚"\n       },\n       {\n        "n": "经典",\n        "v": "经典"\n       },\n       {\n        "n": "青春",\n        "v": "青春"\n       },\n       {\n        "n": "文艺",\n        "v": "文艺"\n       },\n       {\n        "n": "微电影",\n        "v": "微电影"\n       },\n       {\n        "n": "古装",\n        "v": "古装"\n       },\n       {\n        "n": "历史",\n        "v": "历史"\n       },\n       {\n        "n": "运动",\n        "v": "运动"\n       },\n       {\n        "n": "农村",\n        "v": "农村"\n       },\n       {\n        "n": "儿童",\n        "v": "儿童"\n       },\n       {\n        "n": "网络电影",\n        "v": "网络电影"\n       }\n      ]\n     },\n     {\n      "key": "area",\n      "name": "地区",\n      "value": [\n       {\n        "n": "大陆",\n        "v": "大陆"\n       },\n       {\n        "n": "香港",\n        "v": "香港"\n       },\n       {\n        "n": "台湾",\n        "v": "台湾"\n       },\n       {\n        "n": "美国",\n        "v": "美国"\n       },\n       {\n        "n": "法国",\n        "v": "法国"\n       },\n       {\n        "n": "英国",\n        "v": "英国"\n       },\n       {\n        "n": "日本",\n        "v": "日本"\n       },\n       {\n        "n": "韩国",\n        "v": "韩国"\n       },\n       {\n        "n": "德国",\n        "v": "德国"\n       },\n       {\n        "n": "泰国",\n        "v": "泰国"\n       },\n       {\n        "n": "印度",\n        "v": "印度"\n       },\n       {\n        "n": "意大利",\n        "v": "意大利"\n       },\n       {\n        "n": "西班牙",\n        "v": "西班牙"\n       },\n       {\n        "n": "加拿大",\n        "v": "加拿大"\n       },\n       {\n        "n": "其他",\n        "v": "其他"\n       }\n      ]\n     },\n     {\n      "key": "lang",\n      "name": "语言",\n      "value": [\n       {\n        "n": "国语",\n        "v": "国语"\n       },\n       {\n        "n": "英语",\n        "v": "英语"\n       },\n       {\n        "n": "粤语",\n        "v": "粤语"\n       },\n       {\n        "n": "闽南语",\n        "v": "闽南语"\n       },\n       {\n        "n": "韩语",\n        "v": "韩语"\n       },\n       {\n        "n": "日语",\n        "v": "日语"\n       },\n       {\n        "n": "法语",\n        "v": "法语"\n       },\n       {\n        "n": "德语",\n        "v": "德语"\n       },\n       {\n        "n": "其它",\n        "v": "其它"\n       }\n      ]\n     },\n     {\n      "key": "year",\n      "name": "年份",\n      "value": [\n       {\n        "n": "2026",\n        "v": "2026"\n       },\n       {\n        "n": "2025",\n        "v": "2025"\n       },\n       {\n        "n": "2024",\n        "v": "2024"\n       },\n       {\n        "n": "2023",\n        "v": "2023"\n       },\n       {\n        "n": "2022",\n        "v": "2022"\n       },\n       {\n        "n": "2021",\n        "v": "2021"\n       },\n       {\n        "n": "2020",\n        "v": "2020"\n       },\n       {\n        "n": "2019",\n        "v": "2019"\n       },\n       {\n        "n": "2018",\n        "v": "2018"\n       },\n       {\n        "n": "2017",\n        "v": "2017"\n       },\n       {\n        "n": "2016",\n        "v": "2016"\n       },\n       {\n        "n": "2015",\n        "v": "2015"\n       },\n       {\n        "n": "2014",\n        "v": "2014"\n       },\n       {\n        "n": "2013",\n        "v": "2013"\n       },\n       {\n        "n": "2012",\n        "v": "2012"\n       },\n       {\n        "n": "2011",\n        "v": "2011"\n       },\n       {\n        "n": "2010",\n        "v": "2010"\n       }\n      ]\n     },\n     {\n      "key": "extend_sort",\n      "name": "排序",\n      "value": [\n       {\n        "n": "最新",\n        "v": "最新"\n       },\n       {\n        "n": "最热",\n        "v": "最热"\n       },\n       {\n        "n": "好评",\n        "v": "好评"\n       }\n      ]\n     }\n    ],\n    "21": [\n     {\n      "key": "class",\n      "name": "类型",\n      "value": [\n       {\n        "n": "古装",\n        "v": "古装"\n       },\n       {\n        "n": "战争",\n        "v": "战争"\n       },\n       {\n        "n": "青春",\n        "v": "青春"\n       },\n       {\n        "n": "偶像",\n        "v": "偶像"\n       },\n       {\n        "n": "喜剧",\n        "v": "喜剧"\n       },\n       {\n        "n": "家庭",\n        "v": "家庭"\n       },\n       {\n        "n": "犯罪",\n        "v": "犯罪"\n       },\n       {\n        "n": "动作",\n        "v": "动作"\n       },\n       {\n        "n": "奇幻",\n        "v": "奇幻"\n       },\n       {\n        "n": "剧情",\n        "v": "剧情"\n       },\n       {\n        "n": "历史",\n        "v": "历史"\n       },\n       {\n        "n": "经典",\n        "v": "经典"\n       },\n       {\n        "n": "乡村",\n        "v": "乡村"\n       },\n       {\n        "n": "情景",\n        "v": "情景"\n       },\n       {\n        "n": "商战",\n        "v": "商战"\n       },\n       {\n        "n": "网剧",\n        "v": "网剧"\n       },\n       {\n        "n": "其他",\n        "v": "其他"\n       }\n      ]\n     },\n     {\n      "key": "area",\n      "name": "地区",\n      "value": [\n       {\n        "n": "内地",\n        "v": "内地"\n       },\n       {\n        "n": "韩国",\n        "v": "韩国"\n       },\n       {\n        "n": "香港",\n        "v": "香港"\n       },\n       {\n        "n": "台湾",\n        "v": "台湾"\n       },\n       {\n        "n": "日本",\n        "v": "日本"\n       },\n       {\n        "n": "美国",\n        "v": "美国"\n       },\n       {\n        "n": "泰国",\n        "v": "泰国"\n       },\n       {\n        "n": "英国",\n        "v": "英国"\n       },\n       {\n        "n": "新加坡",\n        "v": "新加坡"\n       },\n       {\n        "n": "其他",\n        "v": "其他"\n       }\n      ]\n     },\n     {\n      "key": "lang",\n      "name": "语言",\n      "value": [\n       {\n        "n": "国语",\n        "v": "国语"\n       },\n       {\n        "n": "英语",\n        "v": "英语"\n       },\n       {\n        "n": "粤语",\n        "v": "粤语"\n       },\n       {\n        "n": "闽南语",\n        "v": "闽南语"\n       },\n       {\n        "n": "韩语",\n        "v": "韩语"\n       },\n       {\n        "n": "日语",\n        "v": "日语"\n       },\n       {\n        "n": "其它",\n        "v": "其它"\n       }\n      ]\n     },\n     {\n      "key": "year",\n      "name": "年份",\n      "value": [\n       {\n        "n": "2026",\n        "v": "2026"\n       },\n       {\n        "n": "2025",\n        "v": "2025"\n       },\n       {\n        "n": "2024",\n        "v": "2024"\n       },\n       {\n        "n": "2023",\n        "v": "2023"\n       },\n       {\n        "n": "2022",\n        "v": "2022"\n       },\n       {\n        "n": "2021",\n        "v": "2021"\n       },\n       {\n        "n": "2020",\n        "v": "2020"\n       },\n       {\n        "n": "2019",\n        "v": "2019"\n       },\n       {\n        "n": "2018",\n        "v": "2018"\n       },\n       {\n        "n": "2017",\n        "v": "2017"\n       },\n       {\n        "n": "2016",\n        "v": "2016"\n       },\n       {\n        "n": "2015",\n        "v": "2015"\n       },\n       {\n        "n": "2014",\n        "v": "2014"\n       },\n       {\n        "n": "2013",\n        "v": "2013"\n       },\n       {\n        "n": "2012",\n        "v": "2012"\n       },\n       {\n        "n": "2011",\n        "v": "2011"\n       },\n       {\n        "n": "2010",\n        "v": "2010"\n       },\n       {\n        "n": "2009",\n        "v": "2009"\n       },\n       {\n        "n": "2008",\n        "v": "2008"\n       },\n       {\n        "n": "2007",\n        "v": "2007"\n       },\n       {\n        "n": "2006",\n        "v": "2006"\n       },\n       {\n        "n": "2005",\n        "v": "2005"\n       },\n       {\n        "n": "2004",\n        "v": "2004"\n       },\n       {\n        "n": "2003",\n        "v": "2003"\n       },\n       {\n        "n": "2002",\n        "v": "2002"\n       },\n       {\n        "n": "2001",\n        "v": "2001"\n       },\n       {\n        "n": "2000",\n        "v": "2000"\n       }\n      ]\n     },\n     {\n      "key": "extend_sort",\n      "name": "排序",\n      "value": [\n       {\n        "n": "最新",\n        "v": "最新"\n       },\n       {\n        "n": "最热",\n        "v": "最热"\n       },\n       {\n        "n": "好评",\n        "v": "好评"\n       }\n      ]\n     }\n    ],\n    "22": [\n     {\n      "key": "class",\n      "name": "类型",\n      "value": [\n       {\n        "n": "选秀",\n        "v": "选秀"\n       },\n       {\n        "n": "情感",\n        "v": "情感"\n       },\n       {\n        "n": "访谈",\n        "v": "访谈"\n       },\n       {\n        "n": "播报",\n        "v": "播报"\n       },\n       {\n        "n": "旅游",\n        "v": "旅游"\n       },\n       {\n        "n": "音乐",\n        "v": "音乐"\n       },\n       {\n        "n": "美食",\n        "v": "美食"\n       },\n       {\n        "n": "纪实",\n        "v": "纪实"\n       },\n       {\n        "n": "曲艺",\n        "v": "曲艺"\n       },\n       {\n        "n": "生活",\n        "v": "生活"\n       },\n       {\n        "n": "游戏互动",\n        "v": "游戏互动"\n       },\n       {\n        "n": "财经",\n        "v": "财经"\n       },\n       {\n        "n": "求职",\n        "v": "求职"\n       }\n      ]\n     },\n     {\n      "key": "area",\n      "name": "地区",\n      "value": [\n       {\n        "n": "内地",\n        "v": "内地"\n       },\n       {\n        "n": "港台",\n        "v": "港台"\n       },\n       {\n        "n": "日韩",\n        "v": "日韩"\n       },\n       {\n        "n": "欧美",\n        "v": "欧美"\n       }\n      ]\n     },\n     {\n      "key": "lang",\n      "name": "语言",\n      "value": [\n       {\n        "n": "国语",\n        "v": "国语"\n       },\n       {\n        "n": "英语",\n        "v": "英语"\n       },\n       {\n        "n": "粤语",\n        "v": "粤语"\n       },\n       {\n        "n": "闽南语",\n        "v": "闽南语"\n       },\n       {\n        "n": "韩语",\n        "v": "韩语"\n       },\n       {\n        "n": "日语",\n        "v": "日语"\n       },\n       {\n        "n": "其它",\n        "v": "其它"\n       }\n      ]\n     },\n     {\n      "key": "year",\n      "name": "年份",\n      "value": [\n       {\n        "n": "2026",\n        "v": "2026"\n       },\n       {\n        "n": "2025",\n        "v": "2025"\n       },\n       {\n        "n": "2024",\n        "v": "2024"\n       },\n       {\n        "n": "2023",\n        "v": "2023"\n       },\n       {\n        "n": "2022",\n        "v": "2022"\n       },\n       {\n        "n": "2021",\n        "v": "2021"\n       },\n       {\n        "n": "2020",\n        "v": "2020"\n       },\n       {\n        "n": "2019",\n        "v": "2019"\n       },\n       {\n        "n": "2018",\n        "v": "2018"\n       },\n       {\n        "n": "2017",\n        "v": "2017"\n       },\n       {\n        "n": "2016",\n        "v": "2016"\n       },\n       {\n        "n": "2015",\n        "v": "2015"\n       },\n       {\n        "n": "2014",\n        "v": "2014"\n       },\n       {\n        "n": "2013",\n        "v": "2013"\n       },\n       {\n        "n": "2012",\n        "v": "2012"\n       },\n       {\n        "n": "2011",\n        "v": "2011"\n       },\n       {\n        "n": "2010",\n        "v": "2010"\n       }\n      ]\n     },\n     {\n      "key": "extend_sort",\n      "name": "排序",\n      "value": [\n       {\n        "n": "最新",\n        "v": "最新"\n       },\n       {\n        "n": "最热",\n        "v": "最热"\n       },\n       {\n        "n": "好评",\n        "v": "好评"\n       }\n      ]\n     }\n    ],\n    "23": [\n     {\n      "key": "year",\n      "name": "年份",\n      "value": [\n       {\n        "n": "2026",\n        "v": "2026"\n       },\n       {\n        "n": "2025",\n        "v": "2025"\n       },\n       {\n        "n": "2024",\n        "v": "2024"\n       },\n       {\n        "n": "2023",\n        "v": "2023"\n       },\n       {\n        "n": "2022",\n        "v": "2022"\n       },\n       {\n        "n": "2021",\n        "v": "2021"\n       },\n       {\n        "n": "2020",\n        "v": "2020"\n       },\n       {\n        "n": "2019",\n        "v": "2019"\n       },\n       {\n        "n": "2018",\n        "v": "2018"\n       },\n       {\n        "n": "2017",\n        "v": "2017"\n       },\n       {\n        "n": "2016",\n        "v": "2016"\n       }\n      ]\n     },\n     {\n      "key": "extend_sort",\n      "name": "排序",\n      "value": [\n       {\n        "n": "最新",\n        "v": "最新"\n       },\n       {\n        "n": "最热",\n        "v": "最热"\n       },\n       {\n        "n": "好评",\n        "v": "好评"\n       }\n      ]\n     }\n    ],\n    "24": [\n     {\n      "key": "class",\n      "name": "类型",\n      "value": [\n       {\n        "n": "重生民国",\n        "v": "重生民国"\n       },\n       {\n        "n": "穿越年代",\n        "v": "穿越年代"\n       },\n       {\n        "n": "现代言情",\n        "v": "现代言情"\n       },\n       {\n        "n": "反转爽文",\n        "v": "反转爽文"\n       },\n       {\n        "n": "女恋总裁",\n        "v": "女恋总裁"\n       },\n       {\n        "n": "闪婚离婚",\n        "v": "闪婚离婚"\n       },\n       {\n        "n": "都市脑洞",\n        "v": "都市脑洞"\n       },\n       {\n        "n": "古装仙侠",\n        "v": "古装仙侠"\n       },\n       {\n        "n": "其它",\n        "v": "其它"\n       }\n      ]\n     },\n     {\n      "key": "year",\n      "name": "年份",\n      "value": [\n       {\n        "n": "2026",\n        "v": "2026"\n       },\n       {\n        "n": "2025",\n        "v": "2025"\n       },\n       {\n        "n": "2024",\n        "v": "2024"\n       },\n       {\n        "n": "2023",\n        "v": "2023"\n       },\n       {\n        "n": "2022",\n        "v": "2022"\n       },\n       {\n        "n": "2021",\n        "v": "2021"\n       },\n       {\n        "n": "2020",\n        "v": "2020"\n       },\n       {\n        "n": "2019",\n        "v": "2019"\n       },\n       {\n        "n": "2018",\n        "v": "2018"\n       },\n       {\n        "n": "2017",\n        "v": "2017"\n       },\n       {\n        "n": "2016",\n        "v": "2016"\n       }\n      ]\n     },\n     {\n      "key": "extend_sort",\n      "name": "排序",\n      "value": [\n       {\n        "n": "最新",\n        "v": "最新"\n       },\n       {\n        "n": "最热",\n        "v": "最热"\n       },\n       {\n        "n": "好评",\n        "v": "好评"\n       }\n      ]\n     }\n    ]\n   }\n  },\n  "homeVideoContent": {\n   "list": "$.list"\n  },\n  "categoryContent": {\n   "steps": [\n    {\n     "path": "/api.php/web/filter/vod?type_name={tid}&page={pg}",\n     "method": "get"\n    }\n   ],\n   "resp": [\n    "list",\n    "page",\n    "pagecount",\n    "limit",\n    "total"\n   ],\n   "list": "$.list"\n  },\n  "detailContent": {\n   "resp": [\n    "vod_id",\n    "vod_name",\n    "vod_pic",\n    "vod_remarks",\n    "vod_year",\n    "vod_area",\n    "vod_actor",\n    "vod_director",\n    "vod_content",\n    "vod_play_from",\n    "vod_play_url"\n   ],\n   "map": {\n    "vod_id": "vod_id",\n    "vod_name": "vod_name",\n    "vod_pic": "vod_pic",\n    "vod_remarks": "vod_remarks",\n    "vod_year": "vod_year",\n    "vod_area": "vod_area",\n    "vod_actor": "vod_actor",\n    "vod_director": "vod_director",\n    "vod_content": "vod_content"\n   }\n  },\n  "playerContent": {\n   "steps": [\n    {\n     "path": "http",\n     "method": "get"\n    },\n    {\n     "path": "/api.php/web/play/",\n     "method": "get"\n    }\n   ],\n   "resp": [\n    "url",\n    "header",\n    "parse",\n    "Referer"\n   ],\n   "url": "$.url"\n  },\n  "searchContent": {\n   "list": "$.list"\n  }\n },\n "conf": {\n  "paths": 100,\n  "fields": 0,\n  "crypto": 0,\n  "classes": 90,\n  "filters": 85,\n  "map": 80\n },\n "todo": [\n  "没找到 RSA 公钥：如果源要发加密包，得手工补",\n  "没找到 RSA 私钥：回包若是加密的，解不开",\n  "playerContent 有 2 个请求，字段归属按路径归段，需人核一次",\n  "域名取自 dex 常量（内部类客户端宿主优先）：https://323433ssdfd.top, http://122.228.193.199:30399, http://122.228.193.211:18008"\n ],\n "a3": {\n  "tiers": {\n   "天堂": {\n    "host": "http://122.228.193.211:18008",\n    "site": "https://dyttandroid04-1372779881.cos.ap-shanghai.myqcloud.com/app_dyttandroid.txt",\n    "dataKey": "D2KREWRIBVNAUJJYEDL4VFHOY2Q0PQ==",\n    "pkg": "com.dytiantang.one",\n    "appName": "电影天堂",\n    "version": "3.0.0.7",\n    "decrypt": 0\n   },\n   "华谊": {\n    "host": "http://43.240.158.154:18004",\n    "site": "https://1851089669.cdn.123clouddisk.com/1851089669/44107727",\n    "dataKey": "V04XQZNYRWN6T0JODZFIAG5CTZB3PT0=",\n    "pkg": "com.lxf.sncgtzxyx",\n    "appName": "华谊",\n    "version": "6.0.0.1",\n    "decrypt": 0\n   },\n   "苹果": {\n    "host": "http://122.228.193.211:18008",\n    "site": "https://xpgandroid03-1372779881.cos.ap-beijing.myqcloud.com/app_xpg_android.txt",\n    "dataKey": "S0VNDTJHOFHHCNMRAW5IV2TOS2PBPQ==",\n    "pkg": "com.juechufsh.android.xpg1",\n    "appName": "小苹果",\n    "version": "1.0.0.3",\n    "decrypt": 0\n   }\n  },\n  "default": "天堂",\n  "pub": "MIGfMA0GCSqGSIb3DQEBAQUAA4GNADCBiQKBgQCr8SzZhjYy+rsya1K09t8d2K50pWFoBkgUqMpKOiW+3IEVKd4eTdvg9RSOjQ82kypL6R9BnsmrS1V8s4PVDwjQbUtYhTPPC9Hz16qY7rpD6m0d2vr09/UpWQ5uOy9PR0QTrsioveZ+DIe9jc3C+zBCu/kZSY/R8stwJoiitki3gwIDAQAB",\n  "div": "OC1A06E197EF10CF3F6058CA7A803B5E",\n  "cbc": "ed5fdsgucxumegqa",\n  "zone": "/api/v5/find/app/zone",\n  "list": "/api/proto/v5/drama/category",\n  "cats": "/api/v3/drama/getCategory?orderBy=type_id",\n  "f_id": 3,\n  "f_name": 5,\n  "f_pic": 2,\n  "f_remarks": 13,\n  "kv": {\n   "pagesize": "21",\n   "vodOrderBy": "最新",\n   "typeId1": "{tid}",\n   "page": "{pg}"\n  },\n  "detail": {\n   "ok": true,\n   "num": 29,\n   "map": {\n    "vod_name": 9,\n    "vod_pic": 8,\n    "vod_remarks": 26,\n    "vod_year": 18,\n    "vod_area": 1,\n    "vod_actor": 25,\n    "vod_director": 12,\n    "vod_content": 6\n   },\n   "ep": [\n    10,\n    9,\n    9,\n    4,\n    3,\n    2\n   ]\n  },\n  "dev": {\n   "country": "CN",\n   "vName": "{version}",\n   "cpuId": "MT6893Z%2FCZA",\n   "young": "0",\n   "facturer": "OnePlus",\n   "pkg": "{pkg}",\n   "uuid": "{udid}",\n   "resolution": "1080x2272",\n   "mac": "02%3A00%3A00%3A00%3A00%3A00",\n   "abid": "397",\n   "model": "PJX110",\n   "plat": "android",\n   "udid": "{udid}",\n   "dpi": "440",\n   "net": "1",\n   "lang": "zh",\n   "brand": "OnePlus",\n   "density": "2.75",\n   "appName": "{appName}",\n   "cpu": "arm64-v8a",\n   "chid": "10000",\n   "carrier": "%E8%81%94%E9%80%9A",\n   "_vOsCode": "36",\n   "vOs": "16",\n   "v": "1",\n   "tenantId": "",\n   "vApp": "",\n   "device": "0",\n   "androidID": "{udid}"\n  },\n  "heads": {\n   "headers": [\n    [\n     "User-Agent",\n     "okhttp/3.12.1"\n    ],\n    [\n     "Accept",\n     "application/x-protobuf"\n    ],\n    [\n     "Content-Type",\n     "application/x-protobuf"\n    ],\n    [\n     "Cache-Control",\n     "no-cache"\n    ]\n   ],\n   "pp_head": "publicParams",\n   "pk_key": "paramsData",\n   "k_sig": "sig",\n   "k_rnd": "random_str",\n   "k_ts": "timestamp",\n   "k_s2": "sig2",\n   "k_s3": "sig3",\n   "rndlen": 16,\n   "cut2": 8\n  },\n  "optmap": {\n   "area": "vodArea",\n   "lang": "vodLang",\n   "class": "vodClass",\n   "year": "vodYear"\n  },\n  "detail_path": "/api/proto/v5/drama/getDetail",\n  "play_path": "/api/proto/v5/videoUsableUrl",\n  "search_path": "/api/proto/v5/drama/search"\n },\n "bases": [\n  "https://323433ssdfd.top",\n  "http://122.228.193.199:30399",\n  "http://122.228.193.211:18008"\n ]\n}')

# 默认 ext（TVBox 配置里可以不给，给了就以配置为准）
EXT_DEFAULT = json.loads('{}')

# ====================================================================
# 通用解释器
# ====================================================================

def _D(obj, **kw):
    """壳约定：Spider 方法返回 dict，而不是 json 文本。

    影视仓拿到 str 时不会自己解析，栏目会被整个丢掉 —— 界面表现就是主页一片空白、
    连一个分类都不显示。所以这里直接把对象返回去；**kw 只是为了保留调用点
    （json.dumps(..., ensure_ascii=False)）的原样形态，一律忽略。
    """
    return obj


def _fill_path(url, vars_=None):
    """把 path 里的 {tid} / {pg} / {id} / {flag} / {key} 换成实际值。

    为什么需要：jar 里的请求地址经常是运行时拼的 ——
        bubu.api + "/filter/vod?type_name=" + urlEncode(tid) + "&page=" + pg
    归约到 SPEC 时只剩字面量那段，「type_name=」后面是空的，于是请求永远带着
    空参数发出去（栏目点进去 0 条）。SPEC 里把这段写成 {tid}，这里按同名请求参数填回。
    填不到就留空 —— 与改动之前「原样发空值」的行为一致，不会更差。
    """
    import re as _re
    import urllib.parse as _up
    v = vars_ if isinstance(vars_, dict) else {}

    def rep(m):
        k = m.group(1)
        x = v.get(k)
        if x is None:
            x = ''
        return _up.quote(str(x), safe='')
    return _re.sub(r'\{(\w+)\}', rep, url)


class Spider(object):
    """影视仓 / TVBox 的 python 源接口。全部行为由上面的 SPEC 决定。"""

    def __init__(self):
        self.base = ''
        self.token = ''
        self.uid = ''
        self.ext = {}
        self.ready = False
        self.last_error = ''
        self.a3 = {}

    # ---------------------------------------------------------- 框架接口

    def getName(self):
        return SPEC.get('name') or 'jarscan'

    def init(self, extend=''):
        try:
            if not extend and EXT_DEFAULT:
                extend = json.dumps(EXT_DEFAULT, ensure_ascii=False)
            self.ext = json.loads(extend) if extend else {}
            if not isinstance(self.ext, dict):
                self.ext = {}
        except Exception:
            self.ext = {}
        if 'site' not in self.ext:
            for k in ('host', 'url', 'api'):
                if isinstance(self.ext.get(k), str) and self.ext[k].startswith('http'):
                    self.ext['site'] = self.ext[k]
                    break
        self.base = pick_base(self.ext, {'bases': SPEC.get('bases') or []})
        if not self.base:
            # ext 没给站点时，用 SPEC 里写死的绝对 URL 反推一个 base
            for it in (SPEC.get('entries') or {}).values():
                for st in (it.get('steps') or []):
                    m = re.match(r'^(https?://[^/]+)', st.get('path') or '')
                    if m:
                        self.base = m.group(1)
                        break
                if self.base:
                    break
        # 轮换队列：探测出来的优先，其余按原顺序垫后（域名会轮换失效）
        cands = []
        for v in (self.ext.get('site'), (SPEC.get('bases') or [])):
            if isinstance(v, str):
                v = [x.strip() for x in v.split(',') if x.strip()]
            for u in (v or []):
                if u not in cands:
                    cands.append(u)
        self._bases = ([self.base] if self.base else []) + [u for u in cands if u != self.base]
        # A3 支自带宿主（档位表 + 远端配置），不依赖 base，所以放在 base 判空之前
        try:
            self._a3_boot()
        except Exception:
            self.a3 = {}
        if not self.base and not self._a3_live():
            self.last_error = '没有可用域名（ext.site 为空且 SPEC.bases 为空）'
            return
        try:
            self._login()
            self.ready = True
        except Exception as e:
            self.ready = False
            self.last_error = '%s: %s' % (type(e).__name__, e)

    # ---------------------------------------------------------- 登录

    def _login(self):
        fam = SPEC.get('family') or ''
        if fam == 'gz360-device':
            return self._login_gz()
        au = SPEC.get('auth') or {}
        if au.get('token'):
            self.token = str(au['token'])
        if au.get('uid'):
            self.uid = str(au['uid'])

    def _login_gz(self):
        au = SPEC.get('auth') or {}
        dev = str(au.get('device_id') or '1a2b3c4d5e6f7g8h')
        hot = str(au.get('hot_key') or '')
        paths = au.get('paths') or {}
        new_key = sha1_hex(uuid.uuid4().hex).upper()
        buf = int32(int(time.time())) + int32(random.randint(-2147483648, 2147483647))
        buf += bytes([3, 0]) + int32(jhash(dev))
        if hot:
            buf += int32(jhash(hmac_sha1_b64(hot, buf)))
        old_key = b64e(buf)
        body = {'new_key': new_key, 'old_key': old_key}
        try:
            d = self._req(paths.get('signIn') or '/App/Authentication/Device/signIn', body)
        except IOError as e:
            if 'code=403' not in str(e):
                raise
            body['recommend_id'] = ''
            d = self._req(paths.get('signUp') or '/App/Authentication/Device/signUp', body)
        self.token = str(d.get('token') or '')
        self.uid = str(d.get('app_user_id') or '')
        if not self.token:
            raise IOError('登录没拿到 token：%r' % (list(d.keys())[:8],))

    # ---------------------------------------------------------- 请求

    def _req(self, path, params, method='', vars_=None):
        fam = SPEC.get('family') or ''
        if fam == 'gz360-device':
            return self._req_gz(path, params)
        return self._req_plain(path, params, method, vars_)

    def _req_plain(self, path, params, method='', vars_=None):
        if not path:
            return {}
        url = self._rebase(path)
        if '{' in url:
            url = _fill_path(url, vars_)
        hdr = dict(SPEC.get('header') or {})
        m = (method or SPEC.get('method') or 'post').lower()
        if m == 'get':
            return self._plain(url, 'GET', params or None, hdr)
        try:
            return self._plain(url, 'POST', params, hdr)
        except IOError as e:
            # 405/404 基本都是「其实该用 GET」；试一次 GET，通了就记住
            msg = str(e)
            if not any(x in msg for x in ('HTTP 405', 'HTTP 404', 'code=405', 'code=404')):
                raise
            d = self._plain(url, 'GET', params or None, hdr)
            SPEC['method'] = 'get'
            return d

    def _plain(self, url, verb, params, hdr):
        d = http_json(url, verb, params, hdr)
        code = d.get('code') if isinstance(d, dict) else None
        if code not in (None, 0, 1, 200):
            raise IOError('code=%s msg=%s' % (code, d.get('msg') or d.get('message')))
        return d

    def _req_gz(self, path, params):
        c = SPEC.get('crypto') or {}
        k1, k2 = randstr(16), randstr(16)
        body = json.dumps(params, ensure_ascii=False, separators=(',', ':'))
        enc = hex_up(aes_cbc_enc(k1, k2, body))
        keys = rsa_enc_b64(c.get('pub') or '',
                           json.dumps({'key': k1, 'iv': k2}, separators=(',', ':')))
        ts = str(int(time.time()))
        pairs = [('token_id', ''), ('token', self.token), ('phone_type', '1'),
                 ('request_key', enc), ('app_id', '1'), ('time', ts), ('keys', keys)]
        raw = ','.join('%s=%s' % kv for kv in pairs) + (c.get('salt') or '')
        pairs.append(('signature', md5_hex(raw).upper()))
        pairs.append(('phone_model', 'xiaomi-m2102k1c'))
        pairs.append(('ad_version', ''))
        hdr = dict(SPEC.get('header') or {})
        hdr['User-Agent'] = SPEC.get('ua') or 'okhttp/3.12.0'
        hdr['referer'] = self.base
        obj = self._send(path, pairs)
        code = obj.get('code')
        if code != 200:
            raise IOError('code=%s msg=%s' % (code, obj.get('msg') or obj.get('message')))
        if c.get('priv'):
            return unwrap_obj(c['priv'], obj)
        return obj.get('data') or {}

    def _send(self, path, pairs):
        """带域名轮换的发送：传输层坏 / 路由不存在就换下一个域名，协议错不换。"""
        last = ''
        for base in (self._bases or [self.base])[:4]:
            if not base:
                continue
            url = path if path.startswith('http') else base + path
            hdr = dict(SPEC.get('header') or {})
            hdr['User-Agent'] = SPEC.get('ua') or 'okhttp/3.12.0'
            hdr['referer'] = base
            try:
                st, tx = http(url, 'POST', dict(pairs), hdr)
            except Exception as e:
                last = '%s @%s' % (type(e).__name__, base)
                continue
            try:
                obj = json.loads(tx)
            except ValueError:
                last = 'HTTP %s 非 JSON @%s' % (st, base)
                if st and st < 500:
                    raise IOError(last + '：' + tx[:80])
                continue
            self.base = base
            if obj.get('code') in (300, 301, 302, 303, 304, 305):
                return obj          # 签名/token 类错误，换域名没用
            if obj.get('code') == 200:
                return obj
            last = 'code=%s msg=%s @%s' % (obj.get('code'), obj.get('msg') or '', base)
        raise IOError(last or '没有可用域名')

    def _rebase(self, path):
        """jar 里写死的域名基本都换过好几轮了：ext 给了站点就顶掉它的 host。

        只认「纯主机」形态的 site，避免把 .txt 之类的分发地址当 host。
        """
        if not path.startswith('http'):
            return (self.base or '') + path
        site = self.ext.get('site') if isinstance(self.ext, dict) else ''
        if isinstance(site, list):
            site = site[0] if site else ''
        if not isinstance(site, str) or not re.match(r'^https?://[^/]+/?$', site.strip()):
            return path
        rest = path.split('://', 1)[1]
        rest = rest[rest.find('/'):] if '/' in rest else '/'
        return site.strip().rstrip('/') + rest

    # ---------------------------------------------------------- 取值

    def _fill(self, body, kw=None):
        kw = dict(kw or {})
        base = {'tid': '', 'pg': '1', 'key': '', 'id': '', 'flag': '',
                'ts': str(int(time.time())),
                'token': self.token, 'uid': self.uid}
        base.update(kw)
        ext = self.ext if isinstance(self.ext, dict) else {}
        ext = ext.get('extend') if isinstance(ext.get('extend'), dict) else ext
        out = {}
        for k, t in (body or {}).items():
            if not isinstance(t, str):
                out[k] = t
                continue
            m = re.match(r'^\{(\w+)(?:\|(.*))?\}$', t)
            if not m:
                out[k] = t
                continue
            name, dft = m.group(1), m.group(2)
            v = base.get(name)
            if v in (None, ''):
                v = ext.get(name, dft if dft is not None else '')
            out[k] = '' if v is None else str(v)
        return out

    def _pick(self, raw, names):
        for n in names:
            v = raw.get(n)
            if v not in (None, ''):
                return v
        return ''

    def _v(self, raw, mp):
        mp = mp or {}
        get = lambda k, al: (raw.get(mp.get(k)) if mp.get(k) else None) or self._pick(raw, al)  # noqa: E731
        v = {
            'vod_id': str(get('vod_id', ('vod_id', 'id', 'vid', 'd_id')) or ''),
            'vod_name': str(get('vod_name', ('vod_name', 'c_name', 'name', 'title')) or ''),
            'vod_pic': str(get('vod_pic', ('vod_pic', 'c_pic', 'pic', 'cover')) or ''),
        }
        for key, al in (('vod_remarks', ('new_continue', 'vod_remarks', 'vod_continu', 'remarks')),
                        ('vod_year', ('vod_year', 'vod_addtime', 'year')),
                        ('vod_area', ('vod_area', 'area')),
                        ('vod_actor', ('vod_actor', 'actor')),
                        ('vod_director', ('vod_director', 'vod_directed', 'director')),
                        ('vod_content', ('vod_use_content', 'vod_content', 'content'))):
            val = get(key, al)
            if val not in (None, ''):
                v[key] = str(val)
        sc = get('vod_score', ('vod_scroe', 'vod_score', 'vod_douban_score', 'score'))
        if sc not in (None, ''):
            v['vod_remarks'] = ('%s 评分:%s' % (v.get('vod_remarks', ''), sc)).strip()
        return v

    def _list(self, entry, kw=None):
        item = (SPEC.get('entries') or {}).get(entry) or {}
        step = (item.get('steps') or [{}])[0]
        d = self._req(step.get('path') or '', self._fill(item.get('body'), kw),
                      step.get('method') or '', vars_=kw)
        lst = jlist(d, item.get('list') or '$.list')
        return [self._v(x, item.get('map')) for x in lst if isinstance(x, dict)]

    # ---------------------------------------------------------- 六个入口

    def homeContent(self, filter=False):
        if self._a3_live():
            try:
                cls = self._a3_cats()
            except Exception:
                cls = []
            if cls:
                out = {'class': cls}
                flt = self._a3_filters()
                if filter and flt:
                    out['filters'] = flt
                return _D(out, ensure_ascii=False)
        item = (SPEC.get('entries') or {}).get('homeContent') or {}
        out = {}
        classes = [{'type_id': a, 'type_name': b} for a, b in (item.get('classes') or [])]
        if classes:
            out['class'] = classes
        if filter and item.get('filters'):
            out['filters'] = item['filters']
        return _D(out, ensure_ascii=False)

    def homeVideoContent(self):
        item = (SPEC.get('entries') or {}).get('homeVideoContent') or {}
        try:
            return _D({'list': self._list('homeVideoContent')}, ensure_ascii=False)
        except Exception as e:
            return _D({'list': [], 'msg': str(e)}, ensure_ascii=False) \
                if item else _D({'list': []})

    def categoryContent(self, tid, pg, filter=False, extend=None):
        if self._a3_live():
            return self._a3_category(tid, pg, extend)
        try:
            lst = self._list('categoryContent', {'tid': str(tid), 'pg': str(pg)})
        except Exception as e:
            return _D({'list': [], 'msg': '%s: %s' % (type(e).__name__, e)},
                              ensure_ascii=False)
        n = int(pg or 1)
        return _D({'list': lst, 'page': n, 'pagecount': 9999,
                           'limit': 90, 'total': 999999}, ensure_ascii=False)

    def searchContent(self, key, quick=False):
        if self._a3_live():
            return self._a3_search(key, 1)
        try:
            lst = self._list('searchContent', {'key': key})
        except Exception as e:
            return _D({'list': [], 'msg': '%s: %s' % (type(e).__name__, e)},
                              ensure_ascii=False)
        return _D({'list': lst}, ensure_ascii=False)

    def detailContent(self, ids):
        if self._a3_live():
            return self._a3_detail(str(ids[0] if isinstance(ids, (list, tuple)) else ids))
        item = (SPEC.get('entries') or {}).get('detailContent') or {}
        vid = str(ids[0] if isinstance(ids, (list, tuple)) else ids)
        steps = item.get('steps') or []
        info_step = next((s for s in steps if s.get('role') == 'info'), steps[0] if steps else {})
        ep_step = next((s for s in steps if s.get('role') == 'episodes'), None)
        try:
            d = self._req(info_step.get('path') or '',
                          self._fill(info_step.get('body'), {'id': vid}),
                          vars_={'id': vid})
            info = jget(d, info_step.get('info') or '$.vodInfo') or d
            v = self._v(info if isinstance(info, dict) else {}, item.get('map'))
            v['vod_id'] = vid
            if ep_step:
                ep = self._req(ep_step.get('path') or '',
                               self._fill(ep_step.get('body'), {'id': vid}),
                               vars_={'id': vid})
                lines = jlist(ep, ep_step.get('list') or '$.list')
                order = item.get('quality_order') or ['1080']
                epspec = item.get('episode') or {}
                pkey = epspec.get('param') or 'play.{q}.param'
                tkey = epspec.get('title') or 'title'
                urls = []
                for i, line in enumerate(lines):
                    if not isinstance(line, dict):
                        continue
                    param = ''
                    for q in order:
                        cand = jget(line, pkey.replace('{q}', str(q)))
                        if cand:
                            param = str(cand)
                            break
                    if not param:
                        continue
                    title = str(jget(line, tkey) or (i + 1))
                    urls.append('%s$%s' % (title, b64e(param)))
                if urls:
                    v['vod_play_from'] = item.get('from') or SPEC.get('name') or ''
                    v['vod_play_url'] = '#'.join(urls)
        except Exception as e:
            return _D({'list': [], 'msg': '%s: %s' % (type(e).__name__, e)},
                              ensure_ascii=False)
        return _D({'list': [v]}, ensure_ascii=False)

    def playerContent(self, flag, pid, vipFlags=None):
        if self._a3_live() and pid:
            return self._a3_play(flag, pid)
        item = (SPEC.get('entries') or {}).get('playerContent') or {}
        step = (item.get('steps') or [{}])[0]
        try:
            if item.get('flag') == 'base64_qs':
                qs = b64d(flag).decode('utf-8', 'ignore')
                params = dict(urllib.parse.parse_qsl(qs))
                if 'vod_d_id' in params and 'vod_id' not in params:
                    params['vod_id'] = params.pop('vod_d_id')
            else:
                params = self._fill(item.get('body'),
                                    {'id': pid, 'flag': flag}) or {'flag': flag, 'id': pid}
            d = self._req(step.get('path') or '', params, step.get('method') or '',
                          vars_={'id': pid, 'flag': flag})
            url = jget(d, item.get('url') or '$.url') or ''
        except Exception as e:
            return _D({'parse': 1, 'url': '', 'msg': '%s: %s'
                               % (type(e).__name__, e)}, ensure_ascii=False)
        out = {'parse': 0, 'playUrl': '', 'url': url}
        if item.get('header'):
            out['header'] = json.dumps(item['header'], ensure_ascii=False)
        return _D(out, ensure_ascii=False)

    # ---------------------------------------------------------- A3 签名 protobuf 支
    # 这一类源在 jar 里藏了第二条通道：`configure()` 把档位表里的凭据塞进父类，
    # 请求走「公共参数签名头 + protobuf 体」，字面量那条只是备用明文支。
    # 本段只在 SPEC 里有 a3 段时生效；没有就是死代码，不影响别的源。

    def _a3_live(self):
        return bool((SPEC.get('a3') or {}).get('tiers'))

    def _a3_boot(self):
        cfg = SPEC.get('a3') or {}
        tiers = cfg.get('tiers') or {}
        name = str(self.ext.get('name') or self.ext.get('src') or cfg.get('default') or '')
        t = tiers.get(name) or tiers.get(cfg.get('default')) or {}
        self.a3 = {
            'host': str(self.ext.get('host') or t.get('host') or '').rstrip('/'),
            'site': str(self.ext.get('site') or t.get('site') or ''),
            'dk': t.get('dataKey') or '',
            'pkg': t.get('pkg') or '',
            'app': t.get('appName') or '',
            'ver': t.get('version') or '',
            'sec': '',
            'done': False,
        }
        return bool(self.a3.get('host'))

    def _a3_params(self):
        cfg = SPEC.get('a3') or {}
        dev = cfg.get('dev') or {}
        a = self.a3
        ver = a.get('ver') or ''
        udid = str(self.ext.get('udid') or '').strip()
        if not udid:
            udid = ''.join(random.choice('0123456789abcdef') for _ in range(32))
        if dev:
            # 键、顺序、默认值全部照 jar 的 `params()` 读出来，不在这里写死设备指纹：
            # 换一个同族 App（不同机型/渠道/包名）也能直接用。
            sub = {'pkg': a.get('pkg') or '', 'appName': a.get('app') or '',
                   'udid': udid, 'version': ver}
            out = {}
            for k, v in dev.items():
                if isinstance(v, str) and len(v) > 2 and v[0] == '{' and v[-1] == '}':
                    out[k] = sub.get(v[1:-1], '')
                else:
                    out[k] = v if v is not None else ''
        else:
            # 抽不到设备表才用这一族实测的缺省（设备指纹兜底，不是站点字面量）
            out = {'country': 'CN', 'vName': ver, 'cpuId': 'MT6893Z%2FCZA', 'young': '0',
                   'facturer': 'OnePlus', 'pkg': a.get('pkg') or '', 'uuid': udid,
                   'resolution': '1080x2272', 'mac': '02%3A00%3A00%3A00%3A00%3A00',
                   'abid': '397', 'model': 'PJX110', 'plat': 'android', 'udid': udid,
                   'dpi': '440', 'net': '1', 'lang': 'zh', 'brand': 'OnePlus',
                   'density': '2.75', 'appName': a.get('app') or '', 'cpu': 'arm64-v8a',
                   'chid': '10000', 'carrier': '%E8%81%94%E9%80%9A', '_vOsCode': '36',
                   'vOs': '16', 'v': '1', 'tenantId': '', 'vApp': ver.replace('.', ''),
                   'device': '0', 'androidID': udid}
        out['pkg'] = a.get('pkg') or out.get('pkg') or ''
        out['appName'] = a.get('app') or out.get('appName') or ''
        out['udid'] = udid
        out['uuid'] = udid
        out['androidID'] = udid
        out['vName'] = ver
        out['vApp'] = ver.replace('.', '')
        return out

    def _a3_head(self, pk=''):
        import time as _t
        cfg = SPEC.get('a3') or {}
        hs = cfg.get('heads') or {}
        ts = int(_t.time() * 1000)
        r16 = randstr(int(hs.get('rndlen') or 16))
        p = self._a3_params()
        try:
            p[hs.get('k_sig') or 'sig'] = rsa_enc_b64(
                pk or cfg.get('pub') or '',
                str(ts) + r16 + (self.a3.get('ver') or '').replace('.', ''))
        except Exception:
            pass
        e = ''
        try:
            e = b64e(aes_ecb_enc(cfg.get('div') or '', str(ts) + r16))
        except Exception:
            pass
        cut = int(hs.get('cut2') or 8)
        p[hs.get('k_rnd') or 'random_str'] = r16
        p[hs.get('k_ts') or 'timestamp'] = ts
        p[hs.get('k_s2') or 'sig2'] = e[:cut]
        p[hs.get('k_s3') or 'sig3'] = e[cut:] if len(e) > cut else ''
        pp = ''
        try:
            k = cfg.get('cbc') or ''
            pp = hex_lo(aes_cbc_enc(k, k, json.dumps(p, separators=(',', ':'),
                                                      ensure_ascii=False)))
        except Exception:
            pass
        h = {}
        for kk, vv in (hs.get('headers') or []):
            h[kk] = vv
        if not h:
            h = {'User-Agent': 'okhttp/3.12.1', 'Accept': 'application/x-protobuf',
                 'Content-Type': 'application/x-protobuf', 'Cache-Control': 'no-cache'}
        h[hs.get('pp_head') or 'publicParams'] = json.dumps(
            {hs.get('pk_key') or 'paramsData': pp}, separators=(',', ':'))
        return h

    def _a3_body(self, kv):
        import time as _t
        ts = int(_t.time() * 1000)
        r8 = randstr(8)
        r20 = randstr(20)
        qs = '&'.join('%s=%s' % (k, v) for k, v in kv.items() if v not in (None, ''))
        try:
            full = r8 + b64e(aes_ecb_enc(self.a3.get('dk') or '', qs + str(ts)))
        except Exception:
            full = r8
        cut = min(20, len(full))
        return b''.join([pb_bytes(1, full[:cut]), pb_bytes(2, full[cut:]),
                         pb_bytes(3, r20), pb_int(4, ts), pb_bytes(5, r8)])

    def _a3_ready(self):
        if self.a3.get('done'):
            return
        self.a3['done'] = True
        site = self.a3.get('site') or ''
        if site:
            try:
                _st, tx = http(site, 'GET', None, {}, 10)
                d = json.loads(tx)
                dom = str(d.get('domain') or d.get('url') or d.get('api') or '')
                if dom.lower().startswith('http'):
                    self.a3['host'] = dom.rstrip('/')
            except Exception:
                pass
        cfg = SPEC.get('a3') or {}
        zone = cfg.get('zone') or ''
        if not zone:
            return
        try:
            import time as _t
            ts = int(_t.time() * 1000)
            r16 = randstr(16)
            sig = rsa_enc_b64(cfg.get('pub') or '', str(ts) + r16)
            body = b''.join([pb_int(1, ts), pb_bytes(2, sig), pb_bytes(3, r16),
                             pb_bytes(4, r16), pb_bytes(5, randstr(16))])
            _st, raw = http_bytes(self.a3['host'] + zone, 'POST', body, self._a3_head())
            if pb_code(raw) == 200:
                inner = {n: v for n, w, v in pb_parse(pb_data(raw)) if w == 2}
                self.a3['sec'] = ''.join(inner.get(k, b'').decode('utf-8', 'ignore')
                                         for k in (1, 3, 4, 5))
        except Exception:
            pass

    def _a3_cats(self):
        cfg = SPEC.get('a3') or {}
        path = cfg.get('cats') or ''
        if not path:
            return []
        self._a3_ready()
        h = self._a3_head(self.a3.get('sec') or '')
        h['Accept'] = 'application/json'
        u = (self.a3.get('host') or '') + path
        if '?' not in path:
            u += '?orderBy=type_id'
        _st, tx = http(u, 'GET', None, h, 15)
        d = json.loads(tx)
        out, fv = [], {}
        for it in (d.get('data') or []):
            nm = str(it.get('name') or '').strip()
            if not nm or '公告' in nm:
                continue
            tid = str(it.get('id'))
            out.append({'type_id': tid, 'type_name': nm})
            # `converUrl` 是这一栏的筛选项值域（形如 {"class":"古装,战争"}）。
            # 值域只有接口自己知道，所以运行时读进来，不落 SPEC、不写死站点值。
            raw = it.get('converUrl') or ''
            if raw:
                try:
                    mm = json.loads(raw) if isinstance(raw, str) else raw
                    one = {}
                    for k, v in (mm or {}).items():
                        vals = [x.strip() for x in str(v).split(',') if x.strip()]
                        if vals:
                            one[k] = vals
                    if one:
                        fv[tid] = one
                except Exception:
                    pass
        self.a3['fv'] = fv
        return out

    def _a3_filters(self):
        cfg = SPEC.get('a3') or {}
        om = cfg.get('optmap') or {}
        fv = self.a3.get('fv') or {}
        names = {'vodClass': '类型', 'vodArea': '地区', 'vodYear': '年份', 'vodLang': '语言'}
        out = {}
        for tid, one in fv.items():
            groups = []
            for raw, vals in one.items():
                key = om.get(raw)
                if not key or not vals:
                    continue
                groups.append({'key': key, 'name': names.get(key, raw),
                               'value': [{'n': v, 'v': v} for v in vals]})
            if groups:
                out[str(tid)] = groups
        return out

    def _a3_list(self, tid, pg, extra=None):
        cfg = SPEC.get('a3') or {}
        kv = {}
        for k, v in (cfg.get('kv') or {}).items():
            kv[k] = str(v).replace('{tid}', str(tid)).replace('{pg}', str(pg or 1))
        for k, v in (extra or {}).items():
            if v not in (None, ''):
                kv[k] = str(v)
        return self._a3_items(self._a3_pbpost(cfg.get('list') or '', kv))

    def _a3_category(self, tid, pg, extend=None):
        cfg = SPEC.get('a3') or {}
        known = set((cfg.get('optmap') or {}).values())
        extra = {}
        if isinstance(extend, dict):
            for k, v in extend.items():
                if v not in (None, '') and (k in known or k.startswith('vod')):
                    extra[k] = str(v)
        try:
            lst = self._a3_list(tid, pg, extra)
        except Exception as e:
            return _D({'list': [], 'msg': '%s: %s' % (type(e).__name__, e)},
                      ensure_ascii=False)
        n = int(pg or 1)
        return _D({'list': lst, 'page': n,
                   'pagecount': n + (1 if len(lst) >= 20 else 0),
                   'limit': 21, 'total': len(lst)}, ensure_ascii=False)

    def _a3_pbpost(self, path, kv):
        self._a3_ready()
        _st, raw = http_bytes((self.a3.get('host') or '') + (path or ''), 'POST',
                              self._a3_body(kv),
                              self._a3_head(self.a3.get('sec') or ''))
        code = pb_code(raw)
        if code != 200:
            raise IOError('code=%s' % code)
        return pb_data(raw)

    def _a3_s(self, fm, num):
        v = fm.get(num)
        if isinstance(v, bytes):
            v = v.decode('utf-8', 'ignore')
        return str(v) if v is not None else ''

    def _a3_detail(self, vid):
        import re as _re
        cfg = SPEC.get('a3') or {}
        d = cfg.get('detail') or {}
        try:
            raw = self._a3_pbpost(cfg.get('detail_path') or '', {'id': vid})
        except Exception as e:
            return _D({'list': [], 'msg': '%s: %s' % (type(e).__name__, e)}, ensure_ascii=False)
        # 详情字段在**顶层**（jar 里是遍历顶层 List 建 num→值 的表），不在某个块内
        top = {a: c for a, w, c in pb_parse(raw) if w == 2}
        mp = d.get('map') or {}
        ep = d.get('ep') or [10, 9, 9, 4, 3, 2]
        froms, urls, order = {}, {}, []
        for n, w, v in pb_parse(raw):
            if n != (d.get('num') or 29) or w != 2 or not v:
                continue
            fm = {a: c for a, _w, c in pb_parse(v)}
            name = self._a3_s(fm, ep[0]) or self._a3_s(fm, ep[1]) or '默认'
            frm = self._a3_s(fm, ep[2]) or name
            link = self._a3_s(fm, ep[3]).strip()
            if not link:
                continue
            tag = self._a3_s(fm, ep[4]) or self._a3_s(fm, ep[5]) or '正片'
            # 集地址一律包成 ticket（换链器要的是「来源+地址」成对），
            # 直链与私有协议都由 `/videoUsableUrl` 统一换，避免按后缀猜类型
            link = b64e(json.dumps({'vodPlayFrom': frm, 'playUrl': link},
                                   separators=(',', ':')).encode('utf-8'))
            if name not in froms:
                froms[name] = []
                order.append(name)
            froms[name].append(tag + '$' + link)
        pic = self._a3_s(top, mp.get('vod_pic', 8)) or self._a3_s(top, 2)
        m = _re.search(r'https?://[^\x00-\x20"\\]+', pic)
        body = self._a3_s(top, mp.get('vod_content', 6)) or \
            _re.sub(r'<[^>]+>', '', self._a3_s(top, mp.get('vod_content', 7)))
        v = {
            'vod_id': vid,
            'vod_name': self._a3_s(top, mp.get('vod_name', 9)),
            'vod_pic': m.group(0) if m else '',
            'vod_remarks': self._a3_s(top, mp.get('vod_remarks', 26)),
            'vod_year': self._a3_s(top, mp.get('vod_year', 18)),
            'vod_area': self._a3_s(top, mp.get('vod_area', 1)),
            'vod_actor': self._a3_s(top, mp.get('vod_actor', 25)),
            'vod_director': self._a3_s(top, mp.get('vod_director', 12)),
            'vod_content': _re.sub(r'<[^>]+>', '', body).strip(),
            'vod_play_from': '$$$'.join(order),
            'vod_play_url': '$$$'.join('#'.join(froms[k]) for k in order),
        }
        return _D({'list': [v]}, ensure_ascii=False)

    def _a3_play(self, flag, pid):
        import re as _re
        cfg = SPEC.get('a3') or {}
        pid = str(pid).strip()
        if _re.search(r'^https?://', pid):
            return _D({'parse': 0, 'url': pid, 'header': {}}, ensure_ascii=False)
        try:
            obj = json.loads(b64d(pid).decode('utf-8', 'ignore'))
        except Exception:
            return _D({'parse': 0, 'url': pid, 'header': {}}, ensure_ascii=False)
        kv = {'vodPlayFrom': str(obj.get('vodPlayFrom') or ''),
              'playUrl': str(obj.get('playUrl') or pid)}
        try:
            raw = self._a3_pbpost(cfg.get('play_path') or '', kv)
        except Exception:
            return _D({'parse': 0, 'url': kv['playUrl'], 'header': {}}, ensure_ascii=False)
        url = ''
        for n, w, v in pb_parse(raw):
            if n == 1 and w == 2 and v:
                url = v.decode('utf-8', 'ignore')
                if url.startswith('http'):
                    break
        return _D({'parse': 0, 'url': url or kv['playUrl'], 'header': {}}, ensure_ascii=False)

    def _a3_search(self, key, pg):
        cfg = SPEC.get('a3') or {}
        path = cfg.get('search_path') or ''
        if not path:
            return _D({'list': []}, ensure_ascii=False)
        kv = {'searchKeys': str(key), 'page': str(pg or 1),
              'pagesize': str((cfg.get('kv') or {}).get('pagesize') or 21)}
        try:
            raw = self._a3_pbpost(path, kv)
        except Exception as e:
            return _D({'list': [], 'msg': '%s: %s' % (type(e).__name__, e)}, ensure_ascii=False)
        return _D({'list': self._a3_items(raw)}, ensure_ascii=False)

    def _a3_items(self, raw):
        import re as _re
        cfg = SPEC.get('a3') or {}
        fi, fn = cfg.get('f_id') or 3, cfg.get('f_name') or 5
        fp, fr = cfg.get('f_pic'), cfg.get('f_remarks')
        out = []
        for n, w, v in pb_parse(raw):
            if n != 1 or w != 2 or not v:
                continue
            f = {a: c for a, _w, c in pb_parse(v)}
            vid, nm = f.get(fi), f.get(fn)
            if isinstance(nm, bytes):
                nm = nm.decode('utf-8', 'ignore')
            if vid is None or not nm:
                continue
            pic = f.get(fp) if fp else b''
            if isinstance(pic, bytes):
                pic = pic.decode('utf-8', 'ignore')
            m = _re.search(r'https?://[^\x00-\x20"\\]+', pic or '')
            rm = f.get(fr) if fr else b''
            if isinstance(rm, bytes):
                rm = rm.decode('utf-8', 'ignore')
            out.append({'vod_id': str(vid), 'vod_name': nm,
                        'vod_pic': m.group(0) if m else '',
                        'vod_remarks': rm or ''})
        return out

