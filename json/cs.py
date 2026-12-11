# -*- coding: utf-8 -*-
# ============================================================================
#  cs —— 合并门面
#  由 tvtool 生成（模板版本 0.5）。这是一个"空门面"：本身没有任何源，
#  先把源合并进来，再拿去 TVBox 里用。
#
#  结构：
#    Spider          门面：首页 / 分类 / 搜索 / 详情 / 播放，五级齐全
#    _build()        makers 源表，tvtool 合并源时会往这里插 ('tag', 类名)
#    ORDER/LABELS    tag 顺序和显示名，合并时自动维护
#    UCATS           通用分类（电影/电视剧/综艺/动漫/短剧/纪录）
#  约定：
#    vod_id 形如 "tag:源内id"，线路名形如 "tag|原线路名"，
#    这样详情/播放能在多源合并后知道该回哪个源取值。
# ============================================================================
import base64
import binascii
import collections
import datetime
import gzip
import hashlib
import hmac
import json
import math
import os
import random
import re
import socket
import ssl
import struct
import sys
import threading
import time
import traceback
import urllib.error
import urllib.parse
import urllib.request
from urllib.parse import parse_qs, quote, unquote, urlencode, urljoin

try:
    import requests
except Exception:
    requests = None

# ------------------------------------------------------------- 传输层兜底
# 影视仓这类精简壳里经常没有 requests。源文件里 `requests.get(...)` 一调用
# 就是 AttributeError，现象是"分类出来了、点进去什么都没有"，或者首页干脆空。
# 下面补一个最小实现，只覆盖 get / post / Session / request 这几个口子；
# 环境里有真 requests 时这段完全不生效。
try:
    _HTTP_CTX = ssl._create_unverified_context()
except Exception:
    _HTTP_CTX = None


class _HttpResp(object):
    """假装成一个 requests.Response。"""

    def __init__(self, code, body, headers, url):
        self.status_code = int(code or 0)
        self.content = body or b''
        self.headers = headers or {}
        self.url = url
        self.encoding = ''

    @property
    def text(self):
        ctype = ''
        try:
            ctype = str(self.headers.get('Content-Type')
                        or self.headers.get('content-type') or '').lower()
        except Exception:
            ctype = ''
        m = re.search(r'charset=([\w-]+)', ctype)
        for enc in ([m.group(1)] if m else []) + ['utf-8', 'gb18030']:
            try:
                return self.content.decode(enc)
            except Exception:
                continue
        return self.content.decode('utf-8', 'replace')

    def json(self):
        return json.loads(self.text)

    def raise_for_status(self):
        if self.status_code >= 400:
            raise Exception('HTTP %s' % self.status_code)

    def __repr__(self):
        return '<_HttpResp %s %s>' % (self.status_code, self.url)


class _HttpSession(object):
    """最小会话：保留 headers / cookies，够源里 new 一个 Session 反复用。"""

    def __init__(self):
        self.headers = {}
        self.cookies = {}

    def _do(self, method, url, headers=None, data=None, timeout=20, **kw):
        h = {}
        try:
            h.update(self.headers or {})
        except Exception:
            pass
        if headers:
            try:
                h.update(headers)
            except Exception:
                pass
        params = kw.get('params')
        if params:
            sep = '&' if ('?' in url) else '?'
            try:
                url = url + sep + urllib.parse.urlencode(params)
            except Exception:
                pass
        body = data
        if body is None and kw.get('json') is not None:
            body = json.dumps(kw.get('json')).encode('utf-8')
            if not any(str(k).lower() == 'content-type' for k in h):
                h['Content-Type'] = 'application/json'
        if isinstance(body, str):
            body = body.encode('utf-8')
        if self.cookies:
            h['Cookie'] = '; '.join('%s=%s' % (k, v) for k, v in self.cookies.items())
        req = urllib.request.Request(url, data=body, headers=h, method=method)
        timeout = timeout or 20
        try:
            if _HTTP_CTX is not None:
                raw = urllib.request.urlopen(req, timeout=timeout, context=_HTTP_CTX)
            else:
                raw = urllib.request.urlopen(req, timeout=timeout)
        except urllib.error.HTTPError as exc:      # 4xx/5xx 也要拿到 body
            raw = exc
        except Exception:
            raise
        blob = raw.read()
        enc = ''
        try:
            enc = str(raw.headers.get('Content-Encoding') or '').lower()
        except Exception:
            pass
        if enc == 'gzip' or (blob[:2] == b'\x1f\x8b'):
            try:
                blob = gzip.decompress(blob)
            except Exception:
                pass
        try:
            for item in (raw.headers.get_all('Set-Cookie') or []):
                one = str(item).split(';')[0]
                if '=' in one:
                    k, v = one.split('=', 1)
                    self.cookies[k.strip()] = v.strip()
        except Exception:
            pass
        try:
            code = raw.getcode()
        except Exception:
            code = getattr(raw, 'code', 0)
        try:
            hd = dict(raw.headers)
        except Exception:
            hd = {}
        return _HttpResp(code, blob, hd, url)

    def get(self, url, **kw):
        return self._do('GET', url, **kw)

    def post(self, url, **kw):
        return self._do('POST', url, **kw)

    def request(self, method, url, **kw):
        return self._do(str(method or 'GET').upper(), url, **kw)

    def close(self):
        pass


class _HttpShim(object):
    """requests 的替身，接口按源里的用法挑着实现。"""

    def __init__(self):
        self.verify = False

    def get(self, url, **kw):
        return _HttpSession()._do('GET', url, **kw)

    def post(self, url, **kw):
        return _HttpSession()._do('POST', url, **kw)

    def request(self, method, url, **kw):
        return _HttpSession()._do(str(method or 'GET').upper(), url, **kw)

    def Session(self):
        return _HttpSession()

    def session(self):
        return _HttpSession()


_REQ_SHIM = _HttpShim()      # 合并源里的 requests 兜底都指向这个对象
if requests is None:
    requests = _REQ_SHIM

# ------------------------------------------------------------- 加密层兜底
# 影视仓 / AVBox 这类壳的 Python 只装 lxml、requests、pyquery，**没有**
# pycryptodome。橘汁、影探这些源全是 AES-CBC / AES-ECB + RSA 加密接口：
# 缺 Crypto 不只是"加载不了"（顶层裸 import 直接炸），而是解密全废。
# 下面是一份纯 Python 实现，接口按 pycryptodome 的用法对齐：
#   AES.new(key, AES.MODE_CBC, iv).encrypt/decrypt、AES.block_size、
#   pad/unpad、PKCS1_v1_5.new(RSA.import_key(pem)).encrypt
# 加密走查表（快 8 倍），解密走字节级 + 乘法表，速度和正确性都实测过。
def _pa_xtime(a):
    a <<= 1
    return (a ^ 0x1B) & 0xFF if a & 0x100 else a


def _pa_gmul(a, b):
    r = 0
    while b:
        if b & 1:
            r ^= a
        hi = a & 0x80
        a = (a << 1) & 0xFF
        if hi:
            a ^= 0x1B
        b >>= 1
    return r


_PA_SBOX = None
_PA_INV = None
_PA_TE = None
_PA_M9 = None
_PA_M11 = None
_PA_M13 = None
_PA_M14 = None


def _pa_tables():
    global _PA_SBOX, _PA_INV, _PA_TE, _PA_M9, _PA_M11, _PA_M13, _PA_M14
    if _PA_TE is not None:
        return
    exp = [0] * 256
    log = [0] * 256
    x = 1
    for i in range(255):
        exp[i] = x
        log[x] = i
        x = _pa_gmul(x, 0x03)
    sb = [0] * 256
    ib = [0] * 256
    for i in range(256):
        inv = 0 if i == 0 else exp[(255 - log[i]) % 255]
        t = inv
        s = inv
        for _ in range(4):
            s = ((s << 1) | (s >> 7)) & 0xFF
            t ^= s
        sb[i] = t ^ 0x63
        ib[sb[i]] = i
    _PA_SBOX = bytes(sb)
    _PA_INV = bytes(ib)
    _PA_M9 = bytes(_pa_gmul(v, 9) for v in range(256))
    _PA_M11 = bytes(_pa_gmul(v, 11) for v in range(256))
    _PA_M13 = bytes(_pa_gmul(v, 13) for v in range(256))
    _PA_M14 = bytes(_pa_gmul(v, 14) for v in range(256))
    te0 = [0] * 256
    for i in range(256):
        s = sb[i]
        s2 = _pa_xtime(s)
        te0[i] = (s2 << 24) | (s << 16) | (s << 8) | (s2 ^ s)
    te = [te0]
    for _ in range(3):
        te.append([((v >> 8) | ((v & 0xFF) << 24)) for v in te[-1]])
    _PA_TE = te


def _pa_expand(key):
    """轮密钥展开，返回 32 位字列表（4*nr+4 个）。"""
    _pa_tables()
    nk = len(key) // 4
    if nk not in (4, 6, 8):
        raise ValueError('bad aes key length')
    nr = nk + 6
    w = [int.from_bytes(key[i * 4:i * 4 + 4], 'big') for i in range(nk)]
    sb = _PA_SBOX
    rcon = 0x01000000
    for i in range(nk, 4 * (nr + 1)):
        t = w[i - 1]
        if i % nk == 0:
            t = ((t << 8) & 0xFFFFFFFF) | (t >> 24)
            t = ((sb[(t >> 24) & 0xFF] << 24) | (sb[(t >> 16) & 0xFF] << 16)
                 | (sb[(t >> 8) & 0xFF] << 8) | sb[t & 0xFF])
            t ^= rcon
            rcon = ((rcon << 1) ^ (0x1B000000 if rcon & 0x80000000 else 0)) & 0xFFFFFFFF
        elif nk > 6 and i % nk == 4:
            t = ((sb[(t >> 24) & 0xFF] << 24) | (sb[(t >> 16) & 0xFF] << 16)
                 | (sb[(t >> 8) & 0xFF] << 8) | sb[t & 0xFF])
        w.append((w[i - nk] ^ t) & 0xFFFFFFFF)
    return w


def _pa_enc_block(block, w):
    """单块加密（查表版）。"""
    nr = len(w) // 4 - 1
    te0, te1, te2, te3 = _PA_TE
    s0 = int.from_bytes(block[0:4], 'big') ^ w[0]
    s1 = int.from_bytes(block[4:8], 'big') ^ w[1]
    s2 = int.from_bytes(block[8:12], 'big') ^ w[2]
    s3 = int.from_bytes(block[12:16], 'big') ^ w[3]
    k = 4
    for _ in range(nr - 1):
        t0 = (te0[(s0 >> 24) & 0xFF] ^ te1[(s1 >> 16) & 0xFF]
              ^ te2[(s2 >> 8) & 0xFF] ^ te3[s3 & 0xFF] ^ w[k])
        t1 = (te0[(s1 >> 24) & 0xFF] ^ te1[(s2 >> 16) & 0xFF]
              ^ te2[(s3 >> 8) & 0xFF] ^ te3[s0 & 0xFF] ^ w[k + 1])
        t2 = (te0[(s2 >> 24) & 0xFF] ^ te1[(s3 >> 16) & 0xFF]
              ^ te2[(s0 >> 8) & 0xFF] ^ te3[s1 & 0xFF] ^ w[k + 2])
        t3 = (te0[(s3 >> 24) & 0xFF] ^ te1[(s0 >> 16) & 0xFF]
              ^ te2[(s1 >> 8) & 0xFF] ^ te3[s2 & 0xFF] ^ w[k + 3])
        s0, s1, s2, s3 = t0, t1, t2, t3
        k += 4
    sb = _PA_SBOX
    r0 = (((sb[(s0 >> 24) & 0xFF] << 24) | (sb[(s1 >> 16) & 0xFF] << 16)
           | (sb[(s2 >> 8) & 0xFF] << 8) | sb[s3 & 0xFF]) ^ w[k]) & 0xFFFFFFFF
    r1 = (((sb[(s1 >> 24) & 0xFF] << 24) | (sb[(s2 >> 16) & 0xFF] << 16)
           | (sb[(s3 >> 8) & 0xFF] << 8) | sb[s0 & 0xFF]) ^ w[k + 1]) & 0xFFFFFFFF
    r2 = (((sb[(s2 >> 24) & 0xFF] << 24) | (sb[(s3 >> 16) & 0xFF] << 16)
           | (sb[(s0 >> 8) & 0xFF] << 8) | sb[s1 & 0xFF]) ^ w[k + 2]) & 0xFFFFFFFF
    r3 = (((sb[(s3 >> 24) & 0xFF] << 24) | (sb[(s0 >> 16) & 0xFF] << 16)
           | (sb[(s1 >> 8) & 0xFF] << 8) | sb[s2 & 0xFF]) ^ w[k + 3]) & 0xFFFFFFFF
    return (r0.to_bytes(4, 'big') + r1.to_bytes(4, 'big')
            + r2.to_bytes(4, 'big') + r3.to_bytes(4, 'big'))


def _pa_shift(state, enc):
    out = [0] * 16
    for r in range(4):
        for c in range(4):
            out[r + 4 * c] = state[r + 4 * ((c + (r if enc else -r)) % 4)]
    return out


def _pa_inv_mix(state):
    out = state[:]
    m9, m11, m13, m14 = _PA_M9, _PA_M11, _PA_M13, _PA_M14
    for c in range(4):
        a = out[4 * c]
        b = out[4 * c + 1]
        d = out[4 * c + 2]
        e = out[4 * c + 3]
        out[4 * c] = m14[a] ^ m11[b] ^ m13[d] ^ m9[e]
        out[4 * c + 1] = m9[a] ^ m14[b] ^ m11[d] ^ m13[e]
        out[4 * c + 2] = m13[a] ^ m9[b] ^ m14[d] ^ m11[e]
        out[4 * c + 3] = m11[a] ^ m13[b] ^ m9[d] ^ m14[e]
    return out


def _pa_dec_block(block, w):
    """单块解密（字节级 + 乘法表）。"""
    nr = len(w) // 4 - 1
    iv = _PA_INV
    st = list(block)
    for i in range(4):
        kk = w[4 * nr + i].to_bytes(4, 'big')
        st[4 * i] ^= kk[0]
        st[4 * i + 1] ^= kk[1]
        st[4 * i + 2] ^= kk[2]
        st[4 * i + 3] ^= kk[3]
    for r in range(nr - 1, 0, -1):
        st = _pa_shift(st, False)
        st = [iv[x] for x in st]
        for i in range(4):
            kk = w[4 * r + i].to_bytes(4, 'big')
            st[4 * i] ^= kk[0]
            st[4 * i + 1] ^= kk[1]
            st[4 * i + 2] ^= kk[2]
            st[4 * i + 3] ^= kk[3]
        st = _pa_inv_mix(st)
    st = _pa_shift(st, False)
    st = [iv[x] for x in st]
    for i in range(4):
        kk = w[i].to_bytes(4, 'big')
        st[4 * i] ^= kk[0]
        st[4 * i + 1] ^= kk[1]
        st[4 * i + 2] ^= kk[2]
        st[4 * i + 3] ^= kk[3]
    return bytes(st)


class _PureAES(object):
    """顶替 Crypto.Cipher.AES（只做 ECB / CBC）。"""

    MODE_ECB = 1
    MODE_CBC = 2
    block_size = 16

    @classmethod
    def new(cls, key, mode, iv=None):
        return cls(key, mode, iv)

    def __init__(self, key, mode, iv=None):
        if isinstance(key, str):
            key = key.encode('utf-8', 'ignore')
        if len(key) not in (16, 24, 32):
            raise ValueError('invalid AES key size %d' % len(key))
        if iv is None:
            iv = b'\x00' * 16
        if isinstance(iv, str):
            iv = iv.encode('utf-8', 'ignore')
        self.key = bytes(key)
        self.mode = mode
        self.iv = bytes(iv)
        self._w = _pa_expand(self.key)

    def encrypt(self, data):
        data = bytes(data)
        if len(data) % 16:
            data = _pure_pad(data, 16)
        out = bytearray()
        prev = self.iv
        for i in range(0, len(data), 16):
            blk = data[i:i + 16]
            if self.mode == 2:
                blk = bytes(a ^ b for a, b in zip(blk, prev))
            enc = _pa_enc_block(blk, self._w)
            out += enc
            prev = enc
        return bytes(out)

    def decrypt(self, data):
        data = bytes(data)
        out = bytearray()
        prev = self.iv
        for i in range(0, len(data) - len(data) % 16, 16):
            blk = data[i:i + 16]
            dec = _pa_dec_block(blk, self._w)
            if self.mode == 2:
                dec = bytes(a ^ b for a, b in zip(dec, prev))
                prev = blk
            out += dec
        return bytes(out)


def _pure_pad(data, block=16):
    """PKCS#7 填充，等价于 Crypto.Util.Padding.pad。"""
    if isinstance(data, str):
        data = data.encode('utf-8')
    block = block or 16
    n = block - (len(data) % block)
    return data + bytes([n]) * n


def _pure_unpad(data, block=16):
    if not data:
        return data
    n = data[-1]
    if 0 < n <= (block or 16) and len(data) >= n:
        return data[:-n]
    return data


def _pa_der_read(buf, i):
    tag = buf[i]
    i += 1
    ln = buf[i]
    i += 1
    if ln & 0x80:
        n = ln & 0x7F
        ln = int.from_bytes(buf[i:i + n], 'big')
        i += n
    return tag, buf[i:i + ln], i + ln


def _pa_rsa_pub(der):
    tag, seq, _ = _pa_der_read(der, 0)
    if tag != 0x30:
        raise ValueError('bad rsa key')
    i = 0
    _t1, _first, i = _pa_der_read(seq, i)
    if i >= len(seq):
        raise ValueError('bad rsa key')
    t2, second, _ = _pa_der_read(seq, i)
    if t2 == 0x03:
        inner = second[1:]
        _t, rs, _x = _pa_der_read(inner, 0)
    elif t2 == 0x30:
        rs = second
    else:
        raise ValueError('bad rsa key')
    j = 0
    _t, nb, j = _pa_der_read(rs, j)
    _t, eb, _x = _pa_der_read(rs, j)
    return int.from_bytes(nb, 'big'), int.from_bytes(eb, 'big')


class _PureRSA(object):
    """顶替 Crypto.PublicKey.RSA：只实现 import_key。"""

    @staticmethod
    def import_key(extern_key):
        raw = extern_key
        if isinstance(raw, str):
            raw = raw.encode('utf-8', 'ignore')
        if b'-----BEGIN' in raw:
            body = b''.join(l.strip() for l in raw.splitlines()
                            if b'-----' not in l and l.strip())
            raw = base64.b64decode(body)
        return _pa_rsa_pub(raw)


class _PurePKCS1(object):
    """顶替 Crypto.Cipher.PKCS1_v1_5：只实现公钥加密。"""

    @classmethod
    def new(cls, key):
        return cls(key)

    def __init__(self, key):
        if isinstance(key, tuple):
            self.n, self.e = key
        elif hasattr(key, 'n') and hasattr(key, 'e'):
            self.n, self.e = key.n, key.e
        else:
            self.n, self.e = _pa_rsa_pub(key)

    def encrypt(self, msg):
        if isinstance(msg, str):
            msg = msg.encode('utf-8')
        k = (self.n.bit_length() + 7) // 8
        if len(msg) > k - 11:
            raise ValueError('data too long for RSA')
        ps = bytearray()
        while len(ps) < k - len(msg) - 3:
            b = os.urandom(1)
            if b != b'\x00':
                ps += b
        em = b'\x00\x02' + bytes(ps) + b'\x00' + msg
        c = pow(int.from_bytes(em, 'big'), self.e, self.n)
        return c.to_bytes(k, 'big')


try:
    from Crypto.Cipher import AES
except Exception:
    AES = _PureAES
try:
    from Crypto.Cipher import AES
except Exception:
    AES = _PureAES

try:
    from base.spider import Spider as _BaseSpider
except Exception:
    class _BaseSpider(object):
        """TVBox 之外（本机测试）用的最小基类。"""

        def __init__(self, *a, **k):
            pass

        def init(self, extend=''):
            return None

        def destroy(self):
            pass

        def getName(self):
            return 'cs'

        def isVideoFormat(self, url):
            return True

        def manualVideoCheck(self):
            return False


def _split(v):
    return [x for x in str(v or '').split('$$$') if x]


def _add_badge(it, label):
    """卡片右上角的来源角标，和 Kishuto 一个风格。"""
    if not label:
        return it
    rem = str(it.get('vod_remarks') or '')
    if label not in rem:
        it['vod_remarks'] = (rem + ' · ' + label) if rem else label
    return it


# ======================================================================
# 模块：X1Spider（由 tvtool 合并，来源：橘汁视频）
# ======================================================================

try:
    from Crypto.Cipher import AES
except Exception:
    AES = _PureAES
try:
    from Crypto.Cipher import PKCS1_v1_5
except Exception:
    PKCS1_v1_5 = _PurePKCS1
try:
    from Crypto.PublicKey import RSA
except Exception:
    RSA = _PureRSA
try:
    import requests as _requests
except Exception:
    _requests = _REQ_SHIM
try:
    import base64
except Exception:
    base64 = None
try:
    import json
except Exception:
    json = None
try:
    from Crypto.Util.Padding import pad
except Exception:
    pad = _pure_pad
try:
    import random
except Exception:
    random = None
try:
    import re
except Exception:
    re = None
try:
    import ssl
except Exception:
    ssl = None
try:
    import string
except Exception:
    string = None
try:
    import urllib.parse
except Exception:
    urllib = None
try:
    import uuid
except Exception:
    uuid = None


CTX = ssl.create_default_context()


HN = string.ascii_letters + string.digits


KN = b'ed5fdsgucxumegqa'          # KEY_NATIVE (jar 硬编码)


PIC_HEADER_SUFFIX = False


SITE_FALLBACK = 'https://1848463092.cdn.123clouddisk.com/1848463092/cct/az.txt'


VIDEO_RE = re.compile(r'(?i).*\.(mp4|m3u8|flv|mkv|avi|ts|mov|mpd|m4a|wmv)(\?.*)?$')


def _dec_fields(buf):
    out = []
    i, n = 0, len(buf)
    while i < n:
        tag = 0
        shift = 0
        while True:
            b = buf[i]
            i += 1
            tag |= (b & 0x7f) << shift
            if not (b & 0x80):
                break
            shift += 7
        field = tag >> 3
        wt = tag & 7
        if wt == 0:
            val = 0
            shift = 0
            while True:
                b = buf[i]
                i += 1
                val |= (b & 0x7f) << shift
                if not (b & 0x80):
                    break
                shift += 7
            out.append((field, wt, val))
        elif wt == 2:
            ln = 0
            shift = 0
            while True:
                b = buf[i]
                i += 1
                ln |= (b & 0x7f) << shift
                if not (b & 0x80):
                    break
                shift += 7
            val = buf[i:i + ln]
            i += ln
            out.append((field, wt, val))
        elif wt == 1:
            val = buf[i:i + 8]
            i += 8
            out.append((field, wt, val))
        elif wt == 5:
            val = buf[i:i + 4]
            i += 4
            out.append((field, wt, val))
        else:
            break
    return out


def _enc_tag(field, wt):
    return _enc_varint((field << 3) | wt)


def _enc_varint(n):
    out = bytearray()
    while True:
        b = n & 0x7f
        n >>= 7
        if n:
            out.append(b | 0x80)
        else:
            out.append(b)
            break
    return bytes(out)


def _unpad(b):
    return b[:-b[-1]] if b and 0 < b[-1] <= 16 else b


def dec_msg(buf):
    """buf -> {field: [(wiretype, value), ...]}"""
    d = {}
    for f, wt, v in _dec_fields(buf):
        d.setdefault(f, []).append((wt, v))
    return d


def enc_str(field, s):
    b = s.encode('utf-8') if isinstance(s, str) else s
    return _enc_tag(field, 2) + _enc_varint(len(b)) + b


def enc_var(field, n):
    return _enc_tag(field, 0) + _enc_varint(n)


def fld(m, fn):
    v = m.get(fn)
    if not v:
        return ''
    val = v[0][1]
    if isinstance(val, bytes):
        return val.decode('utf-8', 'replace')
    return val


class X1Spider(object):
    def __init__(self):
        # 以下为验证过的橘汁真实默认值, 即使 ext 不传也能全链路跑通
        self.host = 'http://juziappcc.hzhcbkj.cn'
        self.dkey = ''          # 动态 RSA 公钥(this.d), init 时由 zone 握手获得
        self.publicKey = 'MIGfMA0GCSqGSIb3DQEBAQUAA4GNADCBiQKBgQCr8SzZhjYy+rsya1K09t8d2K50pWFoBkgUqMpKOiW+3IEVKd4eTdvg9RSOjQ82kypL6R9BnsmrS1V8s4PVDwjQbUtYhTPPC9Hz16qY7rpD6m0d2vr09/UpWQ5uOy9PR0QTrsioveZ+DIe9jc3C+zBCu/kZSY/R8stwJoiitki3gwIDAQAB'
        self.dataKey = 'ZU1DSFFWNENKMDYXVUQRN0ZJDUC4PQ=='
        self.dataIv = 'OC1A06E197EF10CF3F6058CA7A803B5E'
        self.pkg = 'com.asjdhjhd.mgd.p3'
        self.appName = '橘汁'
        self.version = '3.0.7.0'
        self.decrypt = '1'
        self.site = 'https://1848463092.cdn.123clouddisk.com/1848463092/cct/az.txt'
        self._cache = {}
        # ---- 壳工程底座(移植自虫虫电影网.py) ----
        # 三级传输兜底: requests.Session 优先, 缺失则 urllib 降级; 三别名兼容不同壳调用习惯
        self.s = self.session = self.sess = _requests.Session() if _requests else None
        if self.s is not None:
            self.s.verify = False
        self._pcache = {}      # 播放直链缓存: 壳起播/切线路/重试重复请求时省一次站点往返
        self._siteKey = ''
        self._vflags = {}

    # ---------- 工具 ----------
    def _f(self, n):
        return ''.join(random.choice(HN) for _ in range(n - 1)) + '='

    def _device(self):
        u = uuid.uuid4().hex.upper()
        return {
            'country': 'CN', 'vName': self.version, 'cpuId': 'MT6893Z%2FCZA', 'young': 0,
            'facturer': 'OnePlus', 'pkg': self.pkg, 'uuid': u, 'resolution': '1080x2272',
            'mac': '02%3A00%3A00%3A00%3A00%3A00', 'abid': '397', 'model': 'PJZ110',
            'plat': 'android', 'udid': u, 'dpi': '440', 'net': '1', 'lang': 'zh',
            'brand': 'OnePlus', 'density': '2.75', 'appName': self.appName,
            'cpu': 'arm64-v8a', 'chid': '10000', 'carrier': '%E8%81%94%E9%80%9A',
            '_vOsCode': 33, 'vOs': '13', 'v': 1, 'tenantId': '',
            'vApp': self.version.replace('.', ''), 'device': 0, 'androidID': u[:16],
        }

    def _rsa(self, msg, key):
        pem = '-----BEGIN PUBLIC KEY-----\n' + key + '\n-----END PUBLIC KEY-----'
        return base64.b64encode(PKCS1_v1_5.new(RSA.import_key(pem)).encrypt(msg.encode())).decode()

    def _ecb_b64(self, pt, key):
        return base64.b64encode(AES.new(key.encode(), AES.MODE_ECB).encrypt(pad(pt.encode(), 16))).decode()

    def _cbc_hex(self, pt):
        return AES.new(KN, AES.MODE_CBC, KN).encrypt(pad(pt, 16)).hex()

    def _e_headers(self):
        pt = json.dumps(self._device(), separators=(',', ':')).encode()
        pd = self._cbc_hex(pt)
        return {'User-Agent': 'okhttp/3.12.1', 'Accept': 'application/json',
                'Content-Type': 'application/json; charset=utf-8',
                'publicParams': json.dumps({'paramsData': pd}, separators=(',', ':'))}

    def _c_headers(self, key=None):
        rsa_key = key or self.dkey or self.publicKey
        dev = self._device()
        ts = int(time.time() * 1000)
        rnd = self._f(16)
        vApp = dev.get('vApp', '3019')
        dev['sig'] = self._rsa(str(ts) + rnd + vApp, rsa_key)
        e2 = self._ecb_b64(str(ts) + rnd, self.dataIv)
        dev['random_str'] = rnd
        dev['timestamp'] = ts
        dev['sig2'] = e2[:8]
        dev['sig3'] = e2[8:]
        pt = json.dumps(dev, separators=(',', ':')).encode()
        pd = self._cbc_hex(pt)
        return {'User-Agent': 'okhttp/3.12.1', 'Accept': 'application/x-protobuf',
                'Content-Type': 'application/x-protobuf',
                'publicParams': json.dumps({'paramsData': pd}, separators=(',', ':'))}

    def _secure_body(self, params):
        qs = '&'.join('%s=%s' % (k, params[k]) for k in params if params.get(k))
        ts = int(time.time() * 1000)
        rs = self._f(8)
        af = self._f(20)
        body = qs + str(ts)
        aes_enc = self._ecb_b64(body, self.dataKey)
        combined = rs + aes_enc
        b = bytearray()
        b += enc_str(1, combined[:20])
        b += enc_str(2, combined[20:])
        b += enc_str(3, af)
        b += enc_var(4, ts)
        b += enc_str(5, rs)
        return bytes(b)

    def _request(self, url, data=None, headers=None, timeout=20, raw=False):
        """统一传输入口: requests 优先, 缺失则 urllib 兜底(三级传输兜底)。"""
        h = headers or {'User-Agent': 'okhttp/3.12.1'}
        if self.s is not None:
            try:
                if data is not None:
                    r = self.s.post(url, data=data, headers=h, timeout=timeout)
                else:
                    r = self.s.get(url, headers=h, timeout=timeout)
                if r.status_code < 400:
                    return r.content if raw else r.content.decode('utf-8', 'replace')
            except Exception:
                pass
        req = urllib.request.Request(url, data=data, headers=h)
        resp = urllib.request.urlopen(req, timeout=timeout, context=CTX).read()
        return resp if raw else resp.decode('utf-8', 'replace')

    def _get(self, url, headers=None, raw=False, timeout=20):
        return self._request(url, data=None, headers=headers, timeout=timeout, raw=raw)

    def _proto_post(self, path, params, retry=1):
        last = None
        for _ in range(retry + 1):
            try:
                data = self._secure_body(params)
                return self._request(self.host + path, data=data,
                                     headers=self._c_headers(), timeout=14, raw=True)
            except Exception as e:
                last = e
                time.sleep(0.4)
        raise last

    def _json_get(self, path, retry=1):
        last = None
        for _ in range(retry + 1):
            try:
                return json.loads(self._request(self.host + path,
                                                headers=self._e_headers(), timeout=14))
            except Exception as e:
                last = e
                time.sleep(0.4)
        raise last

    def _api(self, raw):
        m = dec_msg(raw)
        code = m.get(1, [(0, 0)])[0][1]
        msg = m.get(2, [(b'', 0)])[0][1]
        data = m.get(3, [(b'', 0)])[0][1]
        msg = msg.decode() if isinstance(msg, bytes) else msg
        data = data if isinstance(data, bytes) else b''
        return code, msg, data

    def _decrypt(self, b64str):
        s1 = _unpad(AES.new(self.dataKey.encode(), AES.MODE_ECB)
                    .decrypt(base64.b64decode(b64str))).decode()
        s2 = _unpad(AES.new(self.dataIv.encode(), AES.MODE_ECB)
                    .decrypt(base64.b64decode(s1)))
        return s2.decode('utf-8', 'replace')

    # ---------- 握手 ----------
    def _zone(self, timeout=12):
        ts = int(time.time() * 1000)
        rnd = self._f(16)
        sign = self._rsa(str(ts) + rnd, self.publicKey)
        b = bytearray()
        b += enc_var(1, ts)
        b += enc_str(2, sign)
        b += enc_str(3, self._f(16))
        b += enc_str(4, rnd)
        b += enc_str(5, self._f(16))
        raw = self._request(self.host + '/api/v5/find/app/zone', data=bytes(b),
                            headers=self._c_headers(self.publicKey), timeout=timeout, raw=True)
        _, _, data = self._api(raw)
        m = dec_msg(data)
        s2 = fld(m, 2)
        s3 = fld(m, 3)
        s4 = fld(m, 4)
        s5 = fld(m, 5)
        return (s2 + s3 + s4 + s5)

    def _resolve_domain(self):
        """从配置分发文件取当前 API 域名。

        站点会不定期换域名（juziapp → juziappcc），分发文件是唯一稳定入口；
        读不到就退回内置候选，保证离线也能起。
        """
        sites = []
        for u in (self.site, SITE_FALLBACK):
            if u and u not in sites:
                sites.append(u)
        for site in sites:
            for _ in range(2):
                try:
                    txt = self._get(site, headers={'User-Agent': 'okhttp/3.12.1'},
                                    timeout=8).strip()
                except Exception:
                    continue
                if not txt:
                    continue
                if txt.startswith('{'):
                    try:
                        j = json.loads(txt)
                    except Exception:
                        continue
                    u = str(j.get('domain') or j.get('host') or j.get('api') or '').strip()
                else:
                    u = txt.split()[0]
                if u.startswith('http'):
                    return u.rstrip('/')
        return ''


    # ---------- 解析 ----------
    def _beans(self, raw):
        out = []
        for wt, v in dec_msg(raw).get(1, []):
            b = dec_msg(v)
            cid = str(fld(b, 3))
            name = fld(b, 5)
            ci = b.get(2, [(b'', 0)])[0][1]
            pic = ''
            if ci:
                ci2 = dec_msg(ci)
                if ci2.get(2):
                    pic = fld(ci2, 2)
                elif ci2.get(1):
                    pic = fld(ci2, 1)
            rem = fld(b, 13)
            if cid and name:
                out.append({'vod_id': cid, 'vod_name': name, 'vod_pic': self._pic(pic), 'vod_remarks': rem})
        return out

    def _paged(self, path, params, pg, size=21):
        """发分页请求并解析真实总数（响应 field 16 就是 total，实测 43642/24360）。"""
        raw = self._proto_post(path, params)
        code, _, data = self._api(raw)
        items = self._beans(data)
        total = 0
        v = dec_msg(data).get(16)
        if v and v[0][0] == 0:
            try:
                total = int(v[0][1])
            except Exception:
                total = 0
        if total > 0:
            pages = max(1, (total + size - 1) // size)
        else:
            # 拿不到总数时按"本页有无数据"推断，避免固定 9999 让壳无限翻页
            pages = pg + 1 if items else pg
        return items, total, pages

    def _video_flag(self, path, source):
        if VIDEO_RE.match(path or ''):
            return path
        return base64.b64encode(
            json.dumps({'vodPlayFrom': source, 'playUrl': path}).encode()).decode()

    def _pic(self, src):
        """图片地址归一(移植自虫虫电影网.py)。

        ★幂等: 重复解析不得叠加后缀; 已带 proxy 前缀的旧版遗留先剥离
          (必须在归一前剥, 否则 proxy?url= 会被当相对路径拼到域名后)。
        ★图片 UA 墙正解: TVBox 生态图片请求头走 URL 后缀约定, 壳侧拆分后自动转成
          请求头 <URL>@Referer=<ref>@User-Agent=<ua>; 本站图床无防盗链, 默认不挂后缀。
        """
        u = (src or '').strip()
        if not u:
            return u
        if u.startswith('proxy?url='):
            u = u[len('proxy?url='):]
            if '%' in u:
                u = urllib.parse.unquote(u)
        elif u.startswith('proxy://'):
            u = u[len('proxy://'):]
        if u.startswith('//'):
            u = 'https:' + u
        if not u.startswith('http'):
            return u
        if not PIC_HEADER_SUFFIX:
            return u
        if ('@User-Agent=' in u or '@Referer=' in u
                or '@Cookie=' in u or '@Headers=' in u):
            return u
        return u + '@Referer=' + self.host + '/@User-Agent=okhttp/3.12.1'

    # ---------------- TVBox 接口 ----------------
    def init(self, extend=''):
        cfg = {}
        if extend:
            try:
                cfg = json.loads(extend) if isinstance(extend, str) else extend
            except Exception:
                cfg = {}
        if isinstance(cfg, dict):
            self.appName = cfg.get('appName', self.appName)
            self.publicKey = cfg.get('publicKey', self.publicKey)
            self.dataKey = cfg.get('dataKey', self.dataKey)
            self.dataIv = cfg.get('dataIv', self.dataIv)
            self.pkg = cfg.get('pkg', self.pkg)
            self.version = cfg.get('version', self.version)
            self.decrypt = cfg.get('decrypt', self.decrypt)
            self.site = cfg.get('site', self.site)
            self.host = cfg.get('host', self.host) or self.host
        self.dkey = ''

        # 候选顺序：配置分发域名 → 传入/内置域名 → 历史域名。
        # 必须"先探活再定 host"：旧版只在 host 为空时才读分发文件，
        # 于是域名一换就死锁在写死的旧域名上（正是本次故障的成因）。
        cands = []
        dist = self._resolve_domain()
        for h in (dist, self.host, 'http://juziappcc.hzhcbkj.cn',
                  'https://juziapp.hzhcbkj.cn'):
            if h and h.rstrip('/') not in cands:
                cands.append(h.rstrip('/'))
        for h in cands:
            self.host = h
            try:
                k = self._zone(timeout=10)
            except Exception:
                k = ''
            if k and len(k) >= 64:
                self.dkey = k
                return self.host
        # 全部不可用：保留最可信的域名，让上层拿到明确失败而不是空 host
        self.host = dist or self.host or 'http://juziappcc.hzhcbkj.cn'
        self.dkey = self.publicKey
        return self.host

    def getName(self):
        return '橘汁视频'

    def isVideoFormat(self, url):
        return bool(VIDEO_RE.match(url or ''))

    def manualVideoCheck(self):
        return False

    # ---------- 壳工程底座回调(移植自虫虫电影网.py, 提升跨壳兼容性) ----------
    def getDependence(self):
        return []

    def destroy(self):
        try:
            if self.s is not None:
                self.s.close()
        except Exception:
            pass

    def progressVideo(self, speed=0, time=0, end=0):
        # 壳播放进度回调; 无弹幕/进度联动需求直接 False
        return False

    def setVideoFlags(self, siteKey='', flags=None):
        # 壳视频标记回调(海阔/影视仓等扩展壳会调); 记录即可
        try:
            self._siteKey = siteKey or self._siteKey
            self._vflags = flags if isinstance(flags, dict) else dict()
        except Exception:
            pass
        return None

    def action(self, action):
        return {}

    def homeVideoContent(self):
        # 部分壳的"首页视频"快捷入口; 复用推荐墙
        try:
            return {'list': self.homeContent(0).get('list', [])}
        except Exception:
            return {'list': []}

    def localProxy(self, param):
        """本地代理兜底(m3u8 分片/KEY、图片代取)。

        ★返回必须是 dict 契约 {'code','content','headers'}(71模板/FongMi 实证);
          list 格式 [status,ctype,body,None] 壳不认, 是资源空白的经典原因。
        ★参数兼容 dict(url/u/key 键) 与裸串; 统一剥离 proxy?url=/proxy:// 前缀并 unquote。
        """
        u = ''
        if isinstance(param, dict):
            u = str(param.get('url') or param.get('u') or param.get('key') or '')
        else:
            u = str(param or '')
        if u.startswith('proxy?url='):
            u = u[len('proxy?url='):]
        elif 'proxy?url=' in u:
            u = u.split('proxy?url=', 1)[-1]
        if u.startswith('proxy://'):
            u = u[len('proxy://'):]
        if '%' in u:
            u = urllib.parse.unquote(u)
        if not u or not u.startswith('http'):
            return {'code': 403, 'content': b'', 'headers': {}}
        h = {'User-Agent': 'okhttp/3.12.1', 'Referer': self.host + '/'}
        try:
            if self.s is not None:
                r = self.s.get(u, headers=h, timeout=15)
                if r.status_code == 200 and r.content:
                    return {'code': 200, 'content': r.content,
                            'headers': {'Content-Type': r.headers.get('Content-Type', 'application/octet-stream')}}
                return {'code': r.status_code, 'content': b'', 'headers': {}}
        except Exception:
            pass
        try:
            req = urllib.request.Request(u, headers=h)
            with urllib.request.urlopen(req, timeout=15, context=CTX) as resp:
                body = resp.read()
                if body:
                    return {'code': 200, 'content': body,
                            'headers': {'Content-Type': resp.headers.get('Content-Type', 'application/octet-stream')}}
        except Exception:
            pass
        return {'code': 404, 'content': b'', 'headers': {}}

    def homeContent(self, filter_):
        # 一次取 tag/list(解密后含: 分类标签块 typeId/typeName + 推荐墙块 sections.vodList)
        arr = []
        try:
            j = self._json_get('/api/ex/v3/security/tag/list')
            data = j.get('data', '')
            if data:
                try:
                    arr = json.loads(self._decrypt(data)) if self.decrypt != '0' else json.loads(data)
                except Exception:
                    try:
                        arr = json.loads(data)
                    except Exception:
                        arr = []
        except Exception:
            arr = []

        # 1) 分类标签: 取带 typeId/typeName 的块(旧 getCategory 接口已废, 改从 tag/list 抽)
        classes = []
        for obj in arr:
            tid = obj.get('typeId')
            nm = obj.get('typeName')
            if tid and nm and str(nm) != '公告':
                classes.append({'type_name': str(nm), 'type_id': str(tid)})

        # 2) 静态兜底分类: 即便 tag/list 全挂, 首页也保证有分类标签可点
        if not classes:
            for tid, nm in [('21', '剧集'), ('20', '电影'), ('22', '综艺'), ('23', '动漫'),
                            ('24', '短剧'), ('26', '漫剧'), ('25', '直播')]:
                classes.append({'type_name': nm, 'type_id': tid})

        # 3) 推荐墙: 遍历各块的 sections.vodList
        wall = []
        for obj in arr:
            for sec in obj.get('sections', []) or []:
                for v in sec.get('vodList', []) or []:
                    cid = str(v.get('id', ''))
                    name = v.get('name', '')
                    pic = (v.get('coverImage') or {}).get('path', '')
                    if cid and name:
                        wall.append({'vod_id': cid, 'vod_name': name,
                                     'vod_pic': self._pic(pic), 'vod_remarks': v.get('remark', '')})

        # 4) 降级: 推荐墙为空时, 用第一个分类的 proto 列表填充, 保证首页有内容
        if not wall:
            try:
                tid = classes[0]['type_id']
                raw = self._proto_post('/api/proto/v5/drama/category',
                                      {'typeId1': tid, 'page': '1', 'pagesize': '21',
                                       'vodOrderBy': '最新'})
                _, _, data = self._api(raw)
                wall = self._beans(data)
            except Exception:
                pass
        return {'class': classes, 'filters': {}, 'list': wall,
                'page': 1, 'pagecount': 1, 'total': len(wall), 'limit': len(wall)}

    def categoryContent(self, tid, pg, filter_, ext):
        try:
            tid = int(tid)
        except Exception:
            tid = 20
        try:
            pg = int(pg)
        except Exception:
            pg = 1
        params = {'typeId1': str(tid), 'page': str(pg), 'pagesize': '21',
                  'vodOrderBy': '最新'}
        if ext and isinstance(ext, dict):
            for k, src in (('vodArea', 'area'), ('vodLang', 'lang'),
                           ('vodClass', 'class'), ('vodYear', 'year'),
                           ('vodOrderBy', 'extend_sort')):
                if ext.get(src):
                    params[k] = ext[src]
        items, total, pages = [], 0, pg
        try:
            items, total, pages = self._paged('/api/proto/v5/drama/category', params, pg)
        except Exception:
            pass
        return {'list': items, 'page': pg, 'pagecount': pages,
                'total': total or len(items), 'limit': len(items)}

    def detailContent(self, ids):
        vid = ids[0] if ids else ''
        dm = {}
        try:
            raw = self._proto_post('/api/proto/v5/drama/getDetail', {'id': str(vid)})
            _, _, data = self._api(raw)
            dm = dec_msg(data)
        except Exception:
            pass
        name = fld(dm, 9)
        actor = fld(dm, 25)
        area = fld(dm, 1)
        year = fld(dm, 18)
        remark = fld(dm, 26)
        intro = fld(dm, 6)
        ci = dm.get(2, [(b'', 0)])[0][1]
        pic = ''
        if ci:
            ci2 = dec_msg(ci)
            if ci2.get(1):
                pic = fld(ci2, 1)
            elif ci2.get(2):
                pic = fld(ci2, 2)
        groups = {}
        for wt, v in dm.get(29, []):
            vm = dec_msg(v)
            title = fld(vm, 2) or '1'
            path = fld(vm, 4)
            source = fld(vm, 9)
            source_cn = fld(vm, 10) or '橘子'
            flag = self._video_flag(path, source)
            groups.setdefault(source_cn, []).append('%s$%s' % (title, flag))
        # 2026-11-29 线路重排（据当日 5 次起播实测）：
        #   自建4K-2(byteimg) 5/5、自建蓝光(picovr) 5/5 —— 整片 MP4，唯一稳定可播，置顶。
        #   VIP4K(api.wki8.com) 2/5 间歇 502/超时、VIP蓝光(ts1.wki8.com) 2/5 间歇 403 —— 降级保留。
        #   NN/NS 分片 403、神话/OO 主 403、自营/自建4K 假活(html/png)、QQ/QY/BL 第三方网页 —— 沉底。
        def _prio(n):
            n = str(n)
            if '自建4K-2' in n or '自建4K-4' in n:  # byteimg 整片 mp4，实测 5/5 秒开
                return 0
            if '自建蓝光' in n:                    # picovr 整片 mp4，实测 5/5
                return 1
            if 'VIP4K' in n:                       # wki8 m3u8，2/5 间歇 502，保留作分片备选
                return 2
            if 'VIP蓝光' in n:                     # wki8 m3u8，2/5 间歇 403
                return 3
            if 'B蓝光' in n:                       # fengbao14 直链 m3u8
                return 4
            return 9                               # NN/OO/神话/NS/自营/自建4K/QQ/QY/BL：假活或403，沉底
        froms = sorted(groups.keys(), key=_prio)
        urls = ['#'.join(groups[s]) for s in froms]
        if not froms:
            print('[橘汁] 详情无线路 id=%s name=%s' % (vid, name))
        return {'list': [{
            'vod_id': vid, 'vod_name': name or str(vid), 'vod_pic': self._pic(pic),
            'vod_actor': actor, 'vod_area': area, 'vod_year': year,
            'vod_remarks': remark, 'vod_content': (intro or '')[:500],
            'vod_play_from': '$$$'.join(froms),
            'vod_play_url': '$$$'.join(urls),
        }]}

    def _probe_dead(self, url):
        """2026-11-29 精简：只判「铁定不是视频」的假活，不再逐分片二次探测。

        教训：旧版对 m3u8 前 2 个分片再发请求，上游偶发 502/403 就把整条线路判死返空，
        且每条线路多 2~3 次网络往返、严重拖慢起播。现只判主资源本身：
          - html 落地页（QQ/爱奇艺/B站/付费墙）、png/jpg 假图、主 404/402 -> 死
          - 其余（含 403/502/超时/m3u8/mp4）一律放行，交给壳子切线路，绝不误杀。
        结果缓存，判死的不再重复探。"""
        if not url or not str(url).startswith('http'):
            return False
        ck = 'dead:' + url
        if ck in self._pcache:
            return self._pcache[ck]
        verdict = False
        try:
            h = {'User-Agent': 'okhttp/3.12.1'}
            if self.s is not None:
                r = self.s.get(url, headers=h, timeout=8, allow_redirects=True, stream=True)
                status, final = r.status_code, r.url
                ctype = r.headers.get('Content-Type', '')
                body = r.raw.read(400, decode_content=True) if hasattr(r, 'raw') else r.content[:400]
            else:
                req = urllib.request.Request(url, headers=h)
                with urllib.request.urlopen(req, timeout=8, context=CTX) as resp:
                    status, final = resp.status, resp.geturl()
                    ctype = resp.headers.get('Content-Type', '')
                    body = resp.read(400)
            low = (ctype or '').lower()
            text = body.decode('utf-8', 'replace').lower()
            # 只有铁定不是视频的才判死；403/502/超时一律放行（上游可能间歇恢复）
            if status in (402, 404) or 'image/' in low or 'text/html' in low or 'payment required' in text:
                verdict = True
        except Exception:
            verdict = False   # 网络异常绝不误杀
        if len(self._pcache) > 300:
            self._pcache.pop(next(iter(self._pcache)), None)
        self._pcache[ck] = verdict
        return verdict

    def playerContent(self, flag, id, vipFlags):
        fid = id or ''
        if VIDEO_RE.match(fid):
            return {'parse': 0, 'url': fid, 'header': {'User-Agent': 'okhttp/3.12.1'}}
        try:
            obj = json.loads(base64.b64decode(fid).decode())
        except Exception:
            return {'parse': 0, 'url': fid, 'header': {}}
        # 播放直链缓存：壳起播/切线路/重试常重复请求同一集，命中则省一次站点往返。
        # ★必须带 TTL：这些直链多数带 token/时间戳，15 分钟前的结果复用会直接 403。
        hit = self._pcache.get(fid)
        if hit and time.time() - hit[1] < 600:
            if self._probe_dead(hit[0]):   # 假活则让壳子切下一条线路
                return {'parse': 0, 'url': '', 'header': {'User-Agent': 'okhttp/3.12.1'}}
            return {'parse': 0, 'url': hit[0], 'header': {'User-Agent': 'okhttp/3.12.1'}}
        url, header = '', {}
        # 2026-11-29：videoUsableUrl 偶发返回空，重试一次再放弃，降低"点播没反应"。
        pm = None
        for _attempt in range(2):
            try:
                raw = self._proto_post('/api/proto/v5/videoUsableUrl',
                                       {'vodPlayFrom': obj.get('vodPlayFrom', ''),
                                        'playUrl': obj.get('playUrl', '')})
                code, msg, data = self._api(raw)
                pm = dec_msg(data)
                url = fld(pm, 1)
                for wt, hv in pm.get(6, []):
                    hm = dec_msg(hv)
                    k = fld(hm, 1)
                    if k:
                        header[k] = fld(hm, 2)
                if url:
                    break
            except Exception:
                pass
        if not url:
            print('[橘汁] videoUsableUrl 空结果(已重试) flag=%s' % obj.get('vodPlayFrom',''))
        # 2026-12-05：个别线路 videoUsableUrl 解不开, 直接原样吐回 shvip-/JD-/xfy-
        # 之类的内部标识(非 http), 壳子拿到当 URL 请求必然失败且卡起播。
        # 判为无效 -> 返回空让壳子自动切下一条真线路。
        if url and not str(url).lower().startswith('http'):
            print('[橘汁] 非直链标识(%s) 判空切线路: %s' % (obj.get('vodPlayFrom',''), str(url)[:40]))
            url = ''
        if url:
            if len(self._pcache) > 300:
                self._pcache.pop(next(iter(self._pcache)), None)
            self._pcache[fid] = (url, time.time())
        if not header:
            header = {'User-Agent': 'okhttp/3.12.1'}
        # 2026-11-23：假活线路（png/html/403）判死返回空，让壳子自动切下一条
        if url and self._probe_dead(url):
            return {'parse': 0, 'url': '', 'header': header}
        return {'parse': 0, 'url': url, 'header': header}

    def searchContent(self, key, quick, pg=1):
        try:
            pg = int(pg)
        except Exception:
            pg = 1
        items, total, pages = [], 0, pg
        try:
            items, total, pages = self._paged('/api/proto/v5/drama/search',
                                              {'searchKeys': key, 'page': str(pg),
                                               'pagesize': '21'}, pg)
        except Exception:
            pass
        return {'list': items, 'page': pg, 'pagecount': pages,
                'total': total or len(items), 'limit': len(items)}


# ======================================================================
# 模块：YiSpider（由 tvtool 合并，来源：yingtan）
# ======================================================================

try:
    from Crypto.Cipher import AES
except Exception:
    AES = _PureAES
try:
    import base64
except Exception:
    base64 = None
try:
    import json
except Exception:
    json = None
try:
    import re
except Exception:
    re = None
try:
    import requests
except Exception:
    requests = _REQ_SHIM
try:
    import socket
except Exception:
    socket = None
try:
    import time
except Exception:
    time = None
try:
    from Crypto.Util.Padding import unpad
except Exception:
    unpad = _pure_unpad
try:
    import urllib.parse
except Exception:
    urllib = None


CMS_KEY = 'z0afJ8wfCMEuLwDMJCFHwFQmaxCzC5zM'


DEC_PREFIX = 'https://baidu.con/'


FILTER_NAMES = {
    'class': '类型', 'area': '地区', 'lang': '语言', 'year': '年份',
    'letter': '字母', 'by': '排序', 'sort': '顺序',
}


HEADERS = {'User-Agent': 'okhttp/4.12.0'}


HOME_CACHE_TTL = 6 * 3600


HOST = 'http://fkcms.lyyytv.cn'


KEY = 'yingtan4k'


PAGE_LIMIT = 20


PARSE_API = 'http://4kzj.lyyytv.cn/api/index?appid=10001&videoUrl='


PARSE_BACKOFF = 0.35


PARSE_FALLBACK_4K = (10, 9, 8, 7, 6, 5)


PARSE_FALLBACK_WEB = (9, 8, 7, 5)


PARSE_HEADERS = {'User-Agent': 'okhttp/4.12.0', 'Accept-Encoding': 'identity'}


PARSE_ID_WEB = 9


PARSE_ROUNDS = 3


PLAYER_HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Linux; Android 13; SM-S918B) AppleWebKit/537.36 '
                  '(KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36',
    'Accept': '*/*',
}


PLAY_CACHE_TTL = 120


_4K_HOST_RE = re.compile(r'(?:^|\.)(?:ym4kjx|hd4kjx|sd4kjx|mm4kjx|mv4kjx|vk4kjx)\.lyyyt(?:v|w)\.cn$', re.I)


_BASE64_RE = re.compile(r'(?:[A-Za-z0-9+/]{4})*(?:[A-Za-z0-9+/]{2}==|[A-Za-z0-9+/]{3}=)?')


_DOMAIN_SWAP = (('lyyytw.cn', 'lyyytv.cn'), ('lyyytv.cn', 'lyyytw.cn'))


_LDMAX_RE = re.compile(r'^https?://ldmax\.cooom/', re.I)


_MEDIA_RE = re.compile(r'\.(?:mp4|m3u8?|flv|avi|mkv|ts|mov|wmv|webm|m4v|mpd)$', re.I)


_STREAM_RE = re.compile(r'\.(?:m3u8?|mpd)$', re.I)


_dns_cache = {}


_home_cache = {}


_play_cache = {}


def _dns_ok(host):
    now = time.time()
    hit = _dns_cache.get(host)
    if hit and hit[1] > now:
        return hit[0]
    ok = False
    try:
        socket.getaddrinfo(host, 80)
        ok = True
    except Exception:
        pass
    _dns_cache[host] = (ok, now + 300)
    return ok


def category(tid, pg, extend):
    page = page_of(pg)
    tid = text(tid)
    if not tid:
        return paginated({'list': []}, page)
    extend = extend if isinstance(extend, dict) else {}
    params = {'tid': tid, 'pg': str(page), 'limit': '18'}
    for key in FILTER_NAMES:
        value = text(extend.get(key))
        if value and value != 'all':
            params[key] = value
    return paginated(cms('video', params), page)


def cms(path, params=None):
    params = params or {}
    query = urllib.parse.urlencode(params)
    data = get_json('%s/api.php/app/%s?%s' % (HOST, path, query))
    code = data.get('code')
    if code is not None:
        try:
            ok = int(code) in (1, 200)
        except (TypeError, ValueError):
            ok = False
        if not ok:
            raise Exception('影探4K：CMS 请求失败')
    return data


def decode_base64(value):
    clean = re.sub(r'\s+', '', text(value))
    if not clean or not _BASE64_RE.fullmatch(clean):
        return None
    try:
        return base64.b64decode(clean)
    except Exception:
        return None


def decrypt_ldmax(value, depth=0):

    if depth > 5:
        return ''
    url = text(value)
    decoded = decode_base64(url)
    if decoded:
        url = re.sub(r'\s+', '', decoded.decode('utf-8', errors='replace'))
    if not is_ldmax_url(url):
        return url
    path = _LDMAX_RE.sub('', url)
    if len(path) <= 16:
        return ''
    try:
        key = path[:16][::-1].encode('utf-8')
        encrypted = decode_base64(path[16:])
        if not encrypted or len(encrypted) % 16:
            return ''
        cipher = AES.new(key, AES.MODE_CBC, key)
        plain = bytearray(cipher.decrypt(encrypted))
        pad = plain[-1]
        if 0 < pad <= 16:
            del plain[-pad:]
        result = bytes(plain).decode('utf-8', errors='replace').strip()
        return decrypt_ldmax(result, depth + 1) if is_ldmax_url(result) else result
    except Exception:
        return ''


def decrypt_lvdou(value):

    original = text(value)
    if not original.startswith('lvdou+'):
        return original
    if not CMS_KEY:
        return original
    try:
        encrypted = decode_base64(original[6:])
        if not encrypted:
            return original
        key = CMS_KEY[:16].encode('utf-8')
        iv = CMS_KEY[16:32].encode('utf-8') if len(CMS_KEY) >= 32 else key
        cipher = AES.new(key, AES.MODE_CBC, iv)
        plain = unpad(cipher.decrypt(encrypted), AES.block_size)
        result = plain.decode('utf-8', errors='replace').strip()
        if result.startswith('http'):
            return result
    except Exception:
        pass
    return original


def detail(ids):
    if not isinstance(ids, (list, tuple)):
        ids = [ids]
    lst = []
    for vid in ids:
        vid = text(vid)
        if not vid:
            continue
        data = cms('video_detail', {'id': vid}).get('data')
        if not isinstance(data, dict):
            continue
        players = data.get('vod_url_with_player')
        vod = {k: v for k, v in data.items() if k != 'vod_url_with_player'}
        names = text(vod.get('vod_play_from')).split('$$$')
        if isinstance(players, list):
            sources = players
        else:
            sources = [
                {'name': names[i] if i < len(names) else '', 'url': u}
                for i, u in enumerate(text(vod.get('vod_play_url')).split('$$$'))
            ]
        froms = []
        urls = []
        for index, source in enumerate(sources):
            if not isinstance(source, dict):
                continue
            url = playlist(source.get('url'))
            if not url:
                continue
            name = text(source.get('name')) or text(source.get('code')) or '线路%d' % (index + 1)
            froms.append(re.sub(r'[$#]', ' ', name))
            urls.append(url)
        vod['vod_play_from'] = '$$$'.join(froms)
        vod['vod_play_url'] = '$$$'.join(urls)
        lst.append(vod)
    return {'list': lst}


def find_url(value):

    if not isinstance(value, dict):
        return ''
    for key in ('url', 'playUrl', 'link'):
        v = value.get(key)
        if v:
            return text(v)
    return find_url(value.get('data'))


def fix_4k_host(url):

    if not is_http_url(url):
        return url
    parsed = urllib.parse.urlparse(text(url))
    host = (parsed.hostname or '').lower()
    if not _4K_HOST_RE.search(host):
        return url
    for bad, good in _DOMAIN_SWAP:
        if host.endswith('.' + bad) or host == bad:
            if not _dns_ok(host) and _dns_ok(host[:-len(bad)] + good):
                return url.replace(host, host[:-len(bad)] + good, 1)
    return url


def get_json(url, headers=None, timeout=15):
    headers = HEADERS if headers is None else headers
    rsp = requests.get(url, headers=headers, timeout=timeout, allow_redirects=True)
    try:
        data = object_of(rsp.json())
    except Exception:
        data = {}
    if not data:
        raise Exception('影探4K：接口未返回有效 JSON')
    return data


def home(extend=''):
    cache_key = '%s_home_%s' % (KEY, text(extend))
    cached = _home_cache.get(cache_key)
    if cached and cached[0] > time.time():
        return cached[1]
    data = cms('nav', {'token': ''})
    classes = []
    filters = {}
    for item in list_of(data.get('list')):
        if not isinstance(item, dict):
            continue
        if item.get('type_id') is None or not text(item.get('type_name')):
            continue
        tid = text(item['type_id'])
        classes.append({'type_id': tid, 'type_name': text(item['type_name'])})
        ext = object_of(item.get('type_extend'))
        groups = []
        for key, name in FILTER_NAMES.items():
            values = [v for v in (text(x) for x in text(ext.get(key)).split(',')) if v]
            values = list(dict.fromkeys(values))
            if values:
                groups.append({
                    'key': key,
                    'name': name,
                    'init': '',
                    'value': [{'n': '全部', 'v': ''}] + [{'n': v, 'v': v} for v in values],
                })
        if groups:
            filters[tid] = groups
    result = {'class': classes, 'filters': filters}
    if classes:
        _home_cache[cache_key] = (time.time() + HOME_CACHE_TTL, result)
    return result


def home_vod():
    data = cms('index_video', {'token': ''})
    vlist = []
    for item in list_of(data.get('list')):
        if isinstance(item, dict):
            vlist.extend(list_of(item.get('vlist')))
    return {'list': vlist}


def is_4k_source(url):

    if not is_http_url(url):
        return False
    host = (urllib.parse.urlparse(text(url)).hostname or '').lower()
    if host and _4K_HOST_RE.search(host):
        return True

    return is_media_url(url) and not is_stream_url(url)


def is_http_url(value):
    try:
        parsed = urllib.parse.urlparse(text(value))
        return parsed.scheme in ('http', 'https') and bool(parsed.netloc)
    except Exception:
        return False


def is_ldmax_url(value):
    return bool(_LDMAX_RE.match(text(value)))


def is_media_url(url):
    if not is_http_url(url):
        return False
    return bool(_MEDIA_RE.search(urllib.parse.urlparse(text(url)).path))


def is_stream_url(url):

    if not is_http_url(url):
        return False
    return bool(_STREAM_RE.search(urllib.parse.urlparse(text(url)).path))


def list_of(value):
    return value if isinstance(value, list) else []


def object_of(value):
    if isinstance(value, dict):
        return value
    if isinstance(value, str):
        try:
            parsed = json.loads(value)
        except Exception:
            return {}
        return parsed if isinstance(parsed, dict) else {}
    return {}


def page_of(value):
    m = re.match(r'\s*[+-]?\d+', '' if value is None else str(value))
    n = int(m.group(0)) if m else 0
    return max(1, n) if n else 1


def paginated(data, requested_page):
    lst = list_of(data.get('list'))
    raw_page = data.get('page')
    page = page_of(raw_page if raw_page is not None else requested_page)
    try:
        limit = int(data.get('limit') or 0)
    except (TypeError, ValueError):
        limit = 0
    if limit <= 0:
        limit = PAGE_LIMIT
    try:
        raw_pagecount = int(data.get('pagecount') or 0)
    except (TypeError, ValueError):
        raw_pagecount = 0
    has_pagecount = raw_pagecount > 0
    pagecount = raw_pagecount if has_pagecount else page + (1 if len(lst) >= limit else 0)
    try:
        raw_total = data.get('total')
        has_total = raw_total is not None and int(raw_total) >= 0
    except (TypeError, ValueError):
        has_total = False
    if has_pagecount and has_total:
        total = int(data.get('total'))
    else:
        total = (page - 1) * limit + len(lst) + (1 if pagecount > page else 0)
    data['page'] = page
    data['pagecount'] = pagecount
    data['limit'] = limit
    data['total'] = total
    data['list'] = lst
    return data


def parse_url(raw, parse_id=PARSE_ID_WEB):

    if not raw:
        return ''

    raw = re.sub(r'(lyyyt(?:v|w)\.cn/d/file/)[0-9a-fA-F]*([0-9a-fA-F]{32})(?=/|$|\?)', r'\1\2', raw, count=1)
    target = '%s%s&parsesId=%d' % (PARSE_API, urllib.parse.quote(raw, safe="!'()*"), parse_id)
    for rnd in range(PARSE_ROUNDS):
        if rnd > 0:
            time.sleep(rnd * PARSE_BACKOFF)
        try:
            rsp = requests.get(target, headers=PARSE_HEADERS, timeout=30)
            if rsp.status_code == 200 and rsp.text:
                resolved = resolve_parse(rsp.text)
                if resolved and resolved.startswith('http'):
                    return resolved
        except Exception:
            pass
    return ''


def play(play_id):

    original = decrypt_lvdou(play_id)
    if not original:
        return {'parse': 0, 'url': '', 'header': dict(PLAYER_HEADERS)}

    if is_ldmax_url(original):
        decrypted = decrypt_ldmax(original)
        if decrypted:
            original = decrypted

    now = time.time()
    cached = _play_cache.get(original)
    if cached and cached[0] > now:
        return {'parse': 0, 'url': cached[1], 'header': dict(PLAYER_HEADERS)}

    if is_4k_source(original) and not is_stream_url(original):

        resolved = ''
        for pid in PARSE_FALLBACK_4K:
            resolved = parse_url(original, pid)
            if resolved:
                break
        if not resolved:
            resolved = fix_4k_host(original)   
    elif is_media_url(original) or is_stream_url(original):
        resolved = fix_4k_host(original)   
    else:
        resolved = ''
        for pid in PARSE_FALLBACK_WEB:
            resolved = parse_url(original, pid)
            if resolved:
                break

    if resolved:
        _play_cache[original] = (now + PLAY_CACHE_TTL, resolved)

    return {'parse': 0, 'url': resolved or '', 'header': dict(PLAYER_HEADERS)}


def playlist(value):
    parts = []
    for entry in text(value).split('#'):
        sep = entry.find('$')
        if sep <= 0 or not text(entry[sep + 1:]):
            continue
        parts.append('%s$%s' % (text(entry[:sep]), decrypt_lvdou(entry[sep + 1:])))
    return '#'.join(parts)


def resolve_parse(body):

    body = text(body)
    if not body:
        return ''

    candidate = body
    if body.startswith('{'):
        try:
            parsed = json.loads(body)
            found = find_url(parsed)
            if found:
                candidate = found
        except Exception:
            pass

    if candidate.startswith(DEC_PREFIX):
        rest = candidate[len(DEC_PREFIX):]
        if len(rest) <= 16:
            return ''
        key = rest[:16].encode('utf-8')
        cipher_b64 = rest[16:]
        # 优先按 base64 密文解密
        try:
            encrypted = base64.b64decode(cipher_b64, validate=False)
            cipher = AES.new(key, AES.MODE_CBC, key)
            plain = unpad(cipher.decrypt(encrypted), AES.block_size)
            result = plain.decode('utf-8', errors='replace').strip()
            if result.startswith('http'):
                return result
        except Exception:
            pass

        try:
            raw = cipher_b64.encode('latin-1', errors='ignore')
            if raw and len(raw) % 16 == 0:
                cipher = AES.new(key, AES.MODE_CBC, key)
                plain = unpad(cipher.decrypt(raw), AES.block_size)
                result = plain.decode('utf-8', errors='replace').strip()
                if result.startswith('http'):
                    return result
        except Exception:
            pass
        return ''

    return candidate


def search(key, pg):
    wd = text(key)
    page = page_of(pg)
    if not wd:
        return paginated({'list': []}, page)
    data = cms('search', {'text': wd, 'pg': str(page)})
    lst = []
    for item in list_of(data.get('list')):
        if isinstance(item, dict):
            lst.append({k: v for k, v in item.items() if k != 'type'})
    data['list'] = lst
    return paginated(data, page)


def text(value):
    return '' if value is None else str(value).strip()


class YiSpider(object):
    def getName(self):
        return '🎬 影探4K'

    def init(self, extend=''):
        self.extend = extend or ''

    def isVideoFormat(self, url):
        return is_media_url(url)

    def manualVideoCheck(self):
        return False

    def homeContent(self, filter):
        return home(self.extend)

    def homeVideoContent(self):
        return home_vod()

    def categoryContent(self, tid, pg, filter, extend):
        return category(tid, pg, extend)

    def detailContent(self, ids):
        return detail(ids)

    def searchContent(self, key, quick, pg='1'):
        return search(key, pg)

    def playerContent(self, flag, id, vipFlags):
        return play(id)

    def localProxy(self, param):
        return None

    def destroy(self):
        pass


class Spider(_BaseSpider):
    NAME = 'cs'

    # ---- 门面常量：tvtool 合并/删除源时按这些锚点改，别改名 ----
    ORDER = ['yi', 'x1']
    LABELS = {'yi': 'yingtan', 'x1': '橘汁视频'}
    CARD_PRI = {'yi': 9, 'x1': 9}
    HOME_CHAIN = []

    # 通用分类：(key, 显示名)
    UCATS = (
        ('movie', '电影'),
        ('tv', '电视剧'),
        ('variety', '综艺'),
        ('anime', '动漫'),
        ('short', '短剧'),
        ('doc', '纪录'),
    )

    SEARCH_LIMIT = 60
    CAT_LIMIT = 40

    # 首页/搜索最多等多久（秒）。TVBox 那边有硬超时，串行拉源很容易拖到空白。
    HOME_BUDGET = 8
    SEARCH_BUDGET = 8
    HOME_CLASS_MAX = 12   # 首页最多挂几个分类：壳会逐个预取，挂几十个必卡死
    HOME_PER_SRC = 3      # 单个源最多贡献几个自己的分类
    HOME_CARD_MAX = 20    # 首页首屏直接带的卡片数

    _SRC_LOCK = threading.RLock()

    def __init__(self):
        self._cache = {}
        self._maker_map = None

    # ---------------- TVBox 必备 ----------------
    def getName(self):
        return self.NAME

    def init(self, extend=''):
        return None

    def destroy(self):
        self._cache = {}
        self._maker_map = None

    def isVideoFormat(self, url):
        u = str(url or '')
        return bool(u) and not u.startswith('http')

    def manualVideoCheck(self):
        return False

    # ---------------- 源表 ----------------
    def _build(self):
        makers = (
            ('yi', YiSpider),
            ('x1', X1Spider),
        )
        return makers

    def _src(self, tag):
        with self._SRC_LOCK:
            ob = self._cache.get(tag)
            if ob is not None:
                return ob
            if self._maker_map is None:
                m = {}
                try:
                    for t, cls in self._build():
                        m[t] = cls
                except Exception:
                    m = {}
                self._maker_map = m
            cls = self._maker_map.get(tag)
        if cls is None:
            return None
        # 实例化和 init 放锁外：有的源 init 要联网握手，不能堵住别的源
        try:
            ob = cls()
        except Exception:
            return None
        try:
            ob.init('{}')
        except TypeError:
            try:
                ob.init('')
            except Exception:
                pass
        except Exception:
            pass
        with self._SRC_LOCK:
            self._cache[tag] = ob
        return ob

    def _label(self, tag):
        return self.LABELS.get(tag, tag)

    def _cat_for(self, tag, key):
        """把通用分类（movie/tv/...）翻译成某个源自己的 type_id。"""
        ob = self._src(tag)
        mapping = getattr(ob, 'UCAT_MAP', None) if ob is not None else None
        if isinstance(mapping, dict) and mapping.get(key):
            v = mapping[key]
            return [str(x) for x in (v if isinstance(v, (list, tuple)) else [v])]
        cats = getattr(self, '_home_cats', {}).get(tag)
        if not cats:
            return [key]
        try:
            idx = [k for k, _n in self.UCATS].index(key)
        except ValueError:
            return [key]
        if idx < len(cats):
            cid = cats[idx].get('type_id')
            if cid not in (None, ''):
                return [str(cid)]
        return [key]

    # ---------------- 并行取源 ----------------
    def _fanout(self, tags, fn, budget):
        """并行跑每个源，超过预算还没回来的这次先不用（线程自己会结束）。"""
        got = {}
        lock = threading.Lock()

        def work(tag):
            try:
                v = fn(tag)
            except Exception:
                return
            if v:
                with lock:
                    got[tag] = v

        ths = []
        for tag in tags:
            th = threading.Thread(target=work, args=(tag,))
            th.daemon = True
            th.start()
            ths.append(th)
        end = time.time() + budget
        for th in ths:
            th.join(max(0.02, end - time.time()))
        with lock:
            return dict(got)

    # ---------------- 首页 ----------------
    def homeContent(self, filter=True):
        # 任何异常都不许把首页拖成一片空白：兜底返回通用分类
        try:
            return self._home(filter)
        except Exception:
            return {'class': [{'type_id': 'U|' + k, 'type_name': n}
                              for k, n in self.UCATS],
                    'filters': {}, 'list': []}

    def homeVideoContent(self):
        # 有的壳不走分类、直接要首页视频墙
        try:
            return {'list': (self.homeContent(True) or {}).get('list') or []}
        except Exception:
            return {'list': []}

    def _home(self, filter=True):
        # 通用分类无条件先返回，源慢/挂了界面也还有东西可点
        classes = [{'type_id': 'U|' + k, 'type_name': n} for k, n in self.UCATS]
        filters = {}

        def grab(tag):
            ob = self._src(tag)
            if ob is None:
                return None
            return ob.homeContent(True) or {}

        got = self._fanout(self.ORDER, grab, self.HOME_BUDGET)
        cache = {}
        for tag in self.ORDER:
            home = got.get(tag) or {}
            cats = [c for c in (home.get('class') or []) if isinstance(c, dict)]
            if not cats:
                continue
            cache[tag] = cats
            # 关键：影视仓/TVBox 会为首页每个分类各拉一次第一页做预览墙。
            # 源自己的分类有几十个，全挂上去 = 几十次请求，界面一直转圈。
            # Kishuto 那边是 HOME_CLASS_MAX=12，这里同样限流。
            take = 0
            for c in cats:
                if len(classes) >= self.HOME_CLASS_MAX or take >= self.HOME_PER_SRC:
                    break
                classes.append({'type_id': '%s:%s' % (tag, c.get('type_id')),
                                'type_name': '%s·%s' % (self._label(tag),
                                                        c.get('type_name') or '')})
                take += 1
            if home.get('filters'):
                filters['U|' + self.UCATS[0][0]] = home.get('filters')
        self._home_cats = cache
        # 顺带把首个分类的第一页塞进 list，壳不用再请求一次，首屏立刻有画面
        cards = []
        try:
            if classes:
                page = self.categoryContent(classes[0]['type_id'], '1', True, None) or {}
                cards = [x for x in (page.get('list') or [])
                         if isinstance(x, dict)][:self.HOME_CARD_MAX]
        except Exception:
            cards = []
        return {'class': classes, 'filters': filters, 'list': cards}

    # ---------------- 分类 ----------------
    def categoryContent(self, tid, pg='1', filter=True, extend=None):
        tid = str(tid or '')
        pg = str(pg or '1')
        if tid.startswith('U|'):
            key = tid[2:].split(':')[0]
            out = []
            for tag in self.ORDER:
                if len(out) >= self.CAT_LIMIT:
                    break
                ob = self._src(tag)
                if ob is None:
                    continue
                items = []
                # 通用分类没有映射时，按顺序回退到该源自己的第 N 个分类
                for cat in self._cat_for(tag, key):
                    try:
                        if hasattr(ob, 'categoryContent'):
                            got = ob.categoryContent(cat, pg, True, {}) or {}
                            items = got.get('list') or []
                        elif hasattr(ob, 'search'):
                            items = ob.search(cat, int(pg)) or []
                    except Exception:
                        items = []
                    if items:
                        break
                for it in items:
                    if not isinstance(it, dict):
                        continue
                    it = dict(it)
                    it['vod_id'] = '%s:%s' % (tag, it.get('vod_id'))
                    out.append(_add_badge(it, self._label(tag)))
            out.sort(key=lambda x: -int(self.CARD_PRI.get(
                str(x.get('vod_id', '')).split(':')[0], 5)))
            return {'list': out[:self.CAT_LIMIT], 'page': int(pg),
                    'pagecount': 9999, 'total': len(out),
                    'limit': self.CAT_LIMIT}
        tag, _, cat = tid.partition(':')
        ob = self._src(tag) if tag in self.ORDER else None
        if ob is None:
            return {'list': [], 'page': 1, 'pagecount': 1, 'total': 0, 'limit': 0}
        try:
            got = ob.categoryContent(cat, pg, True, {}) or {}
        except Exception:
            got = {}
        items = []
        for it in got.get('list') or []:
            if isinstance(it, dict):
                it = dict(it)
                it['vod_id'] = '%s:%s' % (tag, it.get('vod_id'))
                items.append(_add_badge(it, self._label(tag)))
        got['list'] = items
        return got

    # ---------------- 搜索 ----------------
    def searchContent(self, key, quick=False, pg='1'):
        def grab(tag):
            ob = self._src(tag)
            if ob is None:
                return None
            items = []
            if hasattr(ob, 'searchContent'):
                got = ob.searchContent(key, quick, str(pg)) or {}
                items = got.get('list') or []
            elif hasattr(ob, 'search'):
                items = ob.search(key, int(pg)) or []
            return items

        got = self._fanout(self.ORDER, grab, self.SEARCH_BUDGET)
        out = []
        for tag in self.ORDER:
            if len(out) >= self.SEARCH_LIMIT:
                break
            for it in got.get(tag) or []:
                if not isinstance(it, dict):
                    continue
                it = dict(it)
                it['vod_id'] = '%s:%s' % (tag, it.get('vod_id'))
                out.append(_add_badge(it, self._label(tag)))
        return {'list': out, 'page': 1, 'pagecount': 1,
                'total': len(out), 'limit': self.SEARCH_LIMIT}

    # ---------------- 详情 ----------------
    def detailContent(self, ids):
        out = []
        for raw in ids or []:
            tag, _, vid = str(raw).partition(':')
            ob = self._src(tag) if tag in self.ORDER else None
            if ob is None:
                continue
            rows = []
            try:
                if hasattr(ob, 'detailContent'):
                    got = ob.detailContent([vid]) or {}
                    rows = got.get('list') or []
                elif hasattr(ob, 'detail'):
                    rows = [ob.detail(vid)]
            except Exception:
                rows = []
            for r in rows:
                if not isinstance(r, dict):
                    continue
                r = dict(r)
                r['vod_id'] = '%s:%s' % (tag, r.get('vod_id') or vid)
                if not r.get('vod_name'):
                    r['vod_name'] = vid
                # 线路名打上 tag 前缀，播放时才知道回哪个源
                froms = _split(r.get('vod_play_from'))
                if not froms and isinstance(r.get('lines'), list):
                    froms = [x.get('name') for x in r['lines'] if isinstance(x, dict)]
                if froms:
                    r['vod_play_from'] = '$$$'.join(
                        '%s|%s' % (tag, x) for x in froms)
                out.append(r)
        return {'list': out}

    # ---------------- 播放 ----------------
    def playerContent(self, flag, id, vipFlags=None):
        tag, _, line = str(flag or '').partition('|')
        if tag not in self.ORDER:
            tag = self.ORDER[0] if self.ORDER else ''
        ob = self._src(tag) if tag else None
        if ob is None:
            return {'parse': 0, 'url': '', 'header': ''}
        try:
            if hasattr(ob, 'playerContent'):
                got = ob.playerContent(line or flag, id, vipFlags)
            else:
                got = ob.play(line or flag, id)
            return got or {'parse': 0, 'url': ''}
        except Exception:
            return {'parse': 0, 'url': ''}
