# -*- coding: utf-8 -*-

# >>> tvtool 说明 BEGIN
# ====================================================================
# 本文件由 tvtool 合并生成。下面是「合了哪些源」和「常用开关」，
# 改数值就能调行为，不用改逻辑。整段会在下次合并时被替换。
# ====================================================================
#
# 【合并了哪些源】
#   去向       tag        类名                     来源文件
#   外层       is         IsSpider               iSese影库.py
#   外层       og         OgSpider               ogfap.py
#   外层       th         ThSpider               theporny.py
#   外层       ww         WwSpider               人妖影视.py
#   外层       df         DfSpider               小马拉车.py
#   外层       ww2        Ww2Spider              换妻网.py
#   外层       xn         XnSpider               淫兽穴院.py
#   外层       ek         EkSpider               激速阁.py
#   外层       ee         EeSpider               熊猫视频.py
#   外层       wb         WbSpider               熟妇天堂.py
#   外层       gh         GhSpider               草榴社区.py
#
# 【常用开关】都在 class Spider: 里，直接改等号右边
#   名称               当前值          作用
#   HOME_SHOW        ()           首页顶上挂哪些源的栏目（tag 元组，空=只留通用类）
#   HOME_NUM         {}           逐源限制栏目数：tag 到个数的映射，不写=全部
#   HOME_BUDGET      8.0          首页各源并发预算，秒；调小更快但可能漏源
#   HOME_TTL         90           首页结果缓存，秒
#   HOME_CLASS_MAX   12           单源首页分类上限，-1 不限
#   SEARCH_BUDGET    2.8          搜索跨源等待，秒
#   DETAIL_BUDGET    5.5          详情凑线路等待，秒；调大线路更全但更慢
#   PLAY_BUDGET      7.0          播放地址解析等待，秒
#   NET_MAX          3            同时在飞的请求数，调小更稳、调大更快
#   CACHE_TTL        300          源级结果缓存，秒
#   CAT_TTL          60           分类页缓存，秒
#   UF_TTL           900          通用分类目录缓存，秒
#   UF_BUDGET        6.5          通用分类目录构建预算，秒
# ====================================================================
# <<< tvtool 说明 END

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
# ======================================================================
# Kishuto 精简内核（纯净模板）—— 由 Kishuto_模板.py 按可达性裁剪而来
# ======================================================================
# -*- coding: utf-8 -*-
# 发布版：明文源码（已移除封装层）
CODE_VERSION = '20261117.181436'

UPDATE_URL = 'https://gh-proxy.org/https://raw.githubusercontent.com/Altoirea/API/main/Py-Online/update_kishuto.json'

import base64

import gzip

import hashlib

import hmac

import json

import os

import re

import secrets

import socket

import ssl

import threading

import time

import urllib.error

import urllib.parse

import urllib.request

import uuid

import zlib

try:
    from base.spider import Spider as _BaseSpider
except Exception:
    _BaseSpider = object

UA_WEB = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
          '(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36')

# 最近发生的"被吞掉的异常 / 被反爬拦截"，诊断中心和执行日志都从这里取。
# 只保留最近 _NOTE_MAX 条，永远不会抛异常，避免日志本身把主流程带崩。
_NOTE_MAX = 60

_ERRS = []

def _note(kind, where='', detail=''):
    try:
        _ERRS.append((time.time(), str(kind)[:40], str(where)[:80],
                      str(detail)[:200]))
        if len(_ERRS) > _NOTE_MAX:
            del _ERRS[:_NOTE_MAX // 3]
    except Exception:
        pass

def text(value):
    return '' if value is None else str(value).strip()

def as_list(value):
    return value if isinstance(value, list) else []

def loads(value):
    """宽松 JSON 解析：容忍前后缀、非 JSON 内容。"""
    try:
        if not value:
            return {}
        if isinstance(value, (bytes, bytearray)):
            value = value.decode('utf-8', 'replace')
        value = str(value).strip()
        if value[:1] not in ('{', '['):
            m = re.search(r'[\{\[].*[\}\]]', value, re.S)
            if not m:
                return {}
            value = m.group(0)
        return json.loads(value)
    except Exception:
        return {}

def page_of(value):
    m = re.match(r'\s*[+-]?\d+', '' if value is None else str(value))
    n = int(m.group(0)) if m else 0
    return max(1, n) if n else 1

def clean_name(value):
    """线路/标题清洗：去掉 $ # | 以及多余空白，避免破坏 TVBox 分隔符。"""
    s = text(value)
    for ch in ('$', '#', '$$$', '|'):
        s = s.replace(ch, ' ')
    return re.sub(r'\s+', ' ', s).strip()

def norm_title(value):
    s = text(value).lower()
    s = re.sub(r'[\s\-_:：·,，.。!！?？"“”\'’()（）\[\]【】]+', '', s)
    s = re.sub(r'(第[一二三四五六七八九十\d]+季|season\s*\d+|s\d{1,2})$', '', s)
    return s

_SEASON_SIMPLE = re.compile(
    r'(第[一二三四五六七八九十\d]+季|season\s*\d+|s\d{1,2})', re.I)

_QUALITY_NOISE = re.compile(
    r'(4k|8k|2160p?|1080p?|720p?|uhd|hdr\d*|蓝光|高清|超清|'
    r'国语|粤语|中字|字幕|完整版|未删减|合集|正片|bd|hd|dvd|web|remux)', re.I)

def strict_match(title, items):
    """详情页跨源补线路：只认「同一部片」，禁止片名包含式扩展匹配。

    旧 best_match 把「熊出没」⊂「熊出没之雪岭熊风」判成 0.82 分，
    于是剧集《熊出没》详情里挂进了电影版线路。这里要求核心片名完全
    一致，只允许剥掉画质/版本/年份后缀；季数标记不同一律不匹配。
    """
    import difflib

    def core(s):
        t = norm_title(str(s or ''))
        t = re.sub(r'[（(][^）)]*[）)]', '', t)
        t = _QUALITY_NOISE.sub('', t)
        t = re.sub(r'(19|20)\d{2}$', '', t)
        t = re.sub(r'第[一二三四五六七八九十\d]+[季部篇]$', '', t)
        return t.strip()

    want = core(title)
    if not want:
        return None
    wm = _SEASON_SIMPLE.search(str(title or ''))
    wtag = wm.group(0).lower() if wm else ''
    exact, near = [], []
    for it in as_list(items):
        if not isinstance(it, dict):
            continue
        name = str(it.get('vod_name') or it.get('name') or '')
        cm = _SEASON_SIMPLE.search(name)
        ctag = cm.group(0).lower() if cm else ''
        if wtag and ctag and wtag != ctag:
            continue
        got = core(name)
        if not got:
            continue
        if got == want:
            exact.append(it)
        elif (abs(len(got) - len(want)) <= 2
              and difflib.SequenceMatcher(None, got, want).ratio() >= 0.97):
            near.append(it)
    return (exact or near or [None])[0]

_CACHE = {}

_CACHE_LOCK = threading.Lock()

_UPD = {}                 # 自更新运行状态（一次进程只跑一次）

_TITLE_MEMO = {}          # vod_id -> 片名：个别源详情只回数字 id，补线路要靠它

_SRC_IDX = {}                 # 片名(归一) -> {源tag: 时间}，给列表卡片算「N源」

_SRC_IDX_LOCK = threading.Lock()

def _idx_put(base, tags):
    """记下「这个片名有哪几个源确认过」（详情/搜索/分类任何一处看到都算）。"""
    b = str(base or '').strip()
    ts = [t for t in (tags or []) if t]
    if not b or not ts:
        return
    try:
        with _SRC_IDX_LOCK:
            cur = _SRC_IDX.setdefault(b, {})
            now = time.time()
            for t in ts:
                cur[t] = now
            if len(_SRC_IDX) > 2000:
                drop = sorted(_SRC_IDX,
                              key=lambda x: max(_SRC_IDX[x].values()))[:400]
                for k in drop:
                    _SRC_IDX.pop(k, None)
    except Exception:
        pass

def _idx_get(base):
    try:
        with _SRC_IDX_LOCK:
            return set((_SRC_IDX.get(str(base or '').strip()) or {}).keys())
    except Exception:
        return set()

def _memo_title(code, name):
    """记下列表/搜索里看到的真实片名，供详情缺片名时兜底。"""
    t = str(name or '').strip()
    if not code or len(t) < 2 or t.isdigit():
        return
    if len(_TITLE_MEMO) > 4000:
        _TITLE_MEMO.clear()
    _TITLE_MEMO[str(code)] = t

def cache_get(key):
    with _CACHE_LOCK:
        hit = _CACHE.get(key)
        if not hit:
            return None
        if hit[0] < time.time():
            _CACHE.pop(key, None)
            return None
        return hit[1]

def cache_put(key, value, ttl):
    with _CACHE_LOCK:
        if len(_CACHE) > 800:
            now = time.time()
            dead = [k for k, v in _CACHE.items() if v[0] < now]
            for k in dead[:300]:
                _CACHE.pop(k, None)
            if len(_CACHE) > 1000:
                _CACHE.clear()
        _CACHE[key] = (time.time() + ttl, value)

def is_url(value):
    try:
        p = urllib.parse.urlparse(text(value))
        return p.scheme in ('http', 'https') and bool(p.netloc)
    except Exception:
        return False

_STREAM_RE = re.compile(r'\.(?:m3u8|mpd)$', re.I)

_MEDIA_RE = re.compile(r'\.(?:mp4|m3u8|mpd|flv|avi|mkv|ts|mov|wmv|webm|m4v)$', re.I)

def is_stream_url(url):
    if not is_url(url):
        return False
    return bool(_STREAM_RE.search(urllib.parse.urlparse(text(url)).path))

def is_media_url(url):
    if not is_url(url):
        return False
    return bool(_MEDIA_RE.search(urllib.parse.urlparse(text(url)).path))

UPDATE_MAX_BYTES = 4 * 1024 * 1024

SELF_NAME = 'Kishuto.py'

# 自更新默认关闭：需要时在配置里显式打开 {"update": 1}，
# 也可以只换地址 {"update": 1, "update_url": "..."}。
UPDATE_ENABLED = False

# 只允许从这几个域名拉清单/下载脚本，防止配置里一个错字就把本机文件交给陌生主机
UPDATE_HOSTS = ('raw.githubusercontent.com', 'gh-proxy.org', 'gitee.com',
                'objects.githubusercontent.com', 'gitee.io')

def _verified_ctx():
    """自更新专用 TLS 上下文：走系统根证书。

    站点采集接口关校验是可以接受的（数据不落地、无凭据），但「下载并覆盖
    本机脚本」这一步必须验证书，否则中间人可以直接改写源码。
    """
    try:
        return ssl.create_default_context()
    except Exception:
        return None

def _http_verified(url, timeout=8.0, retries=1):
    hdr = {'User-Agent': UA_WEB, 'Cache-Control': 'no-cache'}
    last = (0, b'')
    for i in range(max(1, int(retries))):
        if i:
            time.sleep(0.4 * i)
        try:
            req = urllib.request.Request(url, headers=hdr)
            kw = {'timeout': timeout}
            ctx = _verified_ctx()
            if ctx is not None:
                kw['context'] = ctx
            with urllib.request.urlopen(req, **kw) as rsp:
                return rsp.getcode(), rsp.read()
        except Exception as exc:
            last = (getattr(exc, 'code', 0) or 0, b'')
    return last

def _host_allowed(url):
    try:
        host = urllib.parse.urlparse(text(url)).netloc.lower()
        host = host.split(':')[0]
        return any(host == h or host.endswith('.' + h) for h in UPDATE_HOSTS)
    except Exception:
        return False

def _ver_tuple(value):
    return tuple(int(x) for x in re.findall(r'\d+', text(value))[:4]) or (0,)

def version_newer(far, near):
    """far 是否比 near 新。"""
    a, b = _ver_tuple(far), _ver_tuple(near)
    n = max(len(a), len(b))
    return a + (0,) * (n - len(a)) > b + (0,) * (n - len(b))

def self_path():
    try:
        p = os.path.abspath(__file__)
        if os.path.isfile(p):
            return p
    except Exception as _e:
        _note('swallow', 'self_path', _e)
    return ''

def self_name():
    p = self_path()
    return os.path.basename(p) if p else SELF_NAME

def parse_manifest(body):
    """→ {'version','url','sha256','note'}；纯文本清单只给 version。"""
    if isinstance(body, (bytes, bytearray)):
        try:
            body = bytes(body).decode('utf-8', 'replace')
        except Exception:
            return {}
    raw = text(body).lstrip('\ufeff').strip()
    if not raw:
        return {}
    if raw[:1] == '{':
        try:
            obj = loads(raw)
        except Exception:
            obj = None
        if isinstance(obj, dict):
            return {
                'version': text(obj.get('version') or obj.get('ver')),
                'url': text(obj.get('url') or obj.get('file') or obj.get('py')),
                'sha256': text(obj.get('sha256') or obj.get('hash')).lower(),
                'note': text(obj.get('note') or obj.get('desc')),
            }
    return {'version': raw.splitlines()[0].strip(), 'url': '',
            'sha256': '', 'note': ''}

def _write_self(path, blob):
    """原子替换自身文件。返回 (是否替换成功, 说明)。"""
    folder = os.path.dirname(path) or '.'
    tmp = os.path.join(folder, '.upd_%s.tmp' % uuid.uuid4().hex[:8])
    try:
        with open(tmp, 'wb') as fp:
            fp.write(blob)
            fp.flush()
            try:
                os.fsync(fp.fileno())
            except Exception as _e:
                _note('swallow', '_write_self', _e)
    except Exception as exc:
        try:
            os.remove(tmp)
        except Exception as _e:
            _note('swallow', '_write_self', _e)
        return False, 'write failed: %s' % exc
    try:
        bak = path + '.bak'
        try:
            with open(path, 'rb') as src, open(bak, 'wb') as dst:
                dst.write(src.read())
        except Exception as _e:
            _note('swallow', '_write_self', _e)
        os.replace(tmp, path)
        return True, 'replaced'
    except Exception as exc:
        alt = path + '.new'
        try:
            os.replace(tmp, alt)
            return False, 'replace failed(%s), saved %s' % (exc, os.path.basename(alt))
        except Exception:
            try:
                os.remove(tmp)
            except Exception as _e:
                _note('swallow', '_write_self', _e)
            return False, 'replace failed: %s' % exc

def _fetch_manifest(url):
    """带时间戳采样两次取版本较大的，都失败再回退原始地址。→ (manifest, status)"""
    sep = '&' if '?' in url else '?'
    got, status = [], 0
    for i in range(2):
        hit = '%s%st=%d' % (url, sep, int(time.time() * 1000) + i * 7)
        status, body = _http_verified(hit, timeout=8, retries=2)
        if status == 200 and body:
            got.append(body)
    if not got:
        status, body = _http_verified(url, timeout=8, retries=2)
        if status == 200 and body:
            got.append(body)
    best = {}
    for body in got:
        man = parse_manifest(body)
        ver = text(man.get('version'))
        if ver and (not best or version_newer(ver, text(best.get('version')))):
            best = man
    return best, status

def check_update(url=''):
    """拉清单 → 需要就下载覆盖。返回结果 dict（绝不影响主流程）。"""
    url = text(url or UPDATE_URL)
    out = {'ok': False, 'updated': False, 'version': CODE_VERSION,
           'msg': '', 'note': '', 'at': time.time()}
    if not url:
        out['msg'] = 'no update url'
        return out
    if not _host_allowed(url):
        out['msg'] = 'host not allowed: %s' % url
        return out
    try:
        dest = self_path()
        if not dest:
            out['msg'] = 'self path unknown'
            return out

        # 每轮都重新拉清单：CDN 边缘节点之间可能不同步（清单落后一版、
        # 脚本已是新版），死守一份旧清单会永远 sha 对不上。
        last = ''
        for attempt in range(3):
            if attempt:
                time.sleep(1.2 * attempt)
            man, status = _fetch_manifest(url)
            far = text(man.get('version'))
            if not far:
                last = 'manifest http %s' % status
                continue
            out['version'] = far
            out['note'] = man.get('note') or ''
            if not version_newer(far, CODE_VERSION):
                out['ok'] = True
                out['msg'] = 'up to date (%s)' % CODE_VERSION
                return out

            target_url = text(man.get('url'))
            cands = []
            if target_url:
                cands.append(target_url if is_url(target_url)
                             else urllib.parse.urljoin(url, target_url))
            # 清单没写地址 / 拼出来 404 时的兜底：同目录 ASCII 名、再退本地同名
            for name in ('Kishuto.py', self_name()):
                cands.append(urllib.parse.urljoin(url, name))
            digest = text(man.get('sha256')).lower()

            blob = b''
            seen = set()
            for cand in cands:
                if cand in seen:
                    continue
                seen.add(cand)
                sep = '&' if '?' in cand else '?'
                for hit in ('%s%st=%d' % (cand, sep, int(time.time() * 1000)), cand):
                    st2, body = _http_verified(hit, timeout=25, retries=2)
                    if st2 == 200 and body and b'class Spider' in body:
                        blob = body
                        break
            if not blob:
                last = 'download failed'
                continue
            if len(blob) > UPDATE_MAX_BYTES:
                out['msg'] = 'too large (%d)' % len(blob)
                return out

            if not digest:
                out['msg'] = 'manifest has no sha256, refuse'
                return out
            if hashlib.sha256(blob).hexdigest() != digest:
                # 不再按「内嵌版本号更新」放行：那等于把完整性校验作废
                last = 'sha256 mismatch'
                continue

            done, info = _write_self(dest, blob)
            out['ok'] = True
            out['updated'] = done
            out['msg'] = ('updated %s -> %s, restart to apply'
                          % (CODE_VERSION, far)) if done else info
            return out
        out['msg'] = last or 'update failed'
        return out
    except Exception as exc:
        out['msg'] = 'error: %s' % exc
        return out

try:
    from Crypto.Cipher import AES as _YT_AES
    from Crypto.Util.Padding import unpad as _YT_UNPAD
    _YT_CRYPTO = True
except Exception:
    _YT_CRYPTO = False

    class _YT_AES(object):
        MODE_ECB = 'ECB'
        MODE_CBC = 'CBC'
        block_size = 16

        def __init__(self, key, mode, iv=None):
            k = key if isinstance(key, (bytes, bytearray)) else str(key).encode()
            self.rk = _expand_key(bytes(k))
            self.mode = mode
            self.iv = iv if isinstance(iv, (bytes, bytearray)) else str(iv or '').encode()
            if mode == self.MODE_CBC:
                self.iv = (bytes(self.iv) + b'\x00' * 16)[:16]

        @classmethod
        def new(cls, key, mode, iv=None):
            return cls(key, mode, iv)

        def encrypt(self, data):
            out, prev = bytearray(), self.iv or b'\x00' * 16
            for i in range(0, len(data), 16):
                blk = bytes(data[i:i + 16])
                if self.mode == self.MODE_CBC:
                    blk = bytes(a ^ b for a, b in zip(blk, prev))
                prev = _enc_block(blk, self.rk)
                out += prev
            return bytes(out)

        def decrypt(self, data):
            out, prev = bytearray(), self.iv or b'\x00' * 16
            for i in range(0, len(data), 16):
                blk = bytes(data[i:i + 16])
                dec = _dec_block(blk, self.rk)
                if self.mode == self.MODE_CBC:
                    dec = bytes(a ^ b for a, b in zip(dec, prev))
                    prev = blk
                out += dec
            return bytes(out)

    def _YT_UNPAD(data, block=16):
        if not data:
            return data
        n = data[-1]
        return data[:-n] if 0 < n <= 16 and len(data) >= n else data

# -*- coding: utf-8 -*-
import base64 

import json 

import re 

import socket 

import time 

import urllib .parse 

# ======================================================================
# 模块：橘汁视频 v5（AppDrama 协议，2026-12 起服务端换域名+换协议）
# ======================================================================
# 老实现（T3 私有协议 @103.45.132.22）已经不出线路；这里内嵌一份新协议客户端：
#   /api/v5/find/app/zone 握手换动态 RSA 公钥 → sig 用 RSA/ECB/PKCS1 加密
#   sig2/sig3、paramsData 用 AES；业务接口是 protobuf v5。
# 加密优先用 pycryptodome，缺了就退回本文件内置的纯 Python AES/RSA。
try:
    from Crypto.Cipher import AES as _JZ_AES
    from Crypto.Cipher import PKCS1_v1_5 as _JZ_PKCS1
    from Crypto.PublicKey import RSA as _JZ_RSA
    from Crypto.Util.Padding import pad as _JZ_PAD
    _JZ_CRYPTO = True
except Exception:
    _JZ_CRYPTO = False

    class _JZ_AES(object):
        """ECB/CBC 的 AES 替身：调用形态与 pycryptodome 一致。"""
        MODE_ECB = 'ECB'
        MODE_CBC = 'CBC'

        def __init__(self, key, mode, iv=None):
            k = key if isinstance(key, (bytes, bytearray)) else str(key).encode()
            self.rk = _expand_key(bytes(k))
            self.mode = mode
            self.iv = iv if isinstance(iv, (bytes, bytearray)) else str(iv or '').encode()
            if mode == self.MODE_CBC:
                self.iv = (bytes(self.iv) + b'\x00' * 16)[:16]

        @classmethod
        def new(cls, key, mode, iv=None):
            return cls(key, mode, iv)

        def encrypt(self, data):
            out, prev = bytearray(), self.iv or b'\x00' * 16
            for i in range(0, len(data), 16):
                blk = bytes(data[i:i + 16])
                if self.mode == self.MODE_CBC:
                    blk = bytes(a ^ b for a, b in zip(blk, prev))
                prev = _enc_block(blk, self.rk)
                out += prev
            return bytes(out)

        def decrypt(self, data):
            out, prev = bytearray(), self.iv or b'\x00' * 16
            for i in range(0, len(data), 16):
                blk = bytes(data[i:i + 16])
                dec = _dec_block(blk, self.rk)
                if self.mode == self.MODE_CBC:
                    dec = bytes(a ^ b for a, b in zip(dec, prev))
                    prev = blk
                out += dec
            return bytes(out)

    class _JZ_PKCS1(object):
        class _Key(object):
            def __init__(self, der):
                self.der = der

            def encrypt(self, msg):
                return jzn__PurePKCS1(jzn__rsa_pub_from_der(self.der)).encrypt(msg)

        @classmethod
        def new(cls, key):
            return cls._Key(getattr(key, 'der', key))

    class _JZ_RSA(object):
        @staticmethod
        def import_key(pem):
            body = ''.join(x for x in str(pem or '').splitlines()
                           if x and not x.startswith('-----'))
            try:
                return _JZ_PKCS1._Key(base64.b64decode(body))
            except Exception:
                return _JZ_PKCS1._Key(b'')

    def _JZ_PAD(data, block=16):
        n = block - len(data) % block
        return data + bytes([n]) * n

# -*- coding: utf-8 -*-
# 橘汁视频 TVBox 爬虫源
# 逆向自 xiaosa/spider.jar 的 com.github.catvod.spider.AppDrama
#
# 协议要点(反编译确证):
#   1) init 时先 /api/v5/find/app/zone 握手, RSARequest(protobuf) 换回动态 RSA 公钥(this.d)
#   2) 此后所有请求头的 sig 用【动态公钥】做 RSA/ECB/PKCS1 加密(timestamp+random_str+vApp)
#      sig2/sig3 用 AES-ECB(dataIv) 加密同一串后拆前后两段; paramsData 用 AES-CBC(jzv5_KN,jzv5_KN) 加密设备JSON
#   3) proto/v5 接口: 请求体 = SecureRequest(protobuf), 内层把 query+ts 用 AES-ECB(dataKey) 加密后拼 random_str
#      响应 = ApiResult(protobuf) -> 业务对象(protobuf)
#   4) tag/list 与 getCategory 走 JSON(GET, 仅 paramsData 不含 sig):
#      tag/list 的 data 字段需双层 AES-ECB(dataKey -> dataIv) 解密
#   jzv5_KN = jar 硬编码 "ed5fdsgucxumegqa" (KEY_NATIVE), 用作 paramsData / e() 的 AES-CBC 密钥(同时作 IV)
#
#
# ---- 2026-11-17 修复记录 ----
# 1) 站点换域名: juziapp.hzhcbkj.cn 已 502 -> juziappcc.hzhcbkj.cn
#    旧配置分发 app.txt 所在 COS 桶欠费(UnavailableForLegalReasons), 新分发在 123clouddisk CDN
# 2) init 原来只在 host 为空时才读 site, 域名一换就死锁在写死的旧域名; 改为"先读分发文件,
#    再用候选域名逐个 zone 探活", 并且 ext 里的旧 site 拉不到时自动回落到内置新地址
# 3) 分类/搜索分页原来写死 pagecount=9999 / total=99999, 改为解析响应 field 16 的真实总数
#    (实测 剧集 43642 / 搜索 24360), 壳不再无限翻页
# 4) 播放直链缓存原来永久生效, token 过期后必 403; 改为 600s TTL
# 5) 请求超时 25s -> 14s、重试 2 -> 1, 避免壳端长时间转圈
# 依赖: 仅标准库 + pycryptodome(Crypto), 无需 protobuf 运行库(自带纯 Python protobuf 编解码)
import sys, json, base64, ssl, time, random, re, string, uuid, html

import urllib.request, urllib.error, urllib.parse

try:
    from base.spider import jzv5_Client as _BaseSpider
except Exception:
    class _BaseSpider:
        pass

try:
    import requests as _requests
except Exception:
    _requests = None

import sys

import re

import os

import json

import time

import base64

import difflib

import tempfile

import urllib.parse

import urllib.request

import urllib.error

try:
    import threading
except Exception:
    threading = None

try:
    import gzip
except Exception:
    gzip = None

try:
    import zlib
except Exception:
    zlib = None

try:
    import ssl
except Exception:
    ssl = None

try:
    import http.client as http_client
except Exception:
    http_client = None

try:
    from base.spider import Spider as _SpiderBase
except Exception:
    class _SpiderBase(object):
        pass

# 兼容层：源是 py2 写法（unicode/basestring/long/xrange…），
# 壳里是 py3，这些内置名不存在 -> 导入阶段 NameError。
# 只补缺的，源里自己定义过的不会被覆盖。
try:
    unicode
except NameError:
    unicode = str
class _DummyLock(object):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

try:
    _POOL_LOCK = threading.Lock() if threading else _DummyLock()
    _CACHE_LOCK = threading.Lock() if threading else _DummyLock()
except Exception:
    _POOL_LOCK = _CACHE_LOCK = _DummyLock()

# ======================================================================
# 模块：xj
# ======================================================================
# coding=utf-8
# ================== 影视·正经·小鸡看看 · TVBox ==================
# 🏷️ 源头：软件 小鸡看看 App(com.xmoebr.bdx v1.0.5) / TV版(com.kankan.tv) 接口 https://xjggg.top/api.php/app
# 👤 作者：无聊  |  📅 2026-10-28
# 🏷️ 平台：TVBox / 影视仓  ·  csp_Spider
# 🔍 站型：Expo/RN 壳 App + PHP API，全接口强制五头签名(x-aid/x-ave/x-time/x-nonc/x-sign)
# 🎬 关键：签名 = SHA256(finger&id&nonce&sk&time&v)，sk 与证书指纹从 TV 版 APK 逆向得出
#        http://... 播放令牌(加密) → /app/decode/url 换真直链
# 📦 内容：视频（电影/剧集/动漫/综艺，多线路 7 条）
# ==========================================================
import sys

import json

import time

import random

import hashlib

import base64

import re

import ssl

import gzip

import http.client as xj_http

import urllib.parse

# ---------------- 设备号池（★无限解析的核心★）----------------
# decode/url 是「每设备每日 N 次」的配额制（实测：单枚设备连解 60 次仍未到顶；
# 但一枚设备被榨干后当日恒返回 code 429 "今日解析次数已用完，请明天00:00后再试"）。
# 服务端只认 x-device-id 头，不校验设备唯一性 / 不与账号绑定 → 换一枚 UUID4 立刻恢复。
# 几千人共用一份源 = 几千台「同一设备」，一枚设备几小时就被榨干 → 必须池化 + 轮转：
#   · POOL_SIZE 枚设备轮转使用，压力摊开，单枚寿命 × POOL_SIZE
#   · 429 立即拉黑该枚、换下一枚，永不中断
#   · 设备号落盘到 hiker 数据目录，跨重启复用（避免重启把好设备全丢掉）
import uuid as _uuid

import threading as _th

import sys

import json

import re

import urllib.parse

try:
    from base.spider import Spider
except Exception:
    FofoSpider = object

import json

import time

import uuid

import base64

import hashlib

import hmac

import urllib.parse

import urllib.request          # 原脚本漏了这行：只用 parse 却调 request，壳里必崩

import os

import random

try:
    import requests
except Exception:
    requests = None

try:
    from base.spider import Spider as BaseSpider
except Exception:
    class BaseSpider(object):
        def init(self, extend=""):
            pass

        def getName(self):
            return ""

        def isVideoFormat(self, url):
            return False

        def manualVideoCheck(self):
            return False

        def destroy(self):
            pass

        def localProxy(self, param):
            return None

import base64

import gzip

import hashlib

import hmac

import json

import re

import secrets

import threading

import time

import urllib.error

import urllib.request

import zlib

from urllib.parse import quote

try:
    import requests as _requests
except Exception:
    _requests = None

DIAG_BASE = 'https://gitee.com/tao060702/tvbox/raw/master'

QR_UA = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
         '(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36')

_QR_SRV = {'port': 0, 'cards': {}}

def _qr_png_write(w, h, rows):
    """rows 是 RGB 像素行（bytearray(w*3)），编码成 PNG 字节。"""
    import struct
    import zlib

    def chunk(typ, body):
        return (struct.pack('>I', len(body)) + typ + body
                + struct.pack('>I', zlib.crc32(typ + body) & 0xffffffff))

    raw = b''.join(b'\x00' + bytes(r) for r in rows)
    return (b'\x89PNG\r\n\x1a\n'
            + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0))
            + chunk(b'IDAT', zlib.compress(raw, 9))
            + chunk(b'IEND', b''))

def _qr_server():
    """起一次本地图片服务（端口 39789 起顺延），返回端口号。

    绑定成功后会自发一个探针请求，确认应答确实来自本服务；否则顺延端口。
    避免 Windows 端口复用时「绑上了、请求却被别的进程接走」导致磁贴 404。
    """
    import threading
    import urllib.request
    if _QR_SRV['port']:
        return _QR_SRV['port']
    try:
        from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
    except Exception:
        return 0
    probe = '_kish_probe.png'
    token = b'\x89PNG\r\n\x1a\nKISH'
    _QR_SRV['cards'][probe] = token

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            key = self.path.split('?')[0].lstrip('/')
            blob = _QR_SRV['cards'].get(key)
            if not blob:
                self.send_error(404)
                return
            self.send_response(200)
            self.send_header('Content-Type', 'image/png')
            self.send_header('Content-Length', str(len(blob)))
            self.send_header('Cache-Control', 'no-store')
            self.end_headers()
            try:
                self.wfile.write(blob)
            except Exception as _e:
                _note('swallow', 'Handler.do_GET', _e)

        def log_message(self, *args):
            pass

    for port in range(39789, 39799):
        srv = None
        try:
            srv = ThreadingHTTPServer(('127.0.0.1', port), Handler)
            srv.daemon_threads = True
            threading.Thread(target=srv.serve_forever, daemon=True).start()
            try:
                with urllib.request.urlopen(
                        'http://127.0.0.1:%d/%s' % (port, probe),
                        timeout=1) as resp:
                    mine = (resp.read() == token)
            except Exception:
                mine = False
            if not mine:
                try:
                    srv.shutdown()
                    srv.server_close()
                except Exception as _e:
                    _note('swallow', '_qr_server', _e)
                continue
            _QR_SRV['srv'] = srv
            _QR_SRV['port'] = port
            return port
        except Exception:
            try:
                if srv:
                    srv.server_close()
            except Exception as _e:
                _note('swallow', '_qr_server', _e)
            continue
    _QR_SRV['cards'].pop(probe, None)
    return 0

_DIAG_FONT = {
    '0': ('01110', '10001', '10001', '10001', '10001', '10001', '01110'),
    '1': ('00100', '01100', '00100', '00100', '00100', '00100', '01110'),
    '2': ('01110', '10001', '00001', '00011', '00110', '01000', '11111'),
    '3': ('11110', '00001', '00001', '01110', '00001', '00001', '11110'),
    '4': ('00010', '00110', '01010', '10010', '11111', '00010', '00010'),
    '5': ('11111', '10000', '11110', '00001', '00001', '10001', '01110'),
    '6': ('01110', '10000', '11110', '10001', '10001', '10001', '01110'),
    '7': ('11111', '00001', '00011', '00110', '01100', '01000', '01000'),
    '8': ('01110', '10001', '10001', '01110', '10001', '10001', '01110'),
    '9': ('01110', '10001', '10001', '01111', '00001', '00011', '01100'),
}

# 分区 -> (顶部色, 底部色, 强调色)
_DIAG_THEME = {
    'overview': ((22, 32, 54), (42, 70, 118), (110, 170, 250)),
    'sources':  ((18, 38, 50), (24, 74, 94), (72, 192, 246)),
    'cache':    ((38, 24, 32), (82, 40, 60), (244, 120, 182)),
}

def _diag_card_png(num, group):
    """生成 400x600 竖版编号磁贴，返回 PNG 字节。"""
    W, H, SC = 400, 600, 18
    top, bot, accent = _DIAG_THEME.get(group, _DIAG_THEME['overview'])
    rows = []
    for y in range(H):
        t = (y * 24 // (H - 1)) / 24.0          # 量化渐变，PNG 体积更小
        c = bytes(int(top[i] + (bot[i] - top[i]) * t) for i in range(3))
        rows.append(bytearray(c * W))
    ab = bytes(accent)
    for y in range(H):
        rows[y][0:9 * 3] = ab * 9               # 左侧细色条
    s = '%02d' % (num % 100)
    tw = 12 * SC
    x0, y0 = (W - tw) // 2, (H - 7 * SC) // 2 - 34
    white = b'\xeb\xf0\xf8'
    for idx, ch in enumerate(s):
        for gy, line in enumerate(_DIAG_FONT[ch]):
            for gx, bit in enumerate(line):
                if bit != '1':
                    continue
                xx = x0 + idx * (7 * SC) + gx * SC
                yy = y0 + gy * SC
                block = white * SC
                for j in range(yy, yy + SC):
                    rows[j][xx * 3:(xx + SC) * 3] = block
    by = y0 + 7 * SC + 52
    for j in range(by, by + 5):
        bx = (W - 116) // 2
        rows[j][bx * 3:(bx + 116) * 3] = ab * 116
    return _qr_png_write(W, H, rows)

class KishDiag(object):
    """只读诊断：版本 / 配置 / 源探活 / 缓存管理。"""

    NAME = 'Kishuto 诊断'
    GROUPS = [('overview', '总览'), ('sources', '源状态'), ('cache', '缓存配置')]
    GROUP_KEYS = ('overview', 'sources', 'cache')

    def __init__(self, sp):
        self.sp = sp

    # ---------------- 卡片 ----------------
    @staticmethod
    def _mk(key, name, remarks=''):
        return {'vod_id': 'dg|' + key, 'vod_name': name, 'vod_pic': '',
                'vod_remarks': remarks}

    def homeContent(self, filter=True):
        return {'class': [{'type_id': k, 'type_name': v} for k, v in self.GROUPS],
                'filters': {},
                'list': self.categoryContent(self.GROUPS[0][0], '1', False, {})['list']}

    def homeVideoContent(self):
        return {'list': self.categoryContent(self.GROUPS[0][0], '1', False, {})['list']}

    def categoryContent(self, tid, pg='1', filter=True, extend=None):
        tid = str(tid or 'overview')
        if tid.startswith('dg|'):
            tid = tid[3:]
        if tid not in self.GROUP_KEYS:
            tid = 'overview'
        sp = self.sp
        if tid == 'overview':
            items = [self._mk('ver', '📦 版本与更新', '本地 %s' % CODE_VERSION),
                     self._mk('cfg', '⚙️ 运行配置', '首页源 %s' % getattr(sp, 'HOME_SOURCE', 'yt')),
                     self._mk('speed', '⏱ 首屏预算', '其余源等 %.1fs' % sp.FILL_BUDGET),
                     self._mk('help', '📖 使用说明', '各分区功能速查')]
        elif tid == 'sources':
            items = [self._mk('srcall', '🔍 全部探活', '逐个源跑搜索 + 详情')]
            for tag in sp.ORDER:
                items.append(self._mk('src:%s' % tag,
                                      '▸ %s' % sp.LABELS.get(tag, tag),
                                      '单独探活'))
        elif tid == 'cache':
            items = [self._mk('cache', '📊 缓存状态', '内存缓存条数'),
                     self._mk('cacheclear', '🧹 清空缓存', '点开即执行')]
        else:
            items = []
        # 统一磁贴：本地生成、不联网；ext 加 {"diag_plain":1} 可关掉
        cfg = getattr(sp, 'cfg', {}) or {}
        if str(cfg.get('diag_plain') or '') not in ('1', 'true', 'yes'):
            try:
                port = _qr_server()
                cards = _QR_SRV.setdefault('cards', {})
                for i, it in enumerate(items, 1):
                    ck = 'c_%s_%02d.png' % (tid, i)
                    if ck not in cards:
                        cards[ck] = _diag_card_png(i, tid)
                    it['vod_pic'] = ('http://127.0.0.1:%d/%s?v=1'
                                     % (port, ck)) if port else ''
            except Exception as _e:
                _note('swallow', 'KishDiag.categoryContent', _e)
        return {'list': items, 'page': 1, 'pagecount': 1, 'limit': 50,
                'total': len(items)}

    def searchContent(self, key, quick=False, pg='1'):
        return {'list': []}

    def playerContent(self, flag, pid, vipflags=None):
        raw = str(pid or '').strip()
        url = raw if raw.startswith('http') else ''
        if not url:
            try:
                pad = '=' * (-len(raw) % 4)
                url = base64.urlsafe_b64decode(raw + pad).decode('utf-8', 'replace')
            except Exception:
                url = ''
        if not url.startswith('http'):
            return {'parse': 0, 'jx': 0, 'url': ''}
        # 预留：网页类线路交给壳的 webview
        if '网页' in str(flag or ''):
            return {'parse': 1, 'jx': 0, 'url': url,
                    'header': {'User-Agent': QR_UA}}
        return {'parse': 0, 'jx': 0, 'url': url,
                'header': {'User-Agent': QR_UA}}

    # ---------------- 执行 ----------------
    def detailContent(self, ids):
        raw = ids[0] if isinstance(ids, (list, tuple)) and ids else ids
        key = str(raw or '')
        if key.startswith('dg|'):
            key = key[3:]
        try:
            got = self._run(key)
            title, report = got[0], got[1]
            pic = got[2] if len(got) > 2 else ''
        except Exception as exc:
            title, report, pic = '执行失败', '%s: %s' % (type(exc).__name__, exc), ''
        froms, urls = '', ''   # 壳的播放器只认视频，图片塞进去必然报错，不挂线路
        tail = '\n\n── Kishuto 诊断 · %s · %s' % (
            CODE_VERSION, time.strftime('%H:%M'))
        vod = {'vod_id': 'dg|' + key, 'vod_name': title, 'vod_pic': pic,
               'type_name': '诊断', 'vod_remarks': '',
               'vod_content': str(report).rstrip() + tail,
               'vod_play_from': froms, 'vod_play_url': urls}
        return {'list': [vod]}

    def _run(self, key):
        sp = self.sp
        if key == 'ver':
            return self._ver()
        if key == 'cfg':
            return self._cfg()
        if key == 'speed':
            return ('首屏预算', '详情页等待其余源：%.1f 秒\n'
                    '攒够 %d 条线路提前收工\n'
                    '后台补齐上限：%.1f 秒\n'
                    '搜索预算：%.1f 秒'
                    % (sp.FILL_BUDGET, sp.FILL_ENOUGH,
                       sp.TOPUP_BUDGET, sp.SEARCH_BUDGET))
        if key == 'cache':
            n = len(_CACHE)
            return ('缓存状态', '内存缓存 %d 条\n'
                    '详情缓存 TTL：%d 秒\n搜索缓存 TTL：%d 秒\n'
                    '首页缓存：%d 秒\n分类缓存：%d 秒'
                    % (n, sp.CACHE_TTL, getattr(sp, 'SEARCH_TTL', 600),
                       sp.HOME_TTL, sp.CAT_TTL))
        if key == 'cacheclear':
            n = len(_CACHE)
            try:
                with _CACHE_LOCK:
                    _CACHE.clear()
            except Exception as _e:
                _note('swallow', 'KishDiag._run', _e)
            return ('已清空缓存', '清理 %d 条内存缓存。\n'
                    '（只影响本进程，壳重启后本来也会清空）' % n)
        if key == 'srcall':
            rows, t0 = [], time.time()
            for tag in sp.ORDER:
                rows.append(self._probe(tag))
            return ('全部探活', '\n'.join(rows) + '\n\n合计 %.1f 秒' % (time.time() - t0))
        if key.startswith('src:'):
            tag = key[4:]
            return ('%s 探活' % sp.LABELS.get(tag, tag), self._probe(tag))
        if key == 'help':
            return ('使用说明',
                    'Kishuto 诊断中心 · 只读工具页，不播片。\n\n'
                    '【分区速查】\n'
                    '  总览        版本 / 运行配置 / 首屏预算\n'
                    '  源状态      逐个源实跑搜索 + 详情\n'
                    '  缓存配置    查看 / 清空内存缓存\n\n'
                    '【外观】\n'
                    '  卡片磁贴由本地生成，不联网。\n'
                    '  不想要磁贴：ext 加 {"diag_plain":1}。')
        return ('未知项', '没有这一项：%s' % key)

    def _ver(self):
        local = CODE_VERSION
        try:
            url = DIAG_BASE + '/update_kishuto.json?t=%d' % int(time.time() * 1000)
            req = urllib.request.Request(url, headers={'User-Agent': 'kish-diag'})
            txt = urllib.request.urlopen(req, timeout=15).read().decode('utf-8', 'replace')
            man = json.loads(txt)
            online = str(man.get('version') or '')
            same = (online == local)
            return ('版本与更新',
                    '本地版本：%s\n线上版本：%s\n%s\n\n'
                    '清单大小：%s 字节\n安装地址：%s'
                    % (local, online or '取不到',
                       '已是最新' if same else '有新版本（重开壳会自动拉取）',
                       man.get('size'), man.get('url') or '-'))
        except Exception as exc:
            return ('版本与更新', '本地版本：%s\n拉取清单失败：%s' % (local, exc))

    def _cfg(self):
        sp = self.sp
        rows = ['首页源：%s' % getattr(sp, 'HOME_SOURCE', 'yt'),
                '首页分类上限：%d' % sp.HOME_CLASS_MAX,
                '线路顺序：%s' % ' > '.join(sp.LINE_FIRST),
                '源顺序：%s' % ' > '.join(sp.LABELS.get(t, t) for t in sp.ORDER),
                '详情缓存：%d 秒' % sp.CACHE_TTL]
        ext = sp.cfg or {}
        if ext:
            rows.append('ext 已配置项：%s' % ', '.join(sorted(ext)))
        else:
            rows.append('ext：未配置')
        return ('运行配置', '\n'.join(rows))

    def _probe(self, tag):
        sp = self.sp
        name = sp.LABELS.get(tag, tag)
        try:
            ob = sp._src(tag)
            if ob is None:
                return '%-4s 实例为空' % name
            kw = '芙莉莲' if tag == 'xf' else '庆余年'
            t = time.time()
            got = ob.searchContent(kw, False, '1') or {}
            items = got.get('list') or []
            t1 = time.time() - t
            lines = 0
            if items:
                d = ob.detailContent([items[0].get('vod_id')]) or {}
                v = (d.get('list') or [{}])[0]
                lines = len([x for x in str(v.get('vod_play_from') or '').split('$$$') if x])
            t2 = time.time() - t
            flag = '正常' if items else '无结果'
            return '%-4s %s 搜索 %d 条 %.1fs | 详情 %d 线 %.1fs' % (
                name, flag, len(items), t1, lines, t2)
        except Exception as exc:
            return '%-4s 异常 %s: %s' % (name, type(exc).__name__, str(exc)[:50])

import datetime

import html

import json

import re

import struct

import threading

import time

import zlib

from http import cookiejar as _fq_cj

import urllib.parse

import urllib.request

import urllib.error

try:
    from base.spider import Spider as _FQBase
except Exception:
    class _FQBase(object):
        def getCache(self, key):
            return ''

        def setCache(self, key, value):
            return None

        def log(self, msg):
            return None

import json

import re

import ssl

import time

import base64

import string

import random

import uuid

import os

import threading

import urllib.request

import urllib.parse

import collections

try:
    from base.spider import Spider as jzn__Base
except Exception:
    class jzn__Base:
        pass

# ---------------------------------------------------------------- 加密层
# AVBox 1.3.0 的 pip 只带 lxml/requests/pyquery，没有 pycryptodome。
# 原文件在模块顶层 `from Crypto...` 直接把整个源卡在导入阶段。
# 现在：能用 Crypto 就用（行为与原来完全一致），没有就用内置纯 Python 实现。
try:
    from Crypto.PublicKey import RSA as jzn__CryptoRSA
    from Crypto.Cipher import jzn_PKCS1_v1_5 as jzn__CryptoPKCS1
    from Crypto.Cipher import jzn_AES as jzn__CryptoAES
    jzn__HAVE_CRYPTO = True
except Exception:
    jzn__HAVE_CRYPTO = False

import json

import re

import ssl

import time

import base64

import string

import random

import uuid

import os

import threading

import urllib.request

import urllib.parse

import collections

try:
    from base.spider import Spider as _Base
except Exception:
    class _Base:
        pass

# ---------------------------------------------------------------- 加密层
# AVBox 1.3.0 的 pip 只带 lxml/requests/pyquery，没有 pycryptodome。
# 原文件在模块顶层 `from Crypto...` 直接把整个源卡在导入阶段。
# 现在：能用 Crypto 就用（行为与原来完全一致），没有就用内置纯 Python 实现。
try:
    from Crypto.PublicKey import RSA as _CryptoRSA
    from Crypto.Cipher import PKCS1_v1_5 as _CryptoPKCS1
    from Crypto.Cipher import AES as _CryptoAES
    sk4__HAVE_CRYPTO = True
except Exception:
    sk4__HAVE_CRYPTO = False

import hashlib

# ==================== 剧下饭4K 一级源 jx BEGIN ====================
import http.cookiejar as _jxf_cj

import ssl as _jxf_ssl

import urllib.request as _jxf_ur

import json

import time

import os

import re

import hmac

import uuid

import hashlib

import threading

from base64 import b64encode

from urllib.parse import quote_plus, unquote

try:
    import requests
except Exception:
    requests = None

def kish_play_ok(r):
    """播放结果是否可用：http / magnet 直链，或明确交给播放器处理（jx=1）。

    Kishuto 原来的判定只认 http，剧下饭的 4KK·磁力 线返回 magnet: 会被当成
    「取流失败」，进而换源成片帝的地址——线路名字对不上内容。这里放行。
    """
    if not isinstance(r, dict):
        return False
    u = str(r.get('url') or '')
    if u.startswith('http') or u.startswith('magnet:'):
        return True
    try:
        return bool(int(r.get('jx') or 0)) and bool(u)
    except Exception:
        return False

# ======================================================================
# 模块：GhSpider（由 tvtool 合并，来源：草榴社区）
# ======================================================================

try:
    import base64
except Exception:
    base64 = None
try:
    import html
except Exception:
    html = None
try:
    import json
except Exception:
    json = None
try:
    from urllib.parse import quote
except Exception:
    quote = None
try:
    import re
except Exception:
    re = None
try:
    import requests
except Exception:
    requests = _REQ_SHIM
try:
    from urllib.parse import unquote
except Exception:
    unquote = None


class GhSpider(_BaseSpider):
    session = requests.Session()
    host = 'https://g3h4i5j6.caoliu28.cc'
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'zh-CN,zh;q=0.9',
        'Referer': 'https://g3h4i5j6.caoliu28.cc/',
    }

    def getName(self): return "caoliu28"
    def isVideoFormat(self, url): return bool(url and ('.m3u8' in url or '.mp4' in url or '.ts' in url))
    def manualVideoCheck(self): return False
    def destroy(self): pass
    def localProxy(self, param): return [404, 'text/plain', '']

    def init(self, extend=""):
        self.session.verify = False
        self._pass_ge_validator()

    def _pass_ge_validator(self):
        """处理 ge_js_validator Cookie 验证"""
        try:
            r = self.session.get(self.host + '/', headers=self.headers, timeout=20, verify=False, allow_redirects=True)
            text = r.text
            if 'ge_js_validator' in text and 'window.location.reload' in text:
                m = re.search(r'ge_js_validator_(\d+)=([^;]+)', text)
                if m:
                    key, val = m.group(1), m.group(2).strip().strip('"')
                    self.session.cookies.set(f'ge_js_validator_{key}', val, domain='.caoliu28.cc', path='/')
                    self.session.get(self.host + '/', headers=self.headers, timeout=20, verify=False, allow_redirects=True)
        except Exception:
            pass

    def _fetch(self, url, retries=2):
        """带验证自动重试的请求"""
        try:
            r = self.session.get(url, headers=self.headers, timeout=20, verify=False, allow_redirects=True)
            r.encoding = 'utf-8'
            text = r.text if r.status_code == 200 else ''

            while 'ge_js_validator' in text and 'window.location.reload' in text and retries > 0:
                m = re.search(r'ge_js_validator_(\d+)=([^;]+)', text)
                if m:
                    key, val = m.group(1), m.group(2).strip().strip('"')
                    self.session.cookies.set(f'ge_js_validator_{key}', val, domain='.caoliu28.cc', path='/')
                r = self.session.get(url, headers=self.headers, timeout=20, verify=False, allow_redirects=True)
                r.encoding = 'utf-8'
                text = r.text if r.status_code == 200 else ''
                retries -= 1
            return text
        except Exception:
            return ''

    def homeContent(self, filter):
        classes = [
            {'type_id': '1',   'type_name': '国产传媒'},
            {'type_id': '2',   'type_name': '国产剧情'},
            {'type_id': '58',  'type_name': '网曝黑料'},
            {'type_id': '3',   'type_name': '特色仓库'},
            {'type_id': '69',  'type_name': '精品资源'},
            {'type_id': '78',  'type_name': '热播片库'},
            {'type_id': '92',  'type_name': '原创资源'},
            {'type_id': '6',   'type_name': '偷拍自拍'},
            {'type_id': '7',   'type_name': '国产大制作'},
            {'type_id': '8',   'type_name': '乱伦毁三观'},
            {'type_id': '9',   'type_name': '主播女网红'},
            {'type_id': '10',  'type_name': '黑料网曝'},
            {'type_id': '11',  'type_name': '会所技师'},
            {'type_id': '12',  'type_name': '制服诱惑'},
            {'type_id': '20',  'type_name': '淫乱学生妹'},
            {'type_id': '5',   'type_name': '激情图区'},
            {'type_id': '38',  'type_name': '情色小说'},
        ]
        return {'class': classes, 'filters': self._build_filters(), 'type': '影视'}

    def _build_filters(self):
        filters = {}
        filters['1'] = [{'key': 'sub', 'name': '子分类', 'value': [
            {'n': '全部', 'v': ''}, {'n': '探花约炮', 'v': '13'}, {'n': '传媒视频', 'v': '14'},
            {'n': '主播福利', 'v': '15'}, {'n': 'SWAG', 'v': '16'}, {'n': '91系列', 'v': '17'},
        ]}]
        filters['2'] = [{'key': 'sub', 'name': '子分类', 'value': [
            {'n': '全部', 'v': ''}, {'n': '玩偶姐姐', 'v': '18'}, {'n': 'mini传媒', 'v': '19'},
        ]}]
        filters['58'] = [{'key': 'sub', 'name': '子分类', 'value': [
            {'n': '全部', 'v': ''}, {'n': '网曝门事件', 'v': '59'}, {'n': '黑料吃瓜', 'v': '60'},
        ]}]
        filters['8'] = [{'key': 'sub', 'name': '子分类', 'value': [
            {'n': '全部', 'v': ''}, {'n': '母子乱伦', 'v': '21'}, {'n': '父女乱伦', 'v': '22'},
            {'n': '姐弟乱伦', 'v': '23'}, {'n': '家庭群交', 'v': '24'},
        ]}]
        filters['5'] = [{'key': 'sub', 'name': '子分类', 'value': [
            {'n': '全部', 'v': ''}, {'n': '露出偷窥', 'v': '25'}, {'n': '网友自拍', 'v': '26'},
            {'n': '唯美清纯', 'v': '27'}, {'n': '欧美激情', 'v': '28'}, {'n': 'Gif动图', 'v': '29'},
            {'n': '亚洲性爱', 'v': '30'}, {'n': '卡通漫画', 'v': '31'}, {'n': '高跟丝袜', 'v': '32'},
        ]}]
        filters['38'] = [{'key': 'sub', 'name': '子分类', 'value': [
            {'n': '全部', 'v': ''}, {'n': '暴力虐待', 'v': '33'}, {'n': '学生校园', 'v': '34'},
            {'n': '玄幻仙侠', 'v': '35'}, {'n': '明星偶像', 'v': '36'}, {'n': '生活都市', 'v': '37'},
            {'n': '不伦恋情', 'v': '39'}, {'n': '经验故事', 'v': '40'}, {'n': '科学幻想', 'v': '41'},
        ]}]
        return filters

    def homeVideoContent(self):
        text = self._fetch(self.host + '/')
        items = self._parse_list(text, page=1, is_article=False).get('list', [])
        return {
            'list': items[:30],
            'page': 1,
            'pagecount': 2 if items else 1,
            'limit': len(items),
            'total': len(items)
        }

    def categoryContent(self, tid, pg, filter, extend):
        page = int(pg) if pg else 1
        if isinstance(extend, str):
            try:
                extend = json.loads(extend)
            except Exception:
                extend = {}
        if not extend:
            extend = {}
        sub = extend.get('sub', '')
        if sub:
            tid = sub
        tid_str = str(tid)

        # 文章类ID：图区(5及子类25-32) / 小说(38及子类33-41)
        article_ids = {
            '5', '38', '25', '26', '27', '28', '29', '30', '31', '32',
            '33', '34', '35', '36', '37', '39', '40', '41'
        }
        is_article = tid_str in article_ids

        if is_article:
            url = f'{self.host}/arttype/{tid_str}-{page}.html' if page > 1 else f'{self.host}/arttype/{tid_str}.html'
        else:
            url = f'{self.host}/vodtype/{tid_str}-{page}.html' if page > 1 else f'{self.host}/vodtype/{tid_str}.html'
        text = self._fetch(url)
        return self._parse_list(text, page, is_article)

    def _parse_list(self, text, page=1, is_article=False):
        items = []
        if not text:
            return self._empty_list(page)

        detail_prefix = 'artdetail' if is_article else 'voddetail'

        # ========== 模式0：caoliu28 视频列表 <dl><dt class="preview-item"> 结构 ==========
        if not is_article:
            pattern_caoliu = re.compile(
                r'<dt class="preview-item">\s*'
                r'<a[^>]+href="/voddetail/(\d+)\.html"[^>]*>.*?'
                r'data-original="([^"]*)"[^>]*>.*?'
                r'</dt>\s*<dd>.*?<h3>(.*?)</h3>',
                re.S
            )
            seen = set()
            for m in pattern_caoliu.finditer(text):
                vid, pic, title = m.groups()
                if vid in seen:
                    continue
                seen.add(vid)
                title = html.unescape(title).strip()
                if pic and any(x in pic for x in ['loading', 'blank', 'logo', 'icon', 'load.png']):
                    pic = ''
                items.append({
                    'vod_id': vid,
                    'vod_name': title,
                    'vod_pic': pic,
                    'vod_remarks': '',
                })

        # ========== 模式1：caoliu28 文章列表 <li><a href="/artdetail-{vid}.html"><h3>标题</h3></a></li> ==========
        if is_article and not items:
            pattern_art = re.compile(
                r'<li><a[^>]+href="/artdetail-(\d+)\.html"[^>]*>.*?<h3>(.*?)</h3>.*?</a></li>',
                re.S
            )
            seen = set()
            for m in pattern_art.finditer(text):
                vid, title = m.groups()
                if vid in seen:
                    continue
                seen.add(vid)
                title = html.unescape(title).strip()
                items.append({
                    'vod_id': f'art_{vid}',
                    'vod_name': title,
                    'vod_pic': '',
                    'vod_remarks': '',
                })

        # ========== 模式2：文章列表备用（含 title 属性） ==========
        if is_article and not items:
            pattern_art2 = re.compile(
                r'<li[^>]*>\s*<a[^>]+href="/artdetail-(\d+)\.html"[^>]*title="([^"]*)"[^>]*>.*?</a>\s*</li>',
                re.S
            )
            for m in pattern_art2.finditer(text):
                vid, title = m.groups()
                items.append({
                    'vod_id': f'art_{vid}',
                    'vod_name': html.unescape(title).strip(),
                    'vod_pic': '',
                    'vod_remarks': '',
                })

        # ========== 模式3：content-item 结构（苹果CMS常见） ==========
        if not items:
            pattern = re.compile(
                r'<li[^>]*class="content-item[^"]*"[^>]*>'
                r'.*?<a[^>]+href="/' + detail_prefix + r'/(\d+)\.html"[^>]*title="([^"]*)"[^>]*>'
                r'.*?<img[^>]*?(?:data-original|src)="([^"]*)"[^>]*>'
                r'.*?</li>',
                re.S
            )
            for m in pattern.finditer(text):
                vid, title, pic = m.groups()
                if pic and any(x in pic for x in ['loading', 'blank', 'logo', 'icon', 'load.png']):
                    pic = ''
                items.append({
                    'vod_id': f'art_{vid}' if is_article else vid,
                    'vod_name': html.unescape(title).strip(),
                    'vod_pic': pic,
                    'vod_remarks': '',
                })

        # ========== 模式4：苹果CMS标准 vod 结构 ==========
        if not items:
            pattern2 = re.compile(
                r'<div class="vod">\s*<div class="vod-img">\s*'
                r'<a[^>]+href="/' + detail_prefix + r'/(\d+)\.html"[^>]*>.*?'
                r'<img[^>]*?(?:data-original|src)="([^"]*)"[^>]*>.*?</a>\s*</div>\s*'
                r'<div class="vod-txt">\s*<a[^>]*>([^<]+)</a>',
                re.S
            )
            for m in pattern2.finditer(text):
                vid, pic, title = m.groups()
                if pic and any(x in pic for x in ['loading', 'blank', 'logo', 'icon', 'load.png']):
                    pic = ''
                items.append({
                    'vod_id': f'art_{vid}' if is_article else vid,
                    'vod_name': html.unescape(title).strip(),
                    'vod_pic': pic,
                    'vod_remarks': '',
                })

        # ========== 模式5：通用宽松匹配（兜底） ==========
        if not items:
            pattern3 = re.compile(
                r'<a[^>]+href="/' + detail_prefix + r'/(\d+)\.html"[^>]*(?:title="([^"]*)")?[^>]*>'
                r'.*?<img[^>]*?(?:data-original|src|data-src)="([^"]*)"[^>]*>.*?</a>',
                re.S
            )
            seen = set()
            for m in pattern3.finditer(text):
                vid, title, pic = m.groups()
                if vid in seen:
                    continue
                seen.add(vid)
                if not title:
                    t = re.search(r'<h[1-6][^>]*>\s*<a[^>]+href="/' + detail_prefix + r'/' + vid + r'\.html"[^>]*>([^<]+)</a>', text, re.S)
                    title = t.group(1).strip() if t else f'未知标题{vid}'
                title = html.unescape(title).strip()
                if pic and any(x in pic for x in ['loading', 'blank', 'logo', 'icon', 'load.png']):
                    pic = ''
                items.append({
                    'vod_id': f'art_{vid}' if is_article else vid,
                    'vod_name': title,
                    'vod_pic': pic,
                    'vod_remarks': '',
                })

        # ========== 模式6：纯文字链接（小说列表无图时） ==========
        if not items and is_article:
            pattern4 = re.compile(
                r'<a[^>]+href="/artdetail-(\d+)\.html"[^>]*>([^<]+)</a>',
                re.S
            )
            seen = set()
            for m in pattern4.finditer(text):
                vid, title = m.groups()
                if vid not in seen and len(title.strip()) > 1:
                    seen.add(vid)
                    items.append({
                        'vod_id': f'art_{vid}',
                        'vod_name': html.unescape(title).strip(),
                        'vod_pic': '',
                        'vod_remarks': '',
                    })

        # ========== 文章类列表补充封面图 ==========
        if is_article and items:
            for item in items:
                if not item.get('vod_pic'):
                    vid = item['vod_id'].replace('art_', '')
                    detail_text = self._fetch(f'{self.host}/artdetail-{vid}.html')
                    if detail_text:
                        imgs = re.findall(r'<img[^>]+src="(https?://[^"]+)"', detail_text)
                        for img in imgs:
                            low = img.lower()
                            if any(x in low for x in ['loading', 'blank', 'logo', 'icon', 'avatar', 'smiley', 'ad.', 'gif', 'banner', 'play.png']):
                                continue
                            item['vod_pic'] = img
                            break

        return {
            'list': items,
            'page': page,
            'pagecount': page + 1 if items else page,
            'limit': len(items),
            'total': page * len(items) + 1
        }

    def _empty_list(self, page):
        return {'list': [], 'page': page, 'pagecount': page, 'limit': 0, 'total': 0}

    def detailContent(self, ids):
        vid = str(ids[0] if isinstance(ids, list) else ids)
        if vid.startswith('art_'):
            return self._art_detail(vid.replace('art_', ''))
        return self._vod_detail(vid)

    def _vod_detail(self, vid):
        url = f'{self.host}/voddetail/{vid}.html'
        text = self._fetch(url)
        if not text:
            return {'list': []}

        title = ''
        m = re.search(r'<h1[^>]*>(.*?)</h1>', text, re.S)
        if m:
            title = html.unescape(re.sub(r'<[^>]+>', '', m.group(1))).strip()
        if not title:
            m = re.search(r'<title>([^<]+)</title>', text)
            if m:
                title = html.unescape(m.group(1).replace('- 草榴社区', '').replace('- caoliu28', '')).strip()

        cover = ''
        for pat in [
            r'<div class="vod-img">.*?data-original="([^"]+)"',
            r'<meta[^>]+property="og:image"[^>]+content="([^"]+)"',
            r'<img[^>]+data-original="([^"]+)"[^>]*class="[^"]*content-img',
            r'<img[^>]+src="([^"]+)"[^>]*class="[^"]*content-img',
            r'<img[^>]+data-original="([^"]+)"[^>]*class="[^"]*nature',
        ]:
            m = re.search(pat, text, re.S)
            if m:
                cover = m.group(1)
                if cover and 'loading' not in cover and 'load.png' not in cover:
                    break

        play_from_list = []
        play_url_list = []
        source_blocks = re.findall(
            r'<div[^>]*class="[^"]*(?:play-list|playlist|stui-play__list)[^"]*"[^>]*>(.*?)</div>',
            text, re.S
        )
        if not source_blocks:
            source_blocks = re.findall(
                r'<ul[^>]*class="[^"]*(?:play-list|playlist)[^"]*"[^>]*>(.*?)</ul>',
                text, re.S
            )
        if source_blocks:
            for block in source_blocks:
                eps = re.findall(r'<a[^>]+href="(/vodplay/[^"]+)"[^>]*>([^<]+)</a>', block)
                if eps:
                    urls = '#'.join([f'{name.strip()}${href}' for href, name in eps])
                    play_url_list.append(urls)
                    play_from_list.append('线路' + str(len(play_from_list) + 1))

        if not play_url_list:
            play_url_list.append(f'正片$/vodplay/{vid}-1-1.html')
            play_from_list.append('caoliu28')

        vod = {
            'vod_id': vid,
            'vod_name': title,
            'vod_pic': cover,
            'vod_content': '',
            'vod_remarks': '',
            'vod_play_from': '$$$'.join(play_from_list),
            'vod_play_url': '$$$'.join(play_url_list),
        }
        return {'list': [vod]}

    def _art_detail(self, vid):
        urls_to_try = [
            f'{self.host}/artdetail/{vid}.html',
            f'{self.host}/artdetail-{vid}.html',
            f'{self.host}/art/{vid}.html',
            f'{self.host}/article/{vid}.html',
        ]
        text = ''
        for url in urls_to_try:
            text = self._fetch(url)
            if text:
                break

        if not text:
            return {'list': []}

        title = ''
        for pat in [r'<h1[^>]*>(.*?)</h1>', r'<h2[^>]*>(.*?)</h2>', r'<title>([^<]+)</title>']:
            m = re.search(pat, text, re.S)
            if m:
                title = html.unescape(re.sub(r'<[^>]+>', '', m.group(1))).strip()
                if title:
                    break
        if not title:
            title = f'文章{vid}'

        # ========== 提取内容区（caoliu28 用 class="m1938ing"） ==========
        content_html = ''
        selectors = [
            r'<div[^>]*class="m1938ing"[^>]*>(.*?)</div>',
            r'<div[^>]*class="content"[^>]*>(.*?)</div>',
            r'<div[^>]*class="[^"]*article-content[^"]*"[^>]*>(.*?)</div>',
            r'<div[^>]*class="[^"]*post-content[^"]*"[^>]*>(.*?)</div>',
            r'<div[^>]*class="[^"]*detail-content[^"]*"[^>]*>(.*?)</div>',
            r'<div[^>]*class="[^"]*text-content[^"]*"[^>]*>(.*?)</div>',
            r'<div[^>]*class="[^"]*main-content[^"]*"[^>]*>(.*?)</div>',
            r'<div[^>]*class="[^"]*entry-content[^"]*"[^>]*>(.*?)</div>',
            r'<div[^>]*class="[^"]*show-content[^"]*"[^>]*>(.*?)</div>',
            r'<div[^>]*class="[^"]*art-content[^"]*"[^>]*>(.*?)</div>',
            r'<div[^>]*id="(?:content|post_content|article_content|txt|text)"[^>]*>(.*?)</div>',
            r'<article[^>]*>(.*?)</article>',
            r'<section[^>]*class="[^"]*(?:content|detail)[^"]*"[^>]*>(.*?)</section>',
            r'<div[^>]*class="[^"]*maomi-content[^"]*"[^>]*>.*?<div[^>]*>(.*?)</div>\s*</div>',
        ]
        for selector in selectors:
            m = re.search(selector, text, re.S)
            if m:
                content_html = m.group(1)
                if len(content_html) > 50:
                    break

        if not content_html or len(content_html) < 50:
            body = re.search(r'<body[^>]*>(.*?)</body>', text, re.S)
            if body:
                content_html = body.group(1)
                content_html = re.sub(r'<(header|nav|footer|aside)[^>]*>.*?</\1>', '', content_html, flags=re.S)
                content_html = re.sub(r'<div[^>]*class="[^"]*(?:header|nav|footer|sidebar|ad|ads|links|tags|menu)[^"]*"[^>]*>.*?</div>', '', content_html, flags=re.S)

        # ========== 提取图片（caoliu28 用 <img src="...">） ==========
        imgs = re.findall(r'<img[^>]+(?:src|data-original|data-src|original)="([^"]+)"', content_html)
        big_imgs = []
        for img in imgs:
            low = img.lower()
            if any(x in low for x in ['loading', 'blank', 'logo', 'icon', 'avatar', 'smiley', 'ad.', 'gif', 'banner']):
                continue
            if img.startswith('//'):
                img = 'https:' + img
            elif img.startswith('/'):
                img = self.host + img
            if img.startswith('http') and img not in big_imgs:
                big_imgs.append(img)

        if big_imgs:
            pics = '&&'.join(big_imgs)
            play_url = f'查看$pics://{pics}'
            vod = {
                'vod_id': f'art_{vid}',
                'vod_name': title,
                'vod_pic': big_imgs[0],
                'vod_content': f'共 {len(big_imgs)} 张',
                'vod_remarks': f'{len(big_imgs)}P',
                'vod_play_from': '图片',
                'vod_play_url': play_url,
                'vod_tag': 'image',
            }
            return {'list': [vod]}

        # ========== 小说文本处理 ==========
        txt = content_html
        txt = re.sub(r'<br\s*/?>', '\n', txt)
        txt = re.sub(r'<p>', '\n', txt)
        txt = re.sub(r'</p>', '\n', txt)
        txt = re.sub(r'<li>', '\n• ', txt)
        txt = re.sub(r'</li>', '\n', txt)
        txt = re.sub(r'<div>', '\n', txt)
        txt = re.sub(r'</div>', '\n', txt)
        txt = re.sub(r'<[^>]+>', '', txt)
        txt = re.sub(r'&nbsp;', ' ', txt)
        txt = re.sub(r'&[a-zA-Z]+;', '', txt)
        txt = re.sub(r'\n+', '\n', txt).strip()
        txt = re.sub(r'var\s+\w+\s*=\s*\{.*?\};', '', txt, flags=re.S)
        txt = re.sub(r'function\s+\w+\s*\(.*?\)\s*\{.*?\}', '', txt, flags=re.S)
        txt = re.sub(r'\{[^\}]{0,30}\}', '', txt)

        if len(txt) > 12000:
            txt = txt[:12000] + '...'
        if not txt:
            txt = '暂无内容，请检查文章详情页结构或联系维护者。'

        novel_json = json.dumps({'title': title, 'content': txt}, ensure_ascii=False)
        play_url = f'阅读$novel://{novel_json}'
        vod = {
            'vod_id': f'art_{vid}',
            'vod_name': title,
            'vod_pic': '',
            'vod_content': '',
            'vod_remarks': '',
            'vod_play_from': '小说',
            'vod_play_url': play_url,
            'vod_tag': 'text',
        }
        return {'list': [vod]}

    def searchContent(self, key, quick, pg="1"):
        page = int(pg) if pg else 1
        if page == 1:
            url = f'{self.host}/vodsearch/-------------.html?wd={quote(key)}'
        else:
            url = f'{self.host}/vodsearch/{quote(key)}----------{page}---.html'
        text = self._fetch(url)
        items = self._parse_list(text, page, is_article=False).get('list', [])
        return {
            'list': items,
            'page': page,
            'pagecount': page + 1 if items else page,
            'limit': len(items),
            'total': page * len(items) + 1
        }

    def playerContent(self, flag, id, vipFlags=None):
        if id.startswith(('novel://', 'pics://')):
            return {'parse': 0, 'url': id, 'header': ''}
        if id.startswith('http'):
            return {
                'parse': 0,
                'url': id,
                'header': {'Referer': self.host + '/', 'User-Agent': self.headers['User-Agent']},
                'position': '0'
            }

        url = self.host + ('' if id.startswith('/') else '/') + id
        text = self._fetch(url)
        m3u8 = ''

        if text:
            for var_name in ['player_aaaa', 'player', 'mac_player', 'player_data', 'cms_player']:
                m = re.search(rf'var\s+{var_name}\s*=\s*(\{{.*?\}})\s*</script>', text, re.S)
                if m:
                    try:
                        player = json.loads(m.group(1))
                        raw_url = player.get('url', '')
                        if raw_url and isinstance(raw_url, str):
                            decoded = raw_url.strip()
                            if re.match(r'^[A-Za-z0-9+/=]{20,}$', decoded):
                                try:
                                    decoded = base64.b64decode(decoded).decode('utf-8')
                                except Exception:
                                    pass
                            if '%' in decoded:
                                try:
                                    decoded = unquote(decoded)
                                except Exception:
                                    pass
                            if decoded.startswith('http'):
                                m3u8 = decoded
                                break
                    except Exception:
                        continue

            if not m3u8:
                m = re.search(r'<iframe[^>]+src="([^"]+)"', text, re.S)
                if m:
                    iframe_src = m.group(1)
                    if iframe_src.startswith('http'):
                        m3u8 = iframe_src
                    else:
                        m3u8 = self.host + ('' if iframe_src.startswith('/') else '/') + iframe_src

            if not m3u8:
                m = re.search(r'["\'](https?://[^\s"<>]+?\.(?:m3u8|mp4|ts|flv))["\']', text)
                if m:
                    m3u8 = m.group(1)

            if not m3u8:
                m = re.search(r'unescape\(["\']([^"\']+)["\']\)', text)
                if m:
                    try:
                        decoded = unquote(m.group(1))
                        if decoded.startswith('http'):
                            m3u8 = decoded
                    except Exception:
                        pass

        return {
            'parse': 0,
            'url': m3u8,
            'header': {'Referer': self.host + '/', 'User-Agent': self.headers['User-Agent']},
            'position': '0'
        }


# ======================================================================
# 模块：WbSpider（由 tvtool 合并，来源：熟妇天堂）
# ======================================================================

try:
    import json
except Exception:
    json = None
try:
    from urllib.parse import quote
except Exception:
    quote = None
try:
    import re
except Exception:
    re = None
try:
    import requests
except Exception:
    requests = _REQ_SHIM
try:
    from urllib.parse import unquote
except Exception:
    unquote = None
try:
    from urllib.parse import urljoin
except Exception:
    urljoin = None
try:
    from urllib.parse import urlparse
except Exception:
    urlparse = None


class WbSpider(_BaseSpider):
    session = requests.Session()
    host = 'https://1w1b0w210r.sfttmodfavor.buzz'
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'zh-CN,zh;q=0.9',
        'Referer': 'https://1w1b0w210r.sfttmodfavor.buzz/',
    }

    def getName(self): return "shufu"
    def isVideoFormat(self, url): return bool(url and ('.m3u8' in url or '.mp4' in url or '.ts' in url))
    def manualVideoCheck(self): return False
    def destroy(self): pass
    def localProxy(self, param): return [404, 'text/plain', '']

    def init(self, extend=""):
        self.session.verify = False

    def _fetch(self, url):
        try:
            r = self.session.get(url, headers=self.headers, timeout=20, verify=False)
            r.encoding = 'utf-8'
            return r.text if r.status_code == 200 else ''
        except Exception:
            return ''

    def homeContent(self, filter):
        classes = [
            {'type_id': '49',  'type_name': '国产精品'},
            {'type_id': '50',  'type_name': '华语AV'},
            {'type_id': '51',  'type_name': '黑料吃瓜'},
            {'type_id': '52',  'type_name': '欧美风情'},
            {'type_id': '53',  'type_name': '禁书图录'},
            {'type_id': '54',  'type_name': '学子秘录'},
            {'type_id': '55',  'type_name': '伦理仙影'},
            {'type_id': '56',  'type_name': '探花秘录'},
            {'type_id': '57',  'type_name': '东瀛有印'},
            {'type_id': '58',  'type_name': '东瀛无印'},
            {'type_id': '59',  'type_name': '仙子直播'},
            {'type_id': '60',  'type_name': '东瀛素人'},
            {'type_id': '387', 'type_name': '网红主播'},
            {'type_id': '388', 'type_name': '国产传媒'},
            {'type_id': '389', 'type_name': '探花系列'},
            {'type_id': '390', 'type_name': '人妻仙侣'},
            {'type_id': '391', 'type_name': '东瀛无印'},
            {'type_id': '392', 'type_name': '美乳巨乳'},
            {'type_id': '393', 'type_name': '强制仙缘'},
            {'type_id': '394', 'type_name': '制服诱惑'},
            {'type_id': '395', 'type_name': '绝色佳人'},
            {'type_id': '396', 'type_name': '风俗泡泡浴'},
            {'type_id': '397', 'type_name': '家庭伦理'},
            {'type_id': '398', 'type_name': 'AV解说'},
            {'type_id': '399', 'type_name': '三级电影'},
            {'type_id': '400', 'type_name': '少女萝莉'},
            {'type_id': '401', 'type_name': 'SM调教'},
            {'type_id': '402', 'type_name': '绝顶潮吹'},
        ]
        return {'class': classes, 'filters': {}}

    def homeVideoContent(self):
        text = self._fetch(self.host + '/vod/')
        items = self._parse_list(text).get('list', [])
        return {
            'list': items[:30],
            'page': 1,
            'pagecount': 2 if items else 1,
            'limit': len(items),
            'total': len(items)
        }

    def categoryContent(self, tid, pg, filter, extend):
        page = int(pg) if pg else 1
        url = f'{self.host}/vodtype/{tid}-{page}.html' if page > 1 else f'{self.host}/vodtype/{tid}.html'
        text = self._fetch(url)
        return self._parse_list(text, page)

    def _parse_list(self, text, page=1):
        items = []
        if not text:
            return self._empty_list(page)

        pattern = re.compile(
            r'<article class="excerpt excerpt-c5">.*?'
            r'<a class="thumbnail" href="/voddetail/(\d+)/".*?'
            r'<img[^>]+(?:src|data-src)="([^"]+)"[^>]*>.*?'
            r'<h2><a[^>]*>([^<]+)</a></h2>.*?(?:<footer><time>([^<]*)</time></footer>)?.*?</article>',
            re.S
        )
        for m in pattern.finditer(text):
            vid, pic, title, note = m.groups()
            if pic and any(x in pic for x in ['loading', 'blank', 'logo', 'icon', 'favicon']):
                pic = ''
            remark = note.strip() if note else ''
            items.append({
                'vod_id': vid,
                'vod_name': title.strip(),
                'vod_pic': pic,
                'vod_remarks': remark,
            })

        if not items:
            pattern2 = re.compile(
                r'<div class="vod">.*?<a[^>]+href="/voddetail/(\d+)/?".*?'
                r'<img[^>]+(?:data-original|src|data-src)="([^"]+)"[^>]*>.*?</div>.*?'
                r'<div class="vod-txt">.*?<a[^>]*>([^<]+)</a>',
                re.S
            )
            for m in pattern2.finditer(text):
                vid, pic, title = m.groups()
                if pic and any(x in pic for x in ['loading', 'blank', 'logo', 'icon', 'favicon']):
                    pic = ''
                items.append({
                    'vod_id': vid,
                    'vod_name': title.strip(),
                    'vod_pic': pic,
                    'vod_remarks': '',
                })

        if not items:
            pattern3 = re.compile(
                r'<a[^>]+href="/voddetail/(\d+)/?"[^>]*(?:title="([^"]*)")?[^>]*>.*?'
                r'<img[^>]+(?:src|data-src|data-original)="([^"]+)"[^>]*>.*?</a>',
                re.S
            )
            seen = set()
            for m in pattern3.finditer(text):
                vid, title, pic = m.groups()
                if vid in seen:
                    continue
                seen.add(vid)
                if not title:
                    t = re.search(r'<h[1-6][^>]*>.*?<a[^>]+href="/voddetail/' + vid + r'/?"[^>]*>([^<]+)</a>', text, re.S)
                    title = t.group(1).strip() if t else f'未知道号{vid}'
                if pic and any(x in pic for x in ['loading', 'blank', 'logo', 'icon', 'favicon']):
                    pic = ''
                items.append({
                    'vod_id': vid,
                    'vod_name': title.strip(),
                    'vod_pic': pic,
                    'vod_remarks': '',
                })

        return {
            'list': items,
            'page': page,
            'pagecount': page + 1 if items else page,
            'limit': len(items),
            'total': page * len(items) + 1
        }

    def _empty_list(self, page):
        return {'list': [], 'page': page, 'pagecount': page, 'limit': 0, 'total': 0}

    def detailContent(self, ids):
        vid = str(ids[0] if isinstance(ids, list) else ids)
        return self._vod_detail(vid)

    def _vod_detail(self, vid):
        url = f'{self.host}/voddetail/{vid}/'
        text = self._fetch(url)
        if not text:
            return {'list': []}

        title = ''
        all_h1 = re.findall(r'<h1[^>]*>(.*?)</h1>', text, re.S)
        skip_words = ['站长推荐', '友情连接', '友情', '热门APP', 'APP推荐']
        for h in all_h1:
            t = re.sub(r'<[^>]+>', '', h).strip()
            if t and t not in skip_words and len(t) > 3:
                title = t
                break
        if not title:
            m = re.search(r'<title>([^<]+)</title>', text)
            if m:
                title = m.group(1).split('详情介绍')[0].strip()
        if not title:
            title = f'仙缘录影{vid}'

        cover = ''
        for pat in [
            r'<div class="img-wrap".*?<img src="([^"]+)"',
            r'<meta[^>]+property="og:image"[^>]+content="([^"]+)"',
            r'<img[^>]+data-original="([^"]+)"[^>]*class="[^"]*thumb',
            r'<img[^>]+src="([^"]+)"[^>]*class="[^"]*thumb',
        ]:
            m = re.search(pat, text, re.S)
            if m:
                cover = m.group(1)
                if cover and 'loading' not in cover and 'favicon' not in cover:
                    break

        play_from_list = []
        play_url_list = []
        eps = re.findall(r'<a[^>]+href="(/vodplay/[^"]+)"[^>]*>([^<]+)</a>', text)
        if eps:
            urls = '#'.join([f'{name.strip() or "正片"}${href}' for href, name in eps])
            play_url_list.append(urls)
            play_from_list.append('主线路')
        else:
            play_url_list.append(f'正片$/vodplay/{vid}-1-1/')
            play_from_list.append('熟妇天堂')

        content = '此乃仙缘录影，采天地之灵气，集红尘之百态，供道友观摩修行。'
        if '黑料' in title or '吃瓜' in title:
            content = '红尘风波起，俗世秘闻录。道友可观此卷，以明心见性。'
        elif '探花' in title:
            content = '探花郎行走江湖，采撷百花之精华，留此影像以飨同道。'
        elif '传媒' in title or '制片' in title or '影业' in title:
            content = '传媒宗门倾力打造，仙法录制，画质通灵，乃上乘之作。'
        elif '人妻' in title or '熟女' in title:
            content = '人妻仙侣，风韵天成。此卷记录仙门道侣日常双修之景。'
        elif '学生' in title or '校园' in title:
            content = '学子秘录，青春年华。记录仙门弟子课余修行之趣事。'
        elif '主播' in title or '网红' in title:
            content = '网红仙子直播录影，展示仙法才艺，供道友鉴赏。'
        elif 'SM' in title or '调教' in title:
            content = 'SM仙法秘录，展示特殊双修法门，道友需谨慎观摩。'
        elif '欧美' in title:
            content = '西域风情录，展示异域仙子的修行风采，别开洞天。'
        elif '日本' in title or '东瀛' in title:
            content = '东瀛仙录，记录岛国仙子的修行秘法，别具一格。'
        elif '动漫' in title or '卡通' in title:
            content = '幻境动漫，以仙法绘制，展现二次元修行世界。'
        elif '三级' in title or '伦理' in title:
            content = '伦理仙影，探讨仙门中人伦天道，引人深思。'

        vod = {
            'vod_id': vid,
            'vod_name': title,
            'vod_pic': cover,
            'vod_content': content,
            'vod_remarks': '',
            'vod_play_from': '$$$'.join(play_from_list),
            'vod_play_url': '$$$'.join(play_url_list),
        }
        return {'list': [vod]}

    def searchContent(self, key, quick, pg="1"):
        page = int(pg) if pg else 1
        if page == 1:
            url = f'{self.host}/vodsearch/-------------.html?wd={quote(key)}'
        else:
            url = f'{self.host}/vodsearch/{quote(key)}----------{page}---.html'
        text = self._fetch(url)
        items = self._parse_list(text, page=page).get('list', [])
        return {
            'list': items,
            'page': page,
            'pagecount': page + 1 if items else page,
            'limit': len(items),
            'total': page * len(items) + 1
        }

    # ========== 播放解析（含m3u8广告清洗代理） ==========
    def playerContent(self, flag, id, vipFlags=None):
        if id.startswith('http'):
            return {
                'parse': 0,
                'url': id,
                'header': {'Referer': self.host + '/', 'User-Agent': self.headers['User-Agent']},
                'position': '0'
            }

        url = self.host + ('' if id.startswith('/') else '/') + id
        text = self._fetch(url)
        m3u8 = ''

        if text:
            m = re.search(r'var\s+player_data\s*=\s*(\{.*?\})\s*</script>', text, re.S)
            if m:
                try:
                    player = json.loads(m.group(1))
                    raw_url = player.get('url', '')
                    if raw_url and isinstance(raw_url, str) and raw_url.startswith('http'):
                        m3u8 = raw_url
                except Exception:
                    pass

            if not m3u8:
                for var_name in ['player_aaaa', 'player', 'mac_player', 'cms_player']:
                    m = re.search(rf'var\s+{var_name}\s*=\s*(\{{.*?\}})\s*</script>', text, re.S)
                    if m:
                        try:
                            player = json.loads(m.group(1))
                            raw_url = player.get('url', '')
                            if raw_url and isinstance(raw_url, str):
                                decoded = raw_url.strip()
                                if re.match(r'^[A-Za-z0-9+/=]{20,}$', decoded):
                                    try:
                                        import base64
                                        decoded = base64.b64decode(decoded).decode('utf-8')
                                    except Exception:
                                        pass
                                if '%' in decoded:
                                    try:
                                        decoded = unquote(decoded)
                                    except Exception:
                                        pass
                                if decoded.startswith('http'):
                                    m3u8 = decoded
                                    break
                        except Exception:
                            continue

            if not m3u8:
                m = re.search(r'var\s+now\s*=\s*["\']([^"\']+)["\']', text)
                if m:
                    decoded = m.group(1)
                    if '%' in decoded:
                        try:
                            decoded = unquote(decoded)
                        except Exception:
                            pass
                    if decoded.startswith('http'):
                        m3u8 = decoded

            if not m3u8:
                m = re.search(r'<iframe[^>]+src="([^"]+)"', text, re.S)
                if m:
                    iframe_src = m.group(1)
                    if iframe_src.startswith('http'):
                        m3u8 = iframe_src
                    else:
                        m3u8 = self.host + ('' if iframe_src.startswith('/') else '/') + iframe_src

            if not m3u8:
                m = re.search(r'["\'](https?://[^"\s<>]+?\.(?:m3u8|mp4|ts|flv))["\']', text)
                if m:
                    m3u8 = m.group(1)

        m3u8 = self._sanitize_m3u8_url(m3u8)
        if not m3u8:
            return {
                'parse': 1,
                'url': url,
                'header': {'Referer': self.host + '/', 'User-Agent': self.headers['User-Agent']},
            }

        if m3u8.startswith('//'):
            m3u8 = 'https:' + m3u8
        elif not m3u8.startswith('http'):
            m3u8 = urljoin(self.host, m3u8)

        proxy_url = self._proxy_m3u8_url(m3u8, url)
        media_header = {
            'User-Agent': self.headers['User-Agent'],
            'Referer': url,
            'Origin': self.host
        }
        return {
            'parse': 0,
            'playUrl': '',
            'url': proxy_url,
            'header': media_header,
            'position': '0'
        }

    # ========== m3u8 广告清洗代理工具方法（来自千媚宫） ==========
    def _sanitize_m3u8_url(self, url):
        if not url:
            return url
        url = unquote(url)
        url = re.sub(r'&[Cc]over=.*', '', url)
        url = re.sub(r'&[Pp]oster=.*', '', url)
        url = re.sub(r'&[Tt]humb=.*', '', url)
        url = re.sub(r'&[Pp]ic=.*', '', url)
        url = url.rstrip('&?')
        return url

    def _proxy_m3u8_url(self, url, referer=''):
        try:
            if hasattr(self, 'getProxyUrl'):
                return self.getProxyUrl() + '&type=m3u8&url=' + quote(url, safe='') + '&referer=' + quote(referer or self.host, safe='')
        except Exception:
            pass
        return url

    def _get_m3u8_content(self, url, referer):
        try:
            req_headers = {
                'User-Agent': self.headers['User-Agent'],
                'Accept': '*/*',
                'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
                'Referer': referer,
                'Origin': self.host,
                'Connection': 'keep-alive',
                'sec-fetch-dest': 'empty',
                'sec-fetch-mode': 'cors',
                'sec-fetch-site': 'cross-site',
            }
            resp = requests.get(url, headers=req_headers, timeout=10, allow_redirects=True, verify=False)
            if resp.status_code == 200:
                return resp.text
        except Exception:
            pass
        return None

    def _is_ad_segment(self, uri, dur=0, prev_tags=None):
        u = (uri or '').strip().lower()
        if not u:
            return False
        ad_words = [
            'ad', 'ads', 'advert', 'advertise', 'advertisement', 'sponsor',
            'pre', 'preroll', '片头', '广告', '/gg/', '_gg', 'gg_', '/adv/',
            '/ad/', '/ads/', 'banner', 'promo', 'commercial'
        ]
        if any(w in u for w in ad_words):
            return True
        try:
            if 0 < float(dur) <= 1.2:
                return True
        except:
            pass
        return False

    def _parse_m3u8_segments(self, text):
        lines = [x.strip() for x in (text or '').replace('\r', '').split('\n') if x.strip()]
        header, segments, tail = [], [], []
        pending_tags = []
        media_sequence = 0
        target_duration = 0
        started = False
        i = 0
        while i < len(lines):
            line = lines[i]
            if line.startswith('#EXT-X-MEDIA-SEQUENCE'):
                try:
                    media_sequence = int(line.split(':', 1)[1])
                except:
                    pass
                if not started:
                    header.append(line)
                else:
                    pending_tags.append(line)
            elif line.startswith('#EXT-X-TARGETDURATION'):
                try:
                    target_duration = float(line.split(':', 1)[1])
                except:
                    pass
                if not started:
                    header.append(line)
                else:
                    pending_tags.append(line)
            elif line.startswith('#EXTINF'):
                started = True
                dur = target_duration or 3.0
                m = re.search(r'#EXTINF:\s*([\d.]+)', line)
                if m:
                    try:
                        dur = float(m.group(1))
                    except:
                        pass
                tags = pending_tags + [line]
                pending_tags = []
                uri = ''
                j = i + 1
                while j < len(lines):
                    if lines[j].startswith('#'):
                        tags.append(lines[j])
                        j += 1
                        continue
                    uri = lines[j]
                    break
                if uri:
                    segments.append({'tags': tags, 'uri': uri, 'dur': dur})
                    i = j
                else:
                    tail.extend(tags)
            elif line.startswith('#EXT-X-ENDLIST'):
                tail.append(line)
            elif line.startswith('#'):
                if started:
                    pending_tags.append(line)
                else:
                    header.append(line)
            else:
                started = True
                dur = target_duration or 3.0
                segments.append({'tags': pending_tags, 'uri': line, 'dur': dur})
                pending_tags = []
            i += 1
        return header, segments, tail, media_sequence, target_duration

    def _segment_host_key(self, uri, base_url):
        try:
            full = urljoin(base_url, uri)
            p = urlparse(full)
            path = re.sub(r'/[^/]*$', '/', p.path or '/')
            return (p.netloc.lower(), path.lower())
        except:
            return ('', '')

    def _main_path_marker(self, m3u8_url):
        try:
            p = urlparse(m3u8_url).path
            m = re.search(r'(\/\d{8}\/[^/]+\/\d+kb\/hls\/)', p)
            if m:
                return m.group(1).lower()
            m = re.search(r'(\/\d{8}\/[^/]+\/)', p)
            if m:
                return m.group(1).lower()
        except:
            pass
        return ''

    def _clean_m3u8(self, m3u8_text, m3u8_url='', referer='', skip_seconds=25):
        text = (m3u8_text or '').replace('\r', '')
        if '#EXT-X-STREAM-INF' in text:
            out = []
            last_stream = False
            for raw in text.splitlines():
                line = raw.strip()
                if not line:
                    continue
                if line.startswith('#'):
                    out.append(line)
                    last_stream = line.startswith('#EXT-X-STREAM-INF')
                else:
                    abs_url = urljoin(m3u8_url, line)
                    if last_stream or '.m3u8' in line.lower():
                        out.append(self._proxy_m3u8_url(abs_url, referer or self.host))
                    else:
                        out.append(abs_url)
                    last_stream = False
            return '\n'.join(out) + '\n'

        header, segments, tail, media_sequence, target_duration = self._parse_m3u8_segments(text)
        if not segments:
            return text

        marker = self._main_path_marker(m3u8_url)

        stat = {}
        for seg in segments:
            key = self._segment_host_key(seg['uri'], m3u8_url)
            stat[key] = stat.get(key, 0.0) + float(seg.get('dur') or 0)
        main_key = max(stat.items(), key=lambda x: x[1])[0] if stat else ('', '')
        total_dur = sum(stat.values()) or 0
        main_dur = stat.get(main_key, 0)

        cleaned = []
        removed = 0
        for idx, seg in enumerate(segments):
            key = self._segment_host_key(seg['uri'], m3u8_url)
            is_front = idx < 12
            abs_uri = urljoin(m3u8_url, seg.get('uri', ''))
            is_ad = self._is_ad_segment(seg['uri'], seg.get('dur'), seg.get('tags'))
            if marker and marker not in urlparse(abs_uri).path.lower():
                is_ad = True
            tags_text = '\n'.join(seg.get('tags') or []).upper()
            if is_front and 'METHOD=NONE' in tags_text and marker and marker not in urlparse(abs_uri).path.lower():
                is_ad = True
            if (not is_ad) and is_front and total_dur > 0 and main_dur >= total_dur * 0.6:
                if key != main_key and stat.get(key, 0) <= 90:
                    is_ad = True
            if is_ad:
                removed += 1
                continue
            seg['_idx'] = idx
            cleaned.append(seg)

        if removed == 0 and len(segments) > 4:
            acc = 0.0
            cut = 0
            for idx, seg in enumerate(segments[:12]):
                key = self._segment_host_key(seg['uri'], m3u8_url)
                if key == main_key and acc >= 3:
                    break
                acc += float(seg.get('dur') or target_duration or 3)
                cut = idx + 1
                if acc >= skip_seconds:
                    break
            if cut > 0 and cut < len(segments):
                first_key = self._segment_host_key(segments[0]['uri'], m3u8_url)
                if first_key != main_key:
                    cleaned = segments[cut:]
                    removed = cut

        if not cleaned:
            cleaned = segments
            removed = 0

        new_lines = []
        has_m3u = False
        for line in header:
            if line.startswith('#EXTM3U'):
                has_m3u = True
            if line.startswith('#EXT-X-MEDIA-SEQUENCE') or line.startswith('#EXT-X-START'):
                continue
            if line.startswith('#EXT-X-KEY') and 'METHOD=NONE' in line.upper() and removed > 0:
                continue
            new_lines.append(line)
        if not has_m3u:
            new_lines.insert(0, '#EXTM3U')
        first_idx = cleaned[0].get('_idx', removed) if cleaned else removed
        new_lines.append(f'#EXT-X-MEDIA-SEQUENCE:{media_sequence + first_idx}')

        for seg in cleaned:
            for tag in seg.get('tags') or []:
                if tag.startswith('#EXT-X-KEY') or tag.startswith('#EXT-X-MAP'):
                    def _fix_uri(m):
                        return 'URI="' + urljoin(m3u8_url, m.group(1)) + '"'
                    tag = re.sub(r'URI="([^"]+)"', _fix_uri, tag)
                new_lines.append(tag)
            new_lines.append(urljoin(m3u8_url, seg.get('uri', '')))
        if tail:
            for line in tail:
                if line.startswith('#EXT-X-ENDLIST'):
                    new_lines.append(line)
        elif '#EXT-X-ENDLIST' in text:
            new_lines.append('#EXT-X-ENDLIST')
        return '\n'.join(new_lines) + '\n'

    # ========== TVBox 本地代理入口 ==========
    def localProxy(self, params):
        try:
            if not isinstance(params, dict):
                params = {}
            do = params.get('type') or params.get('action') or params.get('do')
            url = params.get('url', '')
            if do not in ['m3u8', 'py'] and not url:
                return [404, "text/plain", "not found"]
            referer = params.get('referer', '') or self.host
            if isinstance(url, list):
                url = url[0]
            if isinstance(referer, list):
                referer = referer[0]
            url = unquote(url)
            referer = unquote(referer)
            text = self._get_m3u8_content(url, referer)
            if not text:
                return [502, "text/plain", f"m3u8 download failed\nurl: {url}\nreferer: {referer}"]
            cleaned = self._clean_m3u8(text, url, referer)
            return [200, "application/vnd.apple.mpegurl", cleaned]
        except Exception as e:
            return [500, "text/plain", f"proxy error: {e}"]


# ======================================================================
# 模块：EeSpider（由 tvtool 合并，来源：熊猫视频）
# ======================================================================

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


ee_headerx = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 6.1; WOW64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/50.0.2661.87 Safari/537.36'
}


class EeSpider(_BaseSpider):
    global xurl
    global ee_headerx

    def getName(self):
        return "首页"

    def init(self, extend):
        pass

    def isVideoFormat(self, url):
        pass

    def manualVideoCheck(self):
        pass

    def homeContent(self, filter):
        # https://yaselulu.autos/?page_id=9

        data = {"name": "John", "age": 31, "city": "New York"}
        res = requests.post('https://spiderscloudcn2.51111666.com/getDataInit', headers=ee_headerx, json=data)
        res.encoding = "utf-8"
        json_dict = json.loads(res.text)
        menu0ListMap = json_dict["data"]["menu0ListMap"]
        result = {}
        result['class'] = []
        for item in menu0ListMap:
            if item['typeName'] == "传媒" or item['typeName'] == "视频" or item['typeName'] == "电影":
                for item1 in item['menu2List']:
                    result['class'].append({'type_id': item1['typeId2'], 'type_name': item1['typeName2']})

        return result

    def homeVideoContent(self):
        videos = []
        try:
            data = {
                "command": "WEB_GET_INFO",
                "pageNumber": 1,
                "RecordsPage": 20,
                "typeId": "24",
                "typeMid": "1",
                "languageType": "CN",
                "content": ""
            }
            res = requests.post('https://spiderscloudcn2.51111666.com/forward', headers=ee_headerx, json=data)
            res.encoding = "utf-8"
            json_dict = json.loads(res.text)
            menu0ListMap = json_dict["data"]["resultList"]
            for item in menu0ListMap:
                name1 = item['vod_name'].replace("yy8ycom", "")
                pattern = r'(.*?)-(.*?)-\d+\s+'
                name = re.sub(pattern, '', name1)
                id = item['id']
                pic = item['vod_pic']
                id2 = item['vod_server_id']

                video = {
                    "vod_id": str(id) + '#' + str(id2),
                    "vod_name": name,
                    "vod_pic": pic,
                    "vod_remarks": ''
                }
                videos.append(video)
            result = {'list': videos}
            return result
        except:
            pass

    def categoryContent(self, cid, pg, filter, ext):
        result = {}
        videos = []
        if not pg:
            pg = 1

        # https://yaselulu.autos/?cat=3754&paged=1

        videos = []
        try:
            data = {
                "command": "WEB_GET_INFO",
                "pageNumber": pg,
                "RecordsPage": 20,
                "typeId": cid,
                "typeMid": "1",
                "languageType": "CN",
                "content": ""
            }
            res = requests.post('https://spiderscloudcn2.51111666.com/forward', headers=ee_headerx, json=data)
            res.encoding = "utf-8"
            json_dict = json.loads(res.text)
            menu0ListMap = json_dict["data"]["resultList"]
            for item in menu0ListMap:
                name1 = item['vod_name'].replace("yy8ycom", "")
                pattern = r'(.*?)-(.*?)-\d+\s+'
                name = re.sub(pattern, '', name1)
                id = item['id']
                pic = item['vod_pic']
                id2 = item['vod_server_id']

                video = {
                    "vod_id": str(id) + '#' + str(id2),
                    "vod_name": name,
                    "vod_pic": pic,
                    "vod_remarks": ''
                }
                videos.append(video)
        except:
            pass

        result['list'] = videos
        result['page'] = pg
        result['pagecount'] = 9999
        result['limit'] = 90
        result['total'] = 999999
        return result

    def detailContent(self, ids):
        data2 = {"name": "John", "age": 31, "city": "New York"}
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 6.1; WOW64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/50.0.2661.87 Safari/537.36',
            'Content-Type': 'application/json'
        }
        res1 = requests.post('https://spiderscloudcn2.51111666.com/getDataInit', headers=headers, json=data2)

        js1 = json.loads(res1.text)

        did = ids[0]
        cid, svid = did.split("#")
        videos = []
        result = {}
        data = {
            "command": "WEB_GET_INFO_DETAIL",
            "type_Mid": "1",
            "id": cid,
            "languageType": "CN"
        }
        res = requests.post('https://spiderscloudcn2.51111666.com/forward', headers=ee_headerx, json=data)
        res.encoding = "utf-8"

        json_dict = json.loads(res.text)
        if svid:
            purl = js1['data']['macVodLinkMap'][svid]['LINK_2'] + json_dict['data']["result"]["vod_url"]
        else:
            purl = json_dict['data']["result"]["vod_url"]

        videos.append({
            "vod_id": '',
            "vod_name": '',
            "vod_pic": "",
            "type_name": "ぃぅおか🍬 คิดถึง",
            "vod_year": "",
            "vod_area": "",
            "vod_remarks": "",
            "vod_actor": "",
            "vod_director": "",
            "vod_content": "",
            "vod_play_from": "直链播放",
            "vod_play_url": purl
        })

        result['list'] = videos
        return result

    def playerContent(self, flag, id, vipFlags):
        result = {}
        result["parse"] = 0
        result["playUrl"] = ''
        result["url"] = id
        result["header"] = ee_headerx
        return result

    def searchContentPage(self, key, quick, page):
        # https://yaselulu.autos/?s=%E6%88%91%E7%9A%84&paged=2

        result = {}
        videos = []
        if not page:
            page = 1

        data = {
            "command": "WEB_GET_INFO",
            "pageNumber": page,
            "RecordsPage": 20,
            "typeId": "0",
            "typeMid": "1",
            "languageType": "CN",
            "content": key,
            "type": "1"
        }
        res = requests.post('https://spiderscloudcn2.51111666.com/forward', headers=ee_headerx, json=data)
        res.encoding = "utf-8"
        json_dict = json.loads(res.text)
        menu0ListMap = json_dict["data"]["resultList"]
        for item in menu0ListMap:
            name = item['vod_name'].replace("yy8ycom", "")
            id = item['id']
            pic = item['vod_pic']
            id2 = item['vod_server_id']

            video = {
                "vod_id": str(id) + '#' + str(id2),
                "vod_name": name,
                "vod_pic": pic,
                "vod_remarks": ''
            }
            videos.append(video)

        result['list'] = videos
        result['page'] = page
        result['pagecount'] = 9999
        result['limit'] = 90
        result['total'] = 999999
        return result
    def searchContent(self, key, quick):
        return self.searchContentPage(key, quick, '1')



    def localProxy(self, params):
        if params['type'] == "m3u8":
            return self.proxyM3u8(params)
        elif params['type'] == "media":
            return self.proxyMedia(params)
        elif params['type'] == "ts":
            return self.proxyTs(params)
        return None


# ======================================================================
# 模块：EkSpider（由 tvtool 合并，来源：激速阁）
# ======================================================================

try:
    import gzip
except Exception:
    gzip = None
try:
    import json
except Exception:
    json = None
try:
    import re
except Exception:
    re = None
try:
    import urllib.error
except Exception:
    urllib = None


ek_JUVENILE_KEYWORDS = ['萝莉', '幼女', '童', '未成年', 'teen', 'loli', 'schoolgirl', '孩童', '稚子', '玉蕊', '豆蔻', '小学生', '初中生', '幼女']


def ek_is_juvenile(text):
    """检查文本是否包含未成年相关关键词，包含则跳过"""
    if not text:
        return False
    text_lower = text.lower()
    return any(kw.lower() in text_lower for kw in ek_JUVENILE_KEYWORDS)


class EkSpider(_BaseSpider):
    # 站点配置
    baseUrl = "https://eky.jsg4.work"
    siteName = "激速阁"
    
    # 分类硬编码（铁律：禁止兜底，必须与网站实际分类一致）
    # 16个平级分类，id 21-36
    CATEGORIES = [
        {"type_id": "21", "type_name": "女神学生"},
        {"type_id": "22", "type_name": "美女直播"},
        {"type_id": "23", "type_name": "人妻系列"},
        {"type_id": "24", "type_name": "强奸乱伦"},
        {"type_id": "25", "type_name": "自拍偷拍"},
        {"type_id": "26", "type_name": "制服诱惑"},
        {"type_id": "27", "type_name": "巨乳系列"},
        {"type_id": "28", "type_name": "自慰系列"},
        {"type_id": "29", "type_name": "国产视频"},
        {"type_id": "30", "type_name": "无码视频"},
        {"type_id": "31", "type_name": "有码视频"},
        {"type_id": "32", "type_name": "中文字幕"},
        {"type_id": "33", "type_name": "日韩精品"},
        {"type_id": "34", "type_name": "欧美精品"},
        {"type_id": "35", "type_name": "动漫精品"},
        {"type_id": "36", "type_name": "三级伦理"},
    ]
    
    # Safari iOS UA（CF穿透）
    UA_IOS = "Mozilla/5.0 (iPhone; CPU iPhone OS 17_2 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Mobile/15E148 Safari/604.1"
    
    def __init__(self):
        super().__init__()
        self.extend = {}
    
    def init(self, extend=""):
        if isinstance(extend, dict):
            self.extend = extend
        elif isinstance(extend, str) and extend.strip():
            try:
                self.extend = json.loads(extend)
            except Exception:
                self.extend = {}
        else:
            self.extend = {}
    
    def getDependence(self):
        return ""
    
    def destroy(self):
        pass
    
    # ==================== HTTP请求（标准库urllib + Safari iOS UA） ====================
    def _fetch(self, url, timeout=20):
        """发送HTTP请求，自动处理gzip，Safari iOS指纹突破CF"""
        headers = {
            "User-Agent": self.UA_IOS,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "zh-CN,zh;q=0.9",
            "Accept-Encoding": "gzip, deflate",
            "Connection": "keep-alive",
            "Referer": self.baseUrl + "/",
        }
        req = urllib.request.Request(url, headers=headers)
        try:
            resp = urllib.request.urlopen(req, timeout=timeout)
            content = resp.read()
            # 处理gzip
            if resp.headers.get("Content-Encoding") == "gzip":
                try:
                    content = gzip.decompress(content)
                except Exception:
                    pass
            return content.decode("utf-8", errors="replace")
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return ""
            try:
                content = e.read()
                if e.headers.get("Content-Encoding") == "gzip":
                    content = gzip.decompress(content)
                return content.decode("utf-8", errors="replace")
            except Exception:
                return ""
        except Exception:
            return ""
    
    # ==================== 解析工具 ====================
    def _strip_tags(self, html):
        """去除HTML标签"""
        if not html:
            return ""
        return re.sub(r"<[^>]+>", "", html).strip()
    
    def _parse_list(self, html):
        """解析视频列表（blog-item结构）"""
        videos = []
        # 匹配blog-item块
        items = re.findall(r'<div class="blog-item">(.*?)</div>\s*</div>', html, re.S)
        for item in items:
            try:
                # 详情页链接
                link_match = re.search(r'<a[^>]+href="([^"]+)"', item)
                if not link_match:
                    continue
                href = link_match.group(1)
                # 提取vod_id（如 /1147866.html -> 1147866）
                vid_match = re.search(r'/(\d+)\.html', href)
                if not vid_match:
                    continue
                vod_id = vid_match.group(1)
                
                # 标题
                title_match = re.search(r'class="post-title[^"]*"[^>]*>(.*?)</', item, re.S)
                vod_name = self._strip_tags(title_match.group(1)) if title_match else ""
                
                # 未成年过滤（铁律13）
                if ek_is_juvenile(vod_name):
                    continue
                
                # 封面
                img_match = re.search(r'<img[^>]+src="([^"]+)"', item)
                vod_pic = img_match.group(1) if img_match else ""
                
                # 备注/年份（从meta中提取）
                meta_match = re.findall(r'class="fa fa-(?:eye|comments|calendar)[^"]*"[^>]*>[^<]*</i>\s*([^<]+)', item)
                vod_remarks = ""
                if meta_match:
                    vod_remarks = meta_match[0].strip()
                
                videos.append({
                    "vod_id": vod_id,
                    "vod_name": vod_name,
                    "vod_pic": vod_pic,
                    "vod_remarks": vod_remarks,
                })
            except Exception:
                continue
        return videos
    
    def _parse_total(self, html):
        """从分页信息中提取总页数/总数"""
        # 尝试匹配分页链接中的最大页码
        pages = re.findall(r'/vodtype/\d+-(\d+)\.html', html)
        if pages:
            max_page = max(int(p) for p in pages)
            return max_page * 90, max_page  # 每页90个
        return 0, 1
    
    # ==================== 1. homeContent ====================
    def homeContent(self, filter=False):
        classes = []
        filters = {}
        
        for cat in self.CATEGORIES:
            classes.append({
                "type_id": cat["type_id"],
                "type_name": cat["type_name"],
            })
            # 每个分类的筛选项（空dict，铁律要求filters为dict）
            filters[cat["type_id"]] = {}
        
        result = {
            "class": classes,
            "filters": filters,
        }
        return result
    
    # ==================== 2. categoryContent ====================
    def categoryContent(self, tid, pg, filter=False, extend=None):
        pg = int(pg) if pg else 1
        url = f"{self.baseUrl}/vodtype/{tid}-{pg}.html"
        html = self._fetch(url)
        
        videos = self._parse_list(html)
        total, pagecount = self._parse_total(html)
        if pagecount < pg:
            pagecount = pg
        
        result = {
            "page": pg,
            "pagecount": pagecount,
            "limit": 90,
            "total": total,
            "list": videos,
        }
        return result
    
    # ==================== 3. detailContent ====================
    def detailContent(self, ids):
        if isinstance(ids, str):
            ids = [ids]
        if not isinstance(ids, (list, tuple)):
            ids = [str(ids)]
        
        list_data = []
        for vod_id in ids:
            try:
                vod_id = str(vod_id).strip()
                url = f"{self.baseUrl}/{vod_id}.html"
                html = self._fetch(url)
                if not html or len(html) < 2000:
                    continue
                
                # 标题
                title_match = re.search(r'<title>(.*?)</title>', html, re.S)
                vod_name = self._strip_tags(title_match.group(1)) if title_match else ""
                # 清理标题：去掉"正在播放:"前缀和"-分类名"后缀
                vod_name = re.sub(r'^正在播放[:：]\s*', '', vod_name)
                vod_name = re.sub(r'[-_–—]\s*(?:激速阁|女神学生|美女直播|人妻系列|强奸乱伦|自拍偷拍|制服诱惑|巨乳系列|自慰系列|国产视频|无码视频|有码视频|中文字幕|日韩精品|欧美精品|动漫精品|三级伦理).*$', '', vod_name).strip()
                
                # 未成年过滤（铁律13）
                if ek_is_juvenile(vod_name):
                    continue
                
                # 封面（优先从详情页的大图提取）
                vod_pic = ""
                pic_match = re.search(r'<meta[^>]+property="og:image"[^>]+content="([^"]+)"', html)
                if pic_match:
                    vod_pic = pic_match.group(1)
                if not vod_pic:
                    all_imgs = re.findall(r'<img[^>]+src="(https?://[^"]+\.(?:jpg|jpeg|png|webp))"', html)
                    if all_imgs:
                        vod_pic = all_imgs[0]
                
                # 播放地址（详情页硬编码rawUrl）
                play_urls = []
                raw_urls = re.findall(r"rawUrl\s*=\s*['\"]([^'\"]+)['\"]", html)
                for i, m3u8_url in enumerate(raw_urls):
                    # 未成年过滤（检查URL中是否有未成年关键词）
                    if ek_is_juvenile(m3u8_url):
                        continue
                    play_urls.append(f"第{i+1}集${m3u8_url}")
                
                if not play_urls:
                    # 备用：直接找m3u8地址
                    m3u8_matches = re.findall(r'https?://[^\s"\']+\.m3u8[^\s"\']*', html)
                    for i, m3u8_url in enumerate(m3u8_matches):
                        if ek_is_juvenile(m3u8_url):
                            continue
                        play_urls.append(f"第{i+1}集${m3u8_url}")
                
                if not play_urls:
                    continue
                
                # 播放线路（单线路）
                vod_play_from = "激速阁"
                vod_play_url = "#".join(play_urls)
                
                # 详情描述
                content_match = re.search(r'class="(?:vod_content|detail-content|desc)[^"]*"[^>]*>(.*?)</', html, re.S)
                vod_content = self._strip_tags(content_match.group(1)) if content_match else ""
                
                # 年份/地区
                year_match = re.search(r'(\d{4})', vod_name)
                vod_year = year_match.group(1) if year_match else ""
                
                detail = {
                    "vod_id": vod_id,
                    "vod_name": vod_name,
                    "vod_pic": vod_pic,
                    "vod_remarks": "激速阁",
                    "vod_actor": "",
                    "vod_director": "",
                    "vod_content": vod_content,
                    "vod_year": vod_year,
                    "vod_area": "",
                    "vod_tags": "",
                    "vod_douban_score": "",
                    "vod_play_from": vod_play_from,
                    "vod_play_url": vod_play_url,
                }
                list_data.append(detail)
            except Exception:
                continue
        
        result = {"list": list_data}
        return result
    
    # ==================== 4. searchContent ====================
    def searchContent(self, key, quick=False, pg=1):
        """搜索功能（站点搜索404，返回空列表）"""
        result = {
            "page": pg,
            "pagecount": 0,
            "limit": 90,
            "total": 0,
            "list": [],
        }
        return result
    
    # ==================== 5. playerContent ====================
    def playerContent(self, flag, id, vipFlags=None):
        """播放内容解析（直连m3u8，parse=0）"""
        if not id:
            return {"parse": 0, "jx": 0, "url": "", "header": {}}
        
        # id就是m3u8地址（从detailContent的vod_play_url中提取）
        url = id
        
        # 防盗链Header
        header = {
            "User-Agent": self.UA_IOS,
            "Referer": self.baseUrl + "/",
            "Origin": self.baseUrl,
        }
        
        result = {
            "parse": 0,
            "jx": 0,
            "url": url,
            "header": header,
        }
        return result
    
    # ==================== 6. localProxy（封面代理，可选） ====================
    def localProxy(self, param):
        """本地代理（封面图代理，可选实现）"""
        if not param or "do" not in param:
            return [404, "text/plain", ""]
        
        do = param.get("do", "")
        if do == "ck":
            # 封面代理
            url = param.get("url", "")
            if url:
                try:
                    headers = {
                        "User-Agent": self.UA_IOS,
                        "Referer": self.baseUrl + "/",
                    }
                    req = urllib.request.Request(url, headers=headers)
                    resp = urllib.request.urlopen(req, timeout=15)
                    content = resp.read()
                    content_type = resp.headers.get("Content-Type", "image/jpeg")
                    return [200, content_type, content]
                except Exception:
                    pass
        return [404, "text/plain", ""]


# ======================================================================
# 模块：XnSpider（由 tvtool 合并，来源：淫兽穴院）
# ======================================================================

try:
    import urllib.request as _urlreq
except Exception:
    _urlreq = None
try:
    import json
except Exception:
    json = None
try:
    from urllib.parse import quote
except Exception:
    quote = None
try:
    import re
except Exception:
    re = None
try:
    import requests
except Exception:
    requests = _REQ_SHIM
try:
    from html import unescape
except Exception:
    unescape = None
try:
    from urllib.parse import urljoin
except Exception:
    urljoin = None


def xn_clean(value):
    value = unescape(str(value or ""))
    value = re.sub(r"<[^>]*>", "", value)
    return re.sub(r"\s+", " ", value).strip()


def xn_first(value, default=""):
    if isinstance(value, (list, tuple)):
        return value[0] if value else default
    if isinstance(value, dict):
        return next(iter(value.values()), default)
    return value if value is not None else default


def xn_page(value):
    try:
        value = int(str(xn_first(value, 1)).strip())
        return value if value > 0 else 1
    except (ValueError, TypeError):
        return 1


def xn_fix_url(value, host):
    value = unescape(str(value or "")).strip().strip("\"'")
    if not value or value.startswith("data:"):
        return ""
    if value.startswith("//"):
        return "https:" + value
    return urljoin(host.rstrip("/") + "/", value)


def xn_parse_extend(extend):
    if isinstance(extend, dict):
        return dict(extend)
    if isinstance(extend, (list, tuple)):
        return dict(extend) if all(isinstance(x, (list, tuple)) and len(x) >= 2 for x in extend) else {}
    text = str(extend or "").strip()
    if not text:
        return {}
    try:
        data = json.loads(text)
        return data if isinstance(data, dict) else {}
    except (ValueError, TypeError):
        return {"host": text} if text.startswith(("http://", "https://")) else {}


def xn_extract_items(source, host):
    """解析站点真实列表卡片，避免把底部推荐链接当成视频。"""
    result = []
    pattern = re.compile(
        r'<a\s+[^>]*class=["\'][^"\']*\bitem_a\b[^"\']*["\'][^>]*'
        r'href=["\']([^"\']*?[?&]detail=(\d+))[^"\']*["\'][^>]*>.*?</a>'
        r'\s*<span\s+class=["\'][^"\']*\bitem_title\b[^"\']*["\']>(.*?)</span>',
        re.I | re.S,
    )
    for match in pattern.finditer(source or ""):
        href, vid, title = match.group(1), match.group(2), match.group(3)
        block = match.group(0)
        img = re.search(r'<img\b[^>]*?(?:original|data-original|data-src)=["\']([^"\']+)', block, re.I | re.S)
        if not img:
            img = re.search(r'<img\b[^>]*?src=["\']([^"\']+)', block, re.I | re.S)
        pic = xn_fix_url(img.group(1), host) if img else ""
        item = {"vod_id": vid, "vod_name": xn_clean(title), "vod_pic": pic}
        if not any(x["vod_id"] == vid for x in result):
            result.append(item)
    return result


def xn_pagecount(source, current=1):
    nums = []
    for value in re.findall(r'(?:[?&])page=(\d+)', source or "", re.I):
        try:
            nums.append(int(value))
        except ValueError:
            pass
    return max([current] + nums) if nums else 1


def xn_extract_player(source, host):
    text = source or ""
    patterns = (
        r'["\']url["\']\s*:\s*["\'](https?://[^"\'<> ]+?\.m3u8(?:\?[^"\'<> ]*)?)["\']',
        r'url\s*:\s*["\'](https?://[^"\'<> ]+?\.m3u8(?:\?[^"\'<> ]*)?)["\']',
        r'(https?://[^"\'<> ]+?\.m3u8(?:\?[^"\'<> ]*)?)',
    )
    for pattern in patterns:
        match = re.search(pattern, text, re.I | re.S)
        if match:
            return xn_fix_url(match.group(1).replace(r"\/", "/"), host)
    return ""


def xn_extract_poster(source, host):
    match = re.search(r'["\']poster["\']\s*:\s*["\']([^"\']+)', source or "", re.I)
    return xn_fix_url(match.group(1), host) if match else ""


class xn_Response:
    def __init__(self, status=0, text="", content=b"", headers=None, url=""):
        self.status_code = status
        self.text = text
        self.content = content
        self.headers = headers or {}
        self.url = url


class XnSpider:
    def __init__(self):
        self.host = "https://xn--b4w04e.ysxysp.buzz"
        self.name = "淫兽穴院"
        self.timeout = 20
        self.verify = False
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "zh-CN,zh;q=0.9",
            "Referer": self.host + "/y.php",
        }
        self.session = requests.Session() if requests else None
        self.s = self.session

    def getDependence(self):
        return []

    def init(self, extend=""):
        cfg = xn_parse_extend(extend)
        host = str(cfg.get("host") or cfg.get("HOST") or "").strip().rstrip("/")
        if host.startswith(("http://", "https://")):
            self.host = host
        ua = str(cfg.get("ua") or cfg.get("userAgent") or cfg.get("User-Agent") or "").strip()
        if ua:
            self.headers["User-Agent"] = ua
        cookie = str(cfg.get("cookie") or cfg.get("Cookie") or "").strip()
        if cookie:
            self.headers["Cookie"] = cookie
        referer = str(cfg.get("referer") or cfg.get("Referer") or "").strip()
        self.headers["Referer"] = referer if referer.startswith(("http://", "https://")) else self.host + "/y.php"
        try:
            self.timeout = max(3, int(cfg.get("timeout", self.timeout)))
        except (ValueError, TypeError):
            pass
        if self.session:
            self.session.headers.update(self.headers)
        return None

    def getName(self):
        return self.name

    def homeContent(self, filter=None):
        return {
            "class": [
                {"type_name": "国产", "type_id": "1050"},
                {"type_name": "无码", "type_id": "1051"},
                {"type_name": "有码", "type_id": "1052"},
                {"type_name": "字幕", "type_id": "1053"},
                {"type_name": "欧美", "type_id": "1054"},
                {"type_name": "动漫", "type_id": "1055"},
                {"type_name": "伦理", "type_id": "1056"},
            ],
            "filters": {},
        }

    def homeVideoContent(self):
        return self.categoryContent("", 1, {}, {})

    def _get(self, url, headers=None):
        url = xn_fix_url(url, self.host)
        merged = dict(self.headers)
        if headers:
            merged.update(headers)
        try:
            if self.session:
                response = self.session.get(url, headers=merged, timeout=self.timeout, verify=self.verify, allow_redirects=True)
                return response
            if _urlreq:
                request = _urlreq.Request(url, headers=merged)
                with _urlreq.urlopen(request, timeout=self.timeout) as response:
                    body = response.read()
                    return xn_Response(getattr(response, "status", 200), body.decode("utf-8", "ignore"), body, dict(response.headers), url)
        except Exception:
            return None
        return None

    def _list(self, url, page):
        response = self._get(url)
        source = getattr(response, "text", "") if response else ""
        result = {"list": [], "page": page, "pagecount": 1, "limit": 0, "total": 0}
        if not source:
            return result
        result["list"] = xn_extract_items(source, self.host)
        result["pagecount"] = xn_pagecount(source, page)
        result["limit"] = len(result["list"])
        result["total"] = len(result["list"])
        return result

    def categoryContent(self, tid, pg=1, filter=None, extend=None):
        page = xn_page(pg)
        tid = str(xn_first(tid, "")).strip()
        query = "?page=%d" % page
        if tid:
            query = "?class=%s&page=%d" % (quote(tid, safe=""), page)
        return self._list(self.host + "/y.php" + query, page)

    def detailContent(self, ids):
        if isinstance(ids, str):
            text = ids.strip()
            if text.startswith("[") or text.startswith("{"):
                try:
                    ids = json.loads(text)
                except (ValueError, TypeError):
                    pass
        if isinstance(ids, dict):
            ids = ids.get("id") or ids.get("vod_id") or ids.get("ids") or ""
        if isinstance(ids, (list, tuple)):
            ids = ids[0] if ids else ""
        vid = str(ids or "").strip()
        if vid.startswith("?detail="):
            vid = vid.split("=", 1)[1]
        match = re.search(r"(\d+)", vid)
        vid = match.group(1) if match else vid
        if not vid:
            return {"list": []}
        url = self.host + "/y.php?detail=" + quote(vid, safe="")
        response = self._get(url)
        source = getattr(response, "text", "") if response else ""
        if not source:
            return {"list": []}
        title_match = re.search(r'<h1\b[^>]*class=["\'][^"\']*videotitle[^"\']*["\'][^>]*>(.*?)</h1>', source, re.I | re.S)
        if not title_match:
            title_match = re.search(r"<title>(.*?)</title>", source, re.I | re.S)
        title = xn_clean(title_match.group(1) if title_match else vid)
        title = re.sub(r"_淫兽穴院\s*$", "", title).strip()
        pic = xn_extract_poster(source, self.host)
        play_id = url
        return {"list": [{
            "vod_id": vid,
            "vod_name": title,
            "vod_pic": pic,
            "vod_play_from": "默认",
            "vod_play_url": "播放$" + play_id,
        }]}

    def searchContent(self, key, quick=False, pg="1"):
        page = xn_page(pg)
        key = str(xn_first(key, "")).strip()
        url = self.host + "/y.php?wd=" + quote(key, safe="") + "&page=%d" % page
        return self._list(url, page)

    def playerContent(self, flag, ids, vipFlags=None):
        if isinstance(ids, (list, tuple)):
            ids = ids[0] if ids else ""
        if isinstance(ids, dict):
            ids = ids.get("url") or ids.get("id") or ""
        value = str(ids or "").strip()
        if "$" in value and not value.startswith(("http://", "https://")):
            value = value.rsplit("$", 1)[-1]
        if value.startswith("//"):
            value = "https:" + value
        if re.search(r"\.(?:m3u8|mp4)(?:$|\?)", value, re.I):
            return {"parse": 0, "jx": 0, "url": value, "playUrl": "", "header": self._media_headers()}
        source = ""
        if value.startswith(("http://", "https://")):
            response = self._get(value)
            source = getattr(response, "text", "") if response else ""
        play_url = xn_extract_player(source, self.host)
        if play_url:
            return {"parse": 0, "jx": 0, "url": play_url, "playUrl": "", "format": "application/x-mpegURL", "header": self._media_headers()}
        return {"parse": 1, "jx": 0, "url": value, "playUrl": "", "header": self._media_headers()}

    def _media_headers(self):
        result = {"User-Agent": self.headers.get("User-Agent", "Mozilla/5.0"), "Referer": self.host + "/y.php"}
        if self.headers.get("Cookie"):
            result["Cookie"] = self.headers["Cookie"]
        return result

    def _clean_m3u8(self, source, playlist_url):
        lines = []
        for line in str(source or "").replace("\r", "").split("\n"):
            line = line.strip()
            if not line:
                continue
            if line.startswith("#"):
                match = re.search(r'URI="([^"]+)"', line)
                if match and not match.group(1).startswith(("http://", "https://")):
                    line = line.replace('URI="' + match.group(1) + '"', 'URI="' + urljoin(playlist_url, match.group(1)) + '"')
                lines.append(line)
            else:
                lines.append(urljoin(playlist_url, line))
        return "\n".join(lines) + ("\n" if lines else "")

    def localProxy(self, param):
        if isinstance(param, str):
            try:
                param = json.loads(param) if param.strip() else {}
            except (ValueError, TypeError):
                param = {"url": param}
        if not isinstance(param, dict):
            return [404, "text/plain", b""]
        url = str(param.get("url") or "").strip()
        if not url:
            return [404, "text/plain", b""]
        response = self._get(url)
        if response is None or getattr(response, "status_code", 0) >= 400:
            return [404, "text/plain", b""]
        content_type = str(getattr(response, "headers", {}).get("Content-Type", ""))
        if ".m3u8" in url.lower() or "mpegurl" in content_type.lower() or "m3u8" in content_type.lower():
            body = self._clean_m3u8(getattr(response, "text", ""), url).encode("utf-8")
            return [200, "application/vnd.apple.mpegurl", body, {"Content-Type": "application/vnd.apple.mpegurl", "Access-Control-Allow-Origin": "*"}]
        body = getattr(response, "content", b"") or getattr(response, "text", "").encode("utf-8")
        return [200, content_type or "application/octet-stream", body]

    def manualVideoCheck(self):
        return False

    def isVideoFormat(self, url):
        return bool(re.search(r"\.(?:m3u8|mp4|m4v|flv|webm|ts)(?:$|[?#])", str(url or ""), re.I))

    def action(self, action):
        return {}

    def destroy(self):
        try:
            if self.session:
                self.session.close()
        except Exception:
            pass
        return None


# ======================================================================
# 模块：Ww2Spider（由 tvtool 合并，来源：换妻网）
# ======================================================================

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
    from urllib.parse import urljoin
except Exception:
    urljoin = None
try:
    import urllib.parse
except Exception:
    urllib = None


class Ww2Spider(_BaseSpider):
    siteUrl = "https://www.huanqiwang2.cc"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36",
        "Referer": "https://www.huanqiwang2.cc/"
    }

    def getName(self):
        return "环球王2"

    def init(self, extend=""):
        self.session = requests.Session()
        self.session.headers.update(self.headers)
        self.session.verify = False

    def homeContent(self, filter):
        classes = self.classes()
        try:
            r = self.session.get(self.siteUrl + "/a/", timeout=15)
            r.encoding = r.apparent_encoding
            items = self.parseList(r.text)
        except:
            items = []
        return {"class": classes, "list": items}

    def classes(self):
        return [
            {"type_id": "244", "type_name": "163资源"},
            {"type_id": "266", "type_name": "AV解说"},
            {"type_id": "254", "type_name": "国产自拍"},
            {"type_id": "255", "type_name": "熟女人妻"},
            {"type_id": "256", "type_name": "萝莉少女"},
            {"type_id": "257", "type_name": "百合剧情"},
            {"type_id": "258", "type_name": "美乳巨乳"},
            {"type_id": "259", "type_name": "强歼爬灰聚麀"},
            {"type_id": "260", "type_name": "抖音视频"},
            {"type_id": "261", "type_name": "韩国主播"},
            {"type_id": "262", "type_name": "网红头条"},
            {"type_id": "358", "type_name": "少妇资源"},
            {"type_id": "369", "type_name": "高清有码"},
            {"type_id": "368", "type_name": "动漫精选"},
            {"type_id": "367", "type_name": "学生妹"},
            {"type_id": "366", "type_name": "中文字幕"},
            {"type_id": "365", "type_name": "高清无码"},
            {"type_id": "364", "type_name": "黑料网曝"},
            {"type_id": "363", "type_name": "主播网红"},
            {"type_id": "362", "type_name": "爬灰聚麀系列"},
            {"type_id": "361", "type_name": "国产精品"},
            {"type_id": "360", "type_name": "偷拍自拍"},
            {"type_id": "329", "type_name": "裤子资源"},
            {"type_id": "330", "type_name": "日本有码"},
            {"type_id": "331", "type_name": "无码中文"},
            {"type_id": "332", "type_name": "有码中文"},
            {"type_id": "333", "type_name": "日本无码"},
            {"type_id": "334", "type_name": "国产视频"},
            {"type_id": "335", "type_name": "欧美高清"},
            {"type_id": "336", "type_name": "动漫剧情"},
            {"type_id": "119", "type_name": "不卡资源"},
            {"type_id": "120", "type_name": "国产视频2"},
            {"type_id": "121", "type_name": "中文字幕2"},
            {"type_id": "122", "type_name": "国产传媒"},
            {"type_id": "123", "type_name": "日本有码2"},
            {"type_id": "124", "type_name": "日本无码2"},
            {"type_id": "125", "type_name": "欧美无码"},
            {"type_id": "126", "type_name": "强干爬灰聚麀"},
            {"type_id": "127", "type_name": "制服诱惑"},
            {"type_id": "128", "type_name": "国产主播"},
            {"type_id": "129", "type_name": "激情动漫"},
            {"type_id": "286", "type_name": "兔儿资源"},
            {"type_id": "304", "type_name": "精品推荐"},
            {"type_id": "305", "type_name": "主播秀色"},
            {"type_id": "306", "type_name": "日本有码3"},
            {"type_id": "307", "type_name": "日本无码3"},
            {"type_id": "308", "type_name": "中文字幕3"},
            {"type_id": "309", "type_name": "童颜巨乳"},
            {"type_id": "310", "type_name": "性感人妻"},
            {"type_id": "311", "type_name": "强歼爬灰聚麀2"},
            {"type_id": "312", "type_name": "欧美情色"},
            {"type_id": "313", "type_name": "三级伦理"},
            {"type_id": "370", "type_name": "森林资源"},
            {"type_id": "371", "type_name": "精品推荐2"},
            {"type_id": "372", "type_name": "国产情色"},
            {"type_id": "373", "type_name": "亚洲无码"},
            {"type_id": "374", "type_name": "亚洲有码"},
            {"type_id": "375", "type_name": "中文字幕4"},
            {"type_id": "376", "type_name": "强*爬灰聚麀"},
            {"type_id": "377", "type_name": "欧美精品"},
            {"type_id": "378", "type_name": "萝莉少女2"},
            {"type_id": "379", "type_name": "日本精品"},
            {"type_id": "380", "type_name": "Cosplay"}
        ]

    def parseList(self, html):
        items = []
        for m in re.finditer(r'<a class="vod-item" href="([^"]+)"[^>]*>\s*<div class="vod-thumb">\s*<img[^>]+data-original="([^"]*)"[^>]*alt="([^"]*)"[^>]*>\s*</div>\s*<div class="vod-name">([^<]*)</div>', html):
            href, pic, alt, name = m.groups()
            vid = urljoin(self.siteUrl, href)
            title = name.strip() or alt.strip()
            if not title:
                continue
            if pic.startswith("//"):
                pic = "https:" + pic
            items.append({"vod_id": vid, "vod_name": title, "vod_pic": pic})
        return items

    def categoryContent(self, tid, pg, filter, extend):
        if int(pg) <= 1:
            url = self.siteUrl + "/a/index.php/vod/type/id/%s.html" % tid
        else:
            url = self.siteUrl + "/a/index.php/vod/type/id/%s/page/%s.html" % (tid, pg)
        r = self.session.get(url, timeout=15)
        r.encoding = r.apparent_encoding
        html = r.text
        items = self.parseList(html)
        pages = [int(x) for x in re.findall(r'/page/(\d+)\.html', html)]
        pagecount = max(pages) if pages else 1
        return {"list": items, "page": int(pg), "pagecount": pagecount, "limit": 12, "total": pagecount * 12}

    def detailContent(self, ids):
        url = ids[0]
        r = self.session.get(url, timeout=15)
        r.encoding = r.apparent_encoding
        html = r.text
        title = ""
        mh = re.search(r'<h1[^>]*>([^<]+)</h1>', html)
        if mh:
            title = mh.group(1).strip()
        if not title:
            mt = re.search(r'<title>([^<]+)</title>', html)
            if mt:
                title = mt.group(1).strip().split("|")[0].strip()
        pic = ""
        mpi = re.search(r'<img[^>]+data-original="([^"]+)"', html)
        if mpi:
            pic = mpi.group(1)
            if pic.startswith("//"):
                pic = "https:" + pic
        plays = re.findall(r'href="([^"]*vod/play/[^"]+)"[^>]*>([^<]*)</a>', html)
        groups = {}
        for u, t in plays:
            name = t.strip() or "HD"
            groups.setdefault(name, [])
            groups[name].append(urljoin(self.siteUrl, u))
        play_from = "$$$".join(groups.keys())
        play_url = "$$$".join(["#".join(["第%s集$%s" % (i + 1, u) for i, u in enumerate(v)]) for v in groups.values()])
        vod = {
            "vod_id": url,
            "vod_name": title,
            "vod_pic": pic,
            "vod_remarks": "",
            "vod_play_from": play_from,
            "vod_play_url": play_url
        }
        return {"list": [vod]}

    def searchContent(self, key, quick):
        url = self.siteUrl + "/a/index.php/vod/search/wd/" + urllib.parse.quote(key) + ".html"
        r = self.session.get(url, timeout=15)
        r.encoding = r.apparent_encoding
        return {"list": self.parseList(r.text)}

    def playerContent(self, flag, id, vipFlags):
        r = self.session.get(id, timeout=15)
        r.encoding = r.apparent_encoding
        m = re.search(r'player_aaaa\s*=\s*(\{.*?\})\s*</script>', r.text, re.S)
        if m:
            data = json.loads(m.group(1))
            play_url = data.get("url", "")
            if data.get("encrypt") == 1:
                try:
                    import base64
                    play_url = base64.b64decode(play_url).decode("utf-8")
                except:
                    pass
            if play_url.startswith("//"):
                play_url = "https:" + play_url
            header = json.dumps({"User-Agent": self.headers["User-Agent"], "Referer": id})
            return {"parse": 0, "playUrl": "", "url": play_url, "header": header}
        return {"parse": 0, "playUrl": "", "url": id, "header": json.dumps(self.headers)}

    def localProxy(self, param):
        try:
            params = dict(urllib.parse.parse_qsl(param))
            url = params.get("url", "")
            r = self.session.get(url, timeout=15)
            ctype = r.headers.get("Content-Type", "application/octet-stream")
            body = r.content
            if b"#EXTM3U" in body[:200] or "mpegurl" in ctype:
                text = r.content.decode("utf-8", "ignore")
                lines = []
                for line in text.splitlines():
                    s = line.strip()
                    if s and not s.startswith("#"):
                        line = urljoin(url, s)
                    lines.append(line)
                body = "\n".join(lines).encode("utf-8")
                ctype = "application/vnd.apple.mpegurl"
            return [200, ctype, body]
        except:
            return [404, "text/plain", b""]

    def isVideoFormat(self, url):
        return re.search(r'\.(m3u8|mp4|flv|mkv|ts)(\?|$)', url, re.I) is not None

    def manualVideoCheck(self):
        return False


# ======================================================================
# 模块：DfSpider（由 tvtool 合并，来源：小马拉车）
# ======================================================================

try:
    import json
except Exception:
    json = None
try:
    import re
except Exception:
    re = None


class DfSpider(_BaseSpider):

    # canonical 主域：稳定入口，301 跳转到当前落地/内容域
    MAIN = "https://lamak3doo.cyou"

    # 手动覆盖：留空=启动时自动探测落地域；若要写死某域，填这里即可
    HOST = ""

    # 自动探测失败时的历史落地域兜底（按新到旧排列）
    FALLBACK_HOSTS = [
        "https://linke.buzh1sbui.buzz",
        "https://dforandand.edzh1sbit.buzz",
    ]

    UA = ("Mozilla/5.0 (Linux; Android 12; SM-G991B) AppleWebKit/537.36 "
          "(KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36")

    # 分类清单：首页导航真实分类被 HTML 注释隐藏，硬编码写死
    CATE = [
        {"type_id": "600", "type_name": "极品资源"},
        {"type_id": "423", "type_name": "麻豆资源"},
        {"type_id": "1",   "type_name": "百万资源"},
        {"type_id": "18",  "type_name": "大地资源"},
        {"type_id": "48",  "type_name": "桃花资源"},
        {"type_id": "61",  "type_name": "森林资源"},
        {"type_id": "132", "type_name": "杏吧资源"},
        {"type_id": "154", "type_name": "色猫资源"},
        {"type_id": "268", "type_name": "奶香香资源"},
        {"type_id": "382", "type_name": "黄色仓库"},
        {"type_id": "296", "type_name": "奥斯卡资源"},
        {"type_id": "387", "type_name": "网红主播"},
    ]

    def init(self, extend=""):
        try:
            self.session = self._new_session()
        except Exception:
            self.session = None
        try:
            self._resolve_host()
        except Exception:
            pass
        return

    def getName(self):
        return "2026小马拉车"

    def isVideoFormat(self, url):
        pats = ['.m3u8', '.mp4', '.flv', '.ts', '.mkv', '.avi', '.m4a']
        for p in pats:
            if p in url:
                return True
        return False

    def manualVideoCheck(self):
        return False

    def destroy(self):
        return

    # ---------------- 内部工具 ----------------

    def _new_session(self):
        import requests
        s = requests.Session()
        s.headers.update({
            "User-Agent": self.UA,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "zh-CN,zh;q=0.9",
        })
        return s

    def _headers(self):
        return {"User-Agent": self.UA}

    # ---------- 落地域自动探测 ----------

    def _host_of(self, u):
        m = re.match(r'(https?://[^/]+)', u or "")
        return m.group(1) if m else ""

    def _probe_main(self):
        """请求 canonical 主域，跟随 301 跳转拿到当前落地/内容域。"""
        try:
            if getattr(self, "session", None) is None:
                self.session = self._new_session()
            r = self.session.get(self.MAIN + "/", headers=self._headers(),
                                  timeout=15, allow_redirects=True)
            if r is not None:
                # 优先用最终 URL 的 host；再退回 Location 头
                host = self._host_of(getattr(r, "url", "") or "")
                if not host:
                    loc = r.headers.get("Location", "") if getattr(r, "headers", None) else ""
                    host = self._host_of(loc)
                # 排除跳回主域自身的情况
                if host and self._host_of(self.MAIN + "/") not in host:
                    return host
        except Exception:
            pass
        return ""

    def _verify_host(self, host):
        """确认该域根路径能返回真实 MacCMS 列表内容。"""
        if not host:
            return False
        try:
            if getattr(self, "session", None) is None:
                self.session = self._new_session()
            r = self.session.get(host + "/vodtype/1/", headers=self._headers(),
                                  timeout=12, allow_redirects=True)
            if r is not None and getattr(r, "status_code", 0) == 200:
                t = r.text or ""
                if "/voddetail/" in t or "group-item" in t:
                    return True
        except Exception:
            pass
        return False

    def _resolve_host(self, force=False):
        """解析可用内容域。已有 HOST 且非强制则直接返回。"""
        if self.HOST and not force:
            return self.HOST
        candidates = []
        probed = self._probe_main()
        if probed:
            candidates.append(probed)
        for h in self.FALLBACK_HOSTS:
            if h not in candidates:
                candidates.append(h)
        for h in candidates:
            if self._verify_host(h):
                self.HOST = h
                return h
        # 全部校验失败：退回探测域或首个兜底，避免彻底不可用
        self.HOST = probed or (self.FALLBACK_HOSTS[0] if self.FALLBACK_HOSTS else self.MAIN)
        return self.HOST

    def host(self):
        """URL 构建统一入口，惰性解析并缓存。"""
        if not self.HOST:
            try:
                self._resolve_host()
            except Exception:
                self.HOST = self.FALLBACK_HOSTS[0] if self.FALLBACK_HOSTS else self.MAIN
        return self.HOST or self.MAIN


    def fetch(self, url, headers=None, timeout=15):
        """GET，优先复用框架 self.fetch，缺省用 requests。返回 requests.Response 兼容对象。"""
        try:
            # 框架若已注入原生 fetch，会被子类覆盖，这里保证本地可跑
            if getattr(self, "session", None) is None:
                self.session = self._new_session()
            return self.session.get(url, headers=headers, timeout=timeout, allow_redirects=True)
        except Exception:
            return None

    def post(self, url, data=None, headers=None, timeout=15):
        try:
            if getattr(self, "session", None) is None:
                self.session = self._new_session()
            return self.session.post(url, data=data, headers=headers, timeout=timeout, allow_redirects=True)
        except Exception:
            return None

    def _abs(self, u):
        if not u:
            return ""
        if u.startswith("http"):
            return u
        if u.startswith("//"):
            return "https:" + u
        if u.startswith("/"):
            return self.host() + u
        return self.host() + "/" + u

    def _parse_list(self, html):
        """解析 layui-col-md3 卡片列表 -> [{vod_id, vod_name, vod_pic, vod_remarks}]"""
        vods = []
        if not html:
            return vods
        # 每张卡片：<a href="/voddetail/{id}/" ... class="group-item...">(inner)</a>
        cards = re.findall(
            r'<a\s+href="/voddetail/(\d+)/"[^>]*class="group-item[^>]*>(.*?)</a>',
            html, re.S)
        for vid, inner in cards:
            # 图片：优先 data-src(懒加载真图)，退回 src
            pic = ""
            m = re.search(r'data-src="([^"]+)"', inner)
            if m:
                pic = m.group(1)
            else:
                m = re.search(r'\bsrc="([^"]+)"', inner)
                if m:
                    pic = m.group(1)
            # 标题：<p>...</p>
            name = ""
            m = re.search(r'<p>(.*?)</p>', inner, re.S)
            if m:
                name = re.sub(r'<[^>]+>', '', m.group(1)).strip()
            # 备注：score 徽标 ❤️ 82624 / 日期
            remark = ""
            m = re.search(r'class="[^"]*score[^"]*"[^>]*>(.*?)</span>', inner, re.S)
            if m:
                remark = re.sub(r'<[^>]+>', '', m.group(1)).replace("❤️", "").strip()
            if vid and name:
                vods.append({
                    "vod_id": vid,
                    "vod_name": name,
                    "vod_pic": self._abs(pic),
                    "vod_remarks": remark,
                })
        return vods

    # ---------------- 首页 ----------------

    def homeContent(self, filter):
        """成人站：本地零网络返回分类，避免首页广告噪声"""
        classes = [{"type_id": c["type_id"], "type_name": c["type_name"]} for c in self.CATE]
        result = {"class": classes}
        try:
            vods = self.homeVideoContent().get("list", [])
            result["list"] = vods
        except Exception:
            result["list"] = []
        return result

    def homeVideoContent(self):
        """首页推荐：取第一个分类首页"""
        url = "%s/vodtype/%s/" % (self.host(), self.CATE[0]["type_id"])
        r = self.fetch(url, headers=self._headers())
        if not r or getattr(r, "status_code", 0) != 200:
            return {"list": []}
        return {"list": self._parse_list(r.text)}

    # ---------------- 分类 ----------------

    def categoryContent(self, tid, pg, filter, extend):
        try:
            page = int(pg)
        except Exception:
            page = 1
        if page <= 1:
            url = "%s/vodtype/%s/" % (self.host(), tid)
        else:
            url = "%s/vodtype/%s-%d/" % (self.host(), tid, page)
        r = self.fetch(url, headers=self._headers())
        vods = []
        if r and getattr(r, "status_code", 0) == 200:
            vods = self._parse_list(r.text)
        return {
            "list": vods,
            "page": page,
            "pagecount": 9999 if vods else page,
            "limit": len(vods),
            "total": 999999 if vods else 0,
        }

    # ---------------- 详情 ----------------

    def detailContent(self, ids):
        vid = ids[0]
        url = "%s/voddetail/%s/" % (self.host(), vid)
        r = self.fetch(url, headers=self._headers())
        if not r or getattr(r, "status_code", 0) != 200:
            return {"list": []}
        html = r.text

        name = ""
        m = re.search(r'<div class="group-title">\s*<h1>\s*(.*?)</h1>', html, re.S)
        if m:
            name = re.sub(r'<[^>]+>', '', m.group(1)).strip()

        # 详情主图：detail-info 前的图片
        pic = ""
        m = re.search(r'<div class="detail-pic"[^>]*>.*?data-src="([^"]+)"', html, re.S)
        if not m:
            m = re.search(r'data-src="([^"]+)"[^>]*>\s*</div>\s*<div class="detail-info"', html, re.S)
        if m:
            pic = m.group(1)

        def _field(label):
            mm = re.search(label + r'\s*:?：?\s*(.*?)\s*<br', html, re.S)
            if mm:
                return re.sub(r'<[^>]+>', '', mm.group(1)).strip()
            return ""

        actor = _field("主演")
        remarks = _field("备注")
        area = _field("地区")
        year = _field("年代")
        lang = _field("语言")

        # 简介
        desc = ""
        m = re.search(r'详细介绍:\s*<br\s*/?>\s*<p>(.*?)</p>', html, re.S)
        if m:
            desc = re.sub(r'<[^>]+>', '', m.group(1)).strip()
        if not desc:
            desc = name

        # 播放链接：单集 /vodplay/{id}-1-1/
        m = re.search(r'<a\s+class="play"\s+href="/vodplay/([\d\-]+)/"', html)
        play_seg = m.group(1) if m else ("%s-1-1" % vid)

        vod = {
            "vod_id": vid,
            "vod_name": name,
            "vod_pic": self._abs(pic),
            "vod_actor": actor,
            "vod_director": "",
            "vod_area": area,
            "vod_year": year,
            "vod_lang": lang,
            "vod_remarks": remarks,
            "vod_content": desc,
            "vod_play_from": "hsckm3u8",
            "vod_play_url": "正片$" + play_seg,
        }
        return {"list": [vod]}

    # ---------------- 搜索 ----------------

    def searchContent(self, key, quick, pg="1"):
        url = "%s/vodsearch/-------------/" % self.host()
        headers = self._headers()
        headers["Content-Type"] = "application/x-www-form-urlencoded"
        r = self.post(url, data={"wd": key}, headers=headers)
        vods = []
        if r and getattr(r, "status_code", 0) == 200:
            vods = self._parse_list(r.text)
        return {"list": vods, "page": 1}

    # ---------------- 播放 ----------------

    def playerContent(self, flag, id, vipFlags):
        """id 形如 1913282-1-1，取 /vodplay/{id}/ 内 player_data.url (m3u8 直链)"""
        url = "%s/vodplay/%s/" % (self.host(), id)
        r = self.fetch(url, headers=self._headers())
        play_url = ""
        if r and getattr(r, "status_code", 0) == 200:
            m = re.search(r'var\s+player_data\s*=\s*(\{.*?\})\s*</script>', r.text, re.S)
            if m:
                raw = m.group(1)
                try:
                    data = json.loads(raw)
                    play_url = data.get("url", "")
                except Exception:
                    mm = re.search(r'"url"\s*:\s*"([^"]+)"', raw)
                    if mm:
                        play_url = mm.group(1).replace("\\/", "/")
        play_url = play_url.replace("\\/", "/")
        return {
            "parse": 0,
            "playUrl": "",
            "url": play_url,
            "header": {"User-Agent": self.UA, "Accept": "*/*"},
        }

    def localProxy(self, param):
        return [200, "video/MP2T", {}]


# ======================================================================
# 模块：WwSpider（由 tvtool 合并，来源：人妖影视）
# ======================================================================

try:
    import html as _html
except Exception:
    _html = None
try:
    import base64
except Exception:
    base64 = None
try:
    import binascii
except Exception:
    binascii = None
try:
    import json
except Exception:
    json = None
try:
    import re
except Exception:
    re = None
try:
    import ssl
except Exception:
    ssl = None
try:
    import time
except Exception:
    time = None
try:
    import urllib.request
except Exception:
    urllib = None


ww_PROXY_B64 = (
    "aHR0cHM6Ly84OTc0NTYyMTIzLjg4ODg4ODg4"
    "ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4ODg4"
    "LmNjd3UuY2MvP3VybD0="
)


def ww_cfg(b64_str):
    try:
        return base64.b64decode(b64_str.encode("ascii")).decode("utf-8")
    except (binascii.Error, ValueError, UnicodeDecodeError):
        return ""


ww_CTX = ssl.create_default_context()


class WwSpider(_BaseSpider):
    def __init__(self):
        self.name = "人妖影视"
        self.host = "https://www.shemaletubevideos.com"
        self.proxy = ww_cfg(ww_PROXY_B64)
        self.ua = (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/126.0.0.0 Safari/537.36"
        )
        self.page_size = 40
        self.sorts = [
            {"n": "最热", "v": "popular"},
            {"n": "最新", "v": "recent"},
            {"n": "最多播放", "v": "view"},
            {"n": "最高评分", "v": "rate"},
            {"n": "最长", "v": "length"},
        ]
        self.cats = []
        self.counts = {}
        self.pic_cache = {}
        self.extend = ""
        self._last = 0.0
        self._headers = {
            "User-Agent": self.ua,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
            "Referer": self.host + "/",
        }

    def init(self, extend=""):
        self.extend = extend
        ext = str(extend or "").strip()
        if ext.startswith("{"):
            try:
                cfg = json.loads(ext)
            except Exception:
                cfg = {}
            if isinstance(cfg, dict):
                host = str(cfg.get("host") or "").strip().rstrip("/")
                if host:
                    if not host.startswith("http"):
                        host = "https://" + host
                    self.host = host
                    self._headers["Referer"] = host + "/"
                px = str(cfg.get("proxy") or "").strip()
                if px:
                    if "?url=" not in px:
                        px = px.rstrip("/") + "/?url="
                    self.proxy = px
        return {}

    def getName(self):
        return self.name

    def getDependence(self):
        return []

    def isVideoFormat(self, url):
        if not url:
            return False
        u = str(url).lower()
        return (".mp4" in u or ".m3u8" in u or ".flv" in u
                or ".ts" in u or "ccwu.cc" in u)

    def manualVideoCheck(self):
        return False

    def liveContent(self, url=""):
        return ""

    def action(self, action):
        return None

    def destroy(self):
        self.cats = []
        self.counts = {}
        self.pic_cache = {}
        return "已销毁"

    def _throttle(self):
        now = time.time()
        gap = now - self._last
        if gap < 0.3:
            time.sleep(0.3 - gap)
        self._last = time.time()

    def _open(self, url, referer=None, timeout=15, post=None):
        headers = dict(self._headers)
        if referer:
            headers["Referer"] = referer
        data = None
        if post:
            headers["Content-Type"] = "application/x-www-form-urlencoded"
            data = urllib.parse.urlencode(post).encode()
        req = urllib.request.Request(url, headers=headers, data=data)
        resp = urllib.request.urlopen(req, timeout=timeout, context=ww_CTX)
        return resp.read()

    def _fetch(self, path, referer=None, retry=3):
        target = path if str(path).startswith("http") else (self.host + path)
        plans = []
        if self.proxy:
            plans.append((self.proxy + urllib.parse.quote(target, safe=""), retry, 20))
        plans.append((target, 1, 8))
        for url, tries, timeout in plans:
            for _ in range(tries):
                self._throttle()
                try:
                    raw = self._open(url, referer, timeout)
                    if raw and len(raw) > 2500:
                        return raw.decode("utf-8", errors="ignore")
                except Exception:
                    time.sleep(0.4)
        return ""

    def _unwrap(self, url):
        raw = str(url or "").strip()
        if not raw:
            return ""
        if "?url=" in raw:
            tail = raw.split("?url=", 1)[1]
            try:
                tail = urllib.parse.unquote(tail)
            except Exception:
                pass
            if tail.startswith("http"):
                return tail
        if self.proxy and raw.startswith(self.proxy):
            tail = raw[len(self.proxy):]
            try:
                tail = urllib.parse.unquote(tail)
            except Exception:
                pass
            if tail.startswith("http"):
                return tail
        if raw.startswith("https%3A") or raw.startswith("http%3A"):
            try:
                tail = urllib.parse.unquote(raw)
            except Exception:
                return raw
            if tail.startswith("http"):
                return tail
        return raw

    def _wrap(self, url):
        raw = self._unwrap(url)
        if not raw:
            return ""
        if raw.startswith("//"):
            raw = "https:" + raw
        elif raw.startswith("/"):
            raw = self.host + raw
        if not raw.startswith("http"):
            return raw
        if not self.proxy:
            return raw
        if "shemaletubevideos.com" not in raw:
            return raw
        return self.proxy + urllib.parse.quote(raw, safe="")

    def _link(self, href):
        raw = self._unwrap(href)
        return raw.split("?")[0] if "?x=" in raw or "?view=" in raw else raw

    @staticmethod
    def _clean(text):
        value = re.sub(r"<script.*?</script>", " ", str(text or ""), flags=re.S)
        value = re.sub(r"<[^>]+>", " ", value)
        value = _html.unescape(value.replace("&nbsp;", " "))
        return re.sub(r"\s+", " ", value).strip()

    def _scan_categories(self):
        if self.cats:
            return self.cats
        html = self._fetch("/categories/")
        cats = []
        seen = set()
        for m in re.finditer(
                r'<div class="thumb"><h3><a href="([^"]+?)"[^>]*>([^<]+)</a></h3>',
                html):
            path = urllib.parse.unquote(m.group(1))
            name = self._clean(m.group(2))
            mm = re.search(r"/videos/(?:shemale|all)/([a-z0-9]+)-popular\.html", path)
            if not mm or not name:
                continue
            slug = mm.group(1)
            if slug in seen:
                continue
            seen.add(slug)
            cm = re.search(r"Videos \((\d+)\)", html[m.end():m.end() + 1600])
            cats.append({"type_id": slug, "type_name": name})
            self.counts[slug] = int(cm.group(1)) if cm else 0
        self.cats = cats
        return cats

    def _classes(self):
        cls = [{"type_id": "home", "type_name": "首页最新"},
               {"type_id": "all", "type_name": "全部视频"}]
        cls.extend(self._scan_categories())
        return cls

    def _filters(self):
        val = [{"n": "全部", "v": "all"}]
        for c in self._scan_categories():
            val.append({"n": c["type_name"], "v": c["type_id"]})
        out = {}
        for c in self._classes():
            out[c["type_id"]] = [
                {"key": "cat", "name": "分类筛选", "value": val},
                {"key": "sort", "name": "排序", "value": self.sorts},
            ]
        return out

    def homeContent(self, filter=False):
        return {"class": self._classes(), "filters": self._filters()}

    def homeVideoContent(self):
        html = self._fetch("/")
        return {"list": self._cards(html)[:60]}

    @staticmethod
    def _scope(html):
        if not html:
            return ""
        i = html.find('<div class="thumbs-wrap">')
        if i < 0:
            return ""
        j = html.find("pages2-wrap", i)
        return html[i:j if j > 0 else len(html)]

    def _cards(self, html):
        items = []
        seg = self._scope(html)
        if not seg:
            return items
        for blk in re.split(r'<div class="th">', seg)[1:]:
            hm = re.search(r'href="([^"]+?)"', blk)
            if not hm:
                continue
            vid = self._vid_of(self._link(hm.group(1)))
            if not vid:
                continue
            title = ""
            tm = re.search(r'class="ha">([^<]*)</a>', blk)
            if tm:
                title = self._clean(tm.group(1))
            pic = ""
            pm = re.search(r'<img[^>]*src="([^"]+)"', blk)
            if not pm:
                pm = re.search(r'<img[^>]*data-src="([^"]+)"', blk)
            if pm:
                pic = pm.group(1).strip()
            if not title:
                am = re.search(r'alt="([^"]*)"', blk)
                if am:
                    title = self._clean(am.group(1))
            dur = ""
            dm = re.search(r'class="lenght">([^<]*)<', blk)
            if dm:
                dur = dm.group(1).strip()
            views = ""
            vm = re.search(r'class="views">\s*([^<]*?)\s*<', blk)
            if vm:
                views = self._clean(vm.group(1))
            ago = ""
            gm = re.search(r'class="ago">([^<]*)<', blk)
            if gm:
                ago = self._clean(gm.group(1))
            rate = ""
            rm = re.search(r'flag-rating">([^<]*)<', blk)
            if rm:
                rate = rm.group(1).strip()
            bits = []
            for bit in (rate, views, ago):
                if bit:
                    bits.append(bit)
            remarks = (dur + " · " if dur else "") + " · ".join(bits)
            if pic:
                self.pic_cache[vid] = pic
            items.append({
                "vod_id": vid,
                "vod_name": title or vid,
                "vod_pic": self._wrap(pic),
                "vod_remarks": remarks,
            })
        if len(self.pic_cache) > 1200:
            self.pic_cache = dict(list(self.pic_cache.items())[-600:])
        return items

    @staticmethod
    def _vid_of(href):
        if not href:
            return ""
        path = href.split("?")[0]
        parts = [p for p in path.split("/") if p]
        if len(parts) >= 2 and parts[-2] == "video":
            token = parts[-1]
            return token[:-5] if token.endswith(".html") else token
        if len(parts) >= 4 and parts[-4] == "click" and parts[-3] == "video":
            return "%s-%s" % (parts[-1], parts[-2])
        return ""

    def _pagecount(self, html, pg, slug):
        cnt = self.counts.get(slug or "")
        if cnt:
            return max((cnt + self.page_size - 1) // self.page_size, pg)
        if html:
            i = html.find("pages2-wrap")
            if i > 0:
                seg = html[i:i + 3000]
                nums = [int(n) for n in re.findall(r">(\d+)</a>", seg)]
                if nums:
                    top = max(nums)
                    return max(top + 1 if "pagern" in seg else top, pg)
        return pg + 1 if html else pg

    def _list_path(self, slug, sort, pg):
        pool = "all" if slug == "all" else "shemale"
        name = "%s-%s" % (slug if slug == "all" else slug, sort)
        if pg > 1:
            name += "-%d" % pg
        return "/videos/%s/%s.html" % (pool, name)

    def categoryContent(self, tid, pg, filter=False, extend=""):
        tid = str(tid or "").strip() or "home"
        try:
            pg = int(pg) if pg else 1
        except Exception:
            pg = 1
        pg = max(1, pg)
        ext = extend
        if isinstance(ext, str) and ext.strip().startswith("{"):
            try:
                ext = json.loads(ext)
            except Exception:
                ext = {}
        if not isinstance(ext, dict):
            ext = {}
        sub = str(ext.get("cat") or "").strip()
        sort = str(ext.get("sort") or "").strip()
        if sort not in ("popular", "recent", "view", "rate", "length"):
            sort = "popular"
        if tid == "home":
            items = self._cards(self._fetch("/"))
            return {"list": items[:60], "page": 1, "pagecount": 1,
                    "limit": len(items[:60]), "total": len(items[:60]),
                    "parse": 0, "jx": 0}
        slug = sub if (sub and sub != "all") else tid
        if slug not in ("all", "home") and slug not in self.counts:
            slug = tid if tid in self.counts else "all"
        html = self._fetch(self._list_path(slug, sort, pg))
        items = self._cards(html)
        pc = self._pagecount(html, pg, slug) if items else pg
        return {"list": items, "page": pg, "pagecount": pc,
                "limit": self.page_size, "total": pc * self.page_size,
                "parse": 0, "jx": 0}

    def _detail_html(self, vid):
        html = self._fetch("/video/%s.html" % vid, referer=self.host + "/")
        if html and "<source" in html:
            return html
        token = vid.rsplit("-", 1)[-1]
        if token and token != vid:
            for alt_path in ("/click/video/%s/x" % token,
                             "/click/video/%s/_/" % token):
                alt = self._fetch(alt_path, referer=self.host + "/")
                if alt and "<source" in alt:
                    return alt
        return html

    def _sources(self, html):
        out = []
        for m in re.finditer(
                r'<source[^>]*data-res="([^"]+)"[^>]*src="([^"]+)"', html):
            out.append((m.group(1).strip(), m.group(2).strip()))
        for m in re.finditer(
                r'<source[^>]*src="([^"]+)"[^>]*data-res="([^"]+)"', html):
            out.append((m.group(2).strip(), m.group(1).strip()))
        for m in re.finditer(r"<li>Download: </li>([\s\S]*?)</ul>", html):
            for a in re.finditer(r'<a href="([^"]+\.mp4)">([^<]+)</a>', m.group(1)):
                out.append((a.group(2).strip(), a.group(1).strip()))
        seen = set()
        res = []
        for label, url in out:
            url = url.replace("\\/", "/")
            if not url.startswith("http"):
                continue
            key = url.split("/")[-1]
            if key in seen:
                continue
            seen.add(key)
            res.append((label or "正片", url))
        return res

    def detailContent(self, ids):
        raw = ids[0] if isinstance(ids, (list, tuple)) and ids else ids
        vid = self._vid_of(str(raw)) or str(raw or "").strip()
        vid = vid.replace(".html", "")
        if not vid:
            return {"list": [], "parse": 0, "jx": 0}
        html = self._detail_html(vid)
        if not html:
            return {"list": [], "parse": 0, "jx": 0}
        title = ""
        tm = re.search(r"<h1><span>(.*?)</span></h1>", html, re.S)
        if tm:
            title = self._clean(tm.group(1))
        if not title:
            tm = re.search(r"<title>(.*?)</title>", html, re.S)
            if tm:
                title = self._clean(tm.group(1)).split(" - ")[0]
        pic = ""
        pm = re.search(r'<video[^>]*poster="([^"]+)"', html)
        if pm:
            pic = pm.group(1).strip()
        if not pic:
            vm = re.search(r"var videodir\s*=\s*'([^']+)'", html)
            if vm:
                pic = vm.group(1).strip() + "main.jpg"
        if not pic:
            pic = self.pic_cache.get(vid, "")
        desc = ""
        dm = re.search(r"<strong>Description:</strong><br />([\s\S]*?)<BR><BR>", html)
        if dm:
            desc = self._clean(dm.group(1))
        dur = ""
        dm2 = re.search(r"<td>Time: </td>\s*<td><span>([^<]+)</span>", html)
        if dm2:
            dur = dm2.group(1).strip()
        views = ""
        vw = re.search(r"<td>Views: </td>\s*<td><span>([^<]+)</span>", html)
        if vw:
            views = self._clean(vw.group(1))
        actor = ""
        am = re.search(r'class="aupa">([^<]+)</a>', html)
        if am:
            actor = self._clean(am.group(1))
        added = ""
        ad = re.search(r"Added: <strong>([^<]+)</strong>", html)
        if ad:
            added = self._clean(ad.group(1))
        year = ""
        ym = re.search(r"(\d{4})", added)
        if ym:
            year = ym.group(1)
        cats = []
        cm = re.search(r"<li>Categories: </li>([\s\S]*?)</ul>", html)
        if cm:
            for n in re.findall(r">([^<]+)</a>", cm.group(1)):
                n = self._clean(n)
                if n and n not in cats:
                    cats.append(n)
        tags = []
        tg = re.search(r"<li>Tags: </li>([\s\S]*?)</ul>", html)
        if tg:
            for n in re.findall(r">([^<]+)</a>", tg.group(1)):
                n = self._clean(n)
                if n and n not in tags:
                    tags.append(n)
        lines = []
        seen = set()
        for label, url in self._sources(html):
            ln = "%s$%s" % (label, self._wrap(url))
            if ln not in seen:
                seen.add(ln)
                lines.append(ln)
        bits = []
        for bit in (dur, (views + " Views") if views else "", added):
            if bit:
                bits.append(bit)
        vod = {
            "vod_id": vid,
            "vod_name": title or vid,
            "vod_pic": self._wrap(pic),
            "type_name": " · ".join((cats + tags)[:8]),
            "vod_year": year,
            "vod_area": "",
            "vod_lang": "",
            "vod_actor": actor,
            "vod_director": actor,
            "vod_content": desc or " ".join(tags),
            "vod_remarks": " · ".join(bits),
            "vod_play_from": "人妖直链",
            "vod_play_url": "#".join(lines),
        }
        return {"list": [vod], "parse": 0, "jx": 0}

    def playerContent(self, flag, id, vipFlags=None):
        header = {"User-Agent": self.ua, "Referer": self.host + "/"}
        raw = str(id or "").strip()
        if not raw:
            return {"parse": 0, "playUrl": "", "url": "", "header": header, "jx": 0}
        if self.proxy and raw.startswith(self.proxy):
            return {"parse": 0, "playUrl": "", "url": raw, "header": header, "jx": 0}
        inner = self._unwrap(raw)
        low = inner.lower().split("?")[0]
        if low.endswith((".mp4", ".m3u8", ".flv", ".ts")):
            return {"parse": 0, "playUrl": "", "url": self._wrap(inner),
                    "header": header, "jx": 0}
        vid = self._vid_of(inner) or inner.replace(".html", "")
        src = self._sources(self._detail_html(vid))
        best = ""
        if flag:
            for label, url in src:
                if label == flag:
                    best = url
                    break
        if not best:
            for want in ("1080p", "720p", "480p", "360p"):
                for label, url in src:
                    if label == want:
                        best = url
                        break
                if best:
                    break
        if not best and src:
            best = src[0][1]
        if best:
            return {"parse": 0, "playUrl": "", "url": self._wrap(best),
                    "header": header, "jx": 0}
        return {"parse": 1, "playUrl": "", "url": self.host + "/",
                "header": header, "jx": 0}

    def searchContent(self, key, quick=False, pg="1"):
        try:
            pg = int(pg) if pg else 1
        except Exception:
            pg = 1
        pg = max(1, pg)
        kw = str(key or "").strip()
        if not kw:
            return {"list": [], "page": pg, "pagecount": pg,
                    "limit": 0, "total": 0, "parse": 0, "jx": 0}
        seg = urllib.parse.quote(kw, safe="").replace("%20", "+")
        path = "/search/video/%s/" % seg
        if pg > 1:
            path += "%d/" % pg
        html = self._fetch(path, referer=self.host + "/search/")
        items = self._cards(html)
        pc = pg + 1 if items else pg
        nums = [int(n) for n in re.findall(r"/search/video/[^\"']*?/(\d+)/", html)]
        if nums:
            pc = max(max(nums), pg)
        return {"list": items, "page": pg, "pagecount": pc,
                "limit": self.page_size, "total": pc * self.page_size,
                "parse": 0, "jx": 0}

    def searchContentPage(self, key, quick=False, pg="1"):
        return self.searchContent(key, quick, pg)

    def localProxy(self, param):
        if not param:
            return None
        url = param.get("url") if isinstance(param, dict) else param
        url = str(url or "").strip()
        if not url.startswith("http"):
            return None
        try:
            raw = self._open(url, self.host + "/", 20)
            if not raw:
                return None
            mime = "image/jpeg"
            if raw[:8] == b"\x89PNG\r\n\x1a\n":
                mime = "image/png"
            elif raw[:4] == b"RIFF" and raw[8:12] == b"WEBP":
                mime = "image/webp"
            elif raw[:3] == b"GIF":
                mime = "image/gif"
            elif raw[4:8] == b"ftyp":
                mime = "video/mp4"
            elif raw[:7] == b"#EXTM3U":
                mime = "application/vnd.apple.mpegurl"
            return [200, mime, raw]
        except Exception:
            return None


# ======================================================================
# 模块：ThSpider（由 tvtool 合并，来源：theporny）
# ======================================================================

try:
    from urllib.request import Request
except Exception:
    Request = None
try:
    import base64
except Exception:
    base64 = None
try:
    import binascii
except Exception:
    binascii = None
try:
    import hashlib
except Exception:
    hashlib = None
try:
    import json
except Exception:
    json = None
try:
    from urllib.parse import quote
except Exception:
    quote = None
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
    import threading
except Exception:
    threading = None
try:
    import time
except Exception:
    time = None
try:
    from urllib.parse import unquote
except Exception:
    unquote = None
try:
    from urllib.parse import urljoin
except Exception:
    urljoin = None
try:
    from urllib.request import urlopen
except Exception:
    urlopen = None


th_text_type = unicode  # noqa  py2


def th_to_bytes(v):
    if isinstance(v, bytes):
        return v
    if isinstance(v, bytearray):
        return bytes(v)
    if th_text_type is not str and isinstance(v, th_text_type):
        return v.encode("utf-8")
    return str(v).encode("utf-8")


def th_to_text(v):
    if isinstance(v, th_text_type):
        return v
    if isinstance(v, (bytes, bytearray)):
        try:
            return v.decode("utf-8")
        except Exception:
            return v.decode("latin-1", "ignore")
    return th_text_type(v)


def th_md5(data):
    if hashlib is not None:
        return hashlib.md5(data).digest()
    return th_md5_pure(data)


def th_md5_pure(data):
    """纯 Python MD5 (环境无 hashlib 时兜底)。"""
    import struct

    msg = bytearray(data)
    ml = len(msg) * 8
    msg.append(0x80)
    while len(msg) % 64 != 56:
        msg.append(0)
    msg += struct.pack("<Q", ml)

    s = [7, 12, 17, 22] * 4 + [5, 9, 14, 20] * 4 + [4, 11, 16, 23] * 4 + [6, 10, 15, 21] * 4
    k = [int(abs(__import__("math").sin(i + 1)) * 4294967296) & 0xFFFFFFFF for i in range(64)]

    a0, b0, c0, d0 = 0x67452301, 0xEFCDAB89, 0x98BADCFE, 0x10325476
    for off in range(0, len(msg), 64):
        m = struct.unpack("<16I", bytes(msg[off:off + 64]))
        a, b, c, d = a0, b0, c0, d0
        for i in range(64):
            if i < 16:
                f = (b & c) | (~b & d)
                g = i
            elif i < 32:
                f = (d & b) | (~d & c)
                g = (5 * i + 1) % 16
            elif i < 48:
                f = b ^ c ^ d
                g = (3 * i + 5) % 16
            else:
                f = c ^ (b | (~d & 0xFFFFFFFF))
                g = (7 * i) % 16
            f = (f + a + k[i] + m[g]) & 0xFFFFFFFF
            a, d, c, b = d, c, b, (b + ((f << s[i]) | (f >> (32 - s[i])))) & 0xFFFFFFFF
        a0 = (a0 + a) & 0xFFFFFFFF
        b0 = (b0 + b) & 0xFFFFFFFF
        c0 = (c0 + c) & 0xFFFFFFFF
        d0 = (d0 + d) & 0xFFFFFFFF
    return struct.pack("<4I", a0, b0, c0, d0)


th_SBOX_HEX = (
    "637c777bf26b6fc53001672bfed7ab76ca82c97dfa5947f0add4a2af9ca472c0"
    "b7fd9326363ff7cc34a5e5f171d8311504c723c31896059a071280e2eb27b275"
    "09832c1a1b6e5aa0523bd6b329e32f8453d100ed20fcb15b6acbbe394a4c58cf"
    "d0efaafb434d338545f9027f503c9fa851a3408f929d38f5bcb6da2110fff3d2"
    "cd0c13ec5f974417c4a77e3d645d197360814fdc222a908846eeb814de5e0bdb"
    "e0323a0a4906245cc2d3ac629195e479e7c8376d8dd54ea96c56f4ea657aae08"
    "ba78252e1ca6b4c6e8dd741f4bbd8b8a703eb5664803f60e613557b986c11d9e"
    "e1f8981169d98e949b1e87e9ce5528df8ca1890dbfe6426841992d0fb054bb16"
)


th_SBOX = [int(th_SBOX_HEX[i:i + 2], 16) for i in range(0, 512, 2)]


th_INV = [0] * 256


def th_gmul(a, b):
    p = 0
    for _ in range(8):
        if b & 1:
            p ^= a
        hi = a & 0x80
        a = (a << 1) & 0xFF
        if hi:
            a ^= 0x1B
        b >>= 1
    return p


th_M9 = [th_gmul(x, 9) for x in range(256)]


th_M11 = [th_gmul(x, 11) for x in range(256)]


th_M13 = [th_gmul(x, 13) for x in range(256)]


th_M14 = [th_gmul(x, 14) for x in range(256)]


def th_round_keys(key):
    """AES-256 密钥扩展, 返回 15 组 16 字节轮密钥。"""
    nk, nr = 8, 14
    w = [[key[4 * i + j] for j in range(4)] for i in range(nk)]
    rcon = 1
    for i in range(nk, 4 * (nr + 1)):
        t = list(w[i - 1])
        if i % nk == 0:
            t = t[1:] + t[:1]
            t = [th_SBOX[x] for x in t]
            t[0] ^= rcon
            rcon = (rcon << 1) ^ 0x1B if rcon & 0x80 else rcon << 1
        elif i % nk == 4:
            t = [th_SBOX[x] for x in t]
        w.append([w[i - nk][j] ^ t[j] for j in range(4)])
    rks = []
    for r in range(nr + 1):
        k = []
        for c in range(4):
            k.extend(w[4 * r + c])
        rks.append(k)
    return rks


th_RS = (0, 13, 10, 7, 4, 1, 14, 11, 8, 5, 2, 15, 12, 9, 6, 3)


def th_decrypt_block(blk, rks):
    s = [blk[i] ^ rks[14][i] for i in range(16)]
    for rnd in range(13, 0, -1):
        t = [th_INV[s[i]] for i in th_RS]
        t = [t[i] ^ rks[rnd][i] for i in range(16)]
        o = [0] * 16
        for c in range(4):
            a0, a1, a2, a3 = t[4 * c], t[4 * c + 1], t[4 * c + 2], t[4 * c + 3]
            o[4 * c] = th_M14[a0] ^ th_M11[a1] ^ th_M13[a2] ^ th_M9[a3]
            o[4 * c + 1] = th_M9[a0] ^ th_M14[a1] ^ th_M11[a2] ^ th_M13[a3]
            o[4 * c + 2] = th_M13[a0] ^ th_M9[a1] ^ th_M14[a2] ^ th_M11[a3]
            o[4 * c + 3] = th_M11[a0] ^ th_M13[a1] ^ th_M9[a2] ^ th_M14[a3]
        s = o
    t = [th_INV[s[i]] for i in th_RS]
    return [t[i] ^ rks[0][i] for i in range(16)]


def th_aes_cbc_decrypt(key, iv, data):
    rks = th_round_keys(list(key))
    out = []
    prev = list(iv)
    for off in range(0, len(data) - 15, 16):
        blk = list(data[off:off + 16])
        dec = th_decrypt_block(blk, rks)
        out.extend([dec[j] ^ prev[j] for j in range(16)])
        prev = blk
    if out:
        pad = out[-1]
        if 1 <= pad <= 16:
            out = out[:-pad]
    try:
        return bytes(bytearray(out))
    except Exception:
        return b"".join([chr(x) for x in out])


def th_evp_bytes_to_key(pw, salt, need=48):
    """EVP_BytesToKey(MD5, 1 round) -- 与 CryptoJS 口令模式一致。"""
    d = b""
    prev = b""
    while len(d) < need:
        prev = th_md5(prev + pw + salt)
        d += prev
    return d[:need]


class th_Relay(object):
    """极简本地 HTTP 服务, 用于把 m3u8 里的相对分片绝对化。"""

    def __init__(self, spider):
        self.spider = spider
        self.sock = None
        self.port = 0
        self._lock = threading.Lock()

    def ensure(self):
        if self.port:
            return self.port
        with self._lock:
            if self.port:
                return self.port
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            s.bind(("127.0.0.1", 0))
            s.listen(32)
            self.sock = s
            self.port = s.getsockname()[1]
            t = threading.Thread(target=self._loop)
            t.setDaemon(True)
            t.start()
            return self.port

    def _loop(self):
        while True:
            try:
                conn, _ = self.sock.accept()
            except Exception:
                return
            try:
                th = threading.Thread(target=self._handle, args=(conn,))
                th.setDaemon(True)
                th.start()
            except Exception:
                try:
                    conn.close()
                except Exception:
                    pass

    def _handle(self, conn):
        try:
            conn.settimeout(20)
            raw = b""
            while b"\r\n\r\n" not in raw and len(raw) < 65536:
                chunk = conn.recv(4096)
                if not chunk:
                    break
                raw += chunk
            first = raw.split(b"\r\n")[0].decode("latin-1")
            parts = first.split(" ")
            target = parts[1] if len(parts) > 1 else "/"
            body, mime, code = self.spider._relay_dispatch(target)
            head = "HTTP/1.1 %d OK\r\nContent-Type: %s\r\n" \
                   "Content-Length: %d\r\nAccess-Control-Allow-Origin: *\r\n" \
                   "Connection: close\r\n\r\n" % (code, mime, len(body))
            conn.sendall(th_to_bytes(head) + body)
        except Exception:
            pass
        finally:
            try:
                conn.close()
            except Exception:
                pass


class ThSpider(object):

    HOST = "https://theporny.com"
    APP = "theporny.com"
    VER = "260901"
    PASS = b"xxx"

    GATES = [
        "https://v2.cdn199.com",
        "https://v2.kekecdn.net",
        "https://v2.luchu.org",
        "https://v2.madou.ws",
        "https://v2.papapa.biz",
        "https://v2.tianmtv.com",
    ]

    UA = ("Mozilla/5.0 (Linux; Android 13; SM-S918B) AppleWebKit/537.36 "
          "(KHTML, like Gecko) Chrome/122.0.0.0 Mobile Safari/537.36")

    # 实测有独立数据返回的分类 (type 值由站点前端硬编码, 已逐个核对)
    CATS = [
        ("hot", u"热门"),
        ("recent", u"最近更新"),
        ("high", u"高清"),
        ("japan", u"日本AV"),
        ("west", u"欧美风尚"),
        ("torture", u"重口味"),
        ("swag", u"台湾SWAG"),
        ("banana", u"汝工作室"),
        ("pissvids", u"欧美VIP"),
        ("home_91_8", u"91精选"),
        ("home_vip_8", u"国产制片厂"),
        ("home_hot_8", u"国产自拍"),
        ("home_japan_8", u"日本精选"),
        ("home_west_8", u"欧美精选"),
        ("home_torture_8", u"重口精选"),
        ("home_high_8", u"站长推荐"),
        ("home_swag_8", u"SWAG全辑"),
        ("home_banana_8", u"汝工作室精选"),
        ("home_pissvids_8", u"欧美VIP精选"),
    ]

    def __init__(self):
        self.s = None
        self.session = None
        self.sess = None
        self.extend = {}
        self.base = self.GATES[0]
        self.gate_idx = 0
        self.interval = 1.0
        self.img_relay = False
        self.use_proxy = True
        self._last_req = 0.0
        self._relay = th_Relay(self)
        self._cache = {}
        self._req_lock = threading.Lock()

    # -------------------------------------------------- 生命周期

    def getDependence(self):
        return []

    def init(self, extend=""):
        self.extend = self._parse_ext(extend)
        if self.extend.get("base"):
            b = str(self.extend["base"]).strip().rstrip("/")
            if not b.startswith("http"):
                b = "https://" + b
            self.base = b
        try:
            self.interval = float(self.extend.get("interval", 1.0))
        except Exception:
            self.interval = 1.0
        if self.interval < 0:
            self.interval = 0.0
        self.img_relay = str(self.extend.get("img", "direct")).lower() == "relay"
        self.use_proxy = str(self.extend.get("proxy", "1")).lower() not in ("0", "false", "no")
        self._build_session()

    def _parse_ext(self, extend):
        if isinstance(extend, dict):
            return dict(extend)
        d = {}
        if isinstance(extend, (list, tuple)) and extend:
            extend = extend[0]
        if not isinstance(extend, th_text_type):
            return d
        s = extend.strip()
        if not s:
            return d
        if s.startswith("{"):
            try:
                v = json.loads(s)
                if isinstance(v, dict):
                    return v
            except Exception:
                return d
        for part in s.split("|"):
            part = part.strip()
            if not part:
                continue
            if part.startswith("http") and "base" not in d:
                d["base"] = part
            elif "=" in part:
                k, v = part.split("=", 1)
                d[k.strip()] = v.strip()
        return d

    def _build_session(self):
        if requests is None:
            self.s = self.session = self.sess = None
            return
        try:
            s = requests.Session()
            s.headers.update(self._headers())
            self.s = self.session = self.sess = s
        except Exception:
            self.s = self.session = self.sess = None

    def _headers(self):
        return {
            "User-Agent": self.UA,
            "Content-Type": "application/json",
            "Accept": "application/json, text/plain, */*",
            "Origin": self.HOST,
            "Referer": self.HOST + "/",
        }

    def destroy(self):
        self._cache = {}
        return None

    def manualVideoCheck(self):
        return False

    def action(self, action):
        return {}

    def isVideoFormat(self, url):
        if not url:
            return False
        u = str(url).lower()
        for k in (".m3u8", ".mp4", ".flv", ".avi", ".mkv", ".ts"):
            if k in u:
                return True
        return False

    # -------------------------------------------------- 网络

    def _throttle(self):
        if self.interval <= 0:
            return
        with self._req_lock:
            gap = time.time() - self._last_req
            if gap < self.interval:
                time.sleep(self.interval - gap)
            self._last_req = time.time()

    def _post(self, path, tries=3):
        body = {
            "url": path,
            "app": self.APP,
            "version": self.VER,
            "deviceInfo": {},
            "uuid": "novalue",
            "theLink": "novaluenull",
            "isStandalone": False,
        }
        payload = json.dumps(body)
        last = None
        for i in range(tries):
            base = self.GATES[(self.gate_idx + i) % len(self.GATES)]
            try:
                self._throttle()
                txt = self._http_post(base + "/js", payload)
                if not txt:
                    continue
                try:
                    obj = json.loads(txt)
                except Exception:
                    continue
                if isinstance(obj, dict) and "r" in obj:
                    self.gate_idx = (self.gate_idx + i) % len(self.GATES)
                    return self._decrypt(obj["r"])
                if isinstance(obj, dict) and obj.get("blocked"):
                    last = "blocked"
                    continue
                return obj
            except Exception as e:
                last = e
                continue
        if last is not None:
            return None
        return None

    def _http_post(self, url, payload):
        data = th_to_bytes(payload)
        if self.s is not None:
            r = self.s.post(url, data=data, timeout=25)
            if r.status_code != 200:
                raise IOError("http %s" % r.status_code)
            return th_to_text(r.content)
        req = Request(url, data=data, headers=self._headers())
        resp = urlopen(req, timeout=25)
        return th_to_text(resp.read())

    def _get(self, url, referer=None, tries=2):
        """取原始文件 (m3u8 / 图片)。"""
        for i in range(tries):
            try:
                self._throttle()
                hdr = {"User-Agent": self.UA}
                if referer:
                    hdr["Referer"] = referer
                if self.s is not None:
                    r = self.s.get(url, headers=hdr, timeout=25)
                    if r.status_code != 200:
                        raise IOError("http %s" % r.status_code)
                    return r.content
                req = Request(url, headers=hdr)
                return urlopen(req, timeout=25).read()
            except Exception as e:
                # 有些 CDN 会给出偏大的 Content-Length, 读半截报错但数据已到手
                part = getattr(e, "partial", None)
                if part:
                    return part
                if i == tries - 1:
                    return None
        return None

    def _decrypt(self, raw):
        try:
            b = base64.b64decode(th_to_bytes(raw))
        except (binascii.Error, ValueError):
            return None
        if not b.startswith(b"Salted__") or len(b) < 32:
            try:
                return json.loads(th_to_text(b))
            except Exception:
                return None
        salt = b[8:16]
        ct = b[16:]
        material = th_evp_bytes_to_key(self.PASS, salt, 48)
        pt = th_aes_cbc_decrypt(material[:32], material[32:48], ct)
        try:
            return json.loads(th_to_text(pt))
        except Exception:
            return None

    # -------------------------------------------------- 数据整形

    def _pic(self, vid, item=None):
        thumbs = []
        if isinstance(item, dict):
            thumbs = item.get("thumbnails") or item.get("thumbNails") or []
        if thumbs:
            pic = self._fix_url(thumbs[0])
        else:
            pic = "https://tp.helloye.com/%s.jpg" % vid
        if self.img_relay:
            return self._relay_url("img", pic)
        return pic

    def _fix_url(self, u):
        if not u:
            return ""
        u = th_to_text(u).strip()
        if u.startswith("//"):
            return "https:" + u
        if u.startswith("http"):
            return u
        return urljoin(self.HOST + "/", u)

    # 未成年条目一律不进列表 (年龄 <18 的直接丢; 明确写 18/19 岁的不误杀)
    _AGE_RE = re.compile(r"(\d{1,2})\s*岁")

    _MINOR_WORDS = (u"未成年", u"幼女", u"女童", u"小学生", u"初中生", u"初一", u"初二",
                    u"初三", u"儿童色情", u"萝莉幼", u"萝莉妹")

    def _is_minor(self, title):
        t = th_to_text(title or "")
        if not t:
            return False
        for m in self._AGE_RE.finditer(t):
            try:
                if int(m.group(1)) < 18:
                    return True
            except Exception:
                pass
        for w in self._MINOR_WORDS:
            if w in t:
                return True
        return False

    def _video_item(self, v):
        try:
            vid = th_to_text(v.get("id") or v.get("vId") or "")
            name = th_to_text(v.get("title") or "")
            if not name:
                name = th_to_text(v.get("title_en") or vid)
            if self._is_minor(name) or self._is_minor(th_to_text(v.get("title_en") or "")):
                return None
            return {
                "vod_id": vid,
                "vod_name": name,
                "vod_pic": self._pic(vid, v),
                "vod_remarks": th_to_text(v.get("size") or v.get("durationStr") or ""),
            }
        except Exception:
            return None

    def _unwrap(self, data):
        """兼容 服务端可能返回 {list:[...]} 或 裸数组。"""
        if isinstance(data, dict):
            for k in ("list", "videos", "data", "sevenVideos", "result"):
                if isinstance(data.get(k), list):
                    return data[k]
            return []
        if isinstance(data, list):
            return data
        return []

    # -------------------------------------------------- 13 接口

    def homeContent(self, filter=None):
        cats = [{"type_id": t, "type_name": n} for t, n in self.CATS]
        return {"class": cats, "filters": {}}

    def homeVideoContent(self):
        lst = []
        for t, _n in self.CATS[:4]:
            for it in self._list(t, 1):
                lst.append(it)
        return {"list": lst}

    def categoryContent(self, tid, pg=1, filter=None, extend=None):
        tid = th_to_text(tid or self.CATS[0][0])
        try:
            pg = int(str(pg))
        except Exception:
            pg = 1
        if pg < 1:
            pg = 1
        lst = self._list(tid, pg)
        return {"list": lst, "page": pg, "pagecount": pg + 1 if lst else pg,
                "limit": 24, "total": len(lst)}

    def _list(self, tid, pg):
        data = self._post("/sevenVideos?page=%d&type=%s" % (pg, tid))
        raw = self._unwrap(data)
        out = []
        seen = set()
        for v in raw:
            if not isinstance(v, dict):
                continue
            it = self._video_item(v)
            if not it or not it["vod_id"]:
                continue
            if it["vod_id"] in seen:
                continue
            seen.add(it["vod_id"])
            out.append(it)
        return out

    def detailContent(self, ids):
        vid = ids[0] if isinstance(ids, (list, tuple)) and ids else ids
        vid = th_to_text(vid or "")
        vid = vid.split("|")[0].split("$")[0]
        if not vid:
            return {"list": []}
        d = self._detail(vid)
        if not d:
            return {"list": []}
        name = th_to_text(d.get("title") or d.get("title_en") or vid)
        if self._is_minor(name) or self._is_minor(th_to_text(d.get("title_en") or "")):
            return {"list": []}
        pics = d.get("thumbnails") or []
        pic = self._pic(vid, d) if pics else "https://tp.helloye.com/%s.jpg" % vid
        lines = d.get("m3u8s") or []
        if not lines and d.get("m3u8"):
            lines = [d["m3u8"]]
        froms = []
        urls = []
        if len(lines) > 1:
            for i, u in enumerate(lines):
                froms.append(u"线路%d" % (i + 1))
                urls.append(u"正片$%s" % vid)
        else:
            froms.append(u"theporny")
            urls.append(u"正片$%s" % vid)
        cont = u"片名: %s\n主演/来源: %s\n时长: %s\n大小: %s\n播放: %s\n时间: %s" % (
            name,
            th_to_text(d.get("user") or ""),
            th_to_text(d.get("durationStr") or ""),
            th_to_text(d.get("size") or ""),
            th_to_text(d.get("views") or ""),
            th_to_text(d.get("time") or ""),
        )
        return {"list": [{
            "vod_id": vid,
            "vod_name": name,
            "vod_pic": pic,
            "vod_content": cont,
            "vod_play_from": "$$$".join(froms),
            "vod_play_url": "$$$".join(urls),
        }]}

    def _detail(self, vid, ttl=120):
        now = time.time()
        c = self._cache.get(vid)
        if c and now - c[0] < ttl:
            return c[1]
        d = self._post("/sevenVideos/" + quote(vid))
        if isinstance(d, dict) and (d.get("m3u8s") or d.get("title")):
            self._cache[vid] = (now, d)
            return d
        return d if isinstance(d, dict) else None

    def searchContent(self, key, quick=False, pg="1"):
        key = th_to_text(key or "").strip()
        try:
            pg = int(str(pg))
        except Exception:
            pg = 1
        if pg < 1:
            pg = 1
        if not key:
            return {"list": [], "page": pg, "pagecount": pg}
        # 实测: /sevenVideos/s 才认页码; /searchSevenVideos 只回最新一批, 翻页无效
        data = self._post("/sevenVideos/s?page=%d&q=%s&sortBy=time" % (pg, quote(key)))
        raw = self._unwrap(data)
        if not raw:
            data = self._post("/searchSevenVideos?page=%d&keywords=%s" % (pg, quote(key)))
            raw = self._unwrap(data)
        out = []
        seen = set()
        for v in raw:
            if not isinstance(v, dict):
                continue
            it = self._video_item(v)
            if not it or not it["vod_id"] or it["vod_id"] in seen:
                continue
            seen.add(it["vod_id"])
            out.append(it)
        return {"list": out, "page": pg, "pagecount": pg + 1 if out else pg, "limit": 24,
                "total": len(out)}

    def playerContent(self, flag, ids, vipFlags=None):
        vid = ids[0] if isinstance(ids, (list, tuple)) and ids else ids
        vid = th_to_text(vid or "").split("$")[-1].split("|")[0]
        url = self._play_url(vid)
        header = {
            "User-Agent": self.UA,
            "Referer": self.HOST + "/",
            "Origin": self.HOST,
        }
        if not url:
            return {"parse": 0, "jx": 0, "playUrl": "", "url": "", "header": header}
        if self.use_proxy:
            return {"parse": 0, "jx": 0, "playUrl": "", "url": self._relay_url("m3u8", url),
                    "header": header, "format": "application/x-mpegURL"}
        return {"parse": 0, "jx": 0, "playUrl": "", "url": url,
                "header": header, "format": "application/x-mpegURL"}

    def _play_url(self, vid):
        d = self._detail(vid, ttl=60)
        if not d:
            return ""
        lines = d.get("m3u8s") or []
        if not lines and d.get("m3u8"):
            lines = [d["m3u8"]]
        for u in lines:
            u = self._fix_url(u)
            if u:
                return u
        return ""

    # -------------------------------------------------- 本地中转

    def _relay_url(self, kind, target):
        try:
            port = self._relay.ensure()
        except Exception:
            return target
        raw = base64.b64encode(th_to_bytes(target))
        raw = raw.replace(b"+", b"-").replace(b"/", b"_").rstrip(b"=")
        return "http://127.0.0.1:%d/%s?u=%s" % (port, kind, th_to_text(raw))

    def _relay_dispatch(self, target):
        try:
            q = target.split("?", 1)[1] if "?" in target else ""
            kind = "m3u8"
            if target.startswith("/img"):
                kind = "img"
            val = ""
            for kv in q.split("&"):
                if kv.startswith("u="):
                    val = unquote(kv[2:])
                    break
            if not val:
                return b"no url", "text/plain", 400
            pad = "=" * (-len(val) % 4)
            real = th_to_text(base64.b64decode(th_to_bytes(val.replace("-", "+").replace("_", "/") + pad)))
            if kind == "img":
                data = self._get(real, referer=self.HOST + "/")
                if not data:
                    return b"", "image/jpeg", 404
                mime = "image/jpeg"
                if data[:8].startswith(b"\x89PNG"):
                    mime = "image/png"
                elif data[:4] == b"RIFF":
                    mime = "image/webp"
                return data, mime, 200
            raw = self._get(real, referer=self.HOST + "/")
            if not raw:
                return b"", "application/vnd.apple.mpegurl", 502
            clean = self._clean_m3u8(th_to_text(raw), real)
            return th_to_bytes(clean), "application/vnd.apple.mpegurl", 200
        except Exception:
            return b"", "application/vnd.apple.mpegurl", 500

    def _clean_m3u8(self, text, base):
        out = []
        for line in text.splitlines():
            s = line.strip()
            if not s:
                out.append(line)
                continue
            if s.startswith("#"):
                # 只动 #EXT-X-KEY / #EXT-X-MAP 里的 URI, 其余控制标签一律原样保留
                if "URI=" in s:
                    s = re.sub(r'URI="([^"]+)"',
                               lambda m: 'URI="%s"' % urljoin(base, m.group(1)), s)
                out.append(s)
                continue
            out.append(urljoin(base, s))
        return "\n".join(out)

    def localProxy(self, param):
        try:
            if isinstance(param, th_text_type):
                try:
                    param = json.loads(param)
                except Exception:
                    param = {}
            if not isinstance(param, dict):
                param = {}
            target = param.get("url") or param.get("path") or ""
            if not target:
                return [404, "text/plain", b"Not Found", {}]
            body, mime, code = self._relay_dispatch(th_to_text(target))
            return [code, mime, body, {"Access-Control-Allow-Origin": "*"}]
        except Exception:
            return [500, "text/plain", b"error", {}]


# ======================================================================
# 模块：OgSpider（由 tvtool 合并，来源：ogfap）
# ======================================================================

try:
    import json
except Exception:
    json = None
try:
    import time
except Exception:
    time = None


class OgSpider(_BaseSpider):
    API = "https://apin.ogfap.com/v2"
    CDN = "https://xcdn.tv/cdn/production/media"
    SHARD = "0312"            # 实测所有视频同一生产分片

    VIDS_PER_CARD = 100       # 每个合集约 100 条
    CARDS_PER_PAGE = 12       # 分类页每页展示多少张"合集"卡
    SEP = "::"

    UA = ("Mozilla/5.0 (Linux; Android 13; 2201122C) AppleWebKit/537.36 "
          "(KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36")

    # 标签即分类
    TAGS = [
        ("🔥 热门", "porn"), ("素人 Amateur", "amateur"), ("青春 Teen", "teen"),
        ("TikTok", "xxxtik"), ("美乳 Tits", "tits"), ("Boobs", "boobs"),
        ("巨乳 HugeTits", "huge-tits"), ("大奶 BigTits", "big-tits"), ("美臀 BigAss", "big-ass"),
        ("翘臀 Ass", "ass"), ("后入 Doggystyle", "doggystyle"), ("口交 Blowjob", "blowjob"),
        ("金发 Blonde", "blonde"), ("褐发 Brunette", "brunette"), ("可爱 Cute", "cute"),
        ("小只马 Petite", "petite"), ("Pussy", "pussy"), ("POV", "pov"),
        ("户外 Public", "public"), ("自拍 Homemade", "homemade"), ("露出 Flashing", "flashing"),
        ("真实少女 RealGirls", "realgirls"), ("BBC", "bbc"), ("大屌 BigDick", "big-dick"),
        ("颜射 Cumshot", "cumshot"), ("性感 Sexy", "sexy"), ("Babe", "babe"), ("Sex", "sex"),
    ]

    def getName(self):
        return "OGFAP"

    def getDependence(self):
        return []

    def isVideoFormat(self, url):
        return ".mp4" in url or ".m3u8" in url

    def manualVideoCheck(self):
        return False

    def destroy(self):
        return ""

    def liveContent(self, url):
        return ""

    def action(self, action):
        return ""

    def localProxy(self, param):
        return [200, "text/plain", ""]

    # ------------------------------------------------------------------ init
    def init(self, extend=""):
        self.headers = {
            "User-Agent": self.UA,
            "Accept": "application/json",
            "Origin": "https://ogfap.com",
            "Referer": "https://ogfap.com/",
        }

    # --------------------------------------------------------------- net
    def _api(self, path, retries=1, timeout=8):
        for attempt in range(retries + 1):
            try:
                r = self.fetch(self.API + path, headers=self.headers, timeout=timeout)
                txt = ""
                if isinstance(r, str):
                    txt = r
                elif hasattr(r, "text") and r.text:
                    txt = r.text
                elif hasattr(r, "content") and r.content:
                    txt = r.content.decode("utf-8", "ignore")

                if txt:
                    return json.loads(txt)
            except Exception as e:
                pass
            if attempt < retries:
                time.sleep(0.3)
        return None

    def _posts(self, tag, limit, cursor=""):
        tag = (tag or "").strip().lower().replace(" ", "-")
        path = "/post/by-tag-random?cursor=%s&limit=%d&key=&tag=%s" % (cursor, limit, tag)
        j = self._api(path)
        if isinstance(j, dict) and isinstance(j.get("posts"), list):
            return j["posts"]
        return []

    # --------------------------------------------------------------- urls
    def _stream(self, uid):
        return "%s/%s/%s/master.m3u8" % (self.CDN, self.SHARD, uid)

    def _preview(self, uid):
        return "%s/%s/%s/preview.mp4" % (self.CDN, self.SHARD, uid)

    def _thumb(self, uid):
        return "%s/%s/%s/thumbnail.webp" % (self.CDN, self.SHARD, uid)

    def _clean(self, s):
        s = (s or "").replace("#", " ").replace("$", " ").replace("\n", " ").replace("\r", " ")
        return s.strip()

    def _label(self, slug):
        for n, s in self.TAGS:
            if s == slug:
                return n
        return slug

    def _style(self):
        return {"type": "rect", "ratio": 0.75}

    def _pack(self, tag, k):
        return self.SEP.join([tag, str(k)])

    # --------------------------------------------------------------- home
    def homeContent(self, filter):
        classes = [{"type_id": s, "type_name": n} for n, s in self.TAGS]
        result = {"class": classes, "filters": {}}
        try:
            result["list"] = self.homeVideoContent().get("list", [])
        except Exception:
            result["list"] = []
        return result

    def homeVideoContent(self):
        # 优化核心：首页绝不能循环拉取12次API导致超时卡死。
        # 这里一次请求默认拉取热门标签的封面，快速填充首页，瞬间秒开！
        cards = []
        try:
            first_slug = self.TAGS[0][1]
            covers = self._posts(first_slug, 12)
            for i, (n, s) in enumerate(self.TAGS[:12]):
                pic = self._thumb(covers[i]["uid"]) if (covers and i < len(covers)) else ""
                cards.append({
                    "vod_id": self._pack(s, 0),
                    "vod_name": n,
                    "vod_pic": pic,
                    "vod_remarks": "刷短视频 · 约%d条" % self.VIDS_PER_CARD,
                    "vod_tag": "",
                    "style": self._style(),
                })
        except Exception:
            pass
        return {"list": cards}

    # --------------------------------------------------------------- category
    def _cards(self, tag, pg):
        start = (pg - 1) * self.CARDS_PER_PAGE
        covers = self._posts(tag, self.CARDS_PER_PAGE)
        cards = []
        label = self._label(tag)
        for i in range(self.CARDS_PER_PAGE):
            k = start + i
            pic = self._thumb(covers[i]["uid"]) if (covers and i < len(covers)) else ""
            cards.append({
                "vod_id": self._pack(tag, k),
                "vod_name": "%s 第%d辑" % (label, k + 1),
                "vod_pic": pic,
                "vod_remarks": "刷短视频 · 约%d条" % self.VIDS_PER_CARD,
                "vod_tag": "",
                "style": self._style(),
            })
        return cards

    def categoryContent(self, tid, pg, filter, extend):
        try:
            pg = int(pg or 1)
        except Exception:
            pg = 1
        cards = self._cards(str(tid), pg)
        return {
            "list": cards,
            "page": pg,
            "pagecount": 99,
            "limit": self.CARDS_PER_PAGE,
            "total": 99 * self.CARDS_PER_PAGE,
        }

    # --------------------------------------------------------------- detail
    def detailContent(self, ids):
        vid = ids[0]
        parts = vid.split(self.SEP)
        tag = parts[0]
        label = self._label(tag)
        posts = self._posts(tag, self.VIDS_PER_CARD)

        eps, seen, first_pic = [], set(), ""
        for p in posts:
            uid = p.get("uid")
            if not uid or uid in seen:
                continue
            seen.add(uid)
            if not first_pic:
                first_pic = self._thumb(uid)
            title = self._clean(p.get("description", "")) or uid
            eps.append("%03d. %s$%s" % (len(eps) + 1, title[:24], uid))
        if not eps:
            eps = ["暂无$"]

        vod = {
            "vod_id": vid,
            "vod_name": "%s 合集" % label,
            "vod_pic": first_pic,
            "vod_remarks": "共 %d 条短视频" % len(eps),
            "vod_content": "逐集/下一集连续观看，共 %d 条竖屏短视频。" % len(eps),
            "vod_play_from": "OGFAP",
            "vod_play_url": "#".join(eps),
        }
        return {"list": [vod]}

    # --------------------------------------------------------------- search
    def searchContent(self, key, quick, pg="1"):
        try:
            pg = int(pg or 1)
        except Exception:
            pg = 1
        slug = (key or "").strip().lower().replace(" ", "-")
        cards = self._cards(slug, pg)
        return {
            "list": cards,
            "page": pg,
            "pagecount": 99,
            "limit": self.CARDS_PER_PAGE,
            "total": 99 * self.CARDS_PER_PAGE,
        }

    # --------------------------------------------------------------- player
    def playerContent(self, flag, id, vipFlags):
        # 兼容性最好的是直接传标准 dict
        hdr = {"User-Agent": self.UA}
        if not id:
            return {"parse": 0, "url": "", "header": hdr}
        if id.startswith("http"):
            return {"parse": 0, "url": id, "header": hdr}
        # uid 返回 master.m3u8 有声正片
        return {"parse": 0, "url": self._stream(id), "header": hdr}


# ======================================================================
# 模块：IsSpider（由 tvtool 合并，来源：iSese影库）
# ======================================================================

try:
    import html as _html
except Exception:
    _html = None
try:
    import requests as _requests
except Exception:
    _requests = _REQ_SHIM
try:
    import json
except Exception:
    json = None
try:
    import re
except Exception:
    re = None


class IsSpider:
    def __init__(self):
        self.site = "https://830556.iseseav101.buzz"
        self.name = "iSese影库"
        self.header = {
            "User-Agent": "Mozilla/5.0 (Linux; Android 13; SM-S9080) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36",
            "Referer": self.site,
            "Accept-Language": "zh-CN,zh;q=0.9",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        }
        self.s = self.session = self.sess = _requests.Session() if _requests else None
        self._extend = {}
        self._home = None

    def getDependence(self):
        return []

    def manualVideoCheck(self):
        return False

    def isVideoFormat(self, url):
        if not url:
            return False
        u = str(url).lower()
        return u.endswith((".m3u8", ".mp4", ".flv", ".mkv", ".ts", ".avi")) or "m3u8" in u

    def destroy(self):
        pass

    def action(self, action):
        return {}

    def _get(self, url, referer=None):
        h = dict(self.header)
        if referer:
            h["Referer"] = referer
        if self.s is not None:
            try:
                r = self.s.get(url, headers=h, timeout=12, allow_redirects=True, verify=False)
                if r.status_code < 400:
                    return r.text
            except Exception:
                pass
        try:
            import urllib.request
            import ssl
            req = urllib.request.Request(url, headers=h)
            ctx = ssl.create_default_context()
            ctx.check_hostname = False
            ctx.verify_mode = ssl.CERT_NONE
            with urllib.request.urlopen(req, timeout=12, context=ctx) as resp:
                return resp.read().decode("utf-8", "ignore")
        except Exception:
            return ""

    def _u(self, u):
        if not u:
            return u
        u = u.strip()
        if u.startswith("//"):
            return "https:" + u
        if u.startswith("http"):
            return u
        if u.startswith("/"):
            m = re.match(r"(https?://[^/]+)", self.site)
            return (m.group(1) if m else self.site) + u
        return self.site.rstrip("/") + "/" + u.lstrip("/")

    def _extract_player(self, html):
        start = html.find('var player_aaaa=')
        if start == -1:
            start = html.find('var player_aaaa =')
        if start == -1:
            return None
        start = html.find('{', start)
        if start == -1:
            return None
        brace_count = 0
        in_string = False
        escape = False
        for i in range(start, len(html)):
            ch = html[i]
            if escape:
                escape = False
                continue
            if ch == '\\':
                escape = True
                continue
            if ch == '"' and not in_string:
                in_string = True
            elif ch == '"' and in_string:
                in_string = False
            elif ch == '{' and not in_string:
                brace_count += 1
            elif ch == '}' and not in_string:
                brace_count -= 1
                if brace_count == 0:
                    try:
                        return json.loads(html[start:i+1])
                    except Exception:
                        return None
        return None

    def _cats(self):
        if self._home is None:
            self._home = self._get(self.site)
        html = self._home
        out = []
        seen = set()
        pat1 = r'<a[^>]+href="(/aise/index\.php/vod/type/id/(\d+)\.html)"[^>]*>.*?<span[^>]*class="name"[^>]*>([^<]+)</span>'
        for m in re.finditer(pat1, html, re.S):
            href, cid, name = m.group(1), m.group(2), _html.unescape(m.group(3).strip())
            if not name or name in seen or any(w in name for w in ("首页","登录","注册","会员","充值","APP","下载","搜索","排行","最新","热门","专题","资讯","留言","求片","全部")):
                continue
            seen.add(name)
            out.append({"type_id": self._u(href), "type_name": name})
        if not out:
            pat2 = r'<a[^>]+href="(/aise/index\.php/vod/type/id/(\d+)\.html)"[^>]*>([^<]{1,12})</a>'
            for m in re.finditer(pat2, html, re.S):
                href, cid, name = m.group(1), m.group(2), _html.unescape(m.group(3).strip())
                if not name or name in seen or any(w in name for w in ("首页","登录","注册","会员","充值","APP","下载","搜索","排行","最新","热门","专题","资讯","留言","求片","全部")):
                    continue
                seen.add(name)
                out.append({"type_id": self._u(href), "type_name": name})
        if not out:
            fallback = [("26", "国产乱伦"), ("27", "网曝黑料"), ("28", "自拍偷拍"), ("29", "国产传媒"),
                       ("30", "国产精品"), ("31", "探花精品"), ("32", "网红主播"), ("33", "AI换脸"),
                       ("34", "同性恋"), ("35", "3D动漫"), ("36", "欧美精品"), ("37", "韩国主播")]
            for cid, cname in fallback:
                if cname not in seen:
                    seen.add(cname)
                    out.append({"type_id": self.site + "/aise/index.php/vod/type/id/%s.html" % cid, "type_name": cname})
        return out

    def _items(self, html, skip=0):
        out = []
        seen = set()
        if not html:
            return out

        def _extract(block_html):
            _out = []
            for bm in re.finditer(r'<li[^>]*>([\s\S]{20,5000}?)</li>', block_html, re.S):
                block = bm.group(1)
                hm = re.search(r'href="(/aise/index\.php/vod/play/id/\d+/sid/\d+/nid/\d+\.html)"', block)
                if not hm:
                    hm = re.search(r'href="(/aise/index\.php/vod/play/[^"]+)"', block)
                    if not hm:
                        continue
                vid = self._u(hm.group(1))
                pic = ""
                im = re.search(r'<img[^>]+data-original="([^"]+)"', block)
                if im:
                    pic = self._u(im.group(1))
                else:
                    im = re.search(r'<img[^>]+src="([^"]+)"', block)
                    if im:
                        pic = self._u(im.group(1))
                title = ""
                tm = re.search(r'<h5[^>]*>.*?<a[^>]*>([^<]{2,120})</a>.*?</h5>', block, re.S)
                if tm:
                    title = _html.unescape(tm.group(1)).strip()
                else:
                    tm = re.search(r'(?:title|alt)="([^"]{2,120})"', block)
                    if tm:
                        title = _html.unescape(tm.group(1)).strip()
                if not title:
                    continue
                if vid in seen:
                    continue
                seen.add(vid)
                remarks = ""
                rm = re.search(r'<p[^>]*class="vodtitle"[^>]*>([\s\S]{2,200}?)</p>', block, re.S)
                if rm:
                    remarks = re.sub(r"<[^>]+>", "", rm.group(1)).strip()
                    remarks = remarks.replace("\n", " ").replace("\t", " ")
                    remarks = " ".join(remarks.split())
                _out.append({
                    "vod_id": vid,
                    "vod_name": title,
                    "vod_pic": pic,
                    "vod_remarks": remarks,
                })
            return _out

        if skip > 0:
            ul_matches = list(re.finditer(r'<ul[^>]*>[\s\S]*?</ul>', html, re.S))
            has_video_ul = False
            for um in ul_matches:
                ul_html = um.group(0)
                if re.search(r'/aise/index\.php/vod/play/', ul_html):
                    has_video_ul = True
                    block_results = _extract(ul_html)
                    if len(block_results) > skip:
                        out.extend(block_results[skip:])
            if not has_video_ul:
                out = _extract(html)[skip:]
        else:
            out = _extract(html)

        return out

    def init(self, extend=""):
        self._extend = {}
        if isinstance(extend, dict):
            self._extend = extend
        elif isinstance(extend, str) and extend.strip():
            try:
                e = json.loads(extend)
                if isinstance(e, dict):
                    self._extend = e
            except Exception:
                pass

    def homeContent(self, filter=None):
        cats = self._cats()
        html = self._home if self._home is not None else self._get(self.site)
        vod_list = self._items(html, skip=6)
        return {"class": cats, "list": vod_list}

    def homeVideoContent(self):
        if self._home is None:
            self._home = self._get(self.site)
        return {"list": self._items(self._home)}

    def categoryContent(self, tid, pg=1, filter=None, extend=None):
        try:
            pg = int(pg)
        except Exception:
            pg = 1
        url = str(tid)
        if "type/id/" in url:
            if url.endswith(".html"):
                base = url.rsplit(".html", 1)[0]
                url = base + "/page/%d.html" % pg
            elif "/page/" in url:
                url = re.sub(r"/page/\d+\.html", "/page/%d.html" % pg, url)
            else:
                url = url.rstrip("/") + "/page/%d.html" % pg
        else:
            url = self.site + "/aise/index.php/vod/type/id/%s/page/%d.html" % (tid, pg)
        html = self._get(url)
        if not html:
            return {"list": [], "page": pg, "pagecount": 1, "limit": 24, "total": 0}
        vod_list = self._items(html, skip=6)
        pagecount = 1
        total = len(vod_list)
        m = re.search(r'共\s*(\d+)\s*页', html)
        if not m:
            m = re.search(r'pagecount[=:]\s*(\d+)', html, re.S)
        if not m:
            m = re.search(r'totalpage[=:]\s*(\d+)', html, re.S)
        if m:
            pagecount = int(m.group(1))
        else:
            pages = re.findall(r'/page/(\d+)\.html', html)
            if pages:
                pagecount = max(int(p) for p in pages)
        return {"list": vod_list, "page": pg, "pagecount": pagecount, "limit": 24, "total": total}

    def detailContent(self, ids):
        vid = ids
        if isinstance(ids, (list, tuple)):
            vid = ids[0] if ids else ""
        vid = str(vid).strip()
        if not vid:
            return {"list": []}
        url = self._u(vid)
        html = self._get(url)
        if not html:
            return {"list": []}
        title = ""
        pic = ""
        desc = ""
        play_from = self.name
        play_url = ""
        pdata = self._extract_player(html)
        if pdata:
            vdata = pdata.get("vod_data", {})
            title = vdata.get("vod_name", "")
            desc = vdata.get("vod_class", "")
        if not title:
            tm = re.search(r'<title[^>]*>([^<]{2,60})</title>', html)
            if tm:
                title = _html.unescape(tm.group(1)).strip().replace("在线播放--iSeseAV影库", "").replace("--iSeseAV影库", "").replace(" - iSeseAV影库", "")
        if not pic:
            pats = (r'<img[^>]+data-original="([^"]+)"', r'<img[^>]+src="([^"]+)"', r'<img[^>]+data-poster="([^"]+)"')
            for pat in pats:
                im = re.search(pat, html)
                if im:
                    pic = self._u(im.group(1))
                    break
        if not desc:
            dm = re.search(r'<div[^>]*class="[^"]*(content|desc|intro|summary)[^"]*"[^>]*>([\s\S]{10,500}?)</div>', html, re.S)
            if dm:
                desc = re.sub(r"<[^>]+>", "", dm.group(2)).strip()
        # 始终返回播放页URL，让playerContent解析真实地址
        play_url = "第1集$%s" % vid
        return {"list": [{"vod_id": vid, "vod_name": title, "vod_pic": pic,
                          "vod_content": desc, "vod_play_from": play_from,
                          "vod_play_url": play_url}]}

    def searchContent(self, key, quick=False, pg="1"):
        try:
            from urllib.parse import quote
            url = self.site + "/aise/index.php/vod/search.html?wd=" + quote(str(key))
            if int(pg) > 1:
                url += "&page=" + str(pg)
        except Exception:
            return {"list": []}
        html = self._get(url)
        if not html:
            return {"list": []}
        return {"list": self._items(html)}

    def playerContent(self, flag, ids, vipFlags=None):
        url = ids
        if isinstance(ids, (list, tuple)):
            url = ids[0] if ids else ""
        url = str(url or "").strip()
        if not url:
            return {"parse": 0, "url": "", "header": dict(self.header)}
        if not url.startswith("http"):
            url = self._u(url)
        if self.isVideoFormat(url):
            return {"parse": 0, "url": url, "header": dict(self.header)}
        html = self._get(url, referer=self.site)
        if not html:
            return {"parse": 0, "url": "", "header": dict(self.header)}
        found = ""
        pdata = self._extract_player(html)
        if pdata:
            found = pdata.get("url", "")
            if not found:
                found = pdata.get("link", "")
            if not found:
                found = pdata.get("video", "")
        if not found:
            m = re.search(r'(https?://[^\s"\'\\]+\.m3u8[^\s"\'\\]*)', html)
            if m:
                found = m.group(1)
        if not found:
            m = re.search(r'(https?://[^\s"\'\\]+\.mp4[^\s"\'\\]*)', html)
            if m:
                found = m.group(1)
        if not found:
            return {"parse": 0, "url": "", "header": dict(self.header)}
        found = found.strip().replace("\\/", "/")
        if found.startswith("//"):
            found = "https:" + found
        elif not found.startswith("http"):
            found = self._u(found)
        return {"parse": 0, "url": found, "header": dict(self.header)}

    def localProxy(self, param):
        u = param.get("url", "") if isinstance(param, dict) else ""
        if not u:
            return [403, "text/plain", b"", None]
        h = dict(self.header)
        if self.s is not None:
            try:
                r = self.s.get(u, headers=h, timeout=15, verify=False)
                return [200, r.headers.get("Content-Type", "application/octet-stream"), r.content, None]
            except Exception:
                pass
        try:
            import urllib.request
            import ssl
            req = urllib.request.Request(u, headers=h)
            ctx = ssl.create_default_context()
            ctx.check_hostname = False
            ctx.verify_mode = ssl.CERT_NONE
            with urllib.request.urlopen(req, timeout=15, context=ctx) as resp:
                return [200, resp.headers.get("Content-Type", "application/octet-stream"), resp.read(), None]
        except Exception:
            return [403, "text/plain", b"", None]


class Spider(_BaseSpider):
    """五源合一：影探 / 稀饭 / 小鸡看看 / FoFo / 小山。

    分类与搜索按 '<tag>|' 前缀派发；详情页拿到主源数据后，再并发去其余源按
    标题模糊匹配，把匹配到的线路追加在后面。播放时按线路 id 里编码的 tag 派发回原源。
    """

    NAME = 'Kishuto'
    ORDER = ('is', 'og', 'th', 'ww', 'df', 'ww2', 'xn', 'ek', 'ee', 'wb', 'gh')          # 空模板：源由 tvtool 合并写入
    LABELS = {'is': 'iSese影库', 'og': 'ogfap', 'th': 'theporny', 'ww': '人妖影视', 'df': '小马拉车', 'ww2': '换妻网', 'xn': '淫兽穴院', 'ek': '激速阁', 'ee': '熊猫视频', 'wb': '熟妇天堂', 'gh': '草榴社区'}         # 空模板
    # 稀饭聚合下发给子源的线路前缀，digest 时不要再套一层源名
    SUB_LABELS = ('稀饭', 'GiriGiri', '次元城', 'OmoFun')
    DETAIL_BUDGET = 5.5    # 兼容旧配置，_fill 已改成下面的三段式
    FILL_BUDGET = 5.0      # 首屏凑线路的最长等待（秒）：宁可多等，也别只出一个源
    FILL_FULL = 8.0        # 本金源只有一两条线路时，等其它源补上来的上限
    FILL_YT = 8.0          # 影探最全（自带片帝/河豚/天堂/找剧），从别的源进来时多等它一会
    FILL_YT_CAP = 6.5      # 但最多为它多等这么久：影探真挂了不能一直卡着
    FILL_YT_AGG = False    # 影探本站回来后再补问四站聚合壳（多拿咕噜/橘汁4K/找剧的线，代价 +6~10s）
    TAIL_WAIT = 0.5        # 攒够线路后再收尾这么久，把刚回来的源一起带上
    PLAY_HEAD = 2.5        # 本线路超过这么久没出地址才换源
    # 注意：坏线路一般 0.3~0.5s 就返回空，不会等满；2.5s 是为了不误杀
    # 「咕噜·新咕噜4K」这类要 2s 才出地址的正常线路（实测被 1.5s 切走过）
    PLAY_BUDGET = 7.0      # 单条线路（本源内部重试）的总时长上限（秒）
    PLAY_ALT_BUDGET = 4.5  # 本线路彻底死了以后，回查同片其它线路的总时长
    PLAY_ALT_TRY = 1.8     # 每条候选线路最多给这么久
    FILL_ENOUGH = 8        # 线路数到 8 条才算「够」，配合 FILL_SRC 一起判断
    FILL_SRC = 3           # 至少 3 个源回来才提前收工（只有 1 个源就是上面那个 bug）
    TOPUP_BUDGET = 12.0    # 后台补齐的最长等待
    SEARCH_BUDGET = 2.8      # 影探 2.1s 就回来，其余源最多再等 0.7s
    HOME_BUDGET = 4.5
    CACHE_TTL = 300
    HOME_SOURCE = 'yt'     # 首页数据源：yt=影探 / gg=咕噜 / pd=片单已移除
    # 首页回退链：上一个源拿不到内容就试下一个，避免一个源挂了首页全白
    HOME_CHAIN = ()     # 空模板：合并源后由 tvtool 或手工填
    HOME_SHOW = ()      # 首页顶上要不要挂某个源的栏目：默认全不挂，只留「通用·xx」
    HOME_NUM = {}       # 每个源挂几个栏目：tag 到个数的映射，没写的或 0 = 全部
    HOME_CLASS_MAX = 12    # 首页最多挂几个分类（壳会逐个预取，太多拖慢）
    HOME_TTL = 90          # 首页结果缓存（秒）—— 壳会连着调 homeContent/homeVideoContent
    CAT_TTL = 60           # 分类首页缓存（秒）

    def __init__(self):
        self.cfg = {}
        self._ready = {}
        self._srcs = {}
        self._home = (0.0, None)   # (时间戳, 首页结果) —— 壳会连着调 home/homeVideo
        self._cat = {}             # 分类首页缓存，防止来回切页重复打接口
        self._diag = None          # 非 None 时进入诊断中心模式
        self._home_win = ('', 0.0)  # 上次成功出首页的源，优先复用
        self._uf = {'at': 0.0, 'opts': {}, 'tid': {}}   # 通用分类目录（懒加载）
        self._uf_lock = threading.Lock()
        try:
            self._build({})
        except Exception as _e:
            _note('swallow', 'Spider.__init__', _e)

    # ---------------- 生命周期 ----------------
    def getName(self):
        return self.NAME

    def version(self):
        return CODE_VERSION

    def init(self, extend=''):
        cfg = {}
        try:
            if isinstance(extend, dict):
                cfg = dict(extend)
            elif isinstance(extend, str) and extend.strip().startswith('{'):
                cfg = json.loads(extend)
        except Exception:
            cfg = {}
        self.cfg = cfg if isinstance(cfg, dict) else {}
        # 影探那层自己也是四源聚合，首屏预算压到 3.2s：超时的源它会后台补完
        self.cfg.setdefault('detail_budget', 1.2)
        # 首页预热通用页第一页：默认关。启动瞬间对十个源各发一轮分类请求，
        # 影探/找剧这类开 WAF 的站会把本机 IP 拉黑几分钟，表现为
        # 「首页还能用，搜索和详情突然只剩小鸡一个源」。要开就 {"prefetch":1}。
        try:
            self.PREFETCH_PAGES = str(self.cfg.get('prefetch', '')).lower() in (
                '1', 'true', 'on', 'yes')
        except Exception:
            self.PREFETCH_PAGES = False
        try:
            self.NET_MAX = max(1, min(6, int(self.cfg.get('net_max') or self.NET_MAX)))
        except (TypeError, ValueError):
            pass
        if str(self.cfg.get('mode') or '').lower() in ('settings', 'diag'):
            self._diag = KishDiag(self)
        try:
            self._build(self.cfg)
        except Exception as _e:
            _note('swallow', 'Spider.init', _e)
        self._maybe_update()
        return None

    def _maybe_update(self):
        """只有配置里显式打开才检查更新（默认关闭，见 UPDATE_ENABLED）。"""
        cfg = self.cfg or {}
        flag = cfg.get('update')
        if flag is None:
            enabled = UPDATE_ENABLED
        else:
            enabled = str(flag).lower() not in ('0', 'false', 'no', 'off', '')
        if not enabled or _UPD.get('run'):
            return
        _UPD['run'] = True
        url = text(cfg.get('update_url') or UPDATE_URL)
        def run():
            try:
                _UPD.update(check_update(url))
            except Exception as exc:
                _note('update', '', exc)
        try:
            threading.Thread(target=run, daemon=True).start()
        except Exception as _e:
            _note('swallow', 'Spider._maybe_update', _e)

    def _build(self, cfg):
        makers = (
            ('is', IsSpider),
            ('og', OgSpider),
            ('th', ThSpider),
            ('ww', WwSpider),
            ('df', DfSpider),
            ('ww2', Ww2Spider),
            ('xn', XnSpider),
            ('ek', EkSpider),
            ('ee', EeSpider),
            ('wb', WbSpider),
            ('gh', GhSpider),
        )     # 空模板：源由 tvtool 合并写入
        for tag, cls in makers:
            if tag in self._srcs:
                continue
            try:
                self._srcs[tag] = cls()
            except Exception as _e:
                _note('swallow', 'Spider._build', _e)

    def _src(self, tag):
        ob = self._srcs.get(tag)
        if ob is None:
            return None
        if not self._ready.get(tag):
            self._ready[tag] = True
            try:
                ext = json.dumps(self.cfg, ensure_ascii=False) if self.cfg else ''
                ob.init(ext)
            except Exception as _e:
                _note('swallow', 'Spider._src', _e)
        return ob

    def destroy(self):
        for ob in list(self._srcs.values()):
            try:
                ob.destroy()
            except Exception as _e:
                _note('swallow', 'Spider.destroy', _e)
        self._srcs.clear()
        self._ready.clear()

    def isVideoFormat(self, url):
        try:
            return bool(is_stream_url(url) or is_media_url(url))
        except Exception:
            return False

    def manualVideoCheck(self):
        return False

    def localProxy(self, param):
        return None

    # ---------------- id 编解码 ----------------
    @staticmethod
    def _b64(raw):
        return base64.urlsafe_b64encode(raw.encode('utf-8')).decode('ascii').rstrip('=')

    @staticmethod
    def _unb64(s):
        s = str(s or '')
        s += '=' * (-len(s) % 4)
        return base64.urlsafe_b64decode(s.encode('ascii')).decode('utf-8', 'replace')

    def _enc_vid(self, tag, vid):
        return 'k1' + self._b64('%s\x1f%s' % (tag, vid))

    def _dec_vid(self, code):
        s = str(code or '')
        if s.startswith('k1'):
            try:
                tag, _, vid = self._unb64(s[2:]).partition('\x1f')
                if tag in self.ORDER:
                    return tag, vid
            except Exception as _e:
                _note('swallow', 'Spider._dec_vid', _e)
        return 'yt', s

    def _enc_play(self, tag, flag, pid, cid='', ep=''):
        # cid=详情 id、ep=集名：取流失败时要靠它们回查同片其它线路
        return 'k2' + self._b64('%s\x1f%s\x1f%s\x1f%s\x1f%s'
                                % (tag, flag, pid, cid, ep))

    def _dec_play(self, code):
        s = str(code or '')
        if s.startswith('k2'):
            try:
                parts = self._unb64(s[2:]).split('\x1f', 4)
                if len(parts) >= 3 and parts[0] in self.ORDER:
                    while len(parts) < 5:
                        parts.append('')
                    return parts[0], parts[1], parts[2], parts[3], parts[4]
            except Exception as _e:
                _note('swallow', 'Spider._dec_play', _e)
        return 'yt', '', s, '', ''

    # ---------------- 并发小工具 ----------------
    def _fan(self, work, budget):
        box = {}
        ths = []
        for tag in self.ORDER:
            def run(t=tag):
                try:
                    work(t, box)
                except Exception:
                    box.setdefault(t, None)
            th = threading.Thread(target=run)
            th.daemon = True
            th.start()
            ths.append(th)
        deadline = time.time() + budget
        for th in ths:
            try:
                th.join(max(0.02, deadline - time.time()))
            except Exception as _e:
                _note('swallow', 'Spider._fan', _e)
        return box

    # ---------------- 首页 ----------------
    def _home_one(self, tag, filter=True):
        """首页分类 / 筛选 / 推荐取自指定源（默认影探，咕噜作备选）。"""
        ob = self._src(tag)
        if ob is None:
            return None
        try:
            data = ob.homeContent(filter) or {}
        except Exception:
            return None
        label = self.LABELS.get(tag) or tag
        classes = []
        for c in (data.get('class') or []):
            if not isinstance(c, dict):
                continue
            tid = str(c.get('type_id') or '').strip()
            if not tid:
                continue
            if self.HOME_CLASS_MAX and len(classes) >= self.HOME_CLASS_MAX:
                break
            classes.append({'type_id': '%s|%s' % (tag, tid),
                            'type_name': '%s·%s' % (label,
                                                    c.get('type_name') or tid)})
        if not classes:
            return None
        keep = set(c['type_id'].split('|', 1)[1] for c in classes)
        filters = {}
        for k, v in (data.get('filters') or {}).items():
            if str(k) in keep:
                filters['%s|%s' % (tag, k)] = v
        cards = []
        for it in (data.get('list') or [])[:30]:
            if not isinstance(it, dict):
                continue
            it = dict(it)
            it['vod_id'] = self._enc_vid(tag, it.get('vod_id'))
            _memo_title(it['vod_id'], it.get('vod_name'))
            cards.append(it)
        return {'class': classes, 'filters': filters, 'list': cards}

    def probe(self, keyword='庆余年', budget=14.0):
        """逐源自检：拉一次首页 + 搜一次片名，给出每源状态。

        排查「怎么只剩一个源了」用。命令行：
            python3 -c "import json,Kishuto as k; s=k.Spider(); s.init('{}'); print(json.dumps(s.probe(), ensure_ascii=False, indent=1))"
        某源两个数字都是 0 或 ERR，就是它被 403/WAF 挡了：换网络或等冷却。
        """
        def work(tag, box):
            ob = self._src(tag)
            if ob is None:
                box[tag] = {'why': 'not built'}
                return
            rec = {}
            t0 = time.time()
            try:
                h = ob.homeContent(True) or {}
                rec['home'] = [len(h.get('class') or []), round(time.time() - t0, 2)]
            except Exception as exc:
                rec['home'] = ['ERR', round(time.time() - t0, 2)]
                rec['why'] = str(exc)[:60]
            t0 = time.time()
            try:
                r = ob.searchContent(keyword, False, '1') or {}
                rec['search'] = [len(r.get('list') or []), round(time.time() - t0, 2)]
            except Exception as exc:
                rec['search'] = ['ERR', round(time.time() - t0, 2)]
                rec['why'] = str(exc)[:60]
            box[tag] = rec

        box = self._fan_tags(list(self.ORDER), work, budget)
        out = {}
        for tag in self.ORDER:
            out['%s(%s)' % (self.LABELS.get(tag, tag), tag)] = (
                box.get(tag) or {'why': 'timeout'})
        return out

    def homeContent(self, filter=True):
        try:
            return self._home_entry(filter)
        except Exception as _e:
            _note('home-fail', '', _e)
            # 兜底：至少把通用分类挂出来，壳不会整页白屏
            return {'class': [{'type_id': 'U|' + k, 'type_name': '通用·' + nm}
                              for k, nm, _mp in self.UCATS],
                    'filters': {}, 'list': []}

    def _home_entry(self, filter=True):
        if self._diag is not None:
            return self._diag.homeContent(filter)
        now = time.time()
        if self._home[1] and now - self._home[0] < self.HOME_TTL:
            # 缓存里没有通用类/筛选，读缓存也要现挂一遍
            return self._uf_attach(self._uf_copy(self._home[1]))
        got = self._home_best(filter)
        if got:
            # 缓存里只放"源给的原始分类+推荐"，通用分类和筛选每次现挂：
            # 目录是后台建的，若把带/不带筛选的结果连同 90 秒一起缓存，
            # 用户整个启动周期都会看到没有筛选的首页。
            self._home = (now, got)
            return self._uf_attach(self._uf_copy(got))
        return {'class': [], 'filters': {}, 'list': []}

    @staticmethod
    def _uf_copy(got):
        out = dict(got or {})
        out['class'] = list(out.get('class') or [])
        out['filters'] = dict(out.get('filters') or {})
        return out

    def _home_best(self, filter=True):
        """按 HOME_CHAIN 找第一个「有分类且有推荐」的源。

        原来的写法是 `_home_one('yt') or _home_one('gg') or _home_all()`：
        影探现在整站返回 403 页面（HTTP 200 的 HTML），解析出来是空壳但
        dict 为真，于是一个空首页被缓存 90 秒，用户看到的就是全白。
        这里逐源探测，并且优先复用上次成功的源。
        """
        chain = list(self.HOME_CHAIN)
        last = self._home_win
        if last[0] in chain and time.time() - last[1] < 300:
            chain.remove(last[0])
            chain.insert(0, last[0])
        chosen = None
        deadline = time.time() + 9.0     # 首页总时限：超过就先拿现有结果
        for tag in chain:
            if time.time() > deadline:
                break
            got = self._home_one(tag, filter)
            if not got:
                continue
            if got.get('list'):
                self._home_win = (tag, time.time())
                chosen = got
                break
            if chosen is None and got.get('class'):
                chosen = got          # 只有分类没有推荐，先记下当兜底
        if chosen is None:
            chosen = self._home_all(filter)
        return chosen or None

    def _home_all(self, filter=True):
        def work(tag, box):
            ob = self._src(tag)
            got = ob.homeContent(True) if ob else None
            box[tag] = (got or {}).get('class') or []
        box = self._fan(work, self.HOME_BUDGET)
        classes = []
        for tag in self.ORDER:
            for c in box.get(tag) or []:
                if not isinstance(c, dict):
                    continue
                tid = c.get('type_id')
                if tid in (None, ''):
                    continue
                classes.append({
                    'type_id': '%s|%s' % (tag, tid),
                    'type_name': '%s·%s' % (self.LABELS[tag],
                                            c.get('type_name') or tid)})
        if not classes:
            classes = []      # 空模板：不再伪造 yt 分类，交给末尾兜底
        return {'class': classes, 'filters': {}}

    def homeVideoContent(self):
        if self._diag is not None:
            return self._diag.homeVideoContent()
        if self._home[1] and time.time() - self._home[0] < self.HOME_TTL:
            cached = self._home[1].get('list')
            if cached:
                return {'list': cached}
        got = self._home_one('yt') or self._home_one('gg')
        if got and got.get('list'):
            return {'list': got['list']}

        def work(tag, box):
            ob = self._src(tag)
            got = ob.homeVideoContent() if ob else None
            box[tag] = (got or {}).get('list') or []
        box = self._fan(work, self.HOME_BUDGET)
        out = []
        for tag in self.ORDER:
            for it in (box.get(tag) or [])[:12]:
                if not isinstance(it, dict):
                    continue
                it = dict(it)
                it['vod_id'] = self._enc_vid(tag, it.get('vod_id'))
                _memo_title(it['vod_id'], it.get('vod_name'))
                out.append(it)
        return {'list': out[:40]}

    # ---------------- 分类 ----------------
    # ---------------- 通用分类（跨源归并） ----------------
    # 各源的分类 id 完全不一样（电影=1/c_movie/22016…），用户想「点电影就看所有
    # 源的电影」。这里给每个源建一张 通用类 -> 本源 type_id 的映射，首页顶部挂
    # 通用类，点进去并发打所有支持该类的源，再按片名+年份去重合并。
    # ==== 通用栏目配置（tvtool 生成，请用「栏目」页改，勿手改）BEGIN ====
    UF_VER = 6
    UF_CAP = 3
    UF_PROBE_BUDGET = 4.5
    UCATS = (
        ('u1', '自拍', ('自拍', '摄像', 'Webcam', 'VR', '偷拍', 'homemade', '头条', '视频', '露出', 'flashing', 'TikTok')),
        ('u2', '直播', ('直播', '主播', '网红')),
        ('u3', '少女', ('少女', '辣妹', '青春', '萝莉', 'cute', 'babe', '可爱', 'Teen', 'Ladyboy', 'girl', 'Wedding', 'student', '学生', 'Cosplay', '角色', '美伦', '学子', '素人', '绝色', '佳人', '反差', '母狗', '女神')),
        ('u4', '熟女', ('熟女', 'Mature', '少妇', '人妻', '仙侣', '淫妻', '性感 Sexy')),
        ('u5', '乱伦', ('乱伦', '家庭', '伦理', '不伦')),
        ('u6', '口交', ('口交', '深喉', 'Blowjob', 'Deep', 'Throat', 'Facial', 'Gaping', '潮吹', '颜射', 'cumshot')),
        ('u7', '个人', ('个人', '自慰', '自摸', '手淫', 'Solo', 'Masturbation', 'Kissing', 'Post-Op', 'Hand', 'Job', 'Fingering', 'onlyfans')),
        ('u8', '器官', ('器官', '胸', 'Bigtits', '奶', '乳', 'Bikini', 'Latex', 'tit', 'boob', '鲍鱼', 'Pornstars', '臀', '后入', '肛', 'Anal', 'Ass', '大鸟', 'Bigcock', 'bigdick', '大屌', 'Pussy')),
        ('u9', '器具', ('器具', 'Fetish', 'Lingerie', 'Toys')),
        ('u10', '黑料', ('黑料', '吃瓜', '网曝', '强歼', '爬灰', '强干', '销魂视频', '盛宴', '激情')),
        ('u11', '探花', ('探花', '调教', '风俗', '会所', '技师', '足浴', '撩妹', '情趣', '歌房', '奇啪', 'PsychopornTW')),
        ('u12', '传媒', ('传媒', '麻豆', '制片', '香蕉', '解说', '百合', '兔儿', '华语', '糖心', '原创', '兔子', '爱豆', '精东', '影业', '猫爪', '杏吧', '草莓', '淫欲', '糖果', '皇家', '蜜桃', '星空', '工作室', 'HongKongDoll', 'POV', 'BBC', 'SWAG全辑')),
        ('u13', '人妖', ('人妖', '同人', 'Shemale&Shemale', 'Shemale&Female', 'Futanaria', '同性', '男同', '女同')),
        ('u14', '种族', ('种族', '亚裔', 'Ebony', 'Bareback', 'Skinny', 'Interracial', 'Latin', 'Blonde', 'Redhead', 'Brunette', '媚黑', '金发', '褐发', '异族', 'Crossdress')),
        ('u15', '制服', ('制服', '诱惑')),
        ('u16', '性交', ('性交', 'Hardcore', 'Bathroom', '射', 'Cumshot', '群交', 'Groupsex')),
        ('u17', '户外', ('户外', 'Outdoor', 'public', '野战', '车震')),
        ('u18', '重口', ('重口', 'Exotic', 'Bondage', '人兽', '特殊', '换脸', '强制', '强奸', '侵犯', '变态', '动物')),
        ('u19', '欧美', ('欧美', '国外', '美欧', '外国')),
        ('u20', '国产', ('国产', '台湾', '国语')),
        ('u21', '日韩', ('日韩', '中文', '无码', '无印', '女优', 'Asian', '岛国', 'AV')),
        ('u22', '电影', ('电影', '精选', '热门', '热播', '万', '精品', '推荐', '做爱', '资源', '不卡', '字幕', '日片', '最新', 'ckzy(7901', '特色', 'Sex', '最近更新', '高清', '黄色仓库')),
        ('u23', '动漫', ('动漫', '动画', '番剧', '国漫', 'OVA', '日漫', '漫剧', 'Anime')),
        ('u24', '短剧', ('短剧', '竖屏', '微短')),
    )
    # ==== 通用栏目配置 END ====
    # 统一筛选键 -> 各源自己的筛选键（源没这个键就跳过该条件）
    UKEYS = (('类型', 'genre'), ('地区', 'area'), ('年份', 'year'), ('排序', 'sort'))
    UMAP = {'yt': {'genre': 'class', 'area': 'area', 'year': 'year', 'sort': 'by'},
            'xj': {'genre': 'class', 'area': 'area', 'year': 'year', 'sort': 'sort'},
            'gg': {'genre': '类型', 'area': '地区', 'sort': '排序'},
            'ff': {'genre': 'type', 'area': 'area', 'year': 'year', 'sort': 'sort'}}
    UF_EXTRA = ('yt', 'zj', 'jn', 'sk')   # 分类 id 靠首页动态识别的源
    UF_BADGE = True         # 通用分类卡片挂「· N源」角标：N=这一页有几个源有同名片
    UF_BADGE_SHOW = 2       # 至少 2 个源才挂，单源片不挂
    UF_BADGE_IN = 'remarks'  # 角标位置：remarks=下方标签行；year=左上角年份徽标（「2026·5源」）
    UF_TTL = 900
    UF_BUDGET = 6.5        # 通用页等齐各源的时间；太短就只出一个源的片
    UF_PG_TTL = 240        # 合并结果缓存时长
    UF_SRC = 3             # 够 3 个源都出了片就提前返回，不死等卡死的源
    NET_MAX = 3            # 同时对多少个源发请求：开大会被 WAF 当成爬虫
    PREFETCH_PAGES = False  # 首页阶段预热通用页第一页（默认关，见 _uf_prewarm）
    PREFETCH_CATALOG = True  # 首页后台建分类目录；壳加载慢/白屏时改 False（首次进通用页再建）

    def _uf_classes(self):
        """首页顶部的通用分类。目录没建好也照样返回，筛选等目录就绪再挂。

        以前这里会同步跑一遍目录采集（对 9 个源各发一次 homeContent），
        首页就被拖到十几秒，壳直接超时显示白屏。现在只读现状，绝不在
        首页主线程里发请求。
        """
        return [{'type_id': 'U|' + key, 'type_name': '通用·' + name}
                for key, name, _mp in self.UCATS]

    def _fan_tags(self, tags, work, budget):
        """只对指定源并发，和 _fan（全源）区分开：建筛选目录没必要拉上全部 11 个。"""
        box = {}
        ths = []
        sem = threading.Semaphore(max(1, int(self.NET_MAX)))
        for tag in tags:
            def run(t=tag):
                with sem:
                    try:
                        work(t, box)
                    except Exception:
                        box.setdefault(t, None)
            th = threading.Thread(target=run)
            th.daemon = True
            th.start()
            ths.append(th)
        deadline = time.time() + budget
        for th in ths:
            th.join(max(0.02, deadline - time.time()))
        return box

    def _uf_prewarm(self):
        """首页阶段先把分类目录在后台建起来（不阻塞首页，失败也不影响首页）。"""
        if not self.PREFETCH_CATALOG:
            return
        cat = self._uf
        if cat.get('at') and time.time() - cat['at'] < self.UF_TTL:
            return
        if cat.get('building'):
            return

        def run():
            try:
                self._uf_catalog()
                # 页面预热默认关闭：启动瞬间对十个源各发一轮分类请求，
                # 影探/找剧这类开 WAF 的站点会直接把这个 IP 拉黑几分钟，
                # 表现就是「首页还能用，搜索/详情突然只剩小鸡一个源」。
                # 需要时在配置里传 {"prefetch": 1} 打开。
                if self.PREFETCH_PAGES:
                    try:
                        for _cat in ('movie', 'tv'):
                            self._uf_category(_cat, '1', {})
                    except Exception as _e:
                        _note('swallow', '_uf_prewarm.page', _e)
            finally:
                try:
                    self._uf['building'] = False
                except Exception as _e:
                    _note('swallow', '_uf_prewarm.run', _e)

        try:
            threading.Thread(target=run, daemon=True).start()
        except Exception as _e:
            _note('swallow', 'Spider._uf_prewarm', _e)

    def _uf_catalog(self, force=False):
        """采集各源对「通用类」暴露的筛选能力（类型/地区/年份/排序）。

        只在需要时建一次，缓存 10 分钟：每个源各问一次 homeContent，
        拿到它自己那份 filters 结构，按 UMAP 翻译成统一键。
        """
        cat = self._uf
        now = time.time()
        if cat.get('at') and now - cat['at'] < self.UF_TTL:
            return cat
        if cat.get('building') and now - cat.get('b_at', 0) > 15.0:
            cat['building'] = False        # 上一次构建异常中断，别永久卡住
        # 已经有人在建（多半是首页那边的后台预热）：直接返回现状，
        # 不要让首页再同步建一遍 —— 两轮加起来就是对 9 个源各打两次，
        # 影探/找剧这类开 WAF 的站会直接把 IP 拉黑，表现就是首页全白。
        if cat.get('building') and not force:
            return cat
        if not self._uf_lock.acquire(False):
            return cat
        try:
            if cat.get('building') and not force:
                return cat
            cat['building'] = True
        finally:
            self._uf_lock.release()
        want = set(self.UF_EXTRA)
        for key, _n, mp in self.UCATS:
            want.update(mp.keys())
        box = {}

        def work(tag, box):
            ob = self._src(tag)
            if ob is None:
                return
            try:
                box[tag] = ob.homeContent(True) or {}
            except Exception:
                return

        pri = {t: i for i, t in enumerate(self.UF_EXTRA)}
        cat['building'] = True
        cat['b_at'] = time.time()
        try:
            box = self._fan_tags(sorted(want, key=lambda t: (pri.get(t, 9), t)),
                                 work, 3.0)
        except Exception as _e:
            cat['building'] = False
            _note('uf-catalog', '', _e)
            return cat
        # 先摆静态映射（下面校验过的老源），再用各源自己首页里报的分类名
        # 猜一遍剩余分类：影探/找剧/橘汁/四源4K 的分类 id 是服务端下发的，
        # 没法写死，只能按「电影/电视剧/综艺/动漫/短剧/纪录片」这些名字去认。
        tidmap = {}
        for key, _name, mp in self.UCATS:
            tidmap[key] = dict(mp)
        for tag in self.UF_EXTRA:
            data = box.get(tag)
            if not isinstance(data, dict):
                continue
            for c in as_list(data.get('class')):
                if not isinstance(c, dict):
                    continue
                cid = text(c.get('type_id'))
                cname = text(c.get('type_name'))
                if not cid or not cname:
                    continue
                key = self._uf_which(cname)
                if key and not tidmap.get(key, {}).get(tag):
                    tidmap[key][tag] = cid
        opts = {}
        for tag in self.ORDER:
            data = box.get(tag)
            if not isinstance(data, dict) or tag not in want:
                continue
            fl = data.get('filters') or {}
            m = self.UMAP.get(tag) or {}
            for key, _name, mp in self.UCATS:
                tid = tidmap[key].get(tag)
                if tid is None:
                    continue
                items = fl.get(tid)
                if items is None:
                    items = fl.get(str(tid)) or []
                for it in (items or []):
                    if not isinstance(it, dict):
                        continue
                    k = str(it.get('key') or '')
                    for cn, un in self.UKEYS:
                        sk = m.get(un)
                        if not sk or k != sk:
                            continue
                        bucket = opts.setdefault(key, {}).setdefault(un, {})
                        for o in (it.get('value') or []):
                            if not isinstance(o, dict):
                                continue
                            lab = str(o.get('n') or '').strip()
                            if not lab:
                                continue
                            bucket.setdefault(lab, {})[tag] = o.get('v')
        live = {k: dict(v) for k, v in tidmap.items() if v}
        if opts or live:
            self._uf = {'at': now, 'opts': opts, 'tid': live,
                        'building': False, 'b_at': 0}
        else:
            # 一个源都没给出分类（例如全挂）：别把空结果缓存 15 分钟
            self._uf = {'at': now - self.UF_TTL + 120.0, 'opts': {}, 'tid': {},
                        'building': False, 'b_at': 0}
        return self._uf

    def _uf_ensure(self, ucat, mapping):
        """目录里没认出影探/找剧/橘汁/四源4K 时，本页现场补一次识别。

        这些源的分类 id 由服务端下发，只能问它的首页；而影探首页偶尔被风控
        挡住，10 分钟只建一次的目录就会一直缺它 —— 这样通用分类永远只剩小鸡。
        这里带 120 秒冷却，最多每两分钟补问一次，不会变成请求风暴。
        """
        lacks = [t for t in self.UF_EXTRA if t not in mapping]
        if not lacks:
            return mapping
        now = time.time()
        stamp = self.__dict__.setdefault('_uf_try', {})
        lacks = [t for t in lacks if now - stamp.get(t, 0) > 120.0]
        if not lacks:
            return mapping
        def work(tag, box):
            ob = self._src(tag)
            if ob is None:
                return
            box[tag] = ob.homeContent(True) or {}

        for tag in lacks:
            stamp[tag] = now
        subs = self._fan_tags(lacks, work, 3.0)
        for tag in lacks:
            data = subs.get(tag)
            if not isinstance(data, dict):
                continue
            for c in as_list(data.get('class')):
                if not isinstance(c, dict):
                    continue
                if self._uf_which(text(c.get('type_name'))) != ucat:
                    continue
                cid = text(c.get('type_id'))
                if cid:
                    mapping = dict(mapping)
                    mapping[tag] = cid
                    cat = self.__dict__.get('_uf')
                    if isinstance(cat, dict) and isinstance(cat.get('tid'), dict):
                        cat['tid'].setdefault(ucat, {})[tag] = cid
                    break
        return mapping

    # 分类名 -> 通用分类：按顺序认，先特殊后一般（「短剧」不能被「电视剧」抢走）
    UF_GUESS = (('doc', ('纪录',)),
                ('short', ('短剧', '竖屏', '微短')),
                ('anime', ('动漫', '动画', '番剧', '国漫')),
                ('variety', ('综艺', '真人秀')),
                ('movie', ('电影', '片库', '影片', '剧场版', '剧场')),
                ('tv', ('电视剧', '连续剧', '剧集', '剧')))

    @classmethod
    def _uf_which(cls, cname):
        """一个分类名只能归到唯一一个通用分类，避免重复占位。"""
        name = text(cname)
        if not name:
            return ''
        for key, words in cls.UF_GUESS:
            if any(w in name for w in words):
                return key
        return ''

    @classmethod
    def _uf_guess(cls, ucat, cname):
        """这个分类名是不是属于 ucat（给测试/外部调用留的判定）。"""
        return cls._uf_which(cname) == ucat

    def _uf_filters(self, ucat):
        """四组筛选。年份按「最近在前」排（2026→2025→2024…），其余保持源给的顺序。

        原来统一按字符串升序排，年份变成 2019、2020、…、2026，最新的反而在最右边，
        点起来要一路往右划。类型/地区/排序则不该重排——各源给的顺序本身有含义
        （比如「默认/最热/评分/最新」），按字典序排会打乱。
        """
        opts = (self._uf_catalog().get('opts') or {}).get(ucat) or {}
        out = []
        for cn, un in self.UKEYS:
            bucket = opts.get(un) or {}
            if not bucket:
                continue
            vals = [{'n': k, 'v': k} for k in bucket.keys()]
            head = [v for v in vals if v['n'] in ('全部', '默认')]
            rest = [v for v in vals if v['n'] not in ('全部', '默认')]
            if un == 'year':
                def _yk(item):
                    m = re.search(r'(\d{4})', item['n'])
                    return -(int(m.group(1)) if m else 0)
                rest.sort(key=_yk)
            vals = head + rest
            out.append({'key': cn, 'name': cn, 'value': vals})
        return out

    def _uf_attach(self, got):
        """在首页分类最前面插入通用类，并挂上四组筛选。"""
        try:
            cats = self._uf_classes()
            if not cats:
                return got
            got['class'] = cats + [c for c in (got.get('class') or [])
                                   if not str(c.get('type_id') or '').startswith('U|')]
            fl = got.get('filters')
            if not isinstance(fl, dict):
                fl = {}
                got['filters'] = fl
            cat = self._uf
            ready = bool(cat.get('at') and time.time() - cat['at'] < self.UF_TTL)
            if not ready:
                # 以前这里只丢个后台线程就走，当次首页天然没有筛选；而首页结果
                # 又被 HOME_TTL(90s) 缓存，整个启动周期都看不到筛选。
                # 现在当场建一次目录（10 分钟才一次，内部 fan 预算 3 秒），
                # 建不动就退回"先挂通用类、不带筛选"，不影响首页出内容。
                try:
                    self._uf_catalog()
                except Exception as _e:
                    _note('uf-attach.build', '', _e)
                cat = self._uf
                ready = bool(cat.get('at')
                             and time.time() - cat['at'] < self.UF_TTL)
                if not ready and cat.get('building'):
                    ready = self._uf_wait(1.5)
            for key, _name, _mp in self.UCATS:
                f = self._uf_filters(key) if ready else []
                if f:
                    fl['U|' + key] = f
        except Exception as exc:
            _note('uf-attach', '', exc)
        return got

    def _uf_extend(self, tag, ucat, extend):
        """把统一筛选（类型/地区/年份/排序）翻成某个源自己的参数。

        返回 None 表示这个源不具备该主筛选（类型对不上），应整体跳过，
        否则会出现「点了动作片却混进爱情片」。
        """
        m = self.UMAP.get(tag) or {}
        opts = (self._uf_catalog().get('opts') or {}).get(ucat) or {}
        out = {}
        for cn, un in self.UKEYS:
            lab = str((extend or {}).get(cn) or '').strip()
            if not lab or lab in ('全部', '默认'):
                continue
            sk = m.get(un)
            if not sk:
                continue
            bucket = opts.get(un) or {}
            if lab not in bucket:
                if un == 'genre':
                    return None
                continue
            val = bucket[lab].get(tag)
            if val is None:
                if un == 'genre':
                    return None
                continue
            out[sk] = val
        # 没选的条件给它自己的「全部」值：有些源（FoFo）带全参数走的是快路径，
        # 不带参数反而每条都要现算，慢一倍以上。
        for cn, un in self.UKEYS:
            sk = m.get(un)
            if not sk or sk in out:
                continue
            allval = (opts.get(un) or {}).get('全部') or {}
            if tag in allval:
                out[sk] = allval[tag]
        return out

    @staticmethod
    def _item_time(it):
        """从条目里抠出「更新时间」用于排序：日期 > 年份 > 无。

        各源给的字段不统一：小鸡把日期写在 vod_remarks（"2026年07月18日上映"），
        四源4K 用 vod_year，找剧用 "更新至12集"。这里统一折成 (年,月,日)，
        让通用分类能跨源按时间交错，而不是一个源排完再排下一个。
        """
        txt = ' '.join([str(it.get('vod_remarks') or ''),
                        str(it.get('vod_year') or ''),
                        str(it.get('vod_pubdate') or '')])
        m = re.search(r'(\d{4})\s*[年\-/.]\s*(\d{1,2})\s*[月\-/.]\s*(\d{1,2})', txt)
        if m:
            return (int(m.group(1)), int(m.group(2)), int(m.group(3)))
        m = re.search(r'(\d{4})\s*年\s*(\d{1,2})\s*月', txt)
        if m:
            return (int(m.group(1)), int(m.group(2)), 0)
        m = re.search(r'(\d{4})', txt)
        if m:
            return (int(m.group(1)), 0, 0)
        return (0, 0, 0)

    def _uf_wait(self, timeout=3.0):
        """等后台把分类目录建完（最多 timeout 秒）；没人建就自己建。

        注意：_uf_catalog() 结束时会把 self._uf 整个换成一个新 dict，
        所以每轮都必须重新读 self._uf，不能把引用攒在循环外面。
        """
        end = time.time() + timeout
        while time.time() < end:
            cat = self._uf
            if cat.get('at') and time.time() - cat['at'] < self.UF_TTL:
                return True
            if not cat.get('building'):
                self._uf_catalog()
                return bool(self._uf.get('at'))
            time.sleep(0.05)
        return False

    def _uf_category(self, ucat, pg, extend):
        self._uf_wait(3.0)
        mapping = (self._uf_catalog().get('tid') or {}).get(ucat) or {}
        mapping = self._uf_ensure(ucat, mapping)
        page = page_of(pg)
        if not mapping:
            return {'list': [], 'page': page, 'pagecount': page, 'total': 0,
                    'limit': 40}
        # 通用页合并结果缓存：壳翻页/返回再进不会重跑一遍十个源，
        # 也避免「首屏只有小半个源、过一会儿才补齐」的观感。
        ck = 'U|%s|%s|%s' % (ucat, page,
                             json.dumps(extend or {}, sort_keys=True, ensure_ascii=False))
        pgcache = self.__dict__.setdefault('_uf_pg', {})
        hit = pgcache.get(ck)
        if hit:
            # 只「一个源」的合并结果不能缓存太久：用户下一次进来看不到别的源，
            # 会以为永远只有一个源。给 20 秒重试窗口，够下一个源醒过来。
            ttl = self.UF_PG_TTL if hit[2] >= 2 else 20.0
            if time.time() - hit[0] < ttl:
                return self._apply_badge(hit[1])
        box = {}

        def work(tag, box):
            tid = mapping.get(tag)
            if tid is None:
                return
            ob = self._src(tag)
            if ob is None:
                return
            ex = self._uf_extend(tag, ucat, extend)
            if ex is None:
                return
            try:
                box[tag] = ob.categoryContent(tid, pg, True, ex) or {}
            except Exception as exc:
                _note('uf-cat', tag, exc)

        box = {}
        ths = []
        sem = threading.Semaphore(max(1, int(self.NET_MAX)))
        for tag in self.ORDER:
            def run(t=tag):
                with sem:
                    try:
                        work(t, box)
                    except Exception as _e:
                        _note('swallow', 'Spider._uf_category', _e)
            th = threading.Thread(target=run)
            th.daemon = True
            th.tag = tag
            th.start()
            ths.append(th)
        # 等「够多个源」而不是死等预算：3 个源都有片、且已过 2.5s 就先返回，
        # 免得一个卡死的源把整页拖到 6.5s；到点还没够就照实给已有的。
        start = time.time()
        deadline = start + self.UF_BUDGET
        while time.time() < deadline:
            n_src = len([1 for v in box.values()
                         if isinstance(v, dict) and (v.get('list') or [])])
            yt_alive = any(getattr(t, 'tag', '') == 'yt' and t.is_alive()
                           for t in ths)
            if n_src >= self.UF_SRC and time.time() - start >= 2.5 and not yt_alive:
                break
            if not any(t.is_alive() for t in ths):
                break
            time.sleep(0.05)
        pri = getattr(self, 'CARD_PRI', {})
        order = list(self.ORDER)
        tags = sorted(box.keys(),
                      key=lambda t: (pri.get(t, 9),
                                     order.index(t) if t in order else 99))
        # 先数一遍「同一部片有几个源都有」，用来给卡片挂「· N源」角标。
        # 只用这一页已经拿回来的列表，不额外发任何请求，所以角标反映的是
        # 「这次真的聚合到了几个源」，影探被风控时数字会偏小 —— 这是有意的。
        cnt, seen = {}, set()
        for tag in tags:
            for it in ((box.get(tag) or {}).get('list') or [])[:40]:
                if not isinstance(it, dict):
                    continue
                name = str(it.get('vod_name') or '').strip()
                if not name:
                    continue
                cnt.setdefault((self._base_name(name),
                                str(it.get('vod_year') or '')), set()).add(tag)
        yt_absent = not ((box.get('yt') or {}).get('list') or [])
        # 角标不再只看「这一页有几个源碰巧都回来了」：把历史上任何一次
        # （详情补线路、搜索、别的分类页）确认过的源并进来，否则小鸡一统
        # 天下时永远只数到 1，角标永远不出现。
        for _k in list(cnt):
            cnt[_k] |= _idx_get(_k[0])
        items, seen = [], set()
        for tag in tags:
            got = box.get(tag) or {}
            for it in (got.get('list') or [])[:40]:
                if not isinstance(it, dict):
                    continue
                name = str(it.get('vod_name') or '').strip()
                if not name:
                    continue
                sig = (self._base_name(name), str(it.get('vod_year') or ''))
                if sig in seen:
                    continue
                seen.add(sig)
                it = dict(it)
                it['vod_id'] = self._enc_vid(tag, it.get('vod_id'))
                _memo_title(it['vod_id'], name)
                base = self._base_name(name)
                _idx_put(base, [tag])
                it['_uf_base'] = base
                it['_uf_yr0'] = str(it.get('vod_year') or '')
                note = str(it.get('vod_remarks') or '')
                it['_uf_rmk0'] = ('[%s] %s'
                                  % (self.LABELS.get(tag, tag), note)).strip()
                it['_uf_ytless'] = bool(yt_absent and tag != 'yt')
                items.append(it)
        # 先按源优先级稳定排序（决定同一天的先后），再按更新时间倒序整体排，
        # 结果是「各源的片按时间穿插」，最新更新的排在最前面。
        idx = {id(x): i for i, x in enumerate(items)}
        try:
            items.sort(key=lambda x: (tuple(-v for v in self._item_time(x)),
                                      idx[id(x)]))
        except Exception as exc:
            _note('uf-sort', ucat, exc)
        out = {'list': items, 'page': page,
               'pagecount': page + 1 if items else page,
               'total': len(items), 'limit': 40,
               '_cnt': dict((('%s|%s' % (_k[0], _k[1])), sorted(v))
                            for _k, v in cnt.items())}
        n_src = len([1 for v in box.values()
                     if isinstance(v, dict) and (v.get('list') or [])])
        pgcache[ck] = (time.time(), out, n_src)
        if len(pgcache) > 40:
            for k in list(pgcache)[:10]:
                pgcache.pop(k, None)
        return self._apply_badge(out)

    def _apply_badge(self, out):
        """按「本页命中 + 历史索引」重算卡片角标；可反复调用（幂等）。"""
        if not self.UF_BADGE or not isinstance(out, dict):
            return out
        cnt = out.get('_cnt') or {}
        for it in (out.get('list') or []):
            if not isinstance(it, dict) or '_uf_rmk0' not in it:
                continue
            base = it.get('_uf_base') or ''
            yr = str(it.get('_uf_yr0') or '')
            hit = set(cnt.get('%s|%s' % (base, yr)) or ())
            hit |= _idx_get(base)
            it['vod_remarks'] = it.get('_uf_rmk0') or ''
            it['vod_year'] = it.get('_uf_yr0') or ''
            if len(hit) < self.UF_BADGE_SHOW:
                continue
            mark = '%d源' % len(hit)
            if self.UF_BADGE_IN == 'year' and yr.strip():
                it['vod_year'] = '%s·%s' % (yr, mark)
            else:
                it['vod_remarks'] = (it['vod_remarks'] + ' · ' + mark).strip()
        return out

    def categoryContent(self, tid, pg='1', filter=True, extend=None):
        if self._diag is not None:
            return self._diag.categoryContent(tid, pg, filter, extend)
        if str(tid or '').startswith('U|'):
            try:
                return self._uf_category(str(tid)[2:], pg,
                                         extend if isinstance(extend, dict) else {})
            except Exception as _e:
                _note('uf-fail', str(tid), _e)
                return {'list': [], 'page': 1, 'pagecount': 1, 'total': 0,
                        'limit': 40}
        ck = None
        try:
            if str(pg) in ('1', '1.0'):
                ck = '%s|%s' % (tid, json.dumps(extend or {}, sort_keys=True,
                                                ensure_ascii=False))
                hit = self._cat.get(ck)
                if hit and time.time() - hit[0] < self.CAT_TTL:
                    return hit[1]
        except Exception:
            ck = None
        tag, _, real = str(tid or '').partition('|')
        # 只有真没写 tag（纯 tid）才回退到默认源。写了 tag 就尊重它——
        # 否则 `jz2|21` 在 ORDER 里查不到时会变成「拿 jz2|21 去问 yt 源」，
        # 结果是空列表，看起来像"分类页无数据"，很难查。
        if not real:
            tag, real = 'yt', str(tid or '')
        ob = self._src(tag)
        got = None
        if ob is not None:
            try:
                got = ob.categoryContent(real, pg, filter,
                                         extend if isinstance(extend, dict) else {})
            except Exception:
                got = None
        if not isinstance(got, dict):
            got = {'list': []}
        got.setdefault('page', int(str(pg or 1)) if str(pg or 1).isdigit() else 1)
        got.setdefault('pagecount', got['page'] + 1 if got.get('list') else got['page'])
        got.setdefault('total', len(got.get('list') or []))
        for it in (got.get('list') or []):
            try:
                it['vod_id'] = self._enc_vid(tag, it.get('vod_id'))
                _memo_title(it['vod_id'], it.get('vod_name'))
            except Exception as _e:
                _note('swallow', 'Spider.categoryContent', _e)
        if ck and got.get('list'):
            if len(self._cat) > 40:
                self._cat.clear()
            self._cat[ck] = (time.time(), got)
        return got

    # ---------------- 搜索 ----------------
    NAME_NOISE = ('手语版', '字幕助听版', '字幕版', '助听版', '无字幕',
                  '国语版', '粤语版', '日语版', '英语版', '普通话版', '双语版',
                  '中配版', '台配版', '国配版', '日配版', '粤配版', '原声版',
                  '中配', '台配', '国配', '普通话', '国语', '粤语', '日语',
                  '英语', '韩语', '原声',
                  '真人版', '动画版', '重制版', '剧版', '电影版', '电视版',
                  '完整版', '未删减', '无删减', '高清版', '蓝光版', '合集', '正片',
                  '特别篇', '特别版', '解析', '解说', '精彩分享', '剧情揭秘',
                  '揭秘', '预告', '花絮', '片段', '番剧', '在线观看', '正版',
                  '抢先版', '枪版', '修复版', '加长版', '导演剪辑版')

    # 出现在片名中间就说明后面都是衍生内容，直接切断
    NAME_CUT = ('剧情揭秘', '深度解读', '解说', '预告', '花絮', '片段', '特辑',
                '精彩', '分集', '速看', '混剪', '盘点', '年番')

    @classmethod
    def _base_name(cls, name):
        """把「凡人修仙传手语版」「凡人修仙传2025」这类变体归一成主片名。"""
        raw = str(name or '')
        # 站点常把副标题/来源拼进片名，先掐掉「-」「｜」「_」之后的部分
        for sep in ('-', '－', '｜', '|', '_'):
            if sep in raw[1:]:
                raw = raw.split(sep)[0]
        t = norm_title(raw)
        if not t:
            return ''
        t = re.sub(r'[（(][^）)]*[）)]', '', t)
        for _ in range(3):
            for w in cls.NAME_NOISE:
                if t.endswith(w) and len(t) > len(w):
                    t = t[:-len(w)]
                elif t.startswith(w) and len(t) > len(w):
                    t = t[len(w):]
        for w in cls.NAME_CUT:          # 中间出现就切
            i = t.find(w, 1)
            if i > 0:
                t = t[:i]
                break
        if t.endswith('版') and len(t) >= 4:   # 沙丘2版 / 葬送的芙莉莲版
            t = t[:-1]
        t = re.sub(r'第[一二三四五六七八九十\d]+[季部篇]$', '', t)
        t = re.sub(r'(19|20)\d{2}$', '', t)
        t = t.rstrip('之').strip()
        return t or norm_title(raw)

    def _fan_search(self, work, budget, grace=0.8, fq_wait=0.0):
        """并发搜；影探回来且另有 2 个源到齐就收工，最多等 grace 秒。

        fq_wait 是「从搜索开始算」的绝对上限：枫奇4K 首次过验证码约
        3.9s，比主预算慢，不给它单独留时间就永远出不了 [枫奇] 卡片。
        """
        box = {}
        ths = {}
        for tag in self.ORDER:
            def run(t=tag):
                try:
                    work(t, box)
                except Exception:
                    box.setdefault(t, [])
            th = threading.Thread(target=run)
            th.daemon = True
            th.start()
            ths[tag] = th
        start = time.time()
        deadline = start + budget
        hard = max(deadline, start + max(0.0, fq_wait))
        yt_at = None
        while True:
            now = time.time()
            if now >= hard:
                break
            done = False
            if now < deadline:
                if 'yt' in box:
                    ready = sum(1 for t in box if t != 'yt')
                    if ready >= 2:      # 影探 + 另外两个源，够拼卡了
                        done = True
                    elif yt_at is None:
                        yt_at = now
                    elif now - yt_at >= grace:
                        done = True
                elif not any(t.is_alive() for t in ths.values()):
                    done = True
            else:
                done = True
            if done:
                fq = ths.get('fq')
                if (fq_wait > 0 and 'fq' not in box and fq is not None
                        and fq.is_alive() and now < hard):
                    time.sleep(0.03)
                    continue
                break
            time.sleep(0.03)
        return box

    # 出卡时优先用哪个源的元数据（影探有海报且分类准）
    CARD_PRI = {'is': 9, 'og': 9, 'th': 9, 'ww': 9, 'df': 9, 'ww2': 9, 'xn': 9, 'ek': 9, 'ee': 9, 'wb': 9, 'gh': 9}       # 空模板
    SEARCH_TTL = 600        # 正常搜索结果缓存（分钟级）
    SEARCH_TTL_THIN = 45    # 只搜出一个源时只缓存 45 秒：不然一次「只有小鸡」会粘 10 分钟

    def searchContent(self, key, quick=False, pg='1'):
        """搜索退回最初版：六个源各出各的，按源顺序原样列前 12 条。

        不做同名合并、不做相关性过滤、不重排出卡优先级 —— 壳里看到什么
        就是各站点搜索接口返回的什么。并发与短缓存只用于提速，不改结果。
        详情页跨源补线路的匹配另见 strict_match（不再把衍生电影挂进来）。
        """
        if self._diag is not None:
            return self._diag.searchContent(key, quick, pg)
        kw = str(key or '')
        if not kw.strip():
            return {'list': []}
        try:
            page = int(str(pg or 1))
        except Exception:
            page = 1
        if page < 1:
            page = 1

        ck = 'ks:%s:%s' % (norm_title(kw), page)
        hit = cache_get(ck)
        if hit:
            try:
                return json.loads(hit)
            except Exception as _e:
                _note('swallow', 'Spider.searchContent', _e)

        def work(tag, box):
            ob = self._src(tag)
            got = ob.searchContent(kw, quick, pg) if ob else None
            box[tag] = (got or {}).get('list') or []

        box = self._fan_search(work, self.SEARCH_BUDGET, fq_wait=4.6)
        out = []
        for tag in self.ORDER:
            for it in (box.get(tag) or [])[:12]:
                if not isinstance(it, dict):
                    continue
                it = dict(it)
                it['vod_id'] = self._enc_vid(tag, it.get('vod_id'))
                _memo_title(it['vod_id'], it.get('vod_name'))
                _idx_put(self._base_name(it.get('vod_name')), [tag])
                note = str(it.get('vod_remarks') or '')
                it['vod_remarks'] = ('[%s] %s'
                                     % (self.LABELS.get(tag, tag), note)).strip()
                out.append(it)

        # pagecount 原来直接等于 page（永远「只有一页」），壳因此无法翻页。
        # 这里按「本页有结果就允许再翻一页」给值，各源内部自己还会再判断。
        res = {'list': out, 'page': page,
               'pagecount': page + 1 if out else page,
               'total': len(out)}
        # 只出一个源（比如其它源这次被风控/超时剪掉）就别缓存 10 分钟：
        # 否则这个关键词在接下来十分钟里永远只显示那一个源，用户会以为源丢了。
        n_src = len([1 for v in box.values() if v])
        ttl = self.SEARCH_TTL if n_src >= 2 else self.SEARCH_TTL_THIN
        try:
            cache_put(ck, json.dumps(res, ensure_ascii=False), ttl)
        except Exception as _e:
            _note('swallow', 'Spider.searchContent', _e)
        return res

    # ---------------- 详情 ----------------
    # ---- 集号对齐（换源不串集）------------------------------------------
    # 播放码里的 ep 是「集号\x1e集名」：集号是数字才好比，集名各源叫法不同
    # （影探「第01集」、小山「01」、橘子「05-4K」）。只比集名会永远不相等，
    # 换源就退化成「按线路顺序取第一条」= 第 1 集，也就是用户看到的「点 5 播 1」。
    _EP_CN = {'零': 0, '一': 1, '二': 2, '三': 3, '四': 4, '五': 5,
              '六': 6, '七': 7, '八': 8, '九': 9, '十': 10}

    @classmethod
    def _ep_cn(cls, s):
        s = str(s or '').strip()
        if not s or any(c not in cls._EP_CN for c in s):
            return None
        if s == '十':
            return 10
        if '十' in s:
            a, _sep, b = s.partition('十')
            return (cls._EP_CN.get(a, 1) if a else 1) * 10 + (cls._EP_CN.get(b, 0) if b else 0)
        return cls._EP_CN.get(s)

    @classmethod
    def _ep_no(cls, value):
        """从集名/载荷里取集号；取不到返回 None（电影「正片」这类）。"""
        import re as _re
        s = str(value or '')
        if '\x1e' in s:
            s = s.split('\x1e')[0] if s.split('\x1e')[0].strip().isdigit() else s.split('\x1e')[-1]
        s = s.strip()
        if not s:
            return None
        for pat in (r'第\s*(\d{1,4})\s*[集话回期]',
                    r'(?i)\bs\d{1,2}\s*e(\d{1,4})\b',
                    r'(?i)\bep?\.?\s*(\d{1,4})\b',
                    r'(?i)^\s*e(\d{1,4})\s*$',
                    r'^\s*0*(\d{1,3})(?=\D|$)',
                    r'^\s*0*(\d{1,4})\s*$'):
            m = _re.search(pat, s)
            if m:
                try:
                    return int(m.group(1))
                except Exception:
                    return None
        m = _re.search(r'第\s*([一二三四五六七八九十]{1,3})\s*[集话回期]', s)
        if m:
            return cls._ep_cn(m.group(1))
        return None

    @classmethod
    def _ep_part(cls, value):
        s = str(value or '')
        for tag in ('上', '中', '下'):
            if tag in s:
                return tag
        return ''

    @classmethod
    def _ep_norm(cls, name):
        import re as _re
        s = str(name or '').strip().lower()
        s = _re.sub(r'[\s\-_·.（）()\[\]]+', '', s)
        return s

    def _digest(self, tag, vod, cid=''):
        """把某个源 detailContent 返回的线路拆开并按本文件格式重新编码。"""
        froms = str(vod.get('vod_play_from') or '').split('$$$')
        urls = str(vod.get('vod_play_url') or '').split('$$$')
        out = []
        for i, f in enumerate(froms):
            f = str(f or '').strip()
            if not f:
                continue
            seg = urls[i] if i < len(urls) else ''
            eps = []
            idx = 0
            for part in str(seg).split('#'):
                part = part.strip()
                if not part:
                    continue
                nm, sep, pid = part.partition('$')
                if not sep:
                    nm, pid = '正片', part
                idx += 1
                # 播放码里存「集序号\x1e集名」：换源时靠它对齐同一集
                # （影探叫「第01集」、小山叫「01」，光比名字对不上）
                _name = nm.strip() or '正片'
                # 写「真集号」而不是行内序号：线路缺集时序号会错位，换源就串集
                _no = self._ep_no(_name)
                eps.append((_name,
                            self._enc_play(tag, f, pid, cid,
                                           '%d\x1e%s'
                                           % (_no if _no is not None else idx, _name))))
            if eps:
                out.append((self._line_name(tag, f), eps))
        return out

    def _line_name(self, tag, flag):
        label = self.LABELS.get(tag) or tag
        f = str(flag or '').strip()
        if tag == 'yt':
            return clean_name(f) or label        # 影探内部本来就带源名
        # 子源自己已经带过源名前缀（稀饭·新番主线1 / OmoFun·暴风）就别再套
        # 一层，否则会出现「稀饭·稀饭·稀饭新番主线-1」这种三连
        head = f.split('·', 1)[0].strip() if '·' in f else ''
        if head and (head == label or head in self.LABELS.values()
                     or head in self.SUB_LABELS):
            return clean_name(f) or label
        return clean_name('%s·%s' % (label, f)) or label

    @staticmethod
    def _variants(title):
        """片名变体：全角/半角、季数后缀、括号注释、语种后缀都试一遍。

        实测「葬送的芙莉莲第二季」在稀饭搜不到，去掉「第二季」才行；
        而「庆余年第二季」在影视站带季数反而更准，所以原样排第一。
        """
        t = str(title or '').strip()
        out = [t] if t else []
        if not t:
            return out
        pats = (r'第[一二三四五六七八九十百千万0-9]+[季部篇]',
                r'[（(\[][^）)\]）]*[）)\]]',
                r'(国语|粤语|日语|英语|普通话|中字|双语|原声)版?$',
                r'(19|20)\d{2}$')
        for pat in pats:
            v = re.sub(pat, '', t).strip(' -·:：')
            if len(v) >= 2 and v not in out:
                out.append(v)
        for sep in ('：', ':', '·'):
            if sep in t:
                v = t.split(sep)[0].strip()
                if len(v) >= 2 and v not in out:
                    out.append(v)
        return out[:2]

    def _fill_yt_site(self, title, variants, box):
        """影探「本站」直查快通道：只用 cms.lyyytv.cn 一个站，2~3 秒出线路。

        原来补线走的是 _src('yt')，那是四站聚合壳（影探+咕噜+橘汁+找剧），
        它内部排队问四个站，实测 10~14 秒 —— 从小鸡点进来等不到就被剪掉，
        于是又变成「只有小鸡三条」。这里直接拿聚合壳里的影探本站对象，
        单站搜一次、取一次详情，片帝/河豚/天堂这些线 2~3 秒就能回来。
        咕噜和找剧本来就是外层独立的 tag，会各自并发去查，不用在这里重复。
        """
        try:
            agg = self._src('yt')
            site = agg._src('yt') if hasattr(agg, '_src') else None
        except Exception as _e:
            _note('swallow', '_fill_yt_site.src', _e)
            return False
        if site is None or not hasattr(site, 'search') or not hasattr(site, 'detail'):
            return False
        pick = None
        for kw in variants:
            try:
                got = site.search(kw, 1) or {}
            except Exception:
                continue
            pick = strict_match(title, got.get('list') or [])
            if pick:
                break
        if not pick:
            return False
        try:
            data = site.detail(pick.get('vod_id')) or {}
        except Exception as _e:
            _note('swallow', '_fill_yt_site.detail', _e)
            return False
        vv = data.get('list') or []
        if vv and isinstance(vv[0], dict):
            box['yt'] = vv[0]
            return True
        return False

    @staticmethod
    def _merge_vods(base, extra):
        """把 extra 的线路并到 base 后面，按线路名去重（同名只留先到的那条）。"""
        if not isinstance(base, dict):
            return extra if isinstance(extra, dict) else base
        if not isinstance(extra, dict):
            return base
        out = dict(base)
        f1 = [x for x in str(base.get('vod_play_from') or '').split('$$$') if x]
        u1 = str(base.get('vod_play_url') or '').split('$$$')
        f2 = [x for x in str(extra.get('vod_play_from') or '').split('$$$') if x]
        u2 = str(extra.get('vod_play_url') or '').split('$$$')
        names = set(f1)
        for i, name in enumerate(f2):
            if name in names:
                continue
            names.add(name)
            f1.append(name)
            u1.append(u2[i] if i < len(u2) else '')
        out['vod_play_from'] = '$$$'.join(f1)
        out['vod_play_url'] = '$$$'.join(u1)
        return out

    def _fill_yt_agg_merge(self, title, variants, box):
        """可选：影探本站已回来后，再问一次四站聚合壳，补咕噜/橘汁4K/找剧的线。

        默认关闭（FILL_YT_AGG=False）：咕噜、找剧本来就是独立 tag，外层已经
        各查一遍；聚合壳再来一次只是多花 6~10 秒，收益只有「橘汁4K」这一路。
        """
        try:
            agg = self._src('yt')
        except Exception:
            return
        if agg is None:
            return
        pick = None
        for kw in variants:
            try:
                got = agg.searchContent(kw, False, '1') or {}
            except Exception:
                continue
            pick = strict_match(title, got.get('list') or [])
            if pick:
                break
        if not pick:
            return
        try:
            data = agg.detailContent([pick.get('vod_id')]) or {}
        except Exception:
            return
        vv = data.get('list') or []
        if vv and isinstance(vv[0], dict):
            box['yt'] = self._merge_vods(box.get('yt') or {}, vv[0])

    def _fill_start(self, tag, title, skip=()):
        """其余源并发去「搜片名 → 取详情」，返回 (box, threads)。

        box 会被线程陆续塞数据，所以主流程可以只等一小会儿就先渲染。
        skip 里的 tag 不再查（第二轮补线时跳过已经回来的源）。
        """
        box, ths = {}, []
        if not title:
            return box, ths
        variants = self._variants(title)

        def work(tt):
            try:
                if tt == 'yt' and self._fill_yt_site(title, variants, box):
                    if self.FILL_YT_AGG:
                        self._fill_yt_agg_merge(title, variants, box)
                    return
                ob = self._src(tt)
                if ob is None:
                    return
                pick = None
                for kw in variants:
                    try:
                        got = ob.searchContent(kw, False, '1') or {}
                    except Exception:
                        continue
                    pick = strict_match(title, got.get('list') or [])
                    if pick:
                        break
                if not pick:
                    return
                vv = (ob.detailContent([pick.get('vod_id')]) or {}).get('list') or []
                if vv and isinstance(vv[0], dict):
                    box[tt] = vv[0]
            except Exception as _e:
                _note('swallow', '_fill_start.work', _e)

        for tt in self.ORDER:
            if tt == tag or tt in skip:
                continue
            th = threading.Thread(target=work, args=(tt,))
            th.daemon = True
            th.tag = tt
            th.start()
            ths.append(th)
        return box, ths

    @staticmethod
    def _count_lines(box):
        n = 0
        for v in list(box.values()):
            try:
                n += len([x for x in str(v.get('vod_play_from') or '').split('$$$') if x])
            except Exception as _e:
                _note('swallow', 'Spider._count_lines', _e)
        return n

    def _wait_lines(self, box, ths, budget, enough):
        """攒够 enough 条线路、或线程都结束就提前收工（不等满预算）。"""
        deadline = time.time() + budget
        while time.time() < deadline:
            if self._count_lines(box) >= enough:
                return True
            if not any(t.is_alive() for t in ths):
                return True
            time.sleep(0.04)
        return False

    def _wait_yield(self, box, ths, base_lines, budget, tag=''):
        """首屏策略：等「多个源」回来，而不是等「凑够几条线路」。

        原来的判据是「线路数 >= FILL_ENOUGH(5) 就收工」，结果只要有一个源
        回得快（小鸡一次就给 8~10 条），立刻满足条件，影探/找剧/FoFo 这些
        慢一点但线路最全的源全被剪掉 —— 用户点进去只看到一个源的线路。
        现在按「回源的源数」判断：够 FILL_SRC 个源、且线路数够 FILL_ENOUGH，
        再收 TAIL_WAIT 秒把刚好压线的源带上；线程跑完或到预算也收工。
        """
        start = time.time()
        deadline = start + budget
        have = len(base_lines)
        enough_at = None
        while time.time() < deadline:
            n_src = len([1 for v in list(box.values()) if isinstance(v, dict)])
            n_line = have + self._count_lines(box)
            # 够 3 个源且 8 条线路就收工；线路已很多（12+）且等过 3 秒也收工，
            # 说明剩下的源确实没有这部片，不必耗满 5 秒。
            # 影探是唯一自带「片帝/河豚/天堂/小鸡/找剧」全线路的源，
            # 它还没回来就不能收工 —— 否则用户从小鸡点进去永远只有小鸡那三条。
            rich_wait = (tag != 'yt'
                         and time.time() - start < self.FILL_YT_CAP
                         and any(getattr(t, 'tag', '') == 'yt' and t.is_alive()
                                 for t in ths))
            hit_enough = ((n_src >= self.FILL_SRC and n_line >= self.FILL_ENOUGH)
                          or (n_line >= 12 and time.time() - start >= 3.0)
                          or (n_src >= 2 and n_line >= 6
                              and time.time() - start >= 3.5))
            if hit_enough and not rich_wait:
                if enough_at is None:
                    enough_at = time.time()
                elif time.time() - enough_at >= self.TAIL_WAIT:
                    return True
            if not any(t.is_alive() for t in ths):
                return True                  # 所有源都跑完了
            time.sleep(0.04)
        return False

    def _digest_box(self, tag, box, cid=''):
        out = []
        for t in self.ORDER:
            v = box.get(t)
            if isinstance(v, dict):
                try:
                    out.extend(self._digest(t, v, cid))
                except Exception as _e:
                    _note('swallow', 'Spider._digest_box', _e)
        return out

    REAL4K = frozenset(['影探·联通云', '影探·移动云', '影探·天翼云', '影探·腾讯', '小山·蓝光4K【推荐】', '小山·4K', '橘汁·新咕噜4K', '橘汁·鲸宝4K', '橘汁新·自建4K-4', '橘汁新·自建4K-3', '橘汁新·VIP4K', '橘汁新·JD4K-可下载', '小鸡·JD4K', '小鸡·ZJ4K', '小鸡·CO4K', '四源4K·天堂·高清蓝光4K', '四源4K·布布·zijianm3u8', '四源4K·华谊·蓝光4K', '四源4K·苹果·高清蓝光4K', '咕噜·新咕噜4K', '咕噜·鲸宝4K', '枫奇·至臻4K', '找剧·4K海外-官方C'])
    BAD_LINES = frozenset(['咕噜·iyf4k', '咕噜·小熊', '影探·优酷', '影探·爱奇艺', '影探·腾讯', '找剧·1080P-官方Z', '稀饭·次元城·CYC_Main(需登录)'])
    LINE_FIRST = ('影探', '山楂', '小山', '橘汁', '小鸡', '剧下饭', '四源',
                  '咕噜', '枫奇', 'FoFo', '稀饭', '找剧')   # 线路优先级

    @classmethod
    def _r4(cls, name):
        """真 4K 实测名单整体前置；组内保持 LINE_FIRST 原序，坏线路不提前。"""
        nm = str(name or '')
        yt = nm.startswith('影探')
        bad = nm in cls.BAD_LINES or (
            yt and any(k in nm for k in ('爱奇艺', '优酷', '腾讯')))
        real4k = nm in cls.REAL4K or (
            yt and any(k in nm for k in ('移动云', '联通云', '天翼云', '腾讯')))
        return (cls._kw_rank(nm),
                0 if (real4k and not bad) else 1,
                cls._line_rank(nm),
                1 if bad else 0,
                0 if '4k' in nm.lower() else 1)


    @classmethod
    def _line_rank(cls, name):
        nm = str(name or '')
        for i, key in enumerate(cls.LINE_FIRST):
            if key in nm:
                return i
        return len(cls.LINE_FIRST)

    @classmethod
    def _kw_rank(cls, name):
        """关键词档位：越小越前；空表或未命中返回 999（等于不参与排序）。

        BAD_LINES 里的线路不参与提权，免得把坏线路顶到前面。
        """
        kw = getattr(cls, 'KEYWORDS', ()) or ()
        if not kw:
            return 999
        nm = str(name or '')
        if nm in cls.BAD_LINES:
            return 999
        s = nm.lower()
        for i, grp in enumerate(kw):
            for w in str(grp).split('|'):
                w = w.strip().lower()
                if w and w in s:
                    return i
        return 999

    # --- KISH_LINE_TRIM BEGIN ---
    # 注意：这里只做「排序 / 分组」，绝不删除任何线路。
    # 早先版本用白名单 _keep_line 把非 4K 线路整批裁掉，导致详情页只剩几条
    # 4K，用户点不到自己惯用的线路。现在全量保留，只把 4K 组排到前面。
    TOP3 = ('移动云', '天翼云', '联通云')
    # --- KISH_LINE_KW BEGIN ---
    # 线路关键词排序：每项一档，| 分隔同义词，越靠前越优先；空表 = 不启用。
    # 由 tvtool「线路」页写入。
    KEYWORDS = ()
    # --- KISH_LINE_KW END ---

    def _tag_of(self, item):
        try:
            return self._dec_play(item[1][0][1])[0]
        except Exception:
            return ''

    def _trim_lines(self, lines):
        """只排序分组，不删线路：影探移动/天翼/联通置顶 → 4K 组 → 其余线路（FoFo 置末）。
        各组内部保持 _r4 原本相对顺序，只做分组与抽取，不重排、不过滤。"""
        try:
            top = []
            picked = []
            for n in self.TOP3:
                for x in lines:
                    nm = str(x[0] or '')
                    if ('影探' in nm and n in nm) or nm == n:
                        top.append(x)
                        picked.append(id(x))
                        break
            body = [x for x in lines if id(x) not in picked]
            four = [x for x in body if '4k' in str(x[0] or '').lower()]
            rest = [x for x in body if '4k' not in str(x[0] or '').lower()]
            fofo = [x for x in rest
                    if str(x[0] or '').startswith('FoFo')]
            if fofo:
                rest = [x for x in rest
                        if not str(x[0] or '').startswith('FoFo')] + fofo
            return top + four + rest
        except Exception:
            return lines
    # --- KISH_LINE_TRIM END ---

    def _pack(self, vod, lines):
        """按源优先级排序 + 去重 + 唯一化线路名 + 写回 vod_play_from/url。"""
        try:
            lines = sorted(lines, key=lambda x: self._r4(x[0]))
        except Exception as _e:
            _note('swallow', 'Spider._pack', _e)
        lines = self._trim_lines(lines)
        froms, urls, used, seen_sig = [], [], {}, set()
        for name, eps in lines:
            if not eps:
                continue
            nm = clean_name(name) or '线路'
            # 去重判据必须带上首集地址：只按 (名字, 集数) 判重会把两个不同源
            # 恰好同名的线路误删（用户会以为是「线路被删了」）。
            sig = (nm, len(eps), str(eps[0][1] if eps else ''))
            if sig in seen_sig:      # 同名 + 同集数 + 同首集地址 = 真正的重复
                continue
            seen_sig.add(sig)
            if nm in used:
                used[nm] += 1
                nm = '%s·%d' % (nm, used[nm])
            else:
                used[nm] = 1
            froms.append(nm)
            urls.append('#'.join('%s$%s' % (e[0] or '正片', e[1]) for e in eps))
        vod['vod_play_from'] = '$$$'.join(froms)
        vod['vod_play_url'] = '$$$'.join(urls)
        return vod

    def detailContent(self, ids):
        try:
            return self._detail_entry(ids)
        except Exception as _e:
            _note('detail-fail', '', _e)
            return {'list': []}

    def _detail_entry(self, ids):
        if self._diag is not None:
            return self._diag.detailContent(ids)
        raw = ids[0] if isinstance(ids, (list, tuple)) and ids else ids
        tag, vid = self._dec_vid(raw)
        ck = 'kish:%s:%s' % (tag, vid)
        hit = cache_get(ck)
        if hit is not None:
            try:
                return json.loads(hit)
            except Exception as _e:
                _note('swallow', 'Spider.detailContent', _e)

        ob = self._src(tag)
        if ob is None:
            return {'list': []}
        try:
            got = ob.detailContent([vid]) or {}
        except Exception:
            got = {}
        vod = (got.get('list') or [None])[0]
        if not isinstance(vod, dict):
            return {'list': []}

        title = str(vod.get('vod_name') or '')
        # 个别源（FoFo）详情只回数字 id 当片名，跨源补线路会全部匹配失败；
        # 用列表/搜索时记下的真实片名兜底，并修正壳里显示的名字。
        if len(title.strip()) < 2 or title.strip().isdigit():
            alt = _TITLE_MEMO.get(str(raw)) or ''
            if alt:
                title = alt
                vod['vod_name'] = alt
        vod['vod_id'] = self._enc_vid(tag, vod.get('vod_id') or vid)

        cid = str(vod.get('vod_id') or '')
        base_lines = []
        try:
            base_lines.extend(self._digest(tag, vod, cid))
        except Exception as _e:
            _note('swallow', 'Spider.detailContent', _e)

        # 其余源并发跑；首屏只等「够用」（FILL_BUDGET / FILL_ENOUGH），
        # 没赶上的源继续在后台补，补完直接刷新缓存。
        box, ths = self._fill_start(tag, title)
        # 本金源自己就只有一两条线路（典型：首页回落到小鸡，小鸡只给 ZJ4K/CO4K），
        # 这时候用户点进去只会看到一个源，必须多等一会儿让影探/找剧/FoFo 补上来。
        # 本金源线路已经够多就按常规预算走，不为「多几个源」硬拖。
        budget = self.FILL_BUDGET if len(base_lines) >= 3 else self.FILL_FULL
        if tag != 'yt' and len(base_lines) < 6:
            budget = self.FILL_YT        # 线路不全：等影探把整张线路表带回来
        self._wait_yield(box, ths, base_lines, budget, tag=tag)

        lines = list(base_lines) + self._digest_box(tag, box, cid)
        try:
            srcs = [t for t in self.ORDER
                    if t == tag or (isinstance(box.get(t), dict)
                                    and self._count_lines({t: box[t]}) > 0)]
            _idx_put(self._base_name(title), srcs)
        except Exception as _e:
            _note('swallow', 'Spider.detailContent', _e)
        fresh = self._pack(dict(vod), lines)
        # 记 _pack 之后的顺序：换源时第一条就是最快的（小山·蓝光4K）
        # 线路表另存一份到进程内备忘，键就是播放码里的 cid。取流失败要回查
        # 「同片其它线路」时直接读这里，不必再解一层缓存键、也不必重拉详情。
        try:
            memo = self.__dict__.setdefault('_line_memo', {})
            memo[cid] = (fresh.get('vod_play_from') or '',
                         fresh.get('vod_play_url') or '')
            if len(memo) > 60:
                for _k in list(memo)[:20]:
                    memo.pop(_k, None)
        except Exception as _e:
            _note('swallow', 'Spider.detailContent', _e)
        result = {'list': [fresh]}
        try:
            n_line = len([x for x in str(fresh.get('vod_play_from') or '')
                          .split('$$$') if x])
            # 只出一个源、线路很少：说明别的源这次没赶上，短缓存 25 秒，
            # 用户退出再进就会重新聚合；缓存 5 分钟会让人以为永远只有这个源。
            ttl = self.CACHE_TTL if n_line >= 4 else 25
            cache_put(ck, json.dumps(result, ensure_ascii=False), ttl)
        except Exception as _e:
            _note('swallow', 'Spider.detailContent', _e)

        alive = any(t.is_alive() for t in ths)
        if alive:
            try:
                threading.Thread(target=self._topup, daemon=True,
                                 args=(ck, vod, tag, base_lines, box, ths,
                                       cid)).start()
            except Exception as _e:
                _note('swallow', 'Spider.detailContent', _e)
        elif n_line < 4 or len(box) < 2:
            # 线程全结束却几乎没补到东西（典型是第一轮「冷启动」超时）：
            # 隔 1.2 秒再补一轮，补到的结果直接重写缓存，用户退出去再进就有。
            try:
                threading.Thread(target=self._fill_retry, daemon=True,
                                 args=(ck, vod, tag, base_lines, box, cid)).start()
            except Exception as _e:
                _note('swallow', 'Spider.detailContent', _e)
        return result

    def _fill_retry(self, ck, vod, tag, base_lines, box, cid='', delay=1.2):
        """首屏只凑到一个源时的第二轮补线（后台跑，重写缓存）。

        为什么需要它：第一次进详情往往是「冷」的 —— 找剧要先建游客会话、
        影探要握手、枫奇要过验证码，这些准备工作第一次都要现做，于是补线
        全部超时，只剩本金源。等这些会话建好（比如先搜一次），再进来就
        什么都有了 —— 用户看到的就是「从搜索点进去线很多，从分类点进去
        只有小鸡，先搜一次再点又变多了」。
        这里不等用户手动触发，首屏返回 1.2 秒后自动把没回来的源再问一遍。
        """
        try:
            lock = self.__dict__.setdefault('_retry_lock', threading.Lock())
            extra = 0.0
            if not lock.acquire(False):
                return                       # 已经有一轮在跑，别叠加
            try:
                last = self.__dict__.get('_retry_at') or 0.0
                extra = max(0.0, 4.0 - (time.time() - last))
                self.__dict__['_retry_at'] = time.time() + extra
            finally:
                lock.release()
            time.sleep(max(0.0, delay) + extra)
            title = str(vod.get('vod_name') or '')
            if not title:
                return
            skip = set(box.keys())
            skip.add(tag)
            box2, ths2 = self._fill_start(tag, title, skip=skip)
            if not ths2:
                return
            self._wait_lines(box2, ths2, 6.0, 8)
            if not box2:
                return
            box.update(box2)
            lines = list(base_lines) + self._digest_box(tag, box, cid)
            if not lines:
                return
            out = self._pack(dict(vod), lines)
            n_new = len([x for x in str(out.get('vod_play_from') or '')
                         .split('$$$') if x])
            old = cache_get(ck)
            n_old = 0
            if old:
                try:
                    n_old = len([x for x in str((json.loads(old).get('list')
                                                 or [{}])[0].get('vod_play_from') or '')
                                 .split('$$$') if x])
                except Exception:
                    n_old = 0
            if n_new > n_old:
                cache_put(ck, json.dumps({'list': [out]}, ensure_ascii=False),
                          self.CACHE_TTL)
        except Exception as _e:
            _note('swallow', 'Spider._fill_retry', _e)

    def _topup(self, ck, vod, tag, base_lines, box, ths, cid=''):
        """后台把没赶上的源等回来，再按全量线路重写一次缓存。"""
        try:
            deadline = time.time() + self.TOPUP_BUDGET
            for th in ths:
                th.join(max(0.05, deadline - time.time()))
            if not box:
                return
            lines = list(base_lines) + self._digest_box(tag, box, cid)
            if not lines:
                return
            out = self._pack(dict(vod), lines)
            _n_new = len([x for x in str(out.get('vod_play_from') or '')
                          .split('$$$') if x])
            _old = cache_get(ck)
            if _old:
                try:
                    _ov = (json.loads(_old).get('list') or [{}])[0]
                    _n_old = len([x for x in str(_ov.get('vod_play_from') or '')
                                  .split('$$$') if x])
                except Exception:
                    _n_old = 0
                if _n_old > _n_new:
                    return               # 已有缓存更全，别缩水
            cache_put(ck, json.dumps({'list': [out]}, ensure_ascii=False),
                      self.CACHE_TTL + 120)
        except Exception as _e:
            _note('swallow', 'Spider._topup', _e)

    # ---------------- 播放 ----------------
    def _play_alt(self, tag, cid, ep, cur_id):
        """本条线路取流失败时，回查同片其它线路，返回第一条真能播的。

        线路表在 detailContent 阶段已经连同编码好的播放码写进缓存，这里不再
        请求详情页，只按缓存里的 vod_play_url 逐条重试。同一集的候选排在前面，
        免得「换到的线路放的是别的集」。每条候选 PLAY_ALT_TRY 秒，总预算
        PLAY_ALT_BUDGET，用完就认命，不在坏源上无限等。
        """
        if not cid:
            return None
        try:
            vod = None
            pair = (self.__dict__.get('_line_memo') or {}).get(cid)
            if pair:
                vod = {'vod_play_from': pair[0], 'vod_play_url': pair[1]}
            else:
                for key in ('kish:%s:%s' % (tag, cid),
                            'kish:%s:%s' % self._dec_vid(cid)):
                    hit = cache_get(key)
                    if hit:
                        vod = (json.loads(hit).get('list') or [{}])[0]
                        break
        except Exception:
            vod = None
        if not isinstance(vod, dict):
            return None
        froms = str(vod.get('vod_play_from') or '').split('$$$')
        urls = str(vod.get('vod_play_url') or '').split('$$$')
        # 目标集：ep 载荷第一段是真集号（旧缓存是行内序号，所以再用集名解一次）
        tgt = self._ep_no(ep)
        tgt_name = str(ep or '').split('\x1e')[-1]
        tgt_norm = self._ep_norm(tgt_name) or self._ep_norm(ep)
        FILMISH = ('正片', 'hd', '高清', '全集', '完整版', 'movie', 'tc', 'bd')
        cands = []
        for i, seg in enumerate(urls):
            flag = froms[i] if i < len(froms) else ''
            for part in str(seg).split('#'):
                nm, sep, pid = part.partition('$')
                if not sep or not pid or pid == cur_id:
                    continue
                atag, _aflag, _apid, _c, aep = self._dec_play(pid)
                cn = self._ep_no(aep)
                if cn is None:
                    cn = self._ep_no(nm)
                cn_norm = self._ep_norm(aep) or self._ep_norm(nm)
                if tgt is not None and cn is not None:
                    hit = (cn == tgt)
                elif tgt_norm and cn_norm:
                    hit = (cn_norm == tgt_norm)
                else:
                    hit = bool(tgt_norm and (tgt_norm in FILMISH)
                               and (cn_norm in FILMISH))
                # 综艺/长片分上下：集号相同也要分段相同，否则「下」会播成「上」
                if hit:
                    tp = self._ep_part(tgt_name) or self._ep_part(ep)
                    cp = self._ep_part(aep) or self._ep_part(nm)
                    if (tp or cp) and tp != cp:
                        hit = False
                # 只认同一集：宁可这条线失败，也绝不把第 5 集换成第 1 集
                if not hit:
                    continue
                cands.append(((0 if atag != tag else 1), flag, pid))
        if not cands:
            _note('play-alt-nomatch', tag,
                  '第%s集在其它线路里没有同集候选' % (tgt if tgt is not None else tgt_name))
            return None
        cands.sort(key=lambda x: x[0])
        deadline = time.time() + self.PLAY_ALT_BUDGET
        for n, (_rank, flag, pid) in enumerate(cands[:6], 1):
            left = deadline - time.time()
            if left <= 0.4:
                break
            atag, aflag, apid, _c, _e = self._dec_play(pid)
            ob = self._src(atag)
            if ob is None:
                continue
            box = {}

            def work(o=ob, f=aflag or flag, p=apid):
                try:
                    box['r'] = o.playerContent(f, p, None)
                except Exception as _e:
                    _note('swallow', '_play_alt.work', _e)

            th = threading.Thread(target=work)
            th.daemon = True
            th.start()
            th.join(min(self.PLAY_ALT_TRY, left))
            got = box.get('r')
            if kish_play_ok(got):
                _note('play-alt', '%s->%s' % (tag, atag), '第%d条候选命中' % n)
                return got
        return None

    def playerContent(self, flag, id, vipFlags=None):
        if self._diag is not None:
            return self._diag.playerContent(flag, id, vipFlags)
        tag, oflag, pid, cid, ep = self._dec_play(id)
        empty = {'parse': 0, 'jx': 0, 'url': ''}
        ob = self._src(tag)
        box = {}

        def work():
            try:
                box['r'] = ob.playerContent(oflag or flag, pid, vipFlags)
            except Exception as _e:
                _note('swallow', 'playerContent.work', _e)

        th = None
        head = 4.5 if tag == 'ff' else self.PLAY_HEAD
        if ob is not None:
            th = threading.Thread(target=work)
            th.daemon = True
            th.start()
            th.join(head)      # FoFo 取流常需 2.8~3.6s，单独放宽，避免被误杀换源
        got = box.get('r')
        if kish_play_ok(got):
            return got
        # 本源没在 head 时间内出地址：立刻并行让「同片其它线路」开跑，
        # 谁的地址先到就用谁的。串行做的话，本源慢 7 秒 + 换源 4.5 秒，
        # 一集要等十几秒——用户看到的就是「点了没反应」。
        altbox = {}

        def alt_work():
            try:
                altbox['r'] = self._play_alt(tag, cid, ep, id)
            except Exception as exc:
                _note('play-alt', tag, exc)

        alt_th = None
        if th is not None and th.is_alive():
            alt_th = threading.Thread(target=alt_work)
            alt_th.daemon = True
            alt_th.start()
        deadline = time.time() + max(0.2, self.PLAY_BUDGET - head)
        while time.time() < deadline:
            if kish_play_ok(box.get('r')):
                return box['r']
            if kish_play_ok(altbox.get('r')):
                return altbox['r']
            busy = ((th is not None and th.is_alive())
                    or (alt_th is not None and alt_th.is_alive()))
            if not busy:
                break
            time.sleep(0.05)
        got = box.get('r')
        if kish_play_ok(got):
            return got
        alt = altbox.get('r')
        if kish_play_ok(alt):
            return alt
        if alt_th is None:              # 本源线程早就结束了，在这里补一次换源
            try:
                alt = self._play_alt(tag, cid, ep, id)
            except Exception as exc:
                _note('play-alt', tag, exc)
                alt = None
            if kish_play_ok(alt):
                return alt
        return got if isinstance(got, dict) else empty

# ======================================================================
# 空模板：自动装配（UCATS 映射 / UMAP 筛选键 / 首页入口）
# ======================================================================
_TPL_CACHE = {}          # tag -> (时间, homeContent 原始结果)

_TPL_TTL = 600

_TPL_CAP = 0             # 每个源挂几个分类；0 = 全部挂上

_TPL_BUDGET = 6.0        # 拉各源首页的总预算（秒）

_TPL_WIRED = {'done': False, 'sig': ''}

def _tpl_pull(sp):
    """并发拉各源的 homeContent(True)，带缓存。返回 {tag: data}。"""
    import time as _t
    now = _t.time()
    tags = list(getattr(sp, 'ORDER', ()) or ())
    pend = [t for t in tags
            if not (_TPL_CACHE.get(t) and now - _TPL_CACHE[t][0] < _TPL_TTL)]
    if pend:
        box = {}

        def work(tag):
            try:
                ob = sp._src(tag)
                if ob is not None:
                    box[tag] = ob.homeContent(True) or {}
            except Exception:
                return

        ths = []
        for tag in pend:
            th = threading.Thread(target=work, args=(tag,))
            th.daemon = True
            th.start()
            ths.append(th)
        deadline = _t.time() + _TPL_BUDGET
        for th in ths:
            th.join(max(0.0, deadline - _t.time()))
        for tag in pend:
            if isinstance(box.get(tag), dict):
                _TPL_CACHE[tag] = (now, box[tag])
    return dict((t, _TPL_CACHE[t][1]) for t in tags if _TPL_CACHE.get(t))

# 比原版更宽的分类名猜测表：各站的叫法不统一（记录片/纪录片、国漫/番剧）
_TPL_GUESS = (('doc', ('纪录', '记录', '专题', '纪实')),
              ('short', ('短剧', '竖屏', '微短', '小剧场')),
              ('anime', ('动漫', '动画', '番剧', '国漫', '日漫', '漫画', '二次元')),
              ('variety', ('综艺', '真人秀', '脱口秀', '访谈')),
              ('movie', ('电影', '片库', '影片', '剧场版', '剧场')),
              ('tv', ('电视剧', '连续剧', '剧集', '剧')))

def _tpl_which(cname):
    """按分类名猜通用类（比原版 _uf_which 的词表宽，各站叫法不一样）。"""
    name = text(cname)
    if not name:
        return ''
    for key, words in _TPL_GUESS:
        if any(w in name for w in words):
            return key
    return ''

_TPL_KEYS = {'genre': ('class', '类型', 'genre', 'type', 'cate', 'cid', 't'),
             'area': ('area', '地区', 'region'),
             'year': ('year', '年份', 'y'),
             'sort': ('by', 'sort', '排序', 'order')}

def _tpl_wire(sp, data):
    """把各源首页里报的分类名/筛选键，装配成通用分类映射和 UMAP。

    模板把 UCATS 的映射清空了（那些是 Kishuto 自带源的 type_id，对别人的源
    没有意义），所以这里按分类名字（电影/电视剧/综艺/动漫/短剧/纪录）现认一遍，
    再把筛选键（class/area/year/by 之类）对到统一键上，通用页的筛选才不会失效。
    """
    order = list(getattr(sp, 'ORDER', ()) or ())
    sig = '|'.join(order)
    # 有源还没认出任何通用类映射（多半是首次拉首页时它超时了），就重跑一遍
    _new = bool(sp.UCATS) and isinstance(sp.UCATS[0][2], (tuple, list))
    missing = [] if _new else [t for t in order
                               if not any(t in mp for _k, _n, mp in sp.UCATS)]
    if _TPL_WIRED['done'] and _TPL_WIRED['sig'] == sig and not missing:
        return
    tid = dict((k, dict(mp) if isinstance(mp, dict) else {})
               for k, _n, mp in sp.UCATS)
    umap = dict(getattr(sp, 'UMAP', {}) or {})
    for tag in order:
        d = data.get(tag) or {}
        for c in as_list(d.get('class')):
            if not isinstance(c, dict):
                continue
            cid, cname = text(c.get('type_id')), text(c.get('type_name'))
            if not cid or not cname:
                continue
            key = _tpl_which(cname)
            if key and not tid.get(key, {}).get(tag):
                tid.setdefault(key, {})[tag] = cid
        keys = set()
        for v in (d.get('filters') or {}).values():
            for it in as_list(v):
                if isinstance(it, dict):
                    k = str(it.get('key') or '')
                    if k:
                        keys.add(k)
        m = {}
        for un, cands in _TPL_KEYS.items():
            for c in cands:
                if c in keys:
                    m[un] = c
                    break
        if m:
            umap[tag] = m
    sp.UMAP = umap
    if _new:
        # 新配置（词表）：编号不落配置，由 _uf_catalog 运行时按词表在各源定位。
        # 这里回写会把词表覆盖成编号映射，必须早退；UMAP 已经补好了。
        _TPL_WIRED['done'] = True
        _TPL_WIRED['sig'] = sig
        return
    sp.UCATS = tuple((k, n, tid.get(k, {})) for k, n, _mp in sp.UCATS)
    sp.UF_EXTRA = tuple(order)      # 所有源的分类 id 都由服务端下发，全走动态识别
    # 目录缓存里有旧的 tidmap，重建一次
    try:
        sp._uf = {'at': 0, 'opts': {}, 'tid': {}, 'building': False, 'b_at': 0}
    except Exception:
        pass
    _TPL_WIRED['done'] = True
    _TPL_WIRED['sig'] = sig


def _fit_args(fn):
    """按方法签名裁参数：源只写了 (key, quick)，壳传 (key, quick, pg) 也不炸。"""
    try:
        import inspect as _ins
        ps = list(_ins.signature(fn).parameters.values())
        if any(p.kind == p.VAR_POSITIONAL for p in ps):
            return fn
        n = len([p for p in ps
                 if p.kind in (p.POSITIONAL_ONLY, p.POSITIONAL_OR_KEYWORD)])
    except Exception:
        return fn

    def wrap(*a, **k):
        return fn(*a[:n], **k)

    wrap.__name__ = getattr(fn, '__name__', 'fn')
    return wrap


_TPL_ORIG_SRC = Spider._src


def _tpl_src(self, tag):
    """子源方法参数自适应。

    有的源写得比标准少一个参数（懂片帝 searchContent(self, key, quick) 没有
    pg），壳按标准传三个就 TypeError，被 except 吞掉 —— 表现是「栏目里有这个
    源、通用页也有它的片，但搜索永远搜不到」。这里按签名裁一次参数。

    放在补丁区（而不是 Spider 类里）是有意的：`tvtool --refresh-tpl` 会把整个
    _tpl_* 区块换成当前模板的版本，这样老的合并产物也能拿到这个修复。
    """
    ob = _TPL_ORIG_SRC(self, tag)
    if ob is not None and not getattr(ob, '_fit_ok', False):
        try:
            ob.searchContent = _fit_args(ob.searchContent)
            ob.categoryContent = _fit_args(ob.categoryContent)
            ob.detailContent = _fit_args(ob.detailContent)
            ob._fit_ok = True
        except Exception as _e:
            _note('swallow', 'Spider._src.fit', _e)
    return ob


Spider._src = _tpl_src

_TPL_ORIG_EXT = Spider._uf_extend


def _tpl_extend(self, tag, ucat, extend):
    """没有筛选映射的源，在用户选了条件时整源跳过。

    橘汁这类源 homeContent 不提供 filters，UMAP 里就没有它。原来这种源会拿到
    空 extend（=不过滤）照样出片，于是"点了动作片，前几屏全是 2019 年的文艺片"，
    看起来就是筛选失效。默认条件（全部/默认）时仍然照常出片。
    """
    m = self.UMAP.get(tag) or {}
    if not m:
        for cn, un in self.UKEYS:
            lab = str((extend or {}).get(cn) or '').strip()
            if lab and lab not in ('全部', '默认'):
                return None
        return {}
    return _TPL_ORIG_EXT(self, tag, ucat, extend)


Spider._uf_extend = _tpl_extend



def _tpl_classes(sp, data):
    out = []
    # 默认一个源都不上首页：源多了顶上一字排开会很难看，
    # 需要哪个源的栏目，就把那个 tag 加进 HOME_SHOW。
    _order = tuple(getattr(sp, 'ORDER', ()) or ())
    for tag in list(getattr(sp, 'HOME_SHOW', ()) or ()):
        if tag not in _order:
            # 挂上去也点不开（categoryContent 里找不到这个源），干脆不挂
            try:
                _note('warn', 'HOME_SHOW', '%s 不在 ORDER %s' % (tag, list(_order)))
            except Exception:
                pass
            continue
        d = data.get(tag) or {}
        label = (getattr(sp, 'LABELS', {}) or {}).get(tag) or tag
        # 逐源上限优先：HOME_NUM 里写了就按那个数，没写才用全局 _TPL_CAP
        try:
            num = int((getattr(sp, 'HOME_NUM', {}) or {}).get(tag) or 0)
        except Exception:
            num = 0
        cap = num or _TPL_CAP or None
        for c in as_list(d.get('class'))[:cap]:
            if not isinstance(c, dict):
                continue
            tid = c.get('type_id')
            if tid in (None, ''):
                continue
            out.append({'type_id': '%s|%s' % (tag, tid),
                        'type_name': '%s·%s' % (label, c.get('type_name') or tid)})
    return out

_TPL_ORIG_HOME = Spider.homeContent

_TPL_ORIG_CAT = Spider.categoryContent

def _tpl_home(self, filter=True):
    # HOME_CHAIN 没填就自动用 ORDER 的前两个：首页走"逐源探测"，
    # 分类数量才会被 HOME_CLASS_MAX 限住，而不是把每个源的全部目录摊开。
    try:
        if not self.HOME_CHAIN and self.ORDER:
            self.HOME_CHAIN = tuple(self.ORDER[:2])
    except Exception:
        pass
    # 拉各源首页（为了自动接线）跟本模板自己的首页并行跑，别串起来等两遍
    res = {}

    def _bg():
        try:
            res['data'] = _tpl_pull(self)
        except Exception:
            res['data'] = {}

    th = threading.Thread(target=_bg)
    th.daemon = True
    th.start()
    got = _TPL_ORIG_HOME(self, filter)
    th.join(1.5)
    data = res.get('data') or {}
    extra = []
    try:
        _tpl_wire(self, data)
        extra = _tpl_classes(self, data)
    except Exception:
        extra = []
    if not isinstance(got, dict):
        got = {}
    # 只保留「通用·xx」，具体源的栏目由 HOME_SHOW 决定，
    # 这样无论 _home_best 抽到哪个源、_home_all 摊了几个源，顶上都是可控的。
    cl = [c for c in (got.get('class') or [])
          if isinstance(c, dict)
          and str(c.get('type_id') or '').startswith('U|')]
    have = set(c.get('type_id') for c in cl)
    for c in extra:
        if c['type_id'] not in have:
            cl.append(c)
            have.add(c['type_id'])
    if cl:
        got['class'] = cl
    if not cl:
        got['class'] = [{'type_id': 'tpl|note', 'type_name': '模板·待合并源'}]
    # 具体源分类（yingtan|1 这种）的筛选表：外壳不认这些键，得我们一个个挂上，
    # 否则只有「通用·xx」能筛，源自己的栏目点进去筛选框是空的。
    try:
        fl = got.get('filters')
        if not isinstance(fl, dict):
            fl = {}
            got['filters'] = fl
        for c in extra:
            tag, _sep, tid = str(c['type_id']).partition('|')
            sub = (data.get(tag) or {}).get('filters') or {}
            v = sub.get(tid) if isinstance(sub, dict) else None
            if isinstance(v, list) and v:
                fl[str(c['type_id'])] = v
    except Exception:
        pass
    # 通用页的筛选表也要现挂：_uf_attach 已经跑过，这里补一次。
    # 注意不能写成「filters 为空才补」——只要挂了任何一个具体源栏目的筛选表，
    # filters 就非空，U|movie 这些就永远补不上，影探里通用栏目顶上没有筛选条。
    try:
        _fl = got.get('filters')
        if not isinstance(_fl, dict):
            _fl = {}
            got['filters'] = _fl
        _u = self._uf_attach({'class': [], 'filters': {}, 'list': []}).get('filters') or {}
        for _k, _v in _u.items():
            if _k.startswith('U|') and _v:
                _fl[_k] = _v
    except Exception:
        pass
    if not (got.get('list') or []):
        got['list'] = [{'vod_id': 'tpl|note',
                        'vod_name': '这是空模板，还没有任何源',
                        'vod_pic': '',
                        'vod_remarks': '用 tvtool 合并源后再放进壳'}]
    return got

def _tpl_cat(self, tid, pg='1', filter=True, extend=None):
    if str(tid or '').startswith('tpl|'):
        return {'list': [{'vod_id': 'tpl|note',
                          'vod_name': '这是空模板，还没有任何源',
                          'vod_pic': '',
                          'vod_remarks': '用 tvtool 合并源后再放进壳'}],
                'page': 1, 'pagecount': 1, 'total': 1, 'limit': 20}
    if str(tid or '').startswith('U|') and not _TPL_WIRED['done']:
        try:
            _tpl_wire(self, _tpl_pull(self))
        except Exception:
            pass
    return _TPL_ORIG_CAT(self, tid, pg, filter, extend)

Spider.homeContent = _tpl_home

Spider.categoryContent = _tpl_cat

# ==== 通用栏目运行时补丁（tvtool 生成，勿手改）BEGIN ====

def _uf_is_new(sp):
    # 新配置：UCATS 第三项是词表 tuple；老配置是 {源: 编号} 的 dict
    try:
        u = getattr(sp, 'UCATS', ()) or ()
        return bool(u) and isinstance(u[0][2], (tuple, list, str))
    except Exception:
        return False


def _uf_pick(name, words, title=''):
    # 与 ufcfg.pick 同一套规则：同名 4 > 等值 3 > 前缀 2 > 包含 1，同强度比词长
    n = str(name or '').strip().lower()
    n = n.replace('（', '(').replace('）', ')')
    n = re.sub(r'\s+', '', n)
    if not n:
        return None
    t = str(title or '').strip().lower()
    if t and n == t:
        return (4, len(t))
    best = None
    for w in words:
        w2 = str(w or '').strip().lower()
        if not w2:
            continue
        if n == w2:
            cand = (3, len(w2))
        elif n.startswith(w2):
            cand = (2, len(w2))
        elif w2 in n:
            cand = (1, len(w2))
        else:
            continue
        if best is None or cand > best:
            best = cand
    return best


def _uf_catalog_new(self, force=False):
    """按词表逐源定位栏目编号（编号不落配置，每 900 秒重算一次）。"""
    cat = self._uf
    now = time.time()
    if cat.get('at') and now - cat['at'] < self.UF_TTL:
        return cat
    if cat.get('building') and now - cat.get('b_at', 0) > 15.0:
        cat['building'] = False
    if cat.get('building') and not force:
        return cat
    if not self._uf_lock.acquire(False):
        return cat
    try:
        if cat.get('building') and not force:
            return cat
        cat['building'] = True
    finally:
        self._uf_lock.release()
    cap = max(1, int(getattr(self, 'UF_CAP', 3) or 3))
    budget = float(getattr(self, 'UF_PROBE_BUDGET', 4.5) or 4.5)
    box = {}

    def work(tag, box):
        ob = self._src(tag)
        if ob is None:
            return
        try:
            box[tag] = ob.homeContent(True) or {}
        except Exception as _e:
            _note('uf-src', tag, _e)

    cat['building'] = True
    cat['b_at'] = now
    try:
        box = self._fan_tags(list(self.ORDER), work, budget)
    except Exception as _e:
        cat['building'] = False
        _note('uf-catalog', '', _e)
        return cat
    tidmap = dict((k, {}) for k, _n, _w in self.UCATS)
    for tag in self.ORDER:
        data = box.get(tag)
        if not isinstance(data, dict):
            continue
        rows = []
        seq = 0
        for c in as_list(data.get('class')):
            if not isinstance(c, dict):
                continue
            cid = text(c.get('type_id'))
            cname = text(c.get('type_name'))
            if not cid or not cname:
                continue
            seq += 1
            best = None
            for key, _n, words in self.UCATS:
                one = _uf_pick(cname, words, _n)
                if one and (best is None or one > best[1]):
                    best = (key, one)
            if best:
                rows.append((best[0], best[1][0], best[1][1], seq, cid))
        for key, _n, _w in self.UCATS:
            mine = [r for r in rows if r[0] == key]
            if not mine:
                continue
            mine.sort(key=lambda r: (-r[1], -r[2], r[3]))
            tidmap[key][tag] = '|'.join(r[4] for r in mine[:cap])
    # 筛选表只取每个源的主栏目（第一段），避免两个栏目值域串味
    opts = {}
    for tag in self.ORDER:
        data = box.get(tag)
        if not isinstance(data, dict):
            continue
        fl = data.get('filters') or {}
        m = self.UMAP.get(tag) or {}
        for key, _name, _mp in self.UCATS:
            tid = tidmap[key].get(tag)
            if not tid:
                continue
            main = str(tid).split('|')[0]
            items = fl.get(main)
            if items is None:
                items = fl.get(str(main)) or []
            for it in (items or []):
                if not isinstance(it, dict):
                    continue
                k = str(it.get('key') or '')
                for cn, un in self.UKEYS:
                    sk = m.get(un)
                    if not sk or k != sk:
                        continue
                    bucket = opts.setdefault(key, {}).setdefault(un, {})
                    for o in (it.get('value') or []):
                        if not isinstance(o, dict):
                            continue
                        lab = str(o.get('n') or '').strip()
                        if not lab:
                            continue
                        bucket.setdefault(lab, {})[tag] = o.get('v')
    live = dict((k, dict(v)) for k, v in tidmap.items() if v)
    if opts or live:
        self._uf = {'at': now, 'opts': opts, 'tid': live,
                    'building': False, 'b_at': 0}
    else:
        self._uf = {'at': now - self.UF_TTL + 120.0, 'opts': {}, 'tid': {},
                    'building': False, 'b_at': 0}
    _note('uf-catalog', 'new',
          '%d 类 / %d 源有事 / cap=%d' % (len(live), len(live and list(live.values())[0] or ()), cap))
    return self._uf


def _uf_multitid(fn):
    """一个源在一个通用类下有多个栏目（'47|3|1'）：串行取，合并列表。"""

    def call(tid, *a, **kw):
        segs = [x for x in str(tid or '').split('|') if x.strip()]
        if len(segs) > 1:
            # 带了筛选条件就只问主栏目：筛选值是按主栏目的值域翻出来的，
            # 拿去问别的栏目要么空要么串味，宁可窄一点。
            ext = a[2] if len(a) >= 3 else kw.get('extend')
            if ext:
                segs = segs[:1]
        if len(segs) <= 1 or len(segs) > 8:
            one = segs[0] if segs and len(segs) == 1 and segs[0] != str(tid) else tid
            return fn(one, *a, **kw)
        first = None
        items = []
        for one in segs:
            got = fn(one, *a, **kw) or {}
            if first is None:
                first = got
            items.extend(got.get('list') or [])
        out = dict(first or {})
        out['list'] = items
        return out

    return call


_uf_ORIG_CATALOG = Spider._uf_catalog
_uf_ORIG_ENSURE = Spider._uf_ensure
_uf_ORIG_SRC2 = Spider._src


def _uf_catalog_dispatch(self, force=False):
    if _uf_is_new(self):
        return _uf_catalog_new(self, force)
    return _uf_ORIG_CATALOG(self, force)


def _uf_ensure_dispatch(self, ucat, mapping):
    # 新配置每次全量重扫，不需要“补识别”
    if _uf_is_new(self):
        return mapping
    return _uf_ORIG_ENSURE(self, ucat, mapping)


def _uf_src_dispatch(self, tag):
    ob = _uf_ORIG_SRC2(self, tag)
    if ob is not None and not getattr(ob, '_uf_multi', False):
        try:
            ob.categoryContent = _uf_multitid(ob.categoryContent)
            ob._uf_multi = True
        except Exception as _e:
            _note('swallow', 'Spider._uf_multi', _e)
    return ob


try:
    _uf_ORIG_WIRE = _tpl_wire
except NameError:
    _uf_ORIG_WIRE = None


def _uf_wire_guard(sp, data):
    # 老产物里的 _tpl_wire 头一行是 dict(词表) —— 词表是 tuple 时抛 ValueError，
    # 被 _tpl_home 的 try 吞掉，表现为「首页源栏目全丢 + 通用栏目没有筛选」
    # （因为 sp.UMAP 还没赋值就断了）。这里临时把词表换成空 dict 让它正常跑完
    # （它只负责补 UMAP、回写映射），跑完再把词表还原，不用改产物里的 _tpl_wire。
    if _uf_ORIG_WIRE is None or not _uf_is_new(sp):
        return _uf_ORIG_WIRE(sp, data) if _uf_ORIG_WIRE else None
    keep = sp.UCATS
    try:
        sp.UCATS = tuple((k, n, {}) for k, n, _w in keep)
        return _uf_ORIG_WIRE(sp, data)
    finally:
        sp.UCATS = keep


if _uf_ORIG_WIRE is not None:
    _tpl_wire = _uf_wire_guard

Spider._uf_catalog = _uf_catalog_dispatch
Spider._uf_ensure = _uf_ensure_dispatch
Spider._src = _uf_src_dispatch
# ==== 通用栏目运行时补丁 END ====
