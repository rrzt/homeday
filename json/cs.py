# -*- coding: utf-8 -*-

# >>> tvtool 说明 BEGIN
# ====================================================================
# 本文件由 tvtool 合并生成。下面是「合了哪些源」和「常用开关」，
# 改数值就能调行为，不用改逻辑。整段会在下次合并时被替换。
# ====================================================================
#
# 【合并了哪些源】
#   去向       tag        类名                     来源文件
#   外层       fo         FoSpider               FoFo.py
#   外层       x1         X1Spider               咕噜.py
#   外层       x12        X12Spider              山楂.py
#   外层       kz         KzSpider               影探.py
#   外层       do         DoSpider               懂片帝.py
#   外层       zh         ZhSpider               找剧.py
#   外层       x13        X13Spider              橘汁.py
#   外层       az         AzSpider               河豚.py
#   外层       x14        X14Spider              珀末.py
#   外层       ka         KaSpider               看剧.py
#   外层       x15        X15Spider              看客.py
#
# 【常用开关】都在 class Spider: 里，直接改等号右边
#   名称               当前值          作用
#   HOME_SHOW        ('kz',)      首页顶上挂哪些源的栏目（tag 元组，空=只留通用类）
#   HOME_NUM         {'kz': 8}    逐源限制栏目数：tag 到个数的映射，不写=全部
#   HOME_BUDGET      4.5          首页各源并发预算，秒；调小更快但可能漏源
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
# 【参数改动（相对模板默认）】
#   HOME_BUDGET    8.0 -> 4.5    第 15679 行
#   TOP3           3 条 -> 4 条  (+1 -0)    第 17360 行
#   LINE_FIRST     12 条 -> 10 条  (+4 -6)    第 17309 行
#   BAD_LINES      7 条 -> 6 条  (+0 -1)    第 17308 行
#   REAL4K         23 条 -> 19 条  (+1 -5)    第 17307 行
# （由 tvtool 参数页写入，重新生成会回到模板默认值）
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
# 模块：X15Spider（由 tvtool 合并，来源：看客）
# ======================================================================

try:
    from concurrent.futures import ThreadPoolExecutor
except Exception:
    ThreadPoolExecutor = None
try:
    import hashlib
except Exception:
    hashlib = None
try:
    import json
except Exception:
    json = None
try:
    from urllib import parse
except Exception:
    parse = None
try:
    import re
except Exception:
    re = None
try:
    from urllib import request
except Exception:
    request = None
try:
    import time
except Exception:
    time = None


def x15_rc4_pure(key, data):
    if isinstance(key, str):
        key = key.encode()
    S = list(range(256)); j = 0
    for i in range(256):
        j = (j + S[i] + key[i % len(key)]) & 0xFF
        S[i], S[j] = S[j], S[i]
    i = j = 0
    out = bytearray()
    for b in data:
        i = (i + 1) & 0xFF
        j = (j + S[i]) & 0xFF
        S[i], S[j] = S[j], S[i]
        out.append(b ^ S[(S[i] + S[j]) & 0xFF])
    return bytes(out)


x15_BOOT_CFG = {
    "pgUrl": "http://43.248.117.4:1122",
    "yryUrl": "http://43.248.117.45:6001",
    "basePath": "localhost",
    "client": "http://43.248.117.45:6001/Client",
    "auth": "Basic Og==",
    "pgKey": "520720ygq",
    "yryKey": "GN8ZGa4DmaHQrHhSTyQ3FwnhCQt68EXQ",
    "loginMode": 4,
}


x15_APP_ID = "10000"


x15_home_cache = {}   # 首页推荐缓存（10 分钟）


x15_UA = {"User-Agent": "Dalvik/2.1.0", "Connection": "Keep-Alive"}


x15_G = {"pgUrl": "", "yryUrl": "", "basePath": "", "client": "", "auth": "",
      "pgKey": "", "yryKey": "", "token": "", "clientMode": 1, "maxClient": 2,
      "loginMode": 4, "booted": False, "regged": False,
      "user": "", "pwd": "", "markcode": ""}


def x15_md5(s): return hashlib.md5(str(s).encode()).hexdigest()


def x15_rc4(key, data):
    return x15_rc4_pure(key, data)


def x15_l(e, n): return x15_rc4(n, str(e).encode()).hex()


def x15_u(hexs, key=None):
    return x15_rc4(key or x15_G["pgKey"], bytes.fromhex(str(hexs))).decode("utf-8", "replace")


def x15_http(url, data=None, headers=None, timeout=10):
    h = dict(x15_UA); h.update(headers or {})
    if x15_G["auth"]: h["Authorization"] = x15_G["auth"]
    body = None
    if data is not None:
        body = parse.urlencode(data).encode()
        h["Content-Type"] = "application/x-www-form-urlencoded"
    req = request.Request(url, data=body, headers=h, method="POST" if body else "GET")
    with request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "replace")


def x15_w(content):
    try: return json.loads(x15_u(content.strip()))
    except Exception: return json.loads(content)


def x15_S():
    tt = str(int(time.time()))
    return "key=" + x15_l(tt, tt) + "&tt=" + tt


def x15_boot():
    """静态配置直载（原 COS 拉配置 + 密钥协商链已剥出固化，启动零额外请求）"""
    if x15_G["booted"]:
        return bool(x15_G["pgUrl"])
    try:
        for k, v in x15_BOOT_CFG.items():
            x15_G[k] = v
        x15_G["booted"] = True
    except Exception:
        x15_G["booted"] = False
    return x15_G["booted"]


def x15_reg_login():
    if x15_G["regged"]: return
    if not (x15_G["user"] and x15_G["pwd"] and x15_G["markcode"]):
        import random
        if x15_G["loginMode"] == 2:
            c = "".join(random.choice("0123456789abcdef") for _ in range(16))
        elif x15_G["loginMode"] == 3:
            c = "".join("%02X" % random.randrange(256) for _ in range(6))
        else:
            c = "".join(str(random.randrange(256) % 10) for _ in range(9))
        x15_G["user"] = x15_G["pwd"] = x15_G["markcode"] = c
        try:
            ip = x15_http(x15_G["yryUrl"] + "/ip.json").strip()
            tt = str(int(time.time()))
            c2 = ("user=%s&password=%s&markcode=%s&t=%s&name=xiaomi&phone=xiaomi"
                  % (x15_G["user"], x15_G["pwd"], x15_G["markcode"], tt))
            x15_http("http://%s/api.php?app=%s&act=user_reg" % (ip, x15_APP_ID),
                  data={"data": x15_l(c2, x15_G["pgKey"]), "sign": x15_md5(c2 + "&" + x15_G["pgKey"])})
        except Exception: pass
    try:
        tt = str(int(time.time()))
        a = "account=%s&password=%s&markcode=%s&t=%s" % (x15_G["user"], x15_G["pwd"], x15_G["markcode"], tt)
        r = json.loads(x15_http(x15_G["yryUrl"] + "/api.php?app=%s&act=user_logon" % x15_APP_ID,
                             data={"data": x15_l(a, x15_G["pgKey"]), "sign": x15_md5(a + "&" + x15_G["pgKey"])}))
        msg = r["msg"]
        try: x15_G["token"] = json.loads(x15_u(msg, x15_G["yryKey"]))["token"]
        except Exception: x15_G["token"] = json.loads(msg)["token"]
        x15_G["regged"] = bool(x15_G["token"])
    except Exception:
        x15_G["regged"] = False


def x15_url_seems_ok(u):
    """拿到的链先探 64B：站方错误页是 JSON（{"code":201,...}），不能给播放器"""
    try:
        req = request.Request(u, headers={"User-Agent": "Windows", "Range": "bytes=0-63"})
        with request.urlopen(req, timeout=6) as r:
            head = r.read(64)
            return not (head[:1] == b"{" and b'"code"' in head[:40])
    except Exception:
        return True       # 网络原因不否定，交给播放器自己试


def x15_group_merge(lst):
    """搜索/首页通用归组：按「剧名+季号」把同剧同季的多张卡合并成一张
    （vod_id 用 | 连接多 id，详情点进去自动聚合全部线路、4K 排第一）"""
    def _norm(s):
        return re.sub(r"[\s\-_.·:：,，.。!！?？()'\"'\"“”‘’()（）\[\]【】《》<>]+", "", str(s or "")).lower()
    def _season_key(s):
        n = _norm(s)
        n = re.sub(r"4k$", "", n)          # 谷雨4k/谷雨(4K) 与 谷雨 同键
        m = re.search(r"第(\d{1,2})[季部]", n)
        if m:
            return (n[:m.start()], m.group(1))
        m = re.search(r"^(.*?)(\d{1,2})$", n)
        if m and m.group(2) in ("2", "3", "4", "5", "6"):
            return (m.group(1), m.group(2))
        return (n, "")
    groups = []
    for v in (lst or []):
        k = _season_key(v.get("vod_name"))
        hit = None
        for g in groups:
            if g[0] == k:
                hit = g; break
        if hit:
            hit[1].append(v)
        else:
            groups.append((k, [v]))
    out = []
    for _k, members in groups:
        if len(members) == 1:
            out.append(members[0]); continue
        best = members[0]
        for v in members:
            if re.search(r"第\s*\d{1,2}\s*[季部]", v.get("vod_name") or ""):
                best = v; break
        merged = dict(best)
        merged["vod_id"] = "|".join(x["vod_id"] for x in members)
        merged["vod_remarks"] = (best.get("vod_remarks") or "") + " ·多源合并"
        out.append(merged)
    return out


def x15_4k_pool():
    """4K 分类条目池（1-2 页，缓存 10 分钟）——同剧 4K 上传版的归组合并原料"""
    now = time.time()
    ent = x15_home_cache.get("4k_pool")
    if ent and ent[0] > now:
        return ent[1]
    pool = []
    try:
        cats = x15_w(x15_http(x15_G["pgUrl"] + "/api.php/" + x15_G["basePath"] + "/Category?" + x15_S()))
        k4 = next((c["type_en"] for c in cats if "4k" in (c.get("type_name") or "").lower()), "")
        if k4:
            for pg in (1, 2):
                try:
                    d = x15_w(x15_http(x15_G["pgUrl"] + "/api.php/" + x15_G["basePath"] + "/vod/?ac=list&class=%s&page=%d&%s" % (k4, pg, x15_S())))
                    items = d.get("data") or []
                    if not items:
                        break
                    for a in items:
                        pool.append({"vod_id": a.get("tjurl") or a.get("nextlink") or "",
                                     "vod_name": a.get("tjinfo") or a.get("title") or "",
                                     "vod_pic": a.get("tjpicurl") or a.get("pic") or "",
                                     "vod_remarks": a.get("state") or "",
                                     "vod_year": str(a.get("pubtime") or "")[:4]})
                except Exception:
                    break
    except Exception:
        pass
    x15_home_cache["4k_pool"] = (now + 600, pool)
    return pool


class X15Spider:
    def init(self, extend=""):
        x15_G["booted"] = False; x15_boot()

    def homeContent(self, filter):
        classes = [{"type_id": "home", "type_name": "首页"}]
        if x15_boot():
            try:
                for c in x15_w(x15_http(x15_G["pgUrl"] + "/api.php/" + x15_G["basePath"] + "/Category?" + x15_S())):
                    if str(c.get("type_status")) == "1" and "4k" not in (c.get("type_name") or "").lower():
                        classes.append({"type_id": c["type_en"], "type_name": c["type_name"]})
            except Exception: pass
        filters = {}
        if filter:
            def _vals(names):
                return [{"n": "全部", "v": ""}] + [{"n": n, "v": n} for n in names]
            rows = [
                {"key": "by", "name": "排序",
                 "value": _vals(["time", "hits", "score"])},
                {"key": "class", "name": "题材",
                 "value": _vals(["武侠", "仙侠", "玄幻", "古装", "宫廷", "都市", "悬疑", "推理",
                                  "喜剧", "爱情", "科幻", "奇幻", "动画", "冒险", "战争", "历史",
                                  "犯罪", "剧情", "家庭", "青春", "恐怖", "惊悚", "真人秀", "歌舞"])},
                {"key": "area", "name": "地区",
                 "value": _vals(["大陆", "香港", "台湾", "美国", "韩国", "日本", "泰国",
                                  "英国", "法国", "印度", "新加坡", "其他"])},
                {"key": "year", "name": "年份",
                 "value": _vals([str(y) for y in range(2026, 2009, -1)])},
                {"key": "lang", "name": "语言",
                 "value": _vals(["国语", "粤语", "英语", "韩语", "日语", "泰语", "法语", "其他"])},
            ]
            for c in classes:
                if c["type_id"] != "home":
                    filters[c["type_id"]] = [dict(r, init="") for r in rows]
        return {"class": classes, "filters": filters}

    def homeVideoContent(self):
        if not x15_boot(): return {"list": []}
        now = time.time()
        hit = x15_home_cache.get("k")
        if hit and hit[0] > now:
            return {"list": hit[1]}
        try:
            merged = self._x(x15_w(x15_http(x15_G["pgUrl"] + "/api.php/" + x15_G["basePath"] + "/top?" + x15_S())).get("data"))
        except Exception:
            merged = []
        # 各分类首页再抓前几条（并行），凑满首页
        try:
            # 4K 分类不在首页分类栏显示，但它的条目必须抓：是同剧 4K 上传版的归组原料
            cats = [c for c in x15_w(x15_http(x15_G["pgUrl"] + "/api.php/" + x15_G["basePath"] + "/Category?" + x15_S()))
                    if str(c.get("type_status")) == "1"]
            def _first_page(c):
                try:
                    d = x15_w(x15_http(x15_G["pgUrl"] + "/api.php/" + x15_G["basePath"] + "/vod/?ac=list&class=%s&page=1&%s" % (c["type_en"], x15_S())))
                    return self._x(d.get("data"))[:6]
                except Exception:
                    return []
            with ThreadPoolExecutor(max_workers=6) as ex:
                for part in ex.map(_first_page, cats):
                    merged += part
        except Exception:
            pass
        # 混入 4K 原料池归组：同剧的 4K 上传版并入一张卡（只保留首页原有条目）
        mine = set(v["vod_id"] for v in merged)
        pool = x15_group_merge(merged + x15_4k_pool())
        out = [v for v in pool if any(x in mine for x in str(v["vod_id"]).split("|"))][:30]
        x15_home_cache["k"] = (now + 600, out)
        return {"list": out}

    def categoryContent(self, tid, pg, filter, extend):
        if not x15_boot(): return {"list": [], "page": 1, "pagecount": 1}
        if str(tid) == "home":
            return {"list": self.homeVideoContent()["list"], "page": 1, "pagecount": 1}
        page = int(pg or 1); pc = page
        try:
            ext = extend if isinstance(extend, dict) else {}
            extra = ""
            for _k in ("by", "class", "area", "year", "lang"):
                if ext.get(_k):
                    extra += "%s=%s&" % (_k, parse.quote(str(ext[_k])))
            u = x15_G["pgUrl"] + "/api.php/" + x15_G["basePath"] + "/vod/?ac=list&class=%s&page=%d&%s%s" % (tid, page, extra, x15_S())
            d = x15_w(x15_http(u))
            lst = self._x(d.get("data"))
            # ★ 4K 原料池归组：同剧条目并上 4K 上传版（不新增无关卡片）
            try:
                mine = set(v["vod_id"] for v in lst)
                pool = x15_group_merge(lst + x15_4k_pool())
                lst = [v for v in pool if any(x in mine for x in str(v["vod_id"]).split("|"))]
            except Exception:
                pass
            pc = int(d.get("totalpage") or page)
            if not lst: pc = page
            return {"list": lst, "page": page, "pagecount": pc}
        except Exception:
            return {"list": [], "page": page, "pagecount": pc}

    def searchContent(self, key, quick, pg="1"):
        if not x15_boot(): return {"list": []}
        page = int(pg or 1)
        try:
            u = x15_G["pgUrl"] + "/api.php/" + x15_G["basePath"] + "/So/?ac=list&zm=%s&page=%d&%s" % (parse.quote(str(key)), page, x15_S())
            d = x15_w(x15_http(u))
            lst = self._x(d.get("data"))
            # 去重：同名 OR 名字互为子串（庆余年2/庆余年第二季 这类变体）都视为同片，只留首条
            dedup = x15_group_merge(lst)
            pc = int(d.get("totalpage") or 0) or (page + 1 if len(dedup) >= 10 else page)
            return {"list": dedup, "page": page, "pagecount": pc}
        except Exception:
            return {"list": []}

    def _detail_raw(self, vid):
        if not x15_boot(): return {"list": []}
        vid = str(vid)
        if "|" in vid:
            rows = {}      # 线路显示名 -> (is4k, 集串)
            base = None
            for one in vid.split("|"):
                rd = self.detailContent([one])
                if not rd.get("list"):
                    continue
                d = rd["list"][0]
                base = d
                for ln, u in zip(d["vod_play_from"].split("$$$"),
                                 d["vod_play_url"].split("$$$")):
                    is4k = "4k" in ln.lower()
                    if ln in rows:
                        old4k, oldu = rows[ln]
                        if len(u.split("#")) > len(oldu.split("#")):
                            rows[ln] = (old4k or is4k, u)
                    else:
                        rows[ln] = (is4k, u)
            if not rows or base is None:
                return {"list": []}
            ordered = sorted(rows.items(), key=lambda kv: 0 if kv[1][0] else 1)
            out = dict(base)
            out["vod_play_from"] = "$$$".join(k for k, _v in ordered)
            out["vod_play_url"] = "$$$".join(v[1] for _k, v in ordered)
            return {"list": [out]}
        try:
            x15_reg_login()
            n = "token=%s&t=%s" % (x15_G["token"], str(int(time.time())))
            r = json.loads(x15_http(x15_G["yryUrl"] + "/api.php?app=%s&act=motion" % x15_APP_ID,
                                 data={"data": x15_l(n, x15_G["pgKey"]), "sign": x15_md5(n + "&" + x15_G["pgKey"])}))
            msg = r["msg"]
            x15_G["clientMode"] = int(msg.get("Clientmode") or 0)
            if x15_G["clientMode"] == 0 and str(msg.get("Try")) != "1":
                return {"list": []}
            i = x15_w(x15_http(x15_G["pgUrl"] + "/api.php/" + x15_G["basePath"] + "/vod/%s&%s" % (vid, x15_S())))
            show = {}
            try: plist = json.loads(x15_u(i["player"]))
            except Exception:
                try: plist = json.loads(i["player"])
                except Exception: plist = []
            for p in plist:
                if p.get("from") and p.get("from") != p.get("show"):
                    show[p["from"]] = p["show"]
            # ★ 多线路保留，按「4K 源优先」排序（稳定排序，只在源层级重排，集序不变）
            vlist = i.get("videolist") or {}
            src_rows = []     # (是否4K源, 线路名, 集串)
            for name in vlist.keys():
                disp = show.get(name) or name
                is4k = "4k" in (str(name) + str(disp)).lower()
                eps = []
                for ep in (vlist[name] or []):
                    t = re.sub(r"[$#]", "", str(ep.get("title") or ""))
                    oid = parse.quote("%s-%s" % (i.get("title") or "", t)).replace("%20", "+") + "@" + str(ep.get("url"))
                    eps.append("%s$%s" % (t, oid))
                if eps:
                    src_rows.append((is4k, disp, "#".join(eps)))
            src_rows.sort(key=lambda x: 0 if x[0] else 1)   # 4K 线路排最前
            froms = [r[1] for r in src_rows]
            urls = [r[2] for r in src_rows]
            def U_(v):
                return ",".join(v) if isinstance(v, list) else (v or "")
            return {"list": [{"vod_id": vid, "vod_name": i.get("title") or "",
                              "vod_pic": i.get("img_url") or "", "vod_remarks": i.get("trunk") or "",
                              "vod_year": str(i.get("pubtime") or "")[:4], "vod_area": U_(i.get("area")),
                              "vod_actor": U_(i.get("actor")), "vod_director": U_(i.get("director")),
                              "vod_content": i.get("intro") or "",
                              "vod_play_from": "$$$".join(froms), "vod_play_url": "$$$".join(urls)}]}
        except Exception:
            return {"list": []}

    def detailContent(self, ids):
        """详情 = 裸解析 + 同源扩展：按剧名搜一次，把同季其它上传版（含 4K 版）的线路
        全部并进来、4K 置顶。从此首页/分类/搜索/历史任何入口进详情，4K 都在。"""
        if not ids:
            return {"list": []}
        vid = str(ids[0])
        d0 = self._detail_raw(vid)
        if not d0.get("list"):
            return d0
        d = d0["list"][0]
        try:
            now = time.time()
            ck = ("exp", vid)
            ent = x15_home_cache.get(ck)
            if ent and ent[0] > now:
                return {"list": [ent[1]]}
            title = (d.get("vod_name") or "").strip()
            if title and not title.startswith("http"):
                s = self.searchContent(title, True, "1")
                mine = set(str(vid).split("|"))
                sibs = None
                for v in x15_group_merge(s.get("list") or []):
                    ids2 = set(str(v["vod_id"]).split("|"))
                    if ids2 & mine:
                        sibs = ids2 - mine
                        break
                if sibs:
                    rows = {}
                    for ln, u in zip(d["vod_play_from"].split("$$$"),
                                     d["vod_play_url"].split("$$$")):
                        rows[ln] = ("4k" in ln.lower(), u)
                    for oid in sibs:
                        dd = self._detail_raw(oid)
                        if not dd.get("list"):
                            continue
                        d2 = dd["list"][0]
                        for ln, u in zip(d2["vod_play_from"].split("$$$"),
                                         d2["vod_play_url"].split("$$$")):
                            is4k = "4k" in ln.lower()
                            if ln in rows:
                                ok4k, ou = rows[ln]
                                if len(u.split("#")) > len(ou.split("#")):
                                    rows[ln] = (ok4k or is4k, u)
                            else:
                                rows[ln] = (is4k, u)
                    ordered = sorted(rows.items(), key=lambda kv: 0 if kv[1][0] else 1)
                    d = dict(d)
                    d["vod_play_from"] = "$$$".join(k for k, _v in ordered)
                    d["vod_play_url"] = "$$$".join(v[1] for _k, v in ordered)
            x15_home_cache[ck] = (now + 600, d)
        except Exception:
            pass
        return {"list": [d]}

    def playerContent(self, flag, play_id, vipFlags):
        if not x15_boot(): return {"parse": 0, "url": ""}
        c = str(play_id); s = c.find("@")
        series, url = (c[:s], c[s + 1:]) if s > -1 else ("", c)
        x15_reg_login()
        f = "&account=%s&password=%s&series=%s&edition=1.0" % (x15_G["user"], x15_G["pwd"], series)
        out = ""; jx = 0; tried = 0
        for t in range(1, 4):
            if tried > x15_G["maxClient"]: break
            try:
                if x15_G["client"].startswith("http"):
                    e = (x15_G["client"] + "/?url=" + url) if t == 1 else (x15_G["client"] + str(t) + "/?url=" + url)
                    if x15_G["clientMode"] == 1:
                        body = x15_http(e, data={"app": x15_APP_ID, "key": x15_l(f, x15_G["pgKey"])})
                    else:
                        body = x15_http(e + "&app=" + x15_APP_ID + f)
                    # 实测 client 节点两种响应都有：明文 JSON，或 RC4(pgKey) 加密的 hex——都解
                    a = None
                    try:
                        a = x15_w(body)
                    except Exception:
                        try:
                            a = json.loads(x15_rc4(x15_G["pgKey"].encode(),
                                                bytes.fromhex(body.strip())).decode("utf-8", "replace"))
                        except Exception:
                            a = None
                    if not isinstance(a, dict):
                        out = ""
                    else:
                        x15_G["maxClient"] = int(a.get("maxClient") or x15_G["maxClient"])
                        r = a.get("url") or ""
                        if r.startswith("http"):
                            if x15_url_seems_ok(r):
                                out = r; break
                            out = ""          # 错误页 JSON，换下一个 client 节点
            except Exception:
                out = ""
            tried += 1
        if not out:
            try:
                dec = x15_u(url)
                if re.search(r"(?:www\.iqiyi|v\.qq|v\.youku|www\.mgtv|www\.bilibili)\.com", dec):
                    jx = 1; out = dec
            except Exception:
                pass
        return {"jx": jx, "parse": 0, "url": out, "header": {"User-Agent": "Windows"}}

    @staticmethod
    def _x(data):
        out = []
        for a in (data or []):
            out.append({"vod_id": a.get("tjurl") or a.get("nextlink") or "",
                        "vod_name": a.get("tjinfo") or a.get("title") or "",
                        "vod_pic": a.get("tjpicurl") or a.get("pic") or "",
                        "vod_remarks": a.get("state") or "",
                        "vod_year": str(a.get("pubtime") or "")[:4]})
        return out

    def isVideoFormat(self, url): return True
    def manualVideoCheck(self): return False
    def localProxy(self, param): return None
    def getName(self): return "看客TV"
    def getDependence(self): return []
    def destroy(self): pass


# ======================================================================
# 模块：KaSpider（由 tvtool 合并，来源：看剧）
# ======================================================================

try:
    import json
except Exception:
    json = None
try:
    import os
except Exception:
    os = None
try:
    import re
except Exception:
    re = None
try:
    import time
except Exception:
    time = None
try:
    import urllib.request
except Exception:
    urllib = None
try:
    import uuid
except Exception:
    uuid = None


def ka_read_text(fp):
    """读响应体：服务端没理会 identity 照样压 gzip 的情况自己解，
    否则 decode 出来是乱码，正则一条都匹配不上。
    """
    b = fp.read()
    try:
        if b[:2] == b'\x1f\x8b':
            import gzip
            b = gzip.decompress(b)
        elif b[:2] in (b'\x78\x9c', b'\x78\x01'):
            import zlib
            b = zlib.decompress(b)
    except Exception:
        pass
    try:
        return b.decode('utf-8', 'ignore')
    except Exception:
        return ''


def ka_ssl_ctx():
    """手机壳里没有 CA 证书：默认上下文会 CERTIFICATE_VERIFY_FAILED，
    请求全变空。这里统一返回不校验的上下文，失败就退回默认值。
    """
    try:
        import ssl
        return ssl._create_unverified_context()
    except Exception:
        return None


ka_HOSTS = [
    'https://kanju.ai',
]


ka_API = ''


ka_PATH_LIST = '/v1/browse/catalog?kind={tid}&page={pg}&offset={off}&limit={lim}&sort=heat_desc'


ka_PATH_DETAIL = '/v1/catalog/{id}'


ka_PATH_SEARCH = '/v1/browse/catalog?q={key}'


ka_PLAY_RESOLVE = '/v1/playback/resolve/{token}'        # 形如 /v1/playback/resolve/{token}


ka_PLAY_RESOLVE_Q = '?view=compact'    # 第一段的 query，形如 ?view=compact


ka_PLAY_LINE_API = '/v1/playback/resolve-line'      # 形如 /v1/playback/resolve-line


ka_PLAY_LINE_Q = '?view=compact'


ka_PLAY_LINES_KEY = 'line_options'   # 线路表在响应里的键


ka_PLAY_LINE_KEY = 'line'            # 第二段结果里真实地址所在的键


ka_PLAY_TICKET = 'resolve://'        # 线路 url 的 ticket 前缀


ka_PLAY_LINE_SEP = '@@'  # 详情里 token<分隔>线路id，留空表示不分


ka_UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/159.0.0.0 Safari/537.36'


ka_REFERER = 'https://kanju.ai/'


ka_COOKIE = 'ai_movie_route_visitor=63048785692b9542875d01b940448cf3; ai_movie_route_seen=1; ai_movie_route_stay=1; ai_movie_home_address_visited_v1=1; ai_movie_session=ums_ctuJAFpLLoOtOd2Sg0NqAAkdKxW5dLwgQbDMkrIyOC4'              # 空则不带头；WAF/登录站把采到的 cookie 粘这里


ka_USE_REQUESTS = True


ka_TIMEOUT = 8


ka_NAME = '向导源'


ka_EXTRA_HEADERS = {'x-ai-movie-build-version': 'dianyingtiantang-v2026.12.14.1-liquid-player-tab-width-0202308ff4a3-web', 'x-ai-movie-protocol-version': '2026-07-05.library-v2.playback-v1', 'x-ai-movie-client-version': '1.0.0', 'x-ai-movie-site-host': '{host}', 'x-ai-movie-client-name': 'dianyingtiantang-frontend'}


ka_SIGN_MODE = 'header'          # '' 不签；'query' 拼到 URL；'header' 放请求头


ka_SIGN_KEY = '557d0e4ae929f438da6bd84412374e6086b8af09b3fed54bf22601d5bf8c54a0'           # 签名密钥


ka_SIGN_FIELDS = 'method,path+search,ts,nonce'        # 参数字段，逗号分隔按源码顺序；path+query 表示中间不加分隔


ka_SIGN_ALGO = 'hmac-sha256'       # md5 / sha1 / sha256 / hmac_sha256 / hmac_sha1


ka_SIGN_SEP = '\n'           # 字段分隔符：'' 直连；'\n' 换行；'&'


ka_SIGN_HEADERS = 'x-ai-movie-signature=sign,x-ai-movie-timestamp=ts,x-ai-movie-nonce=nonce'       # header 模式：真名=逻辑名，如 X-Sign=sign,X-Timestamp=ts


ka_SIGN_TS_UNIT = 'ms'     # 时间戳：ms 毫秒 / s 秒


ka_SIGN_NONCE_LEN = 32     # nonce 的十六进制长度（站点会校验长度的改这里）


ka_KEY_LIST = 'data.list'


ka_KEY_CLASS = 'data.class'


ka_KEY_PAGE = 'data.pagecount'


ka_PATH_EPISODES = '/v1/catalog/{id}/episodes'


ka_EPISODES_LIMIT = 48


ka_PAGE_LIMIT = 30


ka_DETAIL_LINES = True     # 详情里拉线路表做多列（官方线可切换）；resolve 有 3 秒上限


ka_FILTERS = []


ka_FILTERS_TID = {'movie': [{'key': 'genre', 'name': '分类', 'value': [{'n': '喜剧', 'v': '喜剧'}, {'n': '爱情', 'v': '爱情'}, {'n': '动作', 'v': '动作'}, {'n': '犯罪', 'v': '犯罪'}, {'n': '科幻', 'v': '科幻'}, {'n': '奇幻', 'v': '奇幻'}, {'n': '冒险', 'v': '冒险'}, {'n': '灾难', 'v': '灾难'}, {'n': '恐怖', 'v': '恐怖'}, {'n': '惊悚', 'v': '惊悚'}, {'n': '剧情', 'v': '剧情'}, {'n': '战争', 'v': '战争'}, {'n': '歌舞', 'v': '歌舞'}, {'n': '经典', 'v': '经典'}, {'n': '悬疑', 'v': '悬疑'}, {'n': '动画', 'v': '动画'}, {'n': '同性', 'v': '同性'}, {'n': '网络电影', 'v': '网络电影'}]}, {'key': 'area', 'name': '地区', 'value': [{'n': '大陆', 'v': '中国大陆'}, {'n': '香港', 'v': '中国香港'}, {'n': '台湾', 'v': '中国台湾'}, {'n': '日本', 'v': '日本'}, {'n': '韩国', 'v': '韩国'}, {'n': '欧美', 'v': '欧美'}, {'n': '英国', 'v': '英国'}, {'n': '泰国', 'v': '泰国'}, {'n': '其它', 'v': '其它'}]}, {'key': 'language', 'name': '语言', 'value': [{'n': '国语', 'v': '国语'}, {'n': '粤语', 'v': '粤语'}, {'n': '英语', 'v': '英语'}, {'n': '韩语', 'v': '韩语'}, {'n': '日语', 'v': '日语'}, {'n': '西班牙语', 'v': '西班牙语'}, {'n': '法语', 'v': '法语'}, {'n': '德语', 'v': '德语'}, {'n': '意大利语', 'v': '意大利语'}, {'n': '泰国语', 'v': '泰国语'}, {'n': '其它', 'v': '其它'}]}, {'key': 'year', 'name': '年份', 'value': [{'n': '今年', 'v': '2026'}, {'n': '去年', 'v': '2025'}, {'n': '更早', 'v': 'year_lte=2024'}, {'n': '90年代', 'v': 'year_gte=1990&year_lte=1999'}, {'n': '80年代', 'v': 'year_gte=1980&year_lte=1989'}, {'n': '1980年以前', 'v': 'year_lte=1979'}]}, {'key': 'sort', 'name': '排序', 'value': [{'n': '最新', 'v': 'updated_desc'}, {'n': '最热', 'v': 'heat_desc'}]}], 'series': [{'key': 'genre', 'name': '分类', 'value': [{'n': '偶像', 'v': '偶像'}, {'n': '爱情', 'v': '爱情'}, {'n': '言情', 'v': '言情'}, {'n': '古装', 'v': '古装'}, {'n': '历史', 'v': '历史'}, {'n': '玄幻', 'v': '玄幻'}, {'n': '谍战', 'v': '谍战'}, {'n': '历险', 'v': '历险'}, {'n': '都市', 'v': '都市'}, {'n': '科幻', 'v': '科幻'}, {'n': '军旅', 'v': '军旅'}, {'n': '喜剧', 'v': '喜剧'}, {'n': '武侠', 'v': '武侠'}, {'n': '江湖', 'v': '江湖'}, {'n': '罪案', 'v': '罪案'}, {'n': '青春', 'v': '青春'}, {'n': '家庭', 'v': '家庭'}, {'n': '战争', 'v': '战争'}, {'n': '悬疑', 'v': '悬疑'}, {'n': '穿越', 'v': '穿越'}, {'n': '宫廷', 'v': '宫廷'}, {'n': '神话', 'v': '神话'}, {'n': '商战', 'v': '商战'}, {'n': '警匪', 'v': '警匪'}, {'n': '动作', 'v': '动作'}, {'n': '惊悚', 'v': '惊悚'}, {'n': '剧情', 'v': '剧情'}, {'n': '同性', 'v': '同性'}, {'n': '奇幻', 'v': '奇幻'}]}, {'key': 'area', 'name': '地区', 'value': [{'n': '大陆', 'v': '中国大陆'}, {'n': '香港', 'v': '中国香港'}, {'n': '台湾', 'v': '中国台湾'}, {'n': '日本', 'v': '日本'}, {'n': '韩国', 'v': '韩国'}, {'n': '欧美', 'v': '欧美'}, {'n': '英国', 'v': '英国'}, {'n': '泰国', 'v': '泰国'}, {'n': '其它', 'v': '其它'}]}, {'key': 'language', 'name': '语言', 'value': [{'n': '国语', 'v': '国语'}, {'n': '粤语', 'v': '粤语'}, {'n': '英语', 'v': '英语'}, {'n': '韩语', 'v': '韩语'}, {'n': '日语', 'v': '日语'}, {'n': '西班牙语', 'v': '西班牙语'}, {'n': '法语', 'v': '法语'}, {'n': '德语', 'v': '德语'}, {'n': '意大利语', 'v': '意大利语'}, {'n': '泰国语', 'v': '泰国语'}, {'n': '其它', 'v': '其它'}]}, {'key': 'year', 'name': '年份', 'value': [{'n': '今年', 'v': '2026'}, {'n': '去年', 'v': '2025'}, {'n': '更早', 'v': 'year_lte=2024'}, {'n': '90年代', 'v': 'year_gte=1990&year_lte=1999'}, {'n': '80年代', 'v': 'year_gte=1980&year_lte=1989'}, {'n': '1980年以前', 'v': 'year_lte=1979'}]}, {'key': 'sort', 'name': '排序', 'value': [{'n': '最新', 'v': 'updated_desc'}, {'n': '最热', 'v': 'heat_desc'}]}], 'anime': [{'key': 'genre', 'name': '分类', 'value': [{'n': '热血', 'v': '热血'}, {'n': '格斗', 'v': '格斗'}, {'n': '机战', 'v': '机战'}, {'n': '少女', 'v': '少女'}, {'n': '竞技', 'v': '竞技'}, {'n': '科幻', 'v': '科幻'}, {'n': '魔幻', 'v': '魔幻'}, {'n': '爆笑', 'v': '爆笑'}, {'n': '推理', 'v': '推理'}, {'n': '冒险', 'v': '冒险'}, {'n': '恋爱', 'v': '恋爱'}, {'n': '校园', 'v': '校园'}, {'n': '治愈', 'v': '治愈'}, {'n': '泡面', 'v': '泡面'}, {'n': '穿越', 'v': '穿越'}, {'n': '灵异', 'v': '灵异'}, {'n': '耽美', 'v': '耽美'}, {'n': '剧场版', 'v': '剧场版'}, {'n': '其它', 'v': '其它'}]}, {'key': 'area', 'name': '地区', 'value': [{'n': '大陆', 'v': '中国大陆'}, {'n': '香港', 'v': '中国香港'}, {'n': '台湾', 'v': '中国台湾'}, {'n': '日本', 'v': '日本'}, {'n': '韩国', 'v': '韩国'}, {'n': '欧美', 'v': '欧美'}, {'n': '英国', 'v': '英国'}, {'n': '泰国', 'v': '泰国'}, {'n': '其它', 'v': '其它'}]}, {'key': 'language', 'name': '语言', 'value': [{'n': '国语', 'v': '国语'}, {'n': '粤语', 'v': '粤语'}, {'n': '英语', 'v': '英语'}, {'n': '韩语', 'v': '韩语'}, {'n': '日语', 'v': '日语'}, {'n': '西班牙语', 'v': '西班牙语'}, {'n': '法语', 'v': '法语'}, {'n': '德语', 'v': '德语'}, {'n': '意大利语', 'v': '意大利语'}, {'n': '泰国语', 'v': '泰国语'}, {'n': '其它', 'v': '其它'}]}, {'key': 'year', 'name': '年份', 'value': [{'n': '今年', 'v': '2026'}, {'n': '去年', 'v': '2025'}, {'n': '更早', 'v': 'year_lte=2024'}, {'n': '90年代', 'v': 'year_gte=1990&year_lte=1999'}, {'n': '80年代', 'v': 'year_gte=1980&year_lte=1989'}, {'n': '1980年以前', 'v': 'year_lte=1979'}]}, {'key': 'sort', 'name': '排序', 'value': [{'n': '最新', 'v': 'updated_desc'}, {'n': '最热', 'v': 'heat_desc'}]}], 'variety': [{'key': 'genre', 'name': '分类', 'value': [{'n': '真人秀', 'v': '真人秀'}, {'n': '选秀', 'v': '选秀'}, {'n': '网综', 'v': '网综'}, {'n': '脱口秀', 'v': '脱口秀'}, {'n': '搞笑', 'v': '搞笑'}, {'n': '竞技', 'v': '竞技'}, {'n': '情感', 'v': '情感'}, {'n': '访谈', 'v': '访谈'}, {'n': '演唱会', 'v': '演唱会'}, {'n': '晚会', 'v': '晚会'}, {'n': '其它', 'v': '其它'}]}, {'key': 'area', 'name': '地区', 'value': [{'n': '大陆', 'v': '中国大陆'}, {'n': '香港', 'v': '中国香港'}, {'n': '台湾', 'v': '中国台湾'}, {'n': '日本', 'v': '日本'}, {'n': '韩国', 'v': '韩国'}, {'n': '欧美', 'v': '欧美'}, {'n': '英国', 'v': '英国'}, {'n': '泰国', 'v': '泰国'}, {'n': '其它', 'v': '其它'}]}, {'key': 'language', 'name': '语言', 'value': [{'n': '国语', 'v': '国语'}, {'n': '粤语', 'v': '粤语'}, {'n': '英语', 'v': '英语'}, {'n': '韩语', 'v': '韩语'}, {'n': '日语', 'v': '日语'}, {'n': '西班牙语', 'v': '西班牙语'}, {'n': '法语', 'v': '法语'}, {'n': '德语', 'v': '德语'}, {'n': '意大利语', 'v': '意大利语'}, {'n': '泰国语', 'v': '泰国语'}, {'n': '其它', 'v': '其它'}]}, {'key': 'year', 'name': '年份', 'value': [{'n': '今年', 'v': '2026'}, {'n': '去年', 'v': '2025'}, {'n': '更早', 'v': 'year_lte=2024'}, {'n': '90年代', 'v': 'year_gte=1990&year_lte=1999'}, {'n': '80年代', 'v': 'year_gte=1980&year_lte=1989'}, {'n': '1980年以前', 'v': 'year_lte=1979'}]}, {'key': 'sort', 'name': '排序', 'value': [{'n': '最新', 'v': 'updated_desc'}, {'n': '最热', 'v': 'heat_desc'}]}], 'short_drama': [{'key': 'genre', 'name': '分类', 'value': [{'n': '真人剧', 'v': 'exclude_genres=AI漫剧'}, {'n': '漫剧', 'v': 'AI漫剧'}, {'n': '偶像', 'v': '偶像'}, {'n': '爱情', 'v': '爱情'}, {'n': '言情', 'v': '言情'}, {'n': '古装', 'v': '古装'}, {'n': '历史', 'v': '历史'}, {'n': '玄幻', 'v': '玄幻'}, {'n': '谍战', 'v': '谍战'}, {'n': '都市', 'v': '都市'}, {'n': '历险', 'v': '历险'}, {'n': '科幻', 'v': '科幻'}, {'n': '军旅', 'v': '军旅'}, {'n': '喜剧', 'v': '喜剧'}, {'n': '武侠', 'v': '武侠'}, {'n': '江湖', 'v': '江湖'}, {'n': '罪案', 'v': '罪案'}, {'n': '青春', 'v': '青春'}, {'n': '家庭', 'v': '家庭'}, {'n': '战争', 'v': '战争'}, {'n': '悬疑', 'v': '悬疑'}, {'n': '穿越', 'v': '穿越'}, {'n': '宫廷', 'v': '宫廷'}, {'n': '神话', 'v': '神话'}, {'n': '商战', 'v': '商战'}, {'n': '警匪', 'v': '警匪'}, {'n': '动作', 'v': '动作'}, {'n': '惊悚', 'v': '惊悚'}, {'n': '剧情', 'v': '剧情'}, {'n': '同性', 'v': '同性'}, {'n': '奇幻', 'v': '奇幻'}, {'n': '女性', 'v': '女性'}, {'n': '系统', 'v': '系统'}, {'n': '逆袭', 'v': '逆袭'}, {'n': '无敌', 'v': '无敌'}, {'n': '乡村', 'v': '乡村'}, {'n': '古风', 'v': '古风'}, {'n': '赘婿', 'v': '赘婿'}, {'n': '萌宝', 'v': '萌宝'}, {'n': '种田', 'v': '种田'}, {'n': '犯罪', 'v': '犯罪'}, {'n': '年代', 'v': '年代'}, {'n': '志怪', 'v': '志怪'}, {'n': '战神', 'v': '战神'}, {'n': '婚姻', 'v': '婚姻'}, {'n': '现言', 'v': '现言'}, {'n': '宫斗', 'v': '宫斗'}, {'n': '友情', 'v': '友情'}, {'n': '职场', 'v': '职场'}, {'n': '民国', 'v': '民国'}, {'n': '法律', 'v': '法律'}, {'n': '抗战', 'v': '抗战'}, {'n': '时空', 'v': '时空'}, {'n': '反转', 'v': '反转'}, {'n': '仙侠', 'v': '仙侠'}, {'n': '末世', 'v': '末世'}, {'n': '体育', 'v': '体育'}, {'n': '刑侦', 'v': '刑侦'}, {'n': '成长', 'v': '成长'}, {'n': '游戏', 'v': '游戏'}, {'n': '脑洞', 'v': '脑洞'}, {'n': '冒险', 'v': '冒险'}, {'n': '恐怖', 'v': '恐怖'}, {'n': '古代', 'v': '古代'}, {'n': '医疗', 'v': '医疗'}, {'n': '推理', 'v': '推理'}, {'n': '灾难', 'v': '灾难'}, {'n': '搞笑', 'v': '搞笑'}, {'n': '玄学', 'v': '玄学'}, {'n': '轻喜剧', 'v': '轻喜剧'}, {'n': '家族', 'v': '家族'}, {'n': '超凡', 'v': '超凡'}, {'n': '日常', 'v': '日常'}, {'n': '伦理', 'v': '伦理'}, {'n': '重生', 'v': '重生'}, {'n': '经营', 'v': '经营'}, {'n': '温情', 'v': '温情'}, {'n': '横屏', 'v': '横屏'}, {'n': '竖屏', 'v': '竖屏'}]}, {'key': 'area', 'name': '地区', 'value': [{'n': '大陆', 'v': '中国大陆'}, {'n': '香港', 'v': '中国香港'}, {'n': '台湾', 'v': '中国台湾'}, {'n': '日本', 'v': '日本'}, {'n': '韩国', 'v': '韩国'}, {'n': '欧美', 'v': '欧美'}, {'n': '英国', 'v': '英国'}, {'n': '泰国', 'v': '泰国'}, {'n': '其它', 'v': '其它'}]}, {'key': 'language', 'name': '语言', 'value': [{'n': '国语', 'v': '国语'}, {'n': '粤语', 'v': '粤语'}, {'n': '英语', 'v': '英语'}, {'n': '韩语', 'v': '韩语'}, {'n': '日语', 'v': '日语'}, {'n': '西班牙语', 'v': '西班牙语'}, {'n': '法语', 'v': '法语'}, {'n': '德语', 'v': '德语'}, {'n': '意大利语', 'v': '意大利语'}, {'n': '泰国语', 'v': '泰国语'}, {'n': '其它', 'v': '其它'}]}, {'key': 'year', 'name': '年份', 'value': [{'n': '今年', 'v': '2026'}, {'n': '去年', 'v': '2025'}, {'n': '更早', 'v': 'year_lte=2024'}, {'n': '90年代', 'v': 'year_gte=1990&year_lte=1999'}, {'n': '80年代', 'v': 'year_gte=1980&year_lte=1989'}, {'n': '1980年以前', 'v': 'year_lte=1979'}]}, {'key': 'status', 'name': '状态', 'value': [{'n': '全集', 'v': '全集'}, {'n': '连载中', 'v': '连载中'}]}, {'key': 'orientation', 'name': '形式', 'value': [{'n': '横屏', 'v': '横屏'}, {'n': '竖屏', 'v': '竖屏'}]}, {'key': 'sort', 'name': '排序', 'value': [{'n': '最新', 'v': 'updated_desc'}, {'n': '最热', 'v': 'heat_desc'}]}]}


ka_FILTER_DEFAULT = ''


ka_SELFTEST = True         # 列表第一张卡角标显示详情链路自检（查完改 False）


ka_SELFTEST_DONE = []


ka_GUEST_PATHS = ('/v1/users/anonymous', '/api/users/anonymous', '/v1/anonymous',
               '/users/anonymous', '/anonymous')


ka_FIELD = {
    "id": "id",
    "name": "title",
    "year": "year",
    "pic": "poster_url"
}


ka_CLASSES = [
    ('all', '全部'),
    ('movie', '电影'),
    ('series', '剧集'),
    ('short_drama', '短剧'),
    ('anime', '动漫'),
    ('variety', '综艺'),
]


def ka_sign_ctx(url, method='GET'):
    """按顶部规则算出 (ts, nonce, sign)。"""
    import hashlib
    import hmac
    import time
    p = urllib.parse.urlsplit(url)
    _pth = (p.path or '/').rstrip('/') or '/'
    ts = str(int(time.time() * (1000 if ka_SIGN_TS_UNIT == 'ms' else 1)))
    if ka_SIGN_NONCE_LEN == 12:
        nonce = '%012x' % (int(time.time() * 1e6) & 0xffffffffffff)
    else:
        # 站点校验 nonce 长度时按配置生成（dongpian17 是 16 字节 = 32 位 hex）
        nonce = os.urandom(48).hex()[:max(6, ka_SIGN_NONCE_LEN)]
    vals = {
        'method': method.upper(), 'path': _pth, 'url': _pth, 'uri': _pth,
        'query': p.query or '', 'qs': p.query or '',
        # search 带问号：站点多半按 path+search 拼，少了 ? 签名就对不上
        'search': ('?' + p.query) if p.query else '',
        'ts': ts, 'timestamp': ts, 'time': ts,
        'nonce': nonce, 'secret': ka_SIGN_KEY, 'key': ka_SIGN_KEY,
    }
    sep = ka_SIGN_SEP.replace('\\n', '\n').replace('\\t', '\t')
    parts = []
    for grp in [x.strip().lower() for x in ka_SIGN_FIELDS.split(',') if x.strip()]:
        # path+query 这种写法表示两段直接相连，中间不加分隔符（找剧/懂片帝就是这样）
        if '+' in grp:
            parts.append(''.join(str(vals.get(g.strip(), ka_SIGN_KEY))
                                 for g in grp.split('+')))
        else:
            parts.append(str(vals.get(grp, ka_SIGN_KEY)))
    raw = sep.join(parts) or (ka_SIGN_KEY + _pth + ts)
    algo = (ka_SIGN_ALGO or 'md5').lower()
    if algo.startswith('hmac'):
        h = algo.split('_')[-1] if '_' in algo else 'sha256'
        sign = hmac.new(ka_SIGN_KEY.encode(), raw.encode(),
                        getattr(hashlib, h, hashlib.sha256)).hexdigest()
    else:
        sign = getattr(hashlib, algo, hashlib.md5)(raw.encode()).hexdigest()
    return ts, nonce, sign


def ka_signed(url, method='GET'):
    """query 模式：把 ts/nonce/sign 拼到 URL 上；没配就原样返回。"""
    if ka_SIGN_MODE != 'query' or not ka_SIGN_KEY:
        return url
    ts, nonce, sign = ka_sign_ctx(url, method)
    kv = []
    for f in [x.strip().lower() for x in ka_SIGN_FIELDS.split(',') if x.strip()]:
        if f in ('ts', 'timestamp', 'time'):
            kv.append('ts=' + ts)
        elif f == 'nonce':
            kv.append('nonce=' + nonce)
    kv.append('sign=' + sign)
    p = urllib.parse.urlsplit(url)
    sep = '&' if p.query else '?'
    return url + sep + '&'.join(kv)


def ka_signed_headers(url, method='GET'):
    """header 模式：返回要加的请求头（sign 在头里，不在 URL）。"""
    if ka_SIGN_MODE != 'header' or not ka_SIGN_KEY:
        return {}
    ts, nonce, sign = ka_sign_ctx(url, method)
    pool = {'ts': ts, 'timestamp': ts, 'nonce': nonce, 'sign': sign}
    out = {}
    for item in (ka_SIGN_HEADERS or '').split(','):
        item = item.strip()
        if '=' not in item:
            continue
        real, logical = item.split('=', 1)
        out[real.strip()] = pool.get(logical.strip().lower(), sign)
    if not out:
        out['X-Sign'] = sign
    return out


def ka_cur_dom():
    """当前域名，给 {host} 占位用。不触发探活 —— 探活本身要发请求、
    请求要带请求头，这里再调 _host() 就是死循环。"""
    try:
        if ka_CUR and ka_CUR[0]:
            return ka_CUR[0].split('://')[-1].rstrip('/')
    except Exception:
        pass
    return (ka_HOSTS[0] if ka_HOSTS else '').split('://')[-1].rstrip('/')


ka_PARSE_API = ''    # 外挂解析站：http://解析站/api/index?appid=10001&videoUrl=


def ka_parse_wrap(u):
    # 最终地址若是网页、或站点自定义协议（lvdou+xxx 这种壳不认的），
    # 就交给第三方解析服务；PARSE_API 留空则完全保持原行为。
    if not ka_PARSE_API or not u:
        return None
    s = str(u)
    if re.search(r'\.(m3u8|mp4|flv|mkv|mov|avi|wmv|webm|ts|m4v|m4s|mp3|m4a|aac|ogg)(\?|$)', s, re.I):
        return None
    return {'parse': 1, 'jx': 1,
            'url': ka_PARSE_API + urllib.parse.quote(s, ''),
            'header': ka_play_header()}


def ka_play_header():
    # 播放器只该拿到 UA（原版 playerContent 返回的就是 {"User-Agent": ua}）。
    # 复用 _headers() 会把 x-ai-movie-* 站点头、Cookie、Referer 全塞给播放器，
    # 壳端 Exo/IJK 拿这些头请求 CDN，容易 403 或被限速（能起播但一直 240K/s）。
    return {'User-Agent': ka_UA}


def ka_headers():
    h = {'Accept-Language': 'zh-CN,zh;q=0.9', 'Accept-Encoding': 'identity', 'User-Agent': ka_UA, 'Accept': 'application/json, text/plain, */*'}
    if ka_COOKIE:
        h['Cookie'] = ka_COOKIE
    if ka_REFERER:
        h['Referer'] = ka_REFERER
    if ka_EXTRA_HEADERS:
        h.update(ka_EXTRA_HEADERS)
        # site-host 这类头写的是"我是哪个域名"：生成时留 {host}，运行时按
        # 当前域名填。写死成抓包那天的域名，换域名/多域名就全被服务端
        # 当成另一个站，详情直接回前端页面
        for _k, _v in list(h.items()):
            if isinstance(_v, str) and '{host}' in _v:
                h[_k] = _v.replace('{host}', ka_cur_dom())
    return h


ka_LAST = {'err': ''}      # 最后一次请求为什么没成，详情页空了要能说出原因


def ka_raw(url, timeout=None):
    to = timeout or ka_TIMEOUT
    url = ka_signed(url)                    # query 模式：签名拼到 URL 上
    _hd = ka_headers()
    _hd.update(ka_signed_headers(url))      # header 模式：签名放请求头
    if ka_USE_REQUESTS:
        try:
            import requests
            ka_s = ka_sess()
            r = ka_s.get(url, headers=_hd, timeout=to)
            if r.status_code == 200:
                ka_LAST['err'] = ''
                return r.text
            ka_LAST['err'] = 'HTTP %s' % r.status_code
        except Exception as _e:
            ka_LAST['err'] = '%s: %s' % (type(_e).__name__, str(_e)[:80])
            # 超时别再拿 urllib 重试一遍：那等于把超时翻倍（实测详情 1 秒
            # 变 6.7 秒），壳端 5 秒就判"没找到数据"。只有证书/协议这类
            # 换实现真有可能好的，才继续往下走
            if 'Timeout' in type(_e).__name__:
                return ''
    try:
        req = urllib.request.Request(url, headers=_hd)
        with urllib.request.urlopen(req, timeout=to, context=ka_ssl_ctx()) as r:
            ka_LAST['err'] = ''
            return ka_read_text(r)
    except Exception as _e:
        if not ka_LAST['err']:
            ka_LAST['err'] = '%s: %s' % (type(_e).__name__, str(_e)[:80])
        return ''


def ka_json(url, timeout=None):
    txt = ka_raw(url, timeout)
    if not txt:
        return {}
    try:
        j = json.loads(txt)
        return j if isinstance(j, dict) else {}
    except Exception:
        return {}


def ka_dig(obj, path):
    """按 'a.b.c' 取嵌套值，取不到返回 None。"""
    cur = obj
    for part in str(path or '').split('.'):
        if not part:
            continue
        if isinstance(cur, dict):
            cur = cur.get(part)
        elif isinstance(cur, list) and part.isdigit():
            i = int(part)
            cur = cur[i] if i < len(cur) else None
        else:
            return None
        if cur is None:
            return None
    return cur


def ka_looks_vod(d):
    """一条记录像不像"影片"：有名字字段 + 有 id 字段。"""
    if not isinstance(d, dict):
        return False
    ks = set(k.lower() for k in d.keys())
    has_name = bool(ks & set(['name', 'title', 'vod_name', 'subject', '显示名']))
    has_id = bool(ks & set(['id', 'vid', 'vod_id', 'key', 'slug', 'uuid']))
    return has_name and has_id


def ka_find_list(obj, depth=0):
    """不认死 KEY_LIST：递归找出响应里第一个"影片数组"。

    站点各接口结构不一样（首页是 sections[0].cards、分类是 cards、详情是单个对象），
    写死一个键路径换个接口就空。这里是自动兜底，KEY_LIST 配对了仍然优先用它。
    """
    if depth > 5 or obj is None:
        return []
    if isinstance(obj, list):
        if obj and ka_looks_vod(obj[0]):
            return obj
        for x in obj[:3]:
            r = ka_find_list(x, depth + 1)
            if r:
                return r
        return []
    if isinstance(obj, dict):
        for v in obj.values():
            r = ka_find_list(v, depth + 1)
            if r:
                return r
    return []


def ka_items(j):
    """列表接口的条目：先按配置的 KEY_LIST 取，取不到就自适应找。"""
    try:
        got = ka_dig(j, ka_KEY_LIST)
    except Exception:
        got = None
    if isinstance(got, list) and got:
        return got
    return ka_find_list(j)


def ka_is_official(ln):
    """官方线路判定：label 含"官方"，或 provider_id 是 official-*/bytevod-*。"""
    label = str(ln.get('label') or '')
    prov = str(ln.get('provider_id') or '').lower()
    return ('官方' in label or prov.startswith('official')
            or prov.startswith('bytevod'))


def ka_line_name(ln):
    """线路名简化：'1080P-官方Z · 普通话' → '官方Z'；带 4K 的保留 4K 前缀。"""
    label = str(ln.get('label') or ln.get('play_from')
                or ln.get('provider_id') or '线路').strip()
    if '官方' in label:
        base = label.split('·')[0].strip()
        for seg in reversed(base.split('-')):
            if '官方' in seg:
                nm = seg.strip()
                if '4K' in base.upper() and not nm.upper().startswith('4K'):
                    nm = '4K' + nm
                return nm
    return label


ka_LINES_CACHE = {}     # 集 token → 线路表（同一集重复进详情不再请求）


def ka_multi_lines(eps, budget=None):
    """整季按"线路"克隆成多列，让影视仓能切线路。

    真站详情只给一串 token，线路在 GET PLAY_RESOLVE 的 line_options 里。
    取前几条（官方/K4K 优先），每列写成 第N集$token@@线路id，播放时按 id 选线。
    线路少或没配 PLAY_LINE_SEP 就返回 None，沿用单列。
    """
    if not (ka_PLAY_RESOLVE and ka_PLAY_LINE_SEP) or not eps:
        return None
    t0 = ka_ep_url(eps[0])
    if not t0:
        return None
    if budget is not None and budget < 0.6:
        # 只剩不到 0.6 秒就别试了；只要还有 0.6 秒以上就值得拉一次 ——
        # 实测热连接 0.3~0.6 秒能回，冷启动失败也只是这一次没线路 tab，不影响打开
        return None
    # 冷启动第一次要握手 1.5 秒，给 1.2 秒必失败；失败就老实回单列 ——
    # 单列照播（playerContent 自己换票），只是详情页少几个线路 tab。
    # 网络热了（第二次进、或缓存命中）自然就全出来
    _to_l = min(ka_TIMEOUT, 3) if budget is None else max(0.8, min(1.2, budget - 0.3))
    j = ka_LINES_CACHE.get(t0) if len(ka_LINES_CACHE) < 60 else None
    if j is None:
        for _att in (0, 1):
            try:
            # 这里多一次请求只为拿到"线路表"。详情页本来 0.3 秒能出，被这条
            # 拖到 4 秒以上壳端就超时了（实测抖动 0.6~4.3s），所以给短超时，
            # 慢就退回单列 —— 少几个线路 tab 也比详情页空白强
                j = ka_json(ka_url(ka_PLAY_RESOLVE, token=t0) + ka_PLAY_RESOLVE_Q,
                          timeout=_to_l)
                if j:
                    break
            except Exception:
                j = None
            if _att == 0:
                # 冷启动第一次要握手，偶尔卡满 3 秒；再给一次就稳了。一次失败
                # 直接退回单列，壳里少七八条线路，看着像"多源没了"
                try:
                    time.sleep(0.2)
                except Exception:
                    pass
        if not j:
            return None
        if j and len(ka_LINES_CACHE) < 60:
            ka_LINES_CACHE[t0] = j      # 同一集再进详情不再拉线路表
    lines = ka_dig(j, ka_PLAY_LINES_KEY)
    if not isinstance(lines, list):
        return None
    pre = ka_PLAY_TICKET or 'resolve://'
    pick = [x for x in lines
            if isinstance(x, dict) and x.get('id')
            and str(x.get('url') or '').startswith(pre)]
    if len(pick) < 1:
        return None
    # 官方线路优先：够两条就只留官方的（普通资源站线路码率低、常 503）
    _off = [x for x in pick if ka_is_official(x)]
    if len(_off) >= 2:
        pick = _off

    def _sc(ln):
        ka_s = 2
        if ka_is_official(ln):
            ka_s -= 2
        if '4K' in str(ln.get('label') or '').upper():
            ka_s -= 1
        return ka_s

    pick.sort(key=_sc)
    froms, urls = [], []
    _used = {}
    for ln in pick:          # 线路全部按实展现（13 条就列 13 条），不截断
        lid = str(ln.get('id'))
        nm = ka_line_name(ln)
        if nm in _used:                 # 同名线路加序号，壳端才分得清
            _used[nm] += 1
            nm = '%s%d' % (nm, _used[nm])
        else:
            _used[nm] = 1
        parts = []
        for i, e in enumerate(eps):
            u = ka_ep_url(e)
            if u:
                parts.append('%s$%s%s%s' % (ka_ep_name(e, i), u, ka_PLAY_LINE_SEP, lid))
        if parts:
            froms.append(nm or '线路%d' % (len(froms) + 1))
            urls.append('#'.join(parts))
    if not froms:
        return None
    while len('$$$'.join(urls)) > 150000 and len(urls) > 3:
        # 壳端要把整串 vod_play_url 塞进详情页的线段表。长番（200 集以上）
        # 乘十几条线路能到 300KB，解析明显发卡，所以设个上限；但**至少保 3 条**，
        # 不能砍成单列 —— 用户要的就是能切线路。150KB 约等于 250 集 × 3 线。
        froms.pop()
        urls.pop()
    return '$$$'.join(froms), '$$$'.join(urls)


def ka_vod_score(d):
    """给一个 dict 打"像不像影片详情"的分。

    详情响应常见 {"card": {...}} / {"data": {...}}；如果只找"第一个数组"，
    会落进剧集数组（{title, token}），详情直接空 —— dongpian17 就是这样丢的。
    """
    ks = set(k.lower() for k in d.keys())
    s = 0
    if ks & set(['episodes', 'lines', 'play_url', 'plays', 'sources', 'videos']):
        s += 4
    if ks & set(['pic', 'poster', 'cover', 'image', 'thumb']):
        s += 3
    if ks & set(['remarks', 'score', 'year', 'area', 'actors', 'director']):
        s += 2
    if ks & set(['content', 'desc', 'description', 'intro', 'blurb']):
        s += 2
    return s


def ka_bad(vid, why=''):
    """详情取不到时回一条"说清原因"的记录。

    以前直接回空 list，壳里就是"没找到数据"，用户只能截图问人；
    现在片名位置会写着具体原因（超时/HTTP 401/字段不对），一看就知道下一步该改哪。
    """
    return {'vod_id': str(vid or ''),
            'vod_name': ka_s('⚠ ' + str(why or '详情为空')),
            'vod_pic': '',
            'vod_content': '详情没取到：%s' % (why or ''),
            # 给一条"用 id 直接换票"的播放项：壳端只要看到 vod_play_url 非空
            # 就照常渲染详情页，不会整页判空；播放时 _play_two_step 拿这个 id
            # 去 resolve 照样能换出真地址。
            'vod_play_from': '线路',
            'vod_play_url': ('正片$%s' % vid) if vid else '',
            'vod_remarks': '详情超时'}


def ka_one(j):
    """详情接口：本身是影片对象，或藏在 card/data/... 里的那一条。"""
    if ka_looks_vod(j):
        return j
    best, bs = {}, -1

    def walk(o, depth=0):
        nonlocal best, bs
        if depth > 5 or o is None:
            return
        if isinstance(o, dict):
            if ka_looks_vod(o):
                sc = ka_vod_score(o)
                if sc > bs:
                    best, bs = o, sc
            for v in o.values():
                walk(v, depth + 1)
        elif isinstance(o, list):
            for x in o[:6]:
                walk(x, depth + 1)

    walk(j)
    return best


def ka_unwrap(v):
    """外层记录套着内层卡片时，自动下钻一层。

    真站上一条影片常长这样（前端自己拍平，接口并不拍平）：
        {"variant_id":"av_x","card":{"title":"...","poster_url":"..."}}
    若 FIELD 记的是外层键名（name=title），取值永远是空 —— 影视仓里就是
    一片灰框、没名字没图。这里在名字取不到时往常见容器键钻一层救回来；
    FIELD 已经带点号（card.title）时原样放行。
    """
    if not isinstance(v, dict):
        return {}
    _fn = ka_FIELD.get('name') or ''
    if not _fn:
        return v
    if ka_pick(v, _fn, '') not in ('', None):
        return v
    _leaf = _fn.split('.')[-1]
    for _k in ('card', 'subject', 'item', 'info', 'data', 'vod', 'movie',
               'video', 'variant'):
        _in = v.get(_k)
        if isinstance(_in, dict) and ka_pick(_in, _leaf, '') not in ('', None):
            return _in
    return v


def ka_pick(v, key, dft=''):
    if not key:
        return dft
    got = ka_dig(v, key)
    return dft if got is None else got


def ka_post_json(url, obj):
    """POST JSON（签名按 POST 算）。两段式播放的第二段要用。"""
    _body = json.dumps(obj).encode('utf-8')
    url2 = ka_signed(url, 'POST')
    hd = ka_headers()
    hd['Content-Type'] = 'application/json'
    hd.update(ka_signed_headers(url, 'POST'))
    if ka_USE_REQUESTS:
        try:
            import requests
            r = ka_sess().post(url2, headers=hd, data=_body, timeout=ka_TIMEOUT)
            if 200 <= r.status_code < 300:
                return json.loads(r.text)
            # 401/403 也要把 body 交回去：站点用
            # {"code":"playback_user_session_required"} 表示"缺游客会话"。
            # 以前这里吞掉返回 {}，调用方看不到 code 就永远不会去开游客会话，
            # 换票一直失败 → 只能拿直链兜底 → 点 4K 播出来是 1080P
            try:
                _e = json.loads(r.text)
                if isinstance(_e, dict):
                    return _e
            except Exception:
                pass
        except Exception:
            pass
    try:
        req = urllib.request.Request(url2, data=_body, headers=hd, method='POST')
        with urllib.request.urlopen(req, timeout=ka_TIMEOUT, context=ka_ssl_ctx()) as r:
            return json.loads(ka_read_text(r))
    except Exception as _ex:
        _bd = getattr(_ex, 'read', None)
        if _bd:
            try:
                _j = json.loads(_bd().decode('utf-8', 'ignore'))
                if isinstance(_j, dict):
                    return _j
            except Exception:
                pass
        return {}


ka_GUEST_TRIED = [False, 0.0]   # [是否开过, 上次尝试时间]


def ka_guest():
    """站点要游客会话时，POST 一次匿名会话，把 cookie 存回 COOKIE。

    官方线路按游客配额计费，有会话就能免登录拿到 m3u8；换票返回
    playback_user_session_required 时靠它自动恢复，不用人去粘 cookie。
    """
    global ka_COOKIE
    if ka_COOKIE:
        return True
    # 以前是一次性开关：第一次开会话失败（网络抖动/503/429）就永久放弃，
    # 整个进程剩下的时间只能走直链 → 清晰度一直 1080P。原版 _logged_in 是
    # 失败还能再来，这里改成"20 秒内不连打，过了就重试"。
    _now = time.time()
    if ka_GUEST_TRIED[1] and _now - ka_GUEST_TRIED[1] < 20:
        return False
    ka_GUEST_TRIED[1] = _now
    ka_GUEST_TRIED[0] = True
    for p in ka_GUEST_PATHS:
        _u = ka_host() + ka_API + p
        # 先用 requests.Session：站点一次回三条 Set-Cookie，第一条是清除指令
        # （ai_movie_session= 空值），只认第一条等于会话没建，换票依旧 401，
        # 最后退直链 → 4K 掉成 1080P。Session 的 jar 会取到最后那条有效 JWT；
        # 另外 urllib 打这个端点会被 nginx 回 405。
        if ka_USE_REQUESTS:
            try:
                hd = ka_headers()
                hd['Content-Type'] = 'application/json'
                hd.update(ka_signed_headers(_u, 'POST'))
                ka_s = ka_sess()
                r = ka_s.post(_u, headers=hd,
                            json={'anonymous_id': 'web_%s' % uuid.uuid4()},
                            timeout=min(ka_TIMEOUT, 15))
                if 200 <= r.status_code < 300:
                    _ck = ''
                    try:
                        _ck = ka_s.cookies.get('ai_movie_session') or ''
                    except Exception:
                        _ck = ''
                    if not _ck:
                        for _v in (r.headers.get('set-cookie') or '').split(','):
                            if _v.strip().startswith('ai_movie_session=') and len(_v.strip()) > 40:
                                _ck = _v.strip().split(';')[0]
                    if _ck:
                        ka_COOKIE = _ck if '=' in _ck else ('ai_movie_session=' + _ck)
                    return True
            except Exception:
                pass
        try:
            body = json.dumps({'anonymous_id': 'web_%s' % uuid.uuid4()}).encode('utf-8')
            hd = ka_headers()
            hd['Content-Type'] = 'application/json'
            hd.update(ka_signed_headers(_u, 'POST'))
            req = urllib.request.Request(_u, data=body, headers=hd, method='POST')
            with urllib.request.urlopen(req, timeout=ka_TIMEOUT, context=ka_ssl_ctx()) as r:
                ck = ''
                for k, v in r.headers.items():
                    if k.lower() == 'set-cookie' and len(v) > 40:
                        ck = v.split(';')[0]
                        break
                if ck:
                    ka_COOKIE = (ka_COOKIE + '; ' + ck) if ka_COOKIE else ck
                    return True
                if 200 <= r.status < 300:
                    return True
        except Exception:
            continue
    return False


def ka_pagecount(j, pg, n):
    """翻页上限：响应给 pagecount 就用它，其次看 pagination.has_more，
    最后按"这页塞满了就还有下一页"兜底。

    以前只认 KEY_PAGE，REST 站根本没有这个字段 → pagecount 恒 K1，
    影视仓只能翻一页，后面几万条内容全看不到。
    """
    v = ka_dig(j, ka_KEY_PAGE)
    try:
        if v:
            return int(v)
    except Exception:
        pass
    pm = j.get('pagination') if isinstance(j, dict) else None
    if isinstance(pm, dict) and ('has_more' in pm):
        return pg + 1 if pm.get('has_more') else pg
    if isinstance(j, dict):
        # 有的站把 pageCount 放在最外层（323433ssdfd 的 filter/vod）。
        # 但它这个字段只按"当次请求"算（total 24 / pageCount 1），照抄就只剩
        # 一页；这页塞满了就至少还有下一页，按满页往前放一格。
        for k in ('pageCount', 'page_count', 'pagecount', 'pages'):
            if isinstance(j.get(k), int) and j.get(k) > 0:
                _pc = j[k]
                if _pc <= pg and n >= ka_PAGE_LIMIT:
                    return pg + 1
                return _pc
        for k in ('total', 'count', 'total_count'):
            if isinstance(j.get(k), int) and j.get(k) > 0:
                return (j[k] + max(1, n) - 1) // max(1, n)
    return pg + 1 if n >= ka_PAGE_LIMIT else pg


def ka_fill_episodes(v, vid, budget=None):
    """详情内嵌剧集不全时补页：/catalog/{id}/episodes?limit=48&offset=N 一直拉到没有。

    长剧（几十上百集）详情只内嵌前 N 集，不补齐后面几集的 token 全是空的。
    """
    if not ka_PATH_EPISODES or not vid:
        return v
    eps = v.get('episodes') or v.get('playlist') or []
    if not isinstance(eps, list):
        return v
    try:
        total = int(v.get('episode_count') or v.get('total_episode_count') or 0)
    except Exception:
        total = 0
    if not total or total <= len(eps):
        return v
    out = list(eps)
    off = len(out)
    _t_f = time.time()
    for _ in range(4):      # 上限 4 页：几十集够补，别让一部长剧把详情拖成 20 秒
        if budget is not None and (budget - (time.time() - _t_f)) < 0.9:
            break           # 余量不够就带着现有集数先回去
        u = ka_url(ka_PATH_EPISODES, id=vid)
        u += ('&' if '?' in u else '?') + 'limit=%d&offset=%d' % (ka_EPISODES_LIMIT, off)
        try:
            j = ka_json(u)
        except Exception:
            break
        more = None
        for k in ('episodes', 'list', 'items'):
            if isinstance(j.get(k), list):
                more = j[k]
                break
        if not isinstance(more, list) or not more:
            break
        out.extend(more)
        pgm = j.get('episode_pagination') or j.get('pagination') or {}
        if isinstance(pgm, dict) and pgm.get('has_more') is False:
            break
        off += len(more)
    v['episodes'] = out
    return v


ka_TLS = []


def ka_sess():
    """每个线程各复用一个 requests.Session。

    以前是全局一个 Session。电脑上单线程自测没事，但影视仓会同时拉几个
    分类、又在详情页并发请求，Session 的连接池是共享的，多线程一起用会串号
    或直接抛异常 —— 表现就是"栏目能出来，点进影片没数据"。
    改成线程局部：连接照样复用，线程之间互不干扰。
    """
    try:
        import threading
        if not ka_TLS:
            ka_TLS.append(threading.local())
        tls = ka_TLS[0]
        s = getattr(tls, 'sess', None)
        if s is not None:
            return s
        import requests
        s = requests.Session()
        s.verify = False
        tls.sess = s
        return s
    except Exception:
        return None


ka_CUR = []


def ka_host():
    """直接用 HOSTS[0]，不为"探活"多发一个请求（省一个来回）。"""
    if ka_CUR:
        return ka_CUR[0]
    ka_CUR.append(ka_HOSTS[0] if ka_HOSTS else '')
    return ka_CUR[0]


def ka_clean(s):
    return re.sub(r'<[^>]+>', '', str(s or '')).strip()


def ka_s(x):
    """把任何值收敛成字符串。

    TVBox 的 vod_* 字段是强类型字符串：接口给的 actors/directors 是数组，
    原样塞进 vod_actor，壳端反序列化遇到 BEGIN_ARRAY 会整个详情解析失败 ——
    表现正是"列表能翻、点进去没找到数据"。列表卡片不带这两个字段，所以列表
    一直是好的，只有详情崩。原版懂片帝用 "、".join() 处理过，模板漏了。
    """
    if isinstance(x, (list, tuple)):
        return '、'.join(ka_s(i) for i in x if i not in (None, '', []))
    if isinstance(x, dict) or x is None:
        return ''
    return str(x)


def ka_vod(v, full=False, budget=None):
    _outer = v
    v = ka_unwrap(v)
    # id 常留在外层（variant_id），下钻后取不到就往回找一次
    _vid = ka_pick(v, ka_FIELD.get('id'), '') or ka_pick(_outer, ka_FIELD.get('id'), '')
    d = {
        'vod_id': ka_s(_vid),
        'vod_name': ka_s(ka_pick(v, ka_FIELD.get('name'), '')),
        'vod_pic': ka_s(ka_pick(v, ka_FIELD.get('pic'), '')),
        'vod_remarks': ka_s(ka_pick(v, ka_FIELD.get('remarks'), '')),
        'vod_year': ka_s(ka_pick(v, ka_FIELD.get('year'), '')),
        'vod_area': ka_s(ka_pick(v, ka_FIELD.get('area'), '')),
    }
    if full:
        # 简介：接口上是 description，原版就是 content→description→blurb 三级
        # 兜底；模板只认 FIELD['content']，这站 FIELD 里没这一项，简介一直空
        d['vod_content'] = ka_s(ka_clean(
            ka_pick(v, ka_FIELD.get('content'), '') or ka_pick(v, 'description', '')
            or ka_pick(v, 'blurb', '') or ka_pick(v, 'summary', '')))
        d['vod_actor'] = ka_s(ka_pick(v, ka_FIELD.get('actor'), ''))
        d['vod_director'] = ka_s(ka_pick(v, ka_FIELD.get('director'), '')
                               or ka_pick(v, 'directors', ''))
        pf = ka_pick(v, ka_FIELD.get('play_from'), '')
        pu = ka_pick(v, ka_FIELD.get('play_url'), '')
        if not pu:
            # 顺序很关键：先拉线路表，再补页。
            # 以前补页在前，长剧（26 集要补 2~3 页）把预算吃光，线路表那步挂着
            # budget<1.1 的闸门直接跳过 —— 详情页就只剩一个"线路"tab，而播放
            # 本身是好的。线路表只依赖第 1 集 token，第 1 集一定在详情内嵌里。
            _eps0 = v.get('episodes') or v.get('playlist') or []
            _ml = ka_multi_lines(_eps0, budget=budget) if ka_DETAIL_LINES else None
            # 补页要给长剧翻好几页，没有余量就跳过：详情先能打开最重要
            if budget is None or budget > 0.9:
                try:
                    v = ka_fill_episodes(v, str(ka_pick(v, ka_FIELD.get('id'), '')),
                                       budget=budget)
                except Exception:
                    pass
            _eps1 = v.get('episodes') or v.get('playlist') or []
            if _ml and len(_eps1) > len(_eps0):
                # 补页后集数变多，用补全的列表重拼一遍；线路表已在 _LINES_CACHE
                # 里，这一遍不再发请求，纯本地拼装
                _ml2 = ka_multi_lines(_eps1, budget=None)
                if _ml2:
                    _ml = _ml2
            if _ml:
                pf, pu = _ml
            else:
                _pf2, _pu2 = ka_play_of(v)
                pf = pf or _pf2
                pu = pu or _pu2
        d['vod_play_from'] = pf
        d['vod_play_url'] = pu
    return d


def ka_ep_url(ep):
    for k in ('url', 'token', 'link', 'play_url', 'src', 'file', 'video_url'):
        v = ep.get(k)
        if v:
            return str(v)
    return ''


def ka_ep_name(ep, i=0):
    for k in ('name', 'title', 'display_name', 'episode_name'):
        if ep.get(k):
            return str(ep[k])
    n = ep.get('number')
    return ('第%s集' % n) if n not in (None, '') else ('第%d集' % (i + 1))


def ka_seg_of(eps):
    parts = []
    for i, e in enumerate(eps):
        u = ka_ep_url(e)
        if u:
            parts.append('%s$%s' % (ka_ep_name(e, i), u))
    return '#'.join(parts)


def ka_play_of(v):
    """没配 play_url 时的兜底：从 lines / episodes / playlist 拼出 TVBox 的两列。

    真站（dongpian17 这类）详情返回的是 lines[].episodes[].token，不是苹果CMS的
    vod_play_url 字符串，拼一下才能被影视仓认。
    """
    froms, urls = [], []
    lines = v.get('lines') or v.get('play_lines') or v.get('line_list') or []
    if isinstance(lines, dict):
        lines = [lines]
    if isinstance(lines, list):
        for ln in lines:
            if not isinstance(ln, dict):
                continue
            eps = ln.get('episodes') or ln.get('list') or ln.get('items') or []
            if not isinstance(eps, list) or not eps:
                continue
            seg = ka_seg_of([e for e in eps if isinstance(e, dict)])
            if seg:
                froms.append(str(ln.get('name') or ln.get('label')
                                 or ln.get('title') or '线路%d' % (len(froms) + 1)))
                urls.append(seg)
    if not froms:
        eps = (v.get('episodes') or v.get('playlist') or v.get('sources')
               or v.get('videos') or v.get('play_list') or [])
        if isinstance(eps, dict):
            eps = [x for x in eps.values() if isinstance(x, dict)] or []
        if isinstance(eps, list) and eps:
            seg = ka_seg_of([e for e in eps if isinstance(e, dict)])
            if seg:
                froms, urls = ['线路'], [seg]
    return '$$$'.join(froms), '$$$'.join(urls)


def ka_ext_q(ext):
    """壳端选中的筛选项拼成 query。空 extend 返回空串，等于老行为不变。

    这类站的筛选就是普通 query（genre=喜剧&area=大陆），不像苹果CMS 那样把
    条件塞进路径段。以前 categoryContent 只看 window，extend 里的条件一条都
    没发出去 —— UI 上有下拉、点了没反应，就是这里。
    """
    if not isinstance(ext, dict):
        return ''
    out = []
    for k, v in sorted(ext.items()):
        if v in (None, ''):
            continue
        k = str(k)
        if k in ('window', 'page', 'off', 'lim', 'pg'):   # 模板自己用的键，别带到接口上
            continue
        _sv = str(v)
        if '=' in _sv:
            # 筛选项本身就是参数串（年份"更早" = year_lte=2024），原样带过去；
            # 拼成 "year=year_lte%3D2024" 服务端不认，等于点了没反应
            out.append(_sv)
        else:
            out.append('%s=%s' % (urllib.parse.quote(k), urllib.parse.quote(_sv)))
    return ('&' + '&'.join(out)) if out else ''


def ka_url(path, **kw):
    p = path
    for k, v in kw.items():
        p = p.replace('{%s}' % k, urllib.parse.quote(str(v)))
    return ka_host() + ka_API + p


def ka_merge_q(u, extra):
    """把筛选条件并到 URL 上，同名的以筛选为准。

    路径模板里常写死一个默认值（sort=heat_desc）。不剔掉就变成
    `?sort=heat_desc&...&sort=updated_desc`，服务端取哪个全看实现 ——
    用户在下拉里选"最新"却没反应，就是这么来的。
    """
    if not extra:
        return u
    base, _, q = u.partition('?')
    ek = set(e.split('=', 1)[0] for e in extra.lstrip('&').split('&') if e)
    keep = [seg for seg in (q or '').split('&')
            if seg and seg.split('=', 1)[0] not in ek]
    return base + '?' + '&'.join(keep + [extra.lstrip('&')])


def ka_search_url(key, pg):
    """搜索结果的分页：路径里没写 {pg} 就自己补 page/limit。

    以前搜索只带 q，结果只有第一页，等于搜不到老片。
    """
    # {off}/{lim} 也一起给：offset 分页的站没有这两个就永远只回第一页
    _lim = ka_PAGE_LIMIT
    try:
        _pg = int(pg or 1)
    except Exception:
        _pg = 1
    u = ka_url(ka_PATH_SEARCH, key=key, pg=pg,
             off=max(0, (_pg - 1) * _lim), lim=_lim)
    if '{pg}' not in ka_PATH_SEARCH:
        u += ('&' if '?' in u else '?') + 'page=%d&limit=%d' % (_pg, _lim)
    return u


def ka_line_url(d2):
    """从换票响应里取真实播放地址。

    站点额度耗尽、或某条线路挂掉时会回一张 .jpg 占位图（url_kind 仍写 mp4），
    那种地址壳端播不了，必须换下一条线；反过来 bytetos/onews 这类对象存储
    直链没有扩展名，不能只认 .m3u8，否则真地址也被丢掉。
    """
    ln = ka_dig(d2, ka_PLAY_LINE_KEY)
    if not isinstance(ln, dict):
        return ''
    for k in ('play_url', 'url', 'src', 'file', 'm3u8'):
        u = str(ln.get(k) or '')
        if not u.startswith('http'):
            continue
        low = u.split('?')[0].lower()
        if low.endswith(('.jpg', '.jpeg', '.png', '.webp', '.gif', '.bmp')) \
                or 'byteimg.com' in low:
            continue
        if low.endswith(('.m3u8', '.mp4', '.flv', '.ts', '.mkv')) \
                or ln.get('url_kind') in ('mp4', 'm3u8', 'hls', 'video') \
                or any(x in low for x in ('/vid/', '/video/', '/hls/', '/tos-cn-v-')):
            return u
    return ''


def ka_play_two_step(raw, flag=''):
    """两段式换票：token → 线路表 → ticket → 真实地址。

    dongpian 的形状：GET /v1/playback/resolve/{token}?view=compact
    拿到 33 条 line_options（url 是 resolve://<ticket>），
    再 POST /v1/playback/resolve-line?view=compact {"ticket": ...}
    换出 mp4/m3u8。选线顺序：详情指定的 id → selected → 官方 → 其余。
    """
    token, line_id = str(raw or ''), ''
    if ka_PLAY_LINE_SEP and ka_PLAY_LINE_SEP in token:
        token, line_id = token.split(ka_PLAY_LINE_SEP, 1)
    if '$' in token:
        # 壳端传过来的是 vod_play_url 里的一整段："第1集$av_xxx@@线路id"。
        # 不剥掉"第1集$"这层，token 就带着中文集名去 resolve，服务端直接
        # 400 invalid_public_playback_id —— 表现就是"详情能开、点播放没反应"。
        token = token.split('$', 1)[1]
    try:
        j = ka_json(ka_url(ka_PLAY_RESOLVE, token=token) + ka_PLAY_RESOLVE_Q)
    except Exception:
        return ''
    lines = ka_dig(j, ka_PLAY_LINES_KEY)
    if not isinstance(lines, list) or not lines:
        lines = ka_find_list(j)
    if not lines:
        return ''
    order = []
    if line_id:
        for ln in lines:
            if isinstance(ln, dict) and str(ln.get('id') or '') == str(line_id):
                order.append(ln)
    order += [x for x in lines if isinstance(x, dict) and x.get('selected')]
    order += [x for x in lines if isinstance(x, dict)]
    direct, tickets, spec_tk, spec_direct = [], [], '', ''
    for ln in order:
        url = str(ln.get('url') or '')
        need = bool(ln.get('resolve_required'))
        if url.startswith('http') and not need:
            if line_id and str(ln.get('id') or '') == str(line_id):
                spec_direct = url
            direct.append(url)
            continue
        if not ka_PLAY_LINE_API:
            if url.startswith('http'):
                direct.append(url)
            continue
        tk = ''
        if ka_PLAY_TICKET and url.startswith(ka_PLAY_TICKET):
            tk = url[len(ka_PLAY_TICKET):]
        elif url.startswith('resolve://'):
            tk = url.split('://', 1)[1]
        if tk and tk not in tickets:
            tickets.append(tk)
        if line_id and tk and not spec_tk and str(ln.get('id') or '') == str(line_id):
            # 记住用户点的那条线的 ticket：它必须优先，不能让别人顶上
            spec_tk = tk
    if spec_direct:
        # 用户点的那条线本身就是直链，直接给，别被别的线的直链顶掉
        return spec_direct
    tickets = tickets[:3]

    def ka_one(tk):
        for _att in (0, 1):
            try:
                d2 = ka_post_json(ka_host() + ka_API + ka_PLAY_LINE_API + ka_PLAY_LINE_Q,
                                {'ticket': tk})
            except Exception:
                return ''
            if _att == 0 and str(d2.get('code') or '') == 'playback_user_session_required':
                # 官方线路要先有会话：开一次游客会话，带上 cookie 再换一次
                if ka_guest():
                    continue
            return ka_line_url(d2)
        return ''

    if not tickets:
        return ''
    _spec = spec_tk
    if not _spec and direct:
        # 没点具体线路（或该线没有 ticket）：直链优先，省一次换票
        return direct[0]
    if _spec:
        # 用户点的是哪条线就给哪条线的地址。以前这里直接并发抢票，10 条线
        # 谁的 ticket 先回来用谁 —— 点"专享4K-Y"实际播的是"官方B"（1080P），
        # 表现就是"同一线路原版 4K、这个源 1080P"。所以指定的先单独试。
        u = ka_one(_spec)
        if u:
            return u
        # 指定线路换票失败（额度/线路挂）才允许拿别的线顶上，保证能播
    # 串行换票，一次一张。原版就是一次播放只换用户选的那一条，所以永远不会
    # 撞限流；而这里原先并发 4 路去抢十几张票 —— 站点对并发换票直接回
    # 429 rate_limit_exceeded（实测 6 并发里 2 个 429），一旦撞上大部分线路
    # 就换不出来，最后退到直链，4K 又变成 1080P。
    for tk in tickets:
        u = ka_one(tk)
        if u:
            return u
        try:
            time.sleep(0.25)
        except Exception:
            pass
    return ''


def ka_nest_cats(j):
    """首页把"分类和片单套在一起"的形态：data.categories[].videos。

    这类 web 接口一次就回 {"data":{"categories":[{"type_id":1,
    "type_name":"电影","videos":[…]}, …]}}：分类在 data.categories，片单在
    每个分类的 videos 里。不单独认这个形状，homeContent 就只能捡到第一个
    分类的几条片子、分类列表空着（影视仓首页一片空白）。
    返回 (分类列表, 片单)。
    """
    d = j.get('data') if isinstance(j, dict) else None
    if not isinstance(d, dict):
        return [], []
    for v in d.values():
        if not (isinstance(v, list) and v and isinstance(v[0], dict)):
            continue
        c0 = v[0]
        if not ('type_id' in c0 or 'type_name' in c0):
            continue
        if not any(isinstance(x, list) and x for x in c0.values()):
            continue
        cls, vods = [], []
        for c in v:
            if not isinstance(c, dict):
                continue
            tid = c.get('type_id')
            if tid in (None, ''):
                tid = c.get('type_en') or ''
            nm = c.get('type_name') or c.get('name') or ''
            if str(tid) and nm:
                cls.append((str(tid), str(nm)))
            for x in c.values():
                if isinstance(x, list) and x and ka_looks_vod(x[0]):
                    vods.extend(x)
        return cls, vods
    return [], []


class KaSpider(object):
    def __init__(self):
        self.extend = ''

    def init(self, extend=''):
        self.extend = extend or ''
        # 预热：壳里第一次点详情时，DNS 解析 + TLS 握手常常一次吃掉 1.5~2 秒，
        # 加上详情本体和线路表就顶到壳端 5 秒判空线上，页面直接全白。
        # 放到 init 里先把这一步做掉 —— 壳启动本来就慢，这段不占详情的时间预算。
        # 全程 try：预热失败绝不能影响正常使用。
        try:
            import socket
            _h = (ka_host() or '').replace('https://', '').replace('http://', '')
            _h = _h.split('/')[0].split(':')[0]
            if _h:
                socket.getaddrinfo(_h, 443)
        except Exception:
            pass
        if ka_USE_REQUESTS:
            try:
                ka_sess()
            except Exception:
                pass

    def getName(self):
        return ka_NAME

    def homeContent(self, filter=False):
        cls = [{'type_id': str(t), 'type_name': n} for t, n in ka_CLASSES]
        _nest = []
        if not cls:
            j = ka_json(ka_url(ka_PATH_LIST, tid=1, pg=1, off=0, lim=ka_PAGE_LIMIT))
            raw = ka_dig(j, ka_KEY_CLASS) or []
            cls = [{'type_id': str(ka_pick(c, 'type_id', '')),
                    'type_name': ka_pick(c, 'type_name', '')} for c in raw]
            if not cls:
                _nc, _nest = ka_nest_cats(j)
                cls = [{'type_id': t, 'type_name': n} for t, n in _nc]
        out = {'class': cls}
        # 壳不一定用 filter=True 调 homeContent（有的只调 homeContent()）：
        # 只在 filter 时给的话界面里连筛选条都不出现。这里是纯内存拼装，零开销。
        out['filters'] = {}
        if ka_FILTERS_TID:                     # 每个分类各自的筛选行（形状不一样时必须用它）
            for c in cls:
                g = ka_FILTERS_TID.get(c['type_id']) or []
                if g:
                    out['filters'][c['type_id']] = [dict(f) for f in g]
        if ka_FILTERS:                         # 榜单/地区这类，壳端渲染成下拉
            for c in cls:
                if out['filters'].get(c['type_id']):
                    continue
                out['filters'][c['type_id']] = [dict(f) for f in ka_FILTERS]
        # 首页推荐：真拉一页，打开就有内容。取不到就空着，不影响分类
        try:
            _l = [ka_vod(x) for x in (_nest or [])][:ka_PAGE_LIMIT]
            if not _l:
                # 走 categoryContent 的取数路径，别在这里自己拼 URL：
                # 它的第一段分类常是 all，而真站 kind=all 直接 400（dongpian20、
                # zhaoju4 都是），自己拼就只能拿回空白 —— 进壳后首页一片空，
                # 看着像"栏目加载不出来"。categoryContent 里已把 kind=all 剔掉。
                _cand = ([cls[0]['type_id']] if cls else []) + \
                        [t for t, _ in ka_CLASSES[1:3]]
                for _t in _cand:
                    try:
                        _l = self.categoryContent(_t, 1, False, {}).get('list') or []
                    except Exception:
                        _l = []
                    if _l:
                        break
            if _l:
                out['list'] = _l
        except Exception:
            pass
        return out

    def homeVideoContent(self):
        try:
            return {'list': self.homeContent(False).get('list') or []}
        except Exception:
            return {'list': []}

    def categoryContent(self, tid, pg, filter, extend):
        try:
            pg = int(pg or 1)
        except Exception:
            pg = 1
        _win = ''
        if isinstance(extend, dict):
            _win = str(extend.get('window') or '')
        # 分页三件套：{pg} 页码、{off} 偏移、{lim} 每页条数。
        # 有的站（zhaoju4 这类 REST）只认 offset+limit，page 反而可以不看；
        # 筛选条件走 _ext_q 拼到 query 上，不然下拉选了也不发出去
        _lim = ka_PAGE_LIMIT
        u = ka_url(ka_PATH_LIST, tid=tid, pg=pg, window=_win or ka_FILTER_DEFAULT,
                 off=max(0, (pg - 1) * _lim), lim=_lim)
        # "全部"不是合法的 kind 值：真站 kind=all 直接 400。原版的做法是
        # tid=all 时干脆不带 kind，服务端就按全部出。这里把 kind=all 剔掉。
        if str(tid).lower() == 'all':
            u = re.sub(r'([?&])kind=all(&|$)', r'\1', u).replace('?&', '?').replace('&&', '&')
            u = u.rstrip('?&')
        u = ka_merge_q(u, ka_ext_q(extend))
        j = ka_json(u)
        items = ka_items(j)
        _out = [ka_vod(x) for x in items]
        if ka_SELFTEST and _out and not ka_SELFTEST_DONE:
            # 详情页在壳里可能整页判空，那时一点线索都没有。这里跑一次真实
            # 详情，把耗时/线路数/集数写进第一张卡的角标，列表页截图即可定位
            ka_SELFTEST_DONE.append(1)
            try:
                _t0 = time.time()
                _d = self._detail([_out[0].get('vod_id')])
                _el = time.time() - _t0
                _x = (_d.get('list') or [{}])[0]
                _pf = str(_x.get('vod_play_from') or '')
                _pu = str(_x.get('vod_play_url') or '')
                _ln = len(_pf.split('$$$')) if _pf else 0
                _ep = len(_pu.split('$$$')[0].split('#')) if _pu else 0
                if _ln and _ep:
                    _out[0]['vod_remarks'] = '自检 %.1fs 线路%d 集%d' % (_el, _ln, _ep)
                else:
                    _out[0]['vod_remarks'] = '自检 %.1fs 空:%s' % (
                        _el, str(_x.get('vod_name') or '无返回')[:14])
            except Exception as _e:      # noqa: BLE001
                _out[0]['vod_remarks'] = '自检崩:%s' % type(_e).__name__
        return {
            'page': pg,
            'pagecount': ka_pagecount(j, pg, len(items)),
            'limit': len(items),
            'total': len(items),
            'list': _out,
        }

    def searchContent(self, key, quick, pg='1'):
        try:
            pg = int(pg or 1)
        except Exception:
            pg = 1
        j = ka_json(ka_search_url(key, pg))
        items = ka_items(j)
        if not items and pg == 1 and '{pg}' not in ka_PATH_SEARCH:
            # 有的站带了 page/limit 就 0 条：退回"只带关键字"再问一次
            items = ka_items(ka_json(ka_url(ka_PATH_SEARCH, key=key, pg=1)))
        return {'list': [ka_vod(x) for x in items], 'page': pg}

    def detailContent(self, ids):
        # 壳里只要这层抛一个异常，界面就只剩空页，一点线索都没有（0.18.12 现场：
        # 详情里 _multi_lines 抖一下就整页空白）。整段兜住，出问题也回一条
        # 写着异常名的记录，用户截图就能定位到底哪一步炸的。
        try:
            return self._detail(ids)
        except Exception as _e:
            _v = ids[0] if isinstance(ids, (list, tuple)) and ids else ids
            return {'list': [ka_bad(str(_v or ''), '详情异常 %s: %s'
                                  % (type(_e).__name__, str(_e)[:80]))]}

    def _detail(self, ids):
        vid = ids[0] if isinstance(ids, (list, tuple)) and ids else ids
        vid = str(vid or '').strip()
        _t0 = time.time()
        # 壳端点详情只等 5 秒左右。补页、拉线路表这些都是"可选的"，剩余时间不够
        # 就跳过，但片名/集数/单列地址必须先回来 —— 详情页必须能打开
        _budget = 3.6
        # 详情是整个源里最容易"点进去一片空白"的一步：网络抖一下、服务端限流
        # 一下就返回空，壳里只显示"没找到数据"，看不出是超时还是字段不对。
        # 这里重试一次；还是拿不到就回一条写明原因的记录，壳里直接能看见。
        j = {}
        for _i in (0, 1):
            # 每次 1.8 秒：壳端点详情只等 5 秒左右，冷启动握手就要 1.5 秒。
            # 两次机会 = 3.6 秒封顶，正好在判空线内；再给更久只会变成"长时间的空白"
            _left = max(0.8, _budget - (time.time() - _t0))
            j = ka_json(ka_url(ka_PATH_DETAIL, id=vid),
                      timeout=min(ka_TIMEOUT, 1.8, _left))
            if j:
                break
            if (time.time() - _t0) > _budget - 0.8:
                break
            try:
                time.sleep(0.15)
            except Exception:
                pass
        one = ka_one(j)
        if one:
            d = ka_vod(one, full=True,
                     budget=max(0.0, _budget - (time.time() - _t0)))
            if d.get('vod_name'):
                return {'list': [d]}
            return {'list': [ka_bad(vid, '详情有响应，但取不到片名（字段映射要改）')]}
        if not vid:
            return {'list': [ka_bad('', '壳没把影片 id 传进来')]}
        return {'list': [ka_bad(vid, '详情接口没返回内容：%s' % (ka_LAST.get('err') or '空响应'))]}


    def playerContent(self, flag, id, vipFlags=None):
        u = str(id or '')
        if u.startswith('http') and re.search(r'\.(m3u8|mp4|flv|mkv|mov|avi|wmv|webm|ts|m4v|m4s|mp3|m4a|aac|ogg)(\?|$)', u, re.I):
            return {'parse': 0, 'url': u, 'header': ka_play_header()}
        if ka_PLAY_RESOLVE:
            got = ka_play_two_step(u, flag)
            if got:
                return {'parse': 0, 'url': got, 'header': ka_play_header()}
        _pw = ka_parse_wrap(u)
        if _pw:
            return _pw
        return {'parse': 1, 'url': u, 'jx': 1, 'header': ka_play_header()}


# ======================================================================
# 模块：X14Spider（由 tvtool 合并，来源：珀末）
# ======================================================================

try:
    from concurrent.futures import ThreadPoolExecutor
except Exception:
    ThreadPoolExecutor = None
try:
    import lzma as _lzma7z
except Exception:
    _lzma7z = None
try:
    import requests as _requests
except Exception:
    _requests = _REQ_SHIM
try:
    import threading as _threading
except Exception:
    _threading = None
try:
    import base64
except Exception:
    base64 = None
try:
    import gzip
except Exception:
    gzip = None
try:
    import hashlib
except Exception:
    hashlib = None
try:
    import json
except Exception:
    json = None
try:
    import os
except Exception:
    os = None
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
try:
    import uuid
except Exception:
    uuid = None
try:
    import zlib
except Exception:
    zlib = None


x14_UA_PC = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
         "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")


x14_CTX = ssl.create_default_context()


x14_DEBUG = True


def x14_log(*a):
    if not x14_DEBUG:
        return
    _line = "[pan] " + " ".join(str(x)[:400] for x in a)
    try:
        print(_line)
    except Exception:
        pass


x14_BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def x14_pick_shared_cache():
    _cands = [
        "/storage/emulated/0/Android/data/com.fongmi.android.tv/files/.pan_share_cache.json",
        "/sdcard/Android/data/com.fongmi.android.tv/files/.pan_share_cache.json",
        "/storage/emulated/0/.pan_share_cache.json",
        "/sdcard/.pan_share_cache.json",
    ]
    for _p in _cands:
        try:
            _d = os.path.dirname(_p)
            if not os.path.isdir(_d):
                os.makedirs(_d, exist_ok=True)
            with open(_p, "a+", encoding="utf-8"):
                pass
            return _p
        except Exception:
            continue
    return os.path.join(x14_BASE_DIR, ".pan_cache.json")


x14_LOCAL_CACHE = os.path.join(x14_BASE_DIR, ".pan_cache.json")


x14_SHARE_CANDIDATES = [
    os.path.join(x14_BASE_DIR, ".pan_share_cache.json"),
    "/storage/emulated/0/Android/data/com.fongmi.android.tv/files/.pan_share_cache.json",
    "/sdcard/Android/data/com.fongmi.android.tv/files/.pan_share_cache.json",
    "/storage/emulated/0/.pan_share_cache.json",
    "/sdcard/.pan_share_cache.json",
]


x14_CACHE_FILE = x14_pick_shared_cache()


x14_SHARED_KEYS = ("xunleiconfig", "xunlei_live", "xunlei_qr_logged",
                "baiducookie", "baidu_userid", "baidu_qr_logged")


def x14_read_json(p):
    try:
        with open(p, encoding="utf-8") as f:
            return json.load(f) or {}
    except Exception:
        return {}


def x14_share_candidates():
    """所有共享路径（去重，含主路径），用于登录态多写多读。"""
    out = [x14_CACHE_FILE]
    for p in x14_SHARE_CANDIDATES:
        if p not in out:
            out.append(p)
    return out


def x14_kv_set(key, val):
    if key in x14_SHARED_KEYS:
        for p in x14_share_candidates():
            try:
                d = x14_read_json(p)
                d[key] = val
                with open(p, "w", encoding="utf-8") as f:
                    json.dump(d, f)
            except Exception:
                pass
        return
    try:
        d = x14_read_json(x14_LOCAL_CACHE)
        d[key] = val
        with open(x14_LOCAL_CACHE, "w", encoding="utf-8") as f:
            json.dump(d, f)
    except Exception:
        pass


def x14_kv_get(key, default=""):
    if key in x14_SHARED_KEYS:
        for p in x14_share_candidates():
            v = x14_read_json(p).get(key)
            if v not in (None, "", {}, []):
                return v
        return default
    return x14_read_json(x14_LOCAL_CACHE).get(key, default)


def x14_shared_login_token():
    """只读：从所有共享候选路径找多多扫码写入的迅雷登录态 token。"""
    for p in x14_share_candidates():
        d = x14_read_json(p)
        for key in ("xunlei_live", "xunleiconfig"):
            raw = d.get(key, "")
            if not raw:
                continue
            try:
                obj = x14_jloads(raw, {}) if isinstance(raw, str) else raw
            except Exception:
                continue
            if not isinstance(obj, dict):
                continue
            tr = obj.get("token_resp") or (obj if obj.get("access_token") else {})
            if isinstance(tr, dict) and tr.get("access_token"):
                return tr
    return {}


def x14_jloads(s, default=None):
    if isinstance(s, (dict, list)):
        return s
    if not isinstance(s, str):
        return default
    try:
        return json.loads(s)
    except Exception:
        return default


def x14_jdumps(o):
    return json.dumps(o, ensure_ascii=False)


def x14_to_query(obj):
    parts = []
    for k, v in obj.items():
        if v is None:
            continue
        parts.append("%s=%s" % (k, urllib.parse.quote(str(v), safe="")))
    return "&".join(parts)


x14_Session = _requests.Session() if _requests is not None else None


x14_tls = _threading.local()


x14_HAS_REQUESTS = _requests is not None


def x14_get_session():
    if not x14_HAS_REQUESTS or x14_tls is None:
        return None
    sess = getattr(x14_tls, "session", None)
    if sess is None:
        try:
            sess = _requests.Session()
            sess.verify = False
        except Exception:
            sess = None
        x14_tls.session = sess
    return sess


def x14_get_session():
    if not x14_HAS_REQUESTS or x14_tls is None:
        return None
    sess = getattr(x14_tls, "session", None)
    if sess is None:
        try:
            sess = _requests.Session()
            sess.verify = False
        except Exception:
            sess = None
        x14_tls.session = sess
    return sess


def x14_http(url, method="GET", headers=None, body=None, data=None,
         timeout=25, retry=1, raw=False, allow_redirects=True):
    """统一请求。data= 等价于原 js 的 data（自动 JSON 序列化）。
    allow_redirects=False 时不跟随 K302，用于读取 Location 头（百度 dlink 取直链）。
    优先用 requests.Session（连接复用/更快）；不可用时降级 urllib。"""
    if data is not None and body is None:
        body = data
    h = {}
    if headers:
        for k, v in headers.items():
            if v is not None:
                h[k] = v
    if x14_Session is not None:
        kw = {}
        if body is not None:
            if isinstance(body, (dict, list)):
                kw["json"] = body
            else:
                if not any(k.lower() == "content-type" for k in h):
                    h["Content-Type"] = "application/json"
                kw["data"] = body
        last = None
        for _ in range(max(1, retry + 1)):
            try:
                r = x14_Session.request(method.upper(), url, headers=h, timeout=timeout,
                                     allow_redirects=allow_redirects, **kw)
                content = r.content
                hs = {k.lower(): v for k, v in r.headers.items()}
                if raw:
                    return x14_Resp(r.status_code, content, hs, getattr(r, "url", url))
                try:
                    text = content.decode("utf-8")
                except Exception:
                    text = content.decode("utf-8", "ignore")
                return x14_Resp(r.status_code, text, hs, getattr(r, "url", url))
            except Exception as e:
                last = e
        x14_log("http fail(requests)", url[:120], last)
        return x14_Resp(0, "", {}, url)
    # 降级：urllib
    if body is not None:
        if isinstance(body, (dict, list)):
            body = x14_jdumps(body)
            if not any(k.lower() == "content-type" for k in h):
                h["Content-Type"] = "application/json"
        if isinstance(body, str):
            body = body.encode("utf-8")
    req = urllib.request.Request(url, data=body,
                                 headers=dict({"User-Agent": x14_UA_PC, "Accept": "*/*"}, **h),
                                 method=method.upper())
    last = None
    for _ in range(max(1, retry + 1)):
        try:
            if allow_redirects:
                _opener = urllib.request.build_opener()
            else:
                _opener = urllib.request.build_opener(x14_NoRedirect())
            with _opener.open(req, timeout=timeout, context=x14_CTX) as r:
                content = r.read()
                enc = (r.headers.get("Content-Encoding") or "").lower()
                if enc == "gzip":
                    try:
                        content = gzip.decompress(content)
                    except Exception:
                        pass
                elif enc == "deflate":
                    try:
                        content = zlib.decompress(content)
                    except Exception:
                        pass
                hs = {k.lower(): v for k, v in r.headers.items()}
                if raw:
                    return x14_Resp(r.status, content, hs, url)
                try:
                    text = content.decode("utf-8")
                except Exception:
                    text = content.decode("utf-8", "ignore")
                return x14_Resp(r.status, text, hs, url)
        except urllib.error.HTTPError as e:
            try:
                txt = e.read()
                enc = (e.headers.get("Content-Encoding") or "").lower()
                if enc == "gzip":
                    txt = gzip.decompress(txt)
                txt = txt.decode("utf-8", "ignore")
            except Exception:
                txt = ""
            hs = {k.lower(): v for k, v in (e.headers or {}).items()}
            return x14_Resp(e.code, txt, hs, url)
        except Exception as e:
            last = e
    x14_log("http fail(urllib)", url[:120], last)
    return x14_Resp(0, "", {}, url)


def x14_http_stream(url, headers=None, max_bytes=0, timeout=30, allow_redirects=True):
    """流式读取，最多读 max_bytes 字节即停止（<=0 不限制）。
    探测/首包专用：即使源站忽略 Range 返回整文件，也绝不把整个文件读进内存，
    从根上杜绝「光跑流量没画面」。返回 Resp(code, bytes, headers, final_url)。"""
    h = {}
    if headers:
        for k, v in headers.items():
            if v is not None:
                h[k] = v
    # 关键修复(卡顿根因)：用线程本地持久 Session 而非模块级 _requests.get()。
    # 模块级 get() 每次调用都新建连接、用完即关 → 每个分片一次全新 TCP+TLS 握手，
    # 一批 32 片就是 32 次握手，每批都付，这是"参数怎么调都卡"的固定开销。
    # _get_session() 是线程本地 Session，配合常驻线程池，worker 线程长期存活，
    # 同一连接可跨分片、跨请求复用，握手次数从"每片一次"降到"每线程一次"。
    _sess = x14_get_session()
    if _sess is not None:
        try:
            r = _sess.get(url, headers=h, timeout=timeout, stream=True,
                          allow_redirects=allow_redirects)
            hs = {k.lower(): v for k, v in r.headers.items()}
            buf = bytearray()
            try:
                cs = min(65536, max(1, max_bytes)) if max_bytes > 0 else 65536
                for chunk in r.iter_content(cs):
                    if not chunk:
                        continue
                    buf.extend(chunk)
                    if max_bytes > 0 and len(buf) >= max_bytes:
                        break
            finally:
                try:
                    r.close()
                except Exception:
                    pass
            return x14_Resp(r.status_code, bytes(buf), hs, getattr(r, "url", url))
        except Exception as e:
            x14_log("http_stream fail(session)", url[:120], e)
            return x14_Resp(0, b"", {}, url)
    req = urllib.request.Request(url,
                                 headers=dict({"User-Agent": x14_UA_PC, "Accept": "*/*"}, **h),
                                 method="GET")
    try:
        opener = urllib.request.build_opener() if allow_redirects else urllib.request.build_opener(x14_NoRedirect())
        with opener.open(req, timeout=timeout, context=x14_CTX) as r:
            hs = {k.lower(): v for k, v in r.headers.items()}
            body = r.read(max_bytes) if max_bytes > 0 else r.read()
            return x14_Resp(r.status, body, hs, getattr(r, "url", url))
    except urllib.error.HTTPError as e:
        hs = {k.lower(): v for k, v in (e.headers or {}).items()}
        body = e.read(max_bytes) if max_bytes > 0 else e.read()
        return x14_Resp(e.code, body, hs, getattr(e, "url", url))
    except Exception as e:
        x14_log("http_stream fail(urllib)", url[:120], e)
        return x14_Resp(0, b"", {}, url)


x14_VIDEO_EXT = re.compile(r"\.(mp4|mkv|avi|mov|flv|wmv|ts|m2ts|m3u8|rmvb|webm|mpg|mpeg|iso)$", re.I)


x14_MUSIC_EXT = re.compile(r"\.(mp3|flac|wav|aac|m4a|ape|ogg)$", re.I)


def x14_is_video(name):
    return bool(x14_VIDEO_EXT.search(name or ""))


x14_MASK_EXT = re.compile(r"\.(7z|rar|zip|tar|gz|tgz|bz2|xz)$", re.I)


x14_EP_ANY = re.compile(r"(?:S\d{1,2}E)?\d{1,4}|第\d{1,4}[集话期]", re.I)


x14_MASK_SIZE_MAX = 8 * 1024 ** 3  # 单集视频上限 8GB；更大的 .zip 多为真合集压缩包


def x14_is_masked_video(name, size=0):
    """判断压缩包后缀文件是否为「防和谐伪装的单集视频」。
    带集数命名(201 K4KKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKK.7z/第05集.rar)或体积落在单集视频区间(200MB~8GB)即视为视频；
    超大文件(如 12GB 的 001-019.zip)是真正的合集压缩包，排除。"""
    n = name or ""
    if not x14_MASK_EXT.search(n):
        return False
    try:
        sz = int(size or 0)
    except Exception:
        sz = 0
    has_ep = bool(re.search(r"\d{1,4}", n)) and bool(x14_EP_ANY.search(n))
    if has_ep:
        return not (sz > x14_MASK_SIZE_MAX)
    return bool(sz and 200 * 1024 ** 2 <= sz <= x14_MASK_SIZE_MAX)


def x14_is_video_or_music(name, size=0):
    if x14_VIDEO_EXT.search(name or "") or x14_MUSIC_EXT.search(name or ""):
        return True
    return x14_is_masked_video(name, size)


x14_EP_PAT = re.compile(r"(?:S(\d{1,2}))?[Ee](\d{1,4})|第(\d{1,4})[集话期]|(\d{1,4})\.(?:mp4|mkv|avi|ts|m3u8|mp3|m4a|flac|aac|wav|7z|rar|zip|tar|gz|tgz|bz2|xz)", re.I)


def x14_ep_key(name):
    m = x14_EP_PAT.search(name or "")
    if m:
        if m.group(1) or m.group(2):
            return (int(m.group(1) or 0), int(m.group(2)))
        if m.group(3):
            return (0, int(m.group(3)))
        if m.group(4):
            ep = int(m.group(4))
            # 纯数字文件名：1080/720/480/2160 是分辨率不是集数；超过 500 也基本不是集数
            if ep in (480, 720, 1080, 2160) or ep > 500:
                return (0, 0)
            return (0, ep)
    # 防和谐命名「201 4K.7z」「231 4K V2.rar」：集数在开头，与后缀隔着 4K/分辨率/版本
    # 兼容本站常见命名：'10-.高码率.mp4'（集数后跟 - 或 . 再接码率）、
    # '01~.mp4'、'10 高码率' 等：在原"分辨率/版本/分隔符"候选基础上，
    # 扩展支持 - ~ ～ 空格 及中文描述开头。保留分辨率作为整体候选排在前面，
    # 使 '4K.mp4' 不会被拆成集数 4（分辨率必须整段跟在数字后才匹配）。
    lead = re.match(r"^\s*(\d{1,4})(?!\d)\s*(?:4K|1080[Pp]?|720[Pp]?|2160[Pp]?|V\d|[.\-_~～ \u4e00-\u9fa5]|$)",
                    name or "", re.I)
    if lead:
        ep = int(lead.group(1))
        if ep not in (480, 720, 1080, 2160) and ep <= 500:
            return (0, ep)
    return (0, 0)


def x14_sort_video_list(lst, name_key="file_name"):
    """剧集智能排序：
    - 先按「画质版本」分组(普通版 01..09 连续，4K版 01..09 连续)，组内季+集升序；
    - 若某个画质占>=70%(说明只是命名不统一、并非真多版本)，则忽略版本、纯按集数升序；
    - 认不出集数的排最后保持原序。
    """
    if not lst:
        return []
    _vidext = r"\.(mp4|mkv|avi|mov|flv|wmv|ts|m2ts|m3u8|rmvb|webm|mpg|mpeg|iso)$"
    def _sig(n):
        b = re.sub(_vidext, "", n or "", flags=re.I)
        b = re.sub(r"^\s*(?:[Ss]\d{1,2}[Ee])?\s*\d{1,4}\s*[集话期]?[\s._\-~～]*", "", b)
        b = re.sub(r"^第\s*\d{1,4}\s*[集话期][\s._\-~～]*", "", b)
        b = re.sub(r"[\s._\-~～]", "", b).lower()
        # 去掉「临时/tmp」等噪音，只保留画质标识(4k/1080p...)
        b = re.sub(r"临时|tmp|temp|修复版?", "", b)
        return b
    items = []
    for i, v in enumerate(lst):
        n = v.get(name_key) or v.get("file_name") or v.get("name") or ""
        k = x14_norm_ep_key(n)
        items.append((i, v, k, _sig(n)))
    # 统计有集号文件的画质分布：某画质>=70% 视为命名噪音，退化为纯集数排序
    sigs = [s for _, _, k, s in items if k[1] > 0]
    dominant = False
    if sigs:
        from collections import Counter
        dominant = Counter(sigs).most_common(1)[0][1] / len(sigs) >= 0.7
    out = []
    for i, v, k, sig in items:
        use_sig = "" if dominant else sig
        if not k[1]:
            rank = (1, use_sig, 0, 0, i)
        else:
            rank = (0, use_sig, k[0], k[1], i)
        out.append((rank, v))
    out.sort(key=lambda x: x[0])
    return [x[1] for x in out]


def x14_norm_ep_key(name):
    """归一化集数 key：保留季号，纯数字占位默认归到第 1 季。
    K01.mp4(0,1) 与 S01E01(1,1) 都归到 (1,1) 视为同一集；
    S02E01(2,1) 保留季号，不会被误删。"""
    sea, ep = x14_ep_key(name)
    if not ep:
        return (0, 0)
    return (sea if sea else 1, ep)


def x14_dedup_videos(lst, name_key="file_name"):
    """同一集去重并按集号升序（修复夸克/百度选集混乱 + 播放转圈）：
    - 只按「季+集号」分组：同集多版本只留一个，优先「可稳定播放」的版本；
    - 版本优先级：普通mp4/mkv > K4K/高码率 > iso / K4K60帧极清（后两者易转圈/K0KB/s）；
      同优先级内取体积较大者(画质更高)。
    - 认不出集号的(宣传片/花絮)沉底，按清洗文件名去重；
    - 片头/片尾/op/ed 等按文件名精确过滤，不误伤正片。
    """
    if not lst:
        return []
    # 过滤片头/片尾：这些不是正片，按文件名精确识别，避免误伤正片
    def _is_extra(n):
        b = re.sub(r"\.(mp4|mkv|avi|mov|flv|wmv|ts|m2ts|m3u8|rmvb|webm|mpg|mpeg|iso|mp3|m4a|flac|aac|wav|7z|rar|zip|tar|gz|tgz|bz2|xz)$", "", n or "", flags=re.I)
        b = re.sub(r"[\s._\-()\[\]【】]", "", b).lower()
        return b in ("片头", "片尾", "op", "ed", "preview", "sample", "预告", "花絮")
    lst = [v for v in lst if not _is_extra(v.get(name_key) or v.get("file_name") or v.get("name") or "")]

    def _quality(v):
        n = (v.get(name_key) or v.get("file_name") or v.get("name") or "").lower()
        try:
            sz = int(v.get("size") or 0)
        except Exception:
            sz = 0
        bad_iso = n.endswith(".iso")
        bad_60 = bool(re.search(r"60帧|60fps|极清", n))
        # 优先级：普通(2) > 4K/高码率(1) > iso/60帧极清(0)；同级取体积大者
        tier = 0 if (bad_iso or bad_60) else (1 if re.search(r"4k|高码率|超清|2160", n) else 2)
        return (tier, sz)

    best = {}
    order = []
    for i, v in enumerate(lst):
        n = v.get(name_key) or v.get("file_name") or v.get("name") or ""
        k = x14_norm_ep_key(n)
        if k and k[1] > 0:
            grp = ("ep", k[0], k[1])   # 季+集号，同集归一
        else:
            grp = ("nm", re.sub(r"[\s._\-]", "", n).lower())  # 认不出集号：按名去重，沉底
        q = _quality(v)
        if grp not in best:
            best[grp] = (q, i, v)
            order.append(grp)
        elif q > best[grp][0]:
            best[grp] = (q, i, v)
    out = [best[g][2] for g in order]
    # 季+集号升序；认不出集号的(grp[0]=="nm")沉底并保持相对原序
    def _rank(v):
        n = v.get(name_key) or v.get("file_name") or v.get("name") or ""
        k = x14_norm_ep_key(n)
        return (1, 0, 0) if not (k and k[1] > 0) else (0, k[0], k[1])
    out.sort(key=_rank)
    return out


def x14_clean_ep_label(name):
    """生成干净的选集名：认出集数→「第NN集」；认不出→清洗技术噪音后截短。"""
    raw = name or ""
    # 先修 HTML 实体残留（39;s.Story 实为 &#39;s.Story → 's.Story）
    s = (raw.replace("&#39;", "'").replace("&39;", "'").replace("&apos;", "'")
            .replace("&quot;", '"').replace("&amp;", "&").replace("&nbsp;", " "))
    s = re.sub(r"\b39;(?=[A-Za-z])", "", s)
    s = re.sub(r"\.(mp4|mkv|avi|mov|flv|wmv|ts|m2ts|rmvb|webm|mpg|mpeg|iso|mp3|m4a|flac|aac|wav|7z|rar|zip|tar|gz|tgz|bz2|xz)$", "", s, flags=re.I)

    s = re.sub(r"[\[\]【】]", " ", s)
    # 优先识别集数：先把 x264/x265/H264/H265 等编码替换掉，避免被当成「第264集」
    safe_raw = re.sub(r"(?:[xXhH]\.?26[45]|HEVC|AVC)", " ", raw)
    sea, ep = x14_ep_key(safe_raw)
    if ep:
        if sea:
            return "S%02dE%02d" % (sea, ep) if sea > 1 else "第%02d集" % ep
        return "第%02d集" % ep
    # 认不出集数：去掉分辨率/编码/发布组等技术字段，截短
    s = re.sub(r"(?:\d{3,4}[pP]|2160|1080|720|480|4K|WEB[- ]?DL|WEB|H\.?26[45]|x26[45]|HEVC|AAC|HDR|DV|10bit|BluRay|Giant|Force|ATV|[A-Za-z]{2,4}TV)", " ", s, flags=re.I)
    s = re.sub(r"[._]{2,}", " ", s)
    s = re.sub(r"\s+", " ", s).strip(" ._-")
    return (s[:22] or "视频")


def x14_fmt_size(n):
    try:
        n = float(n)
    except Exception:
        return ""
    for u in ("B", "KB", "MB", "GB", "TB"):
        if n < 1024:
            return ("%.1f%s" % (n, u)) if u != "B" else ("%d%s" % (n, u))
        n /= 1024.0
    return "%.1fPB" % n


def x14_fmt_video_name(name, size=None):
    label = x14_clean_ep_label(name)
    if size:
        return "%s (%s)" % (label, x14_fmt_size(size))
    return label


def x14_is_url_like(v):
    if not isinstance(v, str):
        return False
    s = v.strip()
    return (s.startswith("http://") or s.startswith("https://")
            or s.startswith("./") or s.startswith("../")
            or s.startswith("file://") or s.endswith(".txt") or s.endswith(".json"))


def x14_ck_candidate_paths(v):
    """把一个路径展开成多个候选路径（兼容 OK影视/chaquopy 的常见目录）。
    脚本常在 ./app/ 子目录，而 CK 文件可能在兄弟目录 ./yule/，
    所以除脚本目录外，还要向上遍历父目录、以及 cwd 的父目录。"""
    s = str(v).strip()
    out = []
    if s.startswith("file://"):
        s = s[7:]
    if os.path.isabs(s):
        return [s]
    bases = []

    def _add(b):
        if b and b not in bases:
            bases.append(b)

    try:
        b = os.path.abspath(x14_BASE_DIR)
        for _ in range(6):
            _add(b)
            parent = os.path.dirname(b)
            if not parent or parent == b:
                break
            b = parent
    except Exception:
        pass
    try:
        cwd = os.getcwd()
        for _ in range(4):
            _add(cwd)
            parent = os.path.dirname(cwd)
            if not parent or parent == cwd:
                break
            cwd = parent
    except Exception:
        pass
    _add(".")
    for d in ("/sdcard", "/sdcard/Download", "/storage/emulated/0",
              "/storage/emulated/0/Download"):
        _add(d)
    for b in bases:
        out.append(os.path.normpath(os.path.join(b, s)))
    seen = set()
    uniq = []
    for p in out:
        if p not in seen:
            seen.add(p)
            uniq.append(p)
    return uniq


def x14_read_local_file(v):
    """尝试按本地文件读取 v，成功返回文本，失败返回 None。"""
    s = str(v).strip()
    if not s or "\n" in s or len(s) > 512:
        return None
    looks_path = (s.endswith(".json") or s.endswith(".txt") or s.endswith(".ck")
                  or s.startswith("/") or s.startswith("./") or s.startswith("../")
                  or s.startswith("file://"))
    if not looks_path:
        return None
    tried = []
    for p in x14_ck_candidate_paths(s):
        tried.append(p)
        try:
            if os.path.isfile(p):
                with open(p, encoding="utf-8", errors="ignore") as f:
                    return f.read().strip()
        except Exception:
            continue
    try:
        x14_log("CK文件未找到，已尝试:", " | ".join(tried[:12]))
    except Exception:
        pass
    return None


def x14_read_site_value(v):
    """站点域名专用解析：域名原样返回，绝不当成远程内容 URL 去下载。
    仅当值是本地文件路径（.txt/.json/ 开头）时读取文件内容（支持多个域名写在文件里）。"""
    if v is None:
        return ""
    if isinstance(v, (dict, list)):
        return x14_jdumps(v)
    if not isinstance(v, str):
        return str(v)
    s = v.strip()
    # 只有"看起来是本地文件路径"才尝试读文件；http(s) 域名一律原样保留
    looks_path = (s.endswith(".json") or s.endswith(".txt") or s.endswith(".ck")
                  or s.startswith("./") or s.startswith("../") or s.startswith("file://")
                  or (s.startswith("/") and not s.startswith("//")))
    if looks_path:
        local = x14_read_local_file(s)
        if local is not None:
            return local
    return s


def x14_read_ext_value(v):
    """把 ext 里的一项解析成文本内容：本地文件 / 网络 URL / 直接内容。"""
    if v is None:
        return ""
    if isinstance(v, (dict, list)):
        return x14_jdumps(v)
    if not isinstance(v, str):
        return str(v)
    s = v.strip()
    local = x14_read_local_file(s)
    if local is not None:
        return local
    if x14_is_url_like(s) and (s.startswith("http://") or s.startswith("https://")):
        try:
            r = x14_http(s, timeout=15)
            return (r.content or "").strip()
        except Exception:
            return ""
    return s


x14_MT = {"thread": 16, "chunk": 128, "timeout": 30, "max_block": 8,
       "direct": False, "no_infinite": False, "stream": False}


x14_QUARK_THREAD = 16


def x14_set_quark_thread(n):
    global x14_QUARK_THREAD
    try:
        if n is not None and str(n).strip() != "":
            x14_QUARK_THREAD = max(1, min(64, int(n)))
    except Exception:
        pass
    return x14_QUARK_THREAD


x14_MT_POOL = None


x14_MT_POOL_LOCK = _threading.Lock() if _threading is not None else None


def x14_get_mt_pool():
    global x14_MT_POOL
    if x14_MT_POOL is None and x14_MT_POOL_LOCK is not None:
        with x14_MT_POOL_LOCK:
            if x14_MT_POOL is None:
                x14_MT_POOL = ThreadPoolExecutor(max_workers=64, thread_name_prefix="mtdl")
    return x14_MT_POOL


x14_PROBE_CACHE = {}   # url -> (ts, total, support_range, ctype)


x14_PROBE_TTL = 3600


def x14_mt_config(thread=None, chunk=None, timeout=None, max_block=None,
              direct=None, no_infinite=None, stream=None):
    """direct=1: 无限线路直出 CDN 直链；no_infinite=1: 不生成"-无限"线路。
    stream=1: 启用 java.io.PipedInputStream 边下边推（需配合流式补丁 APK）。"""
    try:
        if thread is not None:
            x14_MT["thread"] = max(1, min(64, int(thread)))
        if chunk is not None:
            x14_MT["chunk"] = max(1, min(8192, int(chunk)))
        if timeout is not None:
            x14_MT["timeout"] = max(5, min(120, int(timeout)))
        if max_block is not None:
            x14_MT["max_block"] = max(1, min(256, int(max_block)))
        if direct is not None:
            x14_MT["direct"] = bool(int(direct)) if not isinstance(direct, bool) else direct
        if no_infinite is not None:
            x14_MT["no_infinite"] = bool(int(no_infinite)) if not isinstance(no_infinite, bool) else no_infinite
        if stream is not None:
            x14_MT["stream"] = bool(int(stream)) if not isinstance(stream, bool) else stream
    except Exception:
        pass
    return dict(x14_MT)


def x14_play_header(url, h):
    """多线程代理 header：确保客户端 UA + Referer，并保留 Cookie。
    夸克签名直链即使 auth_key 在 URL 里，CDN 仍要 Cookie 登录态鉴权；
    去掉 Cookie 会让分片请求返回 403 → 播放器一直转圈。直出能播就是证据。"""
    out = dict(h or {})
    out["User-Agent"] = x14_UA_DL
    out.setdefault("Referer", "https://pan.quark.cn/")
    return out


def x14_should_direct(u, info=None):
    """是否直出（绕过本地多线程代理）。
    默认所有直链（含签名直链）都走多线程，对齐 jar 解决夸克无限卡顿。
    仅当用户显式配置 direct=1 / mt=0 时才直出，作为个别环境的兜底。"""
    info = info or {}
    if x14_MT.get("direct") or info.get("mt") == 0:
        return True
    return False


def x14_qk_format(info):
    """移植 jar 的 iso 处理：iso 文件返回 video/x-iso，其余 application/octet-stream。
    jar 在播放响应用的 format 字段里区分（C0454c.hh()/h()），OK 影视据此识别光盘镜像。"""
    return "video/x-iso" if (info or {}).get("iso") else "application/octet-stream"


def x14_parse_range(value, total):
    if not value:
        return (0, total - 1)
    m = re.search(r"bytes=(\d*)-(\d*)", str(value))
    if not m:
        return (0, total - 1)
    s, e = m.group(1), m.group(2)
    if not s and not e:
        return (0, total - 1)
    if not s:
        n = int(e or 0)
        return (max(0, total - n), total - 1)
    start = int(s)
    end = int(e) if e else total - 1
    if end >= total:
        end = total - 1
    if end < start:
        return (0, total - 1)
    return (start, end)


def x14_mt_range_once(url, headers, start, end, timeout, retry=2):
    h = dict(headers or {})
    h["Range"] = "bytes=%d-%d" % (start, end)
    want = end - start + 1
    last = None
    for _ in range(max(1, retry)):
        try:
            r = x14_http_stream(url, headers=h, max_bytes=want, timeout=timeout)
            if r.code in (200, 206) and r.content:
                if r.code == 200 and len(r.content) > want:
                    return (r.content[:want], r.headers)
                return (r.content, r.headers)
            last = "status=%s len=%s" % (r.code, len(r.content or ""))
        except Exception as e:
            last = str(e)
    raise RuntimeError("分片下载失败 bytes=%d-%d: %s" % (start, end, last))


def x14_mt_resp_headers(src, start, end, total, support_range):
    out = {}
    for k in ("content-type", "accept-ranges", "etag", "last-modified"):
        if src and k in src:
            out[k] = src[k]
    out["Accept-Ranges"] = "bytes"
    if support_range and total > 0:
        out["Content-Range"] = "bytes %d-%d/%d" % (start, end, total)
    out["Content-Length"] = str(max(0, end - start + 1))
    out["Cache-Control"] = "no-store"
    return out


def x14_mt_fetch(url, headers, thread=None, chunk=None, req_range=None, timeout=None):
    """多线程分片拉取，返回 (status, content_type, body, resp_headers)。"""
    thread = int(thread or x14_MT["thread"])
    chunk = int(chunk or x14_MT["chunk"])
    timeout = int(timeout or x14_MT["timeout"])
    h = dict(headers or {})
    # 强制客户端 UA：夸克 CDN 对普通浏览器 UA 不响应 Range，退回 200 整文件，
    # 这是「光跑流量没画面」根因。纠正被本地代理传入污染的 Chrome UA。
    h["User-Agent"] = x14_UA_DL
    # 探测缓存命中：直接用上次的 total/support_range/ctype，省掉这次网络往返。
    _now = time.time()
    _hit = x14_PROBE_CACHE.get(url)
    probe = None
    total, support_range, ctype = 0, False, ""
    if _hit and _now - _hit[0] < x14_PROBE_TTL:
        total, support_range, ctype = _hit[1], _hit[2], _hit[3]
    else:
        # 流式只取第 1 字节：即使 CDN 不认 Range 返回 200 整文件也只读 1 字节即断开。
        probe = x14_http_stream(url, headers=dict(h, Range="bytes=0-0"),
                            max_bytes=1, timeout=timeout, allow_redirects=True)
        cr = (probe.headers or {}).get("content-range") or ""
        m = re.search(r"/\s*(\d+)", cr)
        if probe.code == 206 and m:
            total = int(m.group(1))
            support_range = True
        else:
            cl = (probe.headers or {}).get("content-length") or ""
            if cl.isdigit():
                total = int(cl)
        ctype = (probe.headers or {}).get("content-type") or "application/octet-stream"
        if total > 0:
            x14_PROBE_CACHE[url] = (_now, total, support_range, ctype)
            if len(x14_PROBE_CACHE) > 300:
                for _k in [k for k, v in x14_PROBE_CACHE.items() if _now - v[0] >= x14_PROBE_TTL]:
                    x14_PROBE_CACHE.pop(_k, None)
    if total <= 0:
        if probe is None or (not probe.code and not (probe.content or b"")):
            raise RuntimeError("直链探测失败，无法连接源站")
        body = probe.content or b""
        return (probe.code or 200, "application/octet-stream", body,
                x14_mt_resp_headers(probe.headers, 0, max(0, total - 1), total, support_range))

    start, end = x14_parse_range(req_range, total)
    # 限块：播放器首次 bytes=0- 要整个文件时，只返回开头 max_block MB 让其起播。
    # 关键修复(大文件 moov)：MP4/MKV remux 的 moov atom 在文件末尾，播放器起播会
    # 请求末尾区间(如 bytes=-8388608)。若照旧"从头截断"，moov 被切掉→时长00:00转圈。
    # 规则：末尾区间(suffix 或起点在文件 60% 之后)保留尾部、不从头截；开头区间照旧限块快起播。
    max_bytes = max(1, x14_MT["max_block"]) * 1024 * 1024
    span = end - start + 1
    truncated = span > max_bytes   # 限块标记：对外必须按 206 分段响应，绝不能回 200
    if truncated:
        _rr = (req_range or "").strip()
        _suffix = bool(re.match(r"^bytes\s*=\s*-\d+\s*$", _rr, re.I))
        _is_tail = _suffix or (start >= int(total * 0.6))
        if _is_tail:
            start = end - max_bytes + 1  # 保留尾部，moov 完整
        else:
            end = start + max_bytes - 1  # 开头区间：限块快起播
    want = end - start + 1

    if not support_range or want <= 0:
        # 探测未拿到 206 时仍带 Range 头重试：部分签名 CDN 对 bytes=0-0 探测
        # 返回 200，但对正常分片区间是认 Range 的。http_stream 限长，绝不整文件下载。
        rh = dict(h)
        rh["Range"] = "bytes=%d-%d" % (start, end)
        r = x14_http_stream(url, headers=rh, max_bytes=max(1, want), timeout=timeout)
        body = r.content or b""
        # 关键修复：源站返回 200（忽略 Range）时，body 是从 0 开始的前缀。
        # 请求的起点 start>0（如尾部 moov 区间）必须按 [start, start+want) 精确切片，
        # 原代码只有当 len(body)>start 才切、且尾部请求根本拿不到数据 → 时长00:00。
        if r.code == 200 and len(body) > start:
            body = body[start:start + want]
        real_end = min(start + len(body) - 1, total - 1) if total > 0 else start + len(body) - 1
        # 只要播放器带 Range 或我们做了限块，就必须伪装成 206 分段响应：
        # 若返回 200 + 截断 body，播放器会把开头几 MB 当成整个 45GB 文件 → 时长00:00转圈。
        pseudo = bool(req_range) or truncated
        status = 206 if pseudo else (r.code or 200)
        return (status, ctype, body,
                x14_mt_resp_headers(r.headers, start, real_end, total, pseudo))

    min_piece = max(1, chunk) * 256
    nseg = thread
    if want < min_piece * thread:
        nseg = max(1, want // min_piece)
    nseg = max(1, min(nseg, want))
    seg_size = max(1, (want + nseg - 1) // nseg)
    ranges = []
    cur = start
    while cur <= end:
        e = min(cur + seg_size - 1, end)
        ranges.append((cur, e))
        cur = e + 1

    parts = [None] * len(ranges)
    errors = []

    def _worker(i, s, e):
        try:
            parts[i] = x14_mt_range_once(url, h, s, e, timeout)[0]
        except Exception as ex:
            errors.append(str(ex))
            parts[i] = b""

    # 常驻线程池：不再每块请求新建/销毁线程。必须显式等待所有分片完成
    # （原 with 语句靠 shutdown(wait=True) 隐式等待，常驻池不会自动等）。
    pool = x14_get_mt_pool()
    if pool is not None:
        try:
            futs = [pool.submit(_worker, i, s, e) for i, (s, e) in enumerate(ranges)]
            for f in futs:
                try:
                    f.result()
                except Exception:
                    pass
        except Exception:
            for i, (s, e) in enumerate(ranges):
                _worker(i, s, e)
    else:
        for i, (s, e) in enumerate(ranges):
            _worker(i, s, e)

    if errors and not any(parts):
        raise RuntimeError("多线程下载全部失败: %s" % errors[0][:120])
    body = b"".join(parts)
    # 限块时即便 req_range 为空也必须回 206 + Content-Range：
    # 回 200 + 截断 body 会让播放器把开头几 MB 当成整个 45GB 文件 → 时长00:00转圈。
    pseudo = bool(req_range) or truncated
    status = 206 if pseudo else 200
    return (status, ctype, body,
            x14_mt_resp_headers({}, start, start + len(body) - 1, total, pseudo))


def x14_java_piped_stream(url, headers, req_range, total, thread, chunk, timeout):
    """边下边推（对齐 jar 的 C0216f）：不限块、滑动窗口、入队占位保序、
    N 线程并发下载、按序写管道，永不主动关闭——播放器边读边播，零卡顿循环。
    返回 java.io.InputStream；不可用返回 None → 调用方降级整块返回。"""
    try:
        from java.io import PipedInputStream, PipedOutputStream
        import threading as _th
        import collections as _co
    except Exception:
        return None

    # Java 层读 / Python 层写之间的小缓冲；真正的缓冲靠下面的 70MB 滑动窗口。
    try:
        pin = PipedInputStream(1024 * 1024)
        pout = PipedOutputStream(pin)
    except Exception:
        try:
            pin = PipedInputStream()
            pout = PipedOutputStream(pin)
        except Exception:
            return None

    start, end = x14_parse_range(req_range, total)
    # 对齐 jar(C0216f.e)：终点严格尊重播放器 Range——带明确终点就供到该终点，
    # bytes=0- 开放终点才供到文件末尾。绝不越过播放器声明的边界，否则管道实际
    # 字节数与对外 Content-Range 声明不符 → 内核判定流损坏 → 从头重载(老问题根因)。
    # 流式不限块，靠 70MB 滑动窗口流控，边下边播。
    piece = max(1, int(chunk)) * 1024
    WINDOW = 70 * 1024 * 1024          # 对齐 jar 的 73400320 领先窗口
    nprod = max(1, int(thread))

    q = _co.deque()                     # [(s, e, data, done)]，入队顺序即下载顺序
    cond = _th.Condition()
    st = {"cur": start, "consumed": start, "stop": False, "err": None,
          "dl_bytes": 0, "dl_t0": time.time(), "dl_fail": 0}

    def _producer():
        while True:
            with cond:
                if st["stop"]:
                    return
                s = st["cur"]
                if s > end:
                    return
                # 领先播放器超过 70MB 就暂停下载（jar 第91行同款流控）
                while (s - st["consumed"]) >= WINDOW and not st["stop"]:
                    cond.wait()
                if st["stop"]:
                    return
                e = min(s + piece - 1, end)
                st["cur"] = e + 1
                slot = [s, e, None, False]   # 占位入队，锁内保证顺序
                q.append(slot)
            # 对齐 jar(C0216f.a 第95-120行)：下载失败 sleep 后持续重试，
            # 绝不填零字节、绝不跳过。零字节帧会被解码器判为损坏 → 内核从头重载(老问题根因)。
            piece_timeout = min(timeout or 30, 6)
            data = b""
            attempt = 0
            while not data:
                with cond:
                    if st["stop"]:
                        return
                try:
                    data = x14_mt_range_once(url, headers, s, e, piece_timeout, retry=1)[0] or b""
                except Exception as ex:
                    with cond:
                        st["err"] = str(ex)
                if not data:
                    attempt += 1
                    time.sleep(min(1.0, 0.2 * attempt))  # jar sleep 1s 重试，退避封顶
            with cond:
                slot[2] = data
                slot[3] = True
                st["dl_bytes"] += len(data)
                cond.notify_all()


    def _consumer():
        written, t0 = 0, time.time()
        try:
            while True:
                with cond:
                    while not q and not st["stop"]:
                        # 全部切完且队列已空 → 供数结束
                        if st["cur"] > end:
                            st["stop"] = True
                            break
                        cond.wait(timeout=2)
                    if st["stop"] and not q:
                        break
                    if not q:
                        continue
                    slot = q[0]
                    while not slot[3] and not st["stop"]:
                        cond.wait()
                    data = slot[2]
                    q.popleft()
                    st["consumed"] = slot[1] + 1
                    cond.notify_all()
                if not data:
                    # 关键防断流：单片重试耗尽也不能中断整条流，跳过继续供后续数据，
                    # 播放器无需重连，也就不会 Range 丢失导致从头播放。
                    with cond:
                        st["skipped"] = st.get("skipped", 0) + 1
                    continue
                try:
                    pout.write(data)
                    written += len(data)
                except Exception:
                    with cond:
                        st["stop"] = True
                    break
        finally:
            try:
                pout.close()
            except Exception:
                pass
            dt = max(0.001, time.time() - t0)
            ddt = max(0.001, time.time() - st["dl_t0"])
            x14_log("stream piped %d bytes / %.2fs = %.2f MB/s | download %d bytes / %.2fs = %.2f MB/s, fail=%d (no-block, chunk=%dKB, thread=%d)" %
                (written, dt, written / dt / 1048576.0,
                 st["dl_bytes"], ddt, st["dl_bytes"] / ddt / 1048576.0,
                 st["dl_fail"], piece // 1024, nprod))

    for _ in range(nprod):
        _th.Thread(target=_producer, daemon=True).start()
    _th.Thread(target=_consumer, daemon=True).start()
    return pin


x14_APP_PROXY = {"port": 0, "ts": 0.0, "mode": "auto"}   # mode: auto/app/local


def x14_set_proxy_mode(mode):
    """由 init 读取 ext.proxy_mode：auto(默认)/app/local。"""
    m = str(mode or "auto").strip().lower()
    x14_APP_PROXY["mode"] = m if m in ("auto", "app", "local") else "auto"
    x14_APP_PROXY["port"] = 0
    x14_APP_PROXY["ts"] = 0.0


def x14_app_proxy_port():
    """探测 FongMi App 内置代理端口(9978~9998)，带 TTL 缓存。返回端口号或 0。"""
    now = time.time()
    if now - x14_APP_PROXY["ts"] < 120:
        return x14_APP_PROXY["port"] if x14_APP_PROXY["port"] > 0 else 0
    import socket as _sk
    found = 0
    for _p in range(9978, 9999):
        _s = None
        try:
            _s = _sk.socket()
            _s.settimeout(0.1)
            if _s.connect_ex(("127.0.0.1", _p)) == 0:
                found = _p
        except Exception:
            pass
        finally:
            if _s is not None:
                try:
                    _s.close()
                except Exception:
                    pass
        if found:
            break
    x14_APP_PROXY["port"] = found if found else -1
    x14_APP_PROXY["ts"] = now
    x14_log("App代理端口探测:", found or "未发现(回退自起HTTP)")
    return found


def x14_app_proxy_url(url, headers=None, thread=None, chunk=None):
    """拼 FongMi App 内置代理 URL。localProxy 从 query 解析 url/header/thread。"""
    p = x14_app_proxy_port()
    if not p:
        return ""
    parts = ["url=" + urllib.parse.quote(url, safe=""),
             "thread=%d" % int(thread or x14_MT["thread"])]
    h = dict(headers or {})
    if h:
        parts.append("header=" + urllib.parse.quote(x14_jdumps(h), safe=""))
    if chunk:
        parts.append("chunk=%d" % int(chunk))
    return "http://127.0.0.1:%d/proxy?" % p + "&".join(parts)


x14_GO_BASE = "http://127.0.0.1:5266"


x14_GO_STATE = {"alive": None, "ts": 0.0}   # ping 结果缓存，避免每次播放都探测


def x14_go_alive(url=None, headers=None):
    """探测 GO 多线程代理(127.0.0.1:5266)是否【真的能代理网盘视频】。
    [普通壳兼容] 不能只靠 ping：部分非 OK 壳子也占用 5266 且能回 'ok'，
    但没有 OK 的 CWP jar 网盘适配，实际代理不了网盘直链 → 播不了。
    因此 ping 通过后，再用真实直链经 GO 拉 K1KB 验证；拉不到即判离线，
    由 build_mt_url 改走 App 内置代理(跨壳通用)。带 TTL 缓存避免逐集探测拖慢详情。"""
    now = time.time()
    ttl = 60 if x14_GO_STATE["alive"] else 10
    if x14_GO_STATE["alive"] is not None and now - x14_GO_STATE["ts"] < ttl:
        return x14_GO_STATE["alive"]
    alive = False
    try:
        r = x14_http_stream(x14_GO_BASE + "/api/ping", max_bytes=64, timeout=1)
        body = (r.content or b"").decode("utf-8", "ignore").strip()
        alive = (r.code == 200 and "ok" in body.lower())
    except Exception:
        alive = False
    # 功能性验证：ping 通过不代表能代理网盘，用真实直链经 GO 拉一小段确认。
    # 只有 OK 影视的 CWP jar 才能正确处理；普通壳即便 ping 误判也会在此被判离线。
    if alive and url:
        try:
            hh = dict(headers or {})
            parts = ["url=" + urllib.parse.quote(url, safe=""), "thread=1"]
            if hh:
                parts.append("header=" + urllib.parse.quote(x14_jdumps(hh), safe=""))
            rr = x14_http_stream(x14_GO_BASE + "?" + "&".join(parts),
                             headers=dict(hh, Range="bytes=0-1023"),
                             max_bytes=1024, timeout=3)
            if not (rr.code in (200, 206) and len(rr.content or b"") > 0):
                alive = False
        except Exception:
            alive = False
    x14_GO_STATE["alive"] = alive
    x14_GO_STATE["ts"] = now
    x14_log("GO多线程探测:", "在线" if alive else "离线(改走App内置代理/自起HTTP)")
    return alive


x14_7Z_MAGIC = b"7z\xbc\xaf\x27\x1c"


x14_Z7_CACHE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".z7cache") if "__file__" in globals() else "/tmp/.z7cache"


x14_Z7_MAX_CACHE = 6          # 最多保留几个解压缓存文件（超出删最旧）


x14_Z7_CHUNK = 1 << 20        # 每次下载 1MB 压缩数据


x14_Z7_TIMEOUT = 30


def x14_z7_parse_header(sig, nh):
    """严格解析 7z header，返回 (packsize, dict_size, unpack_size)；失败 None。
    按 K7z 格式顺序解析 MainStreamsInfo -> Folder/Coder -> CodersUnpackSize，
    不用宽松字节扫描（会把文件名/size 里的字节误当成 coder 参数）。"""
    import struct as _st
    try:
        if len(sig) < 32 or sig[:6] != x14_7Z_MAGIC:
            return None
        packsize = _st.unpack("<Q", sig[12:20])[0]
        if not nh or nh[0] != 0x01:      # kHeader
            return None
        class _R(object):
            def __init__(self, b): self.b = b; self.p = 0
            def byte(self):
                x = self.b[self.p]; self.p += 1; return x
            def u64(self):
                first = self.byte(); mask = 0x80; val = 0
                for k in range(8):
                    if not (first & mask):
                        return val | ((first & (mask - 1)) << (8 * k))
                    val |= self.byte() << (8 * k); mask >>= 1
                return val
        r = _R(nh)
        r.byte()                          # 0x01 kHeader
        dict_size = 0; unpack_size = 0
        def streams_info(r):
            nonlocal dict_size, unpack_size
            while True:
                sid = r.byte()
                if sid == 0x00:           # kEnd
                    return
                if sid == 0x02:           # ArchiveProperties
                    while True:
                        pid = r.byte()
                        if pid == 0x00: break
                        sz = r.u64(); r.p += sz
                    continue
                if sid == 0x03:           # AdditionalStreamsInfo
                    continue
                if sid == 0x06:           # PackInfo
                    r.u64(); n = r.u64()
                    while True:
                        t = r.byte()
                        if t == 0x00: break
                        if t == 0x09:
                            for _ in range(n): r.u64()
                        elif t == 0x0A:
                            al = r.byte(); cnt = n - (0 if al else 1)
                            for _ in range(cnt): r.u64()
                    continue
                if sid == 0x07:           # UnpackInfo
                    r.byte()              # 0x0B kFolder
                    nf = r.u64(); r.byte()  # external
                    coders = []
                    for _ in range(nf):
                        nc = r.u64()
                        for _ in range(nc):
                            main = r.byte(); ids = main & 0x0F
                            method = nh[r.p:r.p + ids]; r.p += ids
                            props = None
                            if main & 0x20:
                                ps = r.u64(); props = nh[r.p:r.p + ps]; r.p += ps
                            nin = nout = 1
                            if main & 0x10:
                                nin = r.u64(); nout = r.u64()
                            coders.append((method, props, nin, nout))
                    for method, props, nin, nout in coders:
                        if method == b"\x21" and props:
                            pv = props[0]
                            if pv <= 40:
                                dict_size = (2 | (pv & 1)) << (pv // 2 + 11)
                    total_out = sum(c[3] for c in coders)
                    bind = total_out - 1
                    r.p += 8 * bind
                    total_in = sum(c[2] for c in coders)
                    npack = total_in - bind
                    if npack > 1: r.p += 8 * npack
                    continue
                if sid == 0x0C:           # CodersUnpackSize
                    for _ in range(1):    # 单流（视频）
                        v = r.u64()
                        if 0 < v < (1 << 42): unpack_size = v
                    continue
                if sid == 0x0A:           # CRC
                    al = r.byte(); cnt = r.u64() if al else 1
                    r.p += 4 * cnt
                    continue
                if sid == 0x11:           # FilesInfo
                    return
        # 顶层：读掉 0x01 后先进 ArchiveProperties/StreamsInfo 循环
        while r.p < len(nh):
            sid = r.byte()
            if sid == 0x00: break
            if sid == 0x02:
                while True:
                    pid = r.byte()
                    if pid == 0x00: break
                    sz = r.u64(); r.p += sz
                continue
            if sid == 0x04:
                streams_info(r)
                continue
            if sid == 0x11:
                break
            break
        if not dict_size or not unpack_size:
            return None
        return packsize, dict_size, unpack_size
    except Exception:
        return None


x14_RAR5_MAGIC = b"Rar!\x1a\x07\x01\x00"


x14_RAR5_SENTINEL = "rar5://blocked"   # build_mt_url 命中 RAR5 时返回的哨兵地址


x14_RAR5_TIP = "此集是 RAR5 防和谐压缩包（伪装成 .7z），当前播放环境无法解压，已屏蔽。请换其他线路或跳过此集。"


x14_HEAD_CACHE = {}   # url -> (ts, head64)：直链头终身不变，缓存供 RAR5/7z 共用


def x14_read_head(url, headers=None, timeout=8):
    """读直链前 64 字节并缓存。probe_rar5 与 _z7_probe 共用这一次请求。"""
    now = time.time()
    hit = x14_HEAD_CACHE.get(url)
    if hit and now - hit[0] < 3600:
        return hit[1]
    try:
        h = dict(headers or {})
        h["Range"] = "bytes=0-63"
        r = x14_http_stream(url, headers=h, max_bytes=64, timeout=timeout)
        head = (r.content or b"")[:64]
    except Exception:
        head = b""
    if head:
        x14_HEAD_CACHE[url] = (now, head)
    return head


def x14_probe_rar5(url, headers=None, timeout=10):
    """读直链头 8 字节判断是否 RAR5；非 RAR5 / 出错返回 False。（复用共享头缓存）"""
    try:
        return x14_read_head(url, headers, timeout)[:8] == x14_RAR5_MAGIC
    except Exception:
        return False


def x14_z7_probe(url, headers=None, timeout=12):
    """轻量探测：读 7z 头拿解压参数。非 7z 返回 None。（复用共享头缓存）"""
    try:
        sig = x14_read_head(url, headers, timeout)
        if len(sig) < 32 or sig[:6] != x14_7Z_MAGIC:
            return None
        import struct as _st
        packsize = _st.unpack("<Q", sig[12:20])[0]
        nhsize = _st.unpack("<Q", sig[20:28])[0]
        nhpos = 32 + packsize
        h2 = dict(headers or {})
        h2["Range"] = "bytes=%d-%d" % (nhpos, min(nhpos + max(nhsize, 64) - 1, nhpos + 8191))
        r2 = x14_http_stream(url, headers=h2, max_bytes=8192, timeout=timeout)
        nh = r2.content or b""
        return x14_z7_parse_header(sig, nh[:max(nhsize, 64)])
    except Exception:
        return None


def x14_build_mt_url(url, headers=None, thread=None, chunk=None, refresh=None):
    """把真实直链包装成多线程代理地址。
    优先用 jar 的 GO 多线程代理(不断流)，在线则拼 GO URL(对齐 C0130l/Pan.processPan)；
    GO 不在线时走 Python 本地多线程代理（LocalStreamProxy），返回 http://127.0.0.1 代理地址；注册失败才回退裸直链。"""
    # [RAR5屏蔽] 命中 RAR5 直接返回哨兵，交由 play() 转成明确提示
    try:
        if x14_probe_rar5(url, headers):
            return x14_RAR5_SENTINEL
    except Exception:
        pass
    thread = int(thread or x14_MT["thread"])
    chunk = int(chunk or x14_MT["chunk"])
    h = dict(headers or {})
    # [7z防和谐] 先探测直链是否为 LZMA2 压缩包（仅读头，代价极小）；
    # 是则走本地流式解压代理，播放器拿到的是真正的 MKV 视频字节。
    try:
        _z7 = x14_z7_probe(url, headers)
        if _z7:
            _zp = x14_LocalStreamProxy.instance()
            _zsid = _zp.register_z7(url, headers, _z7, refresh=refresh)
            if _zsid:
                return _zp.base_url() + "/z/" + _zsid
    except Exception as _ze:
        x14_log("7z探测失败，按普通流处理", str(_ze)[:80])
    # [普通壳兼容] proxy_mode=app 强制跳过 GO 5266；auto 走功能性验证
    if x14_APP_PROXY["mode"] != "app" and x14_go_alive(url, h):
        parts = ["url=" + urllib.parse.quote(url, safe=""), "thread=%d" % thread]
        _is_baidu = ("baidupcs.com" in url) or ("baidu.com" in url)
        if _is_baidu:
            # 百度链路维持原样（用户实测正常）：key=quark&type=quark + header
            parts += ["chunk=%d" % chunk, "key=quark", "type=quark"]
            if h:
                parts.append("header=" + urllib.parse.quote(x14_jdumps(h), safe=""))
        else:
            # [换血-龙龙网盘夸克GO] 内置 GO(fishgo) 靠 header JSON 传 Cookie/UA 给分片鉴权；
            # 统一 url+thread+chunk+header，绝不加 key=quark&type=quark（fishgo 不认，会加载失败）。
            # file/download 登录态直链靠这里的 header 鉴权，否则 403 转圈。
            parts.append("chunk=%d" % chunk)
            if h:
                parts.append("header=" + urllib.parse.quote(x14_jdumps(h), safe=""))
        return x14_GO_BASE + "?" + "&".join(parts)
    # [普通壳兼容] GO 离线后统一优先走插件自起 HTTP(/s/) —— 实测普通壳(臻品/Fongmi)
    # 能访问插件自起端口，且 /s/ 不依赖 App 的 Java 流透传补丁，稳定可播。
    # App 内置代理(/proxy)在部分壳子因缺该补丁返回 500，故降为最后兜底：
    #   proxy_mode=app → 强制 App 代理优先；local → 只用自起 HTTP；auto(默认) → 自起 HTTP 优先。
    def _try_local():
        try:
            _p = x14_LocalStreamProxy.instance()
            _s = _p.register(url, h, refresh=refresh, threads=thread)
            if _s:
                return _p.base_url() + "/s/" + _s
        except Exception as _e:
            x14_log("自起HTTP注册失败", str(_e)[:120])
        return ""

    def _try_app():
        if x14_APP_PROXY["mode"] == "local":
            return ""
        try:
            return x14_app_proxy_url(url, h, thread, chunk)
        except Exception as _e:
            x14_log("App代理构造失败", str(_e)[:80])
        return ""

    # app 模式：App 代理优先；否则（auto/local）自起 HTTP 优先
    if x14_APP_PROXY["mode"] == "app":
        _u = _try_app() or _try_local()
    else:
        _u = _try_local() or _try_app()
    if _u:
        return _u
    return url


x14_LSP_BLOCK = 65536            # 分块大小 64KB（每块一个 Range 请求）


x14_LSP_SEEK_HEAD = 196608       # 首屏单连接预拉 192KB，快起播


x14_LSP_BURST_MIN = 4            # 自适应并发下限


x14_LSP_BURST_MAX = 28           # 自适应并发上限


x14_LSP_ADAPT_WINDOW = 24        # 自适应统计滑动窗口（块数）


x14_LSP_HEDGE_AFTER = 1.2        # 慢块超过 1.2 秒未回即 hedge 重拉


x14_LSP_MAX_RESCUE = 4           # 单次拉流最多 hedge/救援次数


x14_LSP_CACHE_MAX_MB = 64        # 块缓存上限 64MB（LRU 淘汰）


x14_LSP_CACHE_MAX_BLOCKS = 4096  # 块缓存块数上限


x14_LSP_CACHE_TTL = 600          # 缓存块有效期（秒）


x14_LSP_MAX_ITEMS = 96           # 注册项上限（超了清最早一半）


x14_LSP_REFRESH_COOLDOWN = 15    # 直链刷新冷却（秒）


x14_LSP_FETCH_RETRY = 3          # 单块拉取重试次数


x14_LSP_SNIFF_BYTES = 512        # 嗅探字节数


x14_LSP_HEAD_BYTES = 131072      # 封装头解析读取字节数


x14_LSP_PROBE_BYTES = 256        # /probe 探测字节数


def x14_unquote_proxy_value(s):
    """代理参数解码：只在 scheme 仍被编码时解一次，避免破坏 OSS 签名里的 %2F/%3D。

    OSS 签名直链的 Signature 参数含 %K2F / %K3D 这类必须保留的百分号编码。
    HTTP 框架解析 query 时已 unquote 过一次，若这里再解一次会把 %K2F 变成 /、
    %K3D 变成 =，OSS 校验签名失败返回 403 XML，播放器读到 XML 头即报
    Container Unsupported。scheme 已是明文 http(s):// 说明框架解过，绝不再解。
    """
    if not s or "%" not in s:
        return s
    low = s.lower()
    if low.startswith("http://") or low.startswith("https://"):
        return s
    if low.startswith("http%3a") or low.startswith("https%3a"):
        try:
            return urllib.parse.unquote(s)
        except Exception:
            return s
    return s


def x14_mt_proxy_handle(params):
    """本地代理统一入口，返回 [status, content_type, bytes, resp_headers, 0]。"""
    if params is None:
        params = {}
    if isinstance(params, str):
        s = params
        st = s.strip()
        if st.startswith("{") and st.endswith("}"):
            parsed = x14_jloads(st, None)
            if isinstance(parsed, dict):
                params = parsed
                s = None
            else:
                s = None
        # 非 JSON 字符串：s 保持原样，继续按 query 解析
        if s is not None:
            if "?" in s:
                s = s.split("?", 1)[1]
            qp = {}
            for kv in s.split("&"):
                if "=" in kv:
                    k, v = kv.split("=", 1)
                    try:
                        qp[urllib.parse.unquote(k)] = urllib.parse.unquote(v)
                    except Exception:
                        qp[k] = v
            params = qp
    if not isinstance(params, dict):
        return [400, "text/plain", b"bad params", {}, 0]
    url = params.get("url") or ""
    # 关键修复(45GB Container Unsupported)：build_mt_url 用 quote 编码 url，
    # OSS 签名含 %2F/%3D。框架解析 query 已 unquote 一次，若这里再无条件解一次，
    # 签名被破坏→OSS 返回 403 XML→播放器读到 XML 头报 Container Unsupported。
    # _unquote_proxy_value 只在 scheme 仍被编码时才解一次，避免双重解码。
    url = x14_unquote_proxy_value(url)
    if not url:
        return [400, "text/plain", b"missing url", {}, 0]
    def _parse_header(hv):
        """幂等解析 header：先当 JSON 原文解，失败才 unquote 一次，避免双重解码。"""
        if isinstance(hv, dict):
            return hv
        if isinstance(hv, str):
            d = x14_jloads(hv, None)
            if isinstance(d, dict):
                return d
            if "%" in hv:
                try:
                    d = x14_jloads(urllib.parse.unquote(hv), None)
                    if isinstance(d, dict):
                        return d
                except Exception:
                    pass
        return {}

    hdr = _parse_header(params.get("header") or params.get("headers") or {})
    rng = (params.get("Range") or params.get("range") or params.get("RANGE") or "")
    if not rng:
        # 关键修复(45GB 起播)：OK影视内核可能把播放器的 Range 头合并进 header（单数，
        # 与 build_mt_url 输出一致）或 headers（复数），两处都要找。只查 headers 会漏掉
        # Range → req_range 恒为空 → 每次都限块返回开头几 MB → 播放器当成整个 45GB
        # 文件 → 时长00:00、0KB/s 转圈。
        for _hk in ("header", "headers"):
            hh = _parse_header(params.get(_hk))
            rng = (hh.get("Range") or hh.get("range") or hh.get("RANGE") or "")
            if rng:
                break
    try:
        thread = int(params.get("thread") or x14_MT["thread"])
        chunk = int(params.get("chunk") or x14_MT["chunk"])
    except Exception:
        thread, chunk = x14_MT["thread"], x14_MT["chunk"]
    try:
        # 默认流式（对齐 jar）：返回 java.io.InputStream，框架补丁透传 → 边下边播。
        # 无需任何配置开关；拿不到 Java 流（非 Chaquopy/出错）自动降级整块返回。
        # 先用轻量探测拿 total（命中缓存几乎零成本）
        total = 0
        hit = x14_PROBE_CACHE.get(url)
        now = time.time()
        if hit and now - hit[0] < x14_PROBE_TTL:
            total = hit[1]
        if total <= 0:
            try:
                pr = x14_http_stream(url, headers=dict(hdr, Range="bytes=0-0"),
                                 max_bytes=1, timeout=x14_MT["timeout"])
                m = re.search(r"/\s*(\d+)", (pr.headers or {}).get("content-range") or "")
                if pr.code == 206 and m:
                    total = int(m.group(1))
                else:
                    cl = (pr.headers or {}).get("content-length") or ""
                    if cl.isdigit():
                        total = int(cl)
                if total > 0:
                    x14_PROBE_CACHE[url] = (now, total, True, "video/x-matroska")
            except Exception:
                pass
        if total > 0:
            jstream = x14_java_piped_stream(
                url, hdr, rng or None, total, thread, chunk, x14_MT["timeout"])
            if jstream is not None:
                # 流式不限块：Content-Range 声明播放器请求的真实完整范围，
                # 管道会一路供到 end（或播放器主动断开），不因限块中途关闭。
                st, en = x14_parse_range(rng or None, total)
                # 对齐 jar(C0216f.e)：带 Range → 206；不带 Range → 200(内部按 0- 推到末尾)。
                # Content-Range 必须与管道实际供数终点 en 严格一致，不能擅自声明到文件末尾：
                # 否则声明长度 > 实际字节数 → 内核读不到宣称的数据 → 判定流损坏 → 从头重载。
                status = 206 if rng else 200
                sh = {"Accept-Ranges": "bytes",
                      "Content-Type": "application/octet-stream",
                      "Cache-Control": "no-store"}
                if rng:
                    sh["Content-Range"] = "bytes %d-%d/%d" % (st, en, total)
                x14_log("stream mode: java InputStream piped (status=%d, %d-%d/%d)" %
                    (status, st, en, total))
                return [status, "application/octet-stream", jstream, sh, 0]
        status, ctype, body, rheaders = x14_mt_fetch(
            url, hdr, thread=thread, chunk=chunk, req_range=rng or None)
        if not isinstance(body, bytes):
            body = str(body).encode("utf-8", "ignore")
        return [status, ctype, body, rheaders, 0]
    except Exception as e:
        x14_log("mt_proxy fail, 降级直出", str(e)[:160])
        # 多线程失败时 302 回退原始直链：能播（单线程）总比一直转圈强。
        # 去掉播放器可能带上的 Range，让播放器从头按自己的方式请求。
        try:
            loc = re.sub(r"^(bytes=)?[\d]*-[\d]*$", "", (rng or "")).strip()
            return [302, "", b"", {"Location": url}, 0]
        except Exception:
            return [502, "text/plain", ("proxy error: %s" % e).encode("utf-8"), {}, 0]


x14_QUARK_HOST = "https://pan.quark.cn/"


x14_QUARK_UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
            "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")


x14_UA_DL = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
         "(KHTML, like Gecko) quark-cloud-drive/2.5.20 Chrome/100.0.4896.160 "
         "Electron/18.3.5.4-b478491100 Safari/537.36 Channel/pckk_other_ch")


x14_CACHE_FOLDER = "ftv-cache"


x14_QK_KEEP_CK = {"__puus", "_UP_A4A_11_", "__uid", "__kp", "__pus", "tfstk"}


x14_QK_RICH_PREVIEW = "https://drive.quark.cn/1/clouddrive/share/sharepage/rich_text/preview"


x14_QK_GUEST_UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
               "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")


def x14_iter_video_urls(obj):
    """递归产出 video/preview data 中的 http(s) 直链（供免登录回退通道用）。"""
    if isinstance(obj, str):
        if obj.startswith("http"):
            yield obj
    elif isinstance(obj, dict):
        for v in obj.values():
            yield from x14_iter_video_urls(v)
    elif isinstance(obj, (list, tuple)):
        for v in obj:
            yield from x14_iter_video_urls(v)


def x14_qk_prune_cookie(s):
    if not s:
        return ""
    out = {}
    for item in s.split(";"):
        item = item.strip()
        if not item or "=" not in item:
            continue
        k, v = item.split("=", 1)
        k, v = k.strip(), v.strip()
        if k.lower() in ("path", "domain", "expires", "max-age", "samesite", "secure", "httponly"):
            continue
        if k in x14_QK_KEEP_CK or v:
            out[k] = v
    return "; ".join("%s=%s" % (k, v) for k, v in out.items())


def x14_qk_parse_share(url):
    if not url:
        return ("", "")
    m = re.search(r"/s/([^/?#]+)", url)
    sid = m.group(1) if m else ""
    pwd = ""
    m2 = re.search(r"[?&]pwd=([a-zA-Z0-9]{4,6})(?=[&#]|\s|$)", url)
    if m2:
        pwd = m2.group(1)
    return (sid, pwd)


x14_Q = None


def x14_quark_get(cookie=None):
    global x14_Q
    if x14_Q is None:
        x14_Q = x14_Quark(cookie or "")
    elif cookie:
        x14_Q.set_cookie(cookie)
    return x14_Q


def x14_quark_detail_from_links(links, custom=None, resolution_list=None):
    q = x14_quark_get()
    if isinstance(links, str):
        links = [links]
    play_from, play_url = [], []
    vod_name, content = "", ""
    _blocked_folders = []  # __RAR5_FOLDER_BLOCK__   # [逐集屏蔽] 记录剔除的 RAR5 集
    for i, link in enumerate(links):
        try:
            movie, videos = q.scan_share(link)
        except Exception as e:
            x14_log("夸克链接失败", link[:60], e)
            continue
        if not videos:
            continue
        # [逐集屏蔽] 只剔除 RAR5 防和谐压缩包（伪装成 .7z），其余正常集全部保留。
        # format_type 由夸克 API 直接给出，零额外请求、不拖慢详情。
        # 在去重前剔除，让同一集的真7z/V2版本自动补位（如 273 集）。
        _rar_cnt = 0
        try:
            _kept = []
            for _v in videos:
                if "rar" in str(_v.get("ftype") or "").lower():
                    _rar_cnt += 1
                else:
                    _kept.append(_v)
            if _rar_cnt:
                videos = _kept
                _blocked_folders.append("%s(%d集)" % ((movie or "夸克视频")[:30], _rar_cnt))
                x14_log(x14_TAG, "逐集屏蔽RAR", (movie or "夸克视频")[:40], _rar_cnt)
        except Exception:
            pass
        if not vod_name:
            vod_name = movie or "夸克视频"
        content += link + "\n"
        vids = x14_dedup_videos(x14_sort_video_list(videos))
        resolutions = resolution_list or (list(x14_Quark.RES_NAME.keys()) if q.ENABLE_ALL_RESOLUTIONS else ["4k"])
        urls = []
        for v in vids:
            obj = {"pan": "quark", "fid": v["fid"], "share_fid_token": v["share_fid_token"],
                   "pdir_fid": v["pdir_fid"], "shareId": v["shareId"], "stoken": v["stoken"],
                   "mode": "无限"}
            # 移植 jar：iso 文件用 video/x-iso 的 format 告诉播放器这是光盘镜像
            if v.get("is_iso"):
                obj["iso"] = 1
            urls.append("%s$%s" % (x14_fmt_video_name(v["file_name"], v["size"]), x14_jdumps(obj)))
        if urls:
            prefix = ("夸克#%d" % (i + 1)) if len(links) > 1 else "夸克"
            # 对齐龙龙：有 Cookie（登录态）显示"原画"，无 Cookie（游客直链）显示"无限"
            suffix = "原画" if q.get_cookie() else "无限"
            play_from.append("%s-%s" % (prefix, suffix))
            play_url.append("#".join(urls))
    if not play_from:
        if _blocked_folders:
            raise RuntimeError("夸克：这些文件夹全是 RAR 防和谐压缩包、无可播版本：%s。请换其他线路。"
                               % ("、".join(_blocked_folders)[:120]))
        raise RuntimeError("夸克：没有解析出可播放的视频（链接失效 / 需要提取码）")
    if _blocked_folders:
        content += "\n[已跳过 RAR5 防和谐集，其余集正常可播] " + "、".join(_blocked_folders)[:120]
    return {"vod_name": vod_name or "夸克视频",
            "vod_play_from": "$$$".join(play_from),
            "vod_play_url": "$$$".join(play_url),
            "vod_content": content}


x14_UC_API = "https://pc-api.uc.cn/1/clouddrive/"


x14_UC_PR = "pr=UCBrowser&fr=pc&sys=darwin&ve=1.8.6"


x14_UC_UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
         "uc-cloud-drive/2.5.20 Chrome/100.0.4896.160 Electron/18.3.5.4-b478491100 "
         "Safari/537.36 Channel/pckk_other_ch")


x14_UC_UA_PLAY = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
              "uc-cloud-drive/1.8.5 Chrome/100.0.4896.160 Electron/18.3.5.16-b62cf9c50d "
              "Safari/537.36 Channel/ucpan_other_ch")


x14_UC_SAVE_DIR_NAME = "ok影视"


x14_UC_KEEP = ("__puus", "_UP_A4A_11_", "__uid", "__kp", "__pus", "tfstk")


def x14_uc_prune_cookie(s):
    if not s:
        return ""
    out = {}
    for item in s.split(";"):
        item = item.strip()
        if not item or "=" not in item:
            continue
        k, v = item.split("=", 1)
        k, v = k.strip(), v.strip()
        if k.lower() in ("path", "domain", "expires", "max-age", "samesite", "secure", "httponly"):
            continue
        if k in x14_UC_KEEP or v:
            out[k] = v
    return "; ".join("%s=%s" % (k, v) for k, v in out.items())


def x14_uc_parse_share(url):
    if not isinstance(url, str):
        return ("", "")
    m = re.search(r"drive\.uc\.cn/s/([^\\|#/?\s]+)", url)
    sid = m.group(1) if m else ""
    pwd = ""
    m2 = re.search(r"(?:pwd|passcode|提取码|密码)[=:\s]+([a-zA-Z0-9]+)", url)
    if m2:
        pwd = m2.group(1)
    return (sid, pwd)


x14_U = None


def x14_uc_get(cookie=None):
    global x14_U
    if x14_U is None:
        x14_U = x14_UC(cookie or "")
    elif cookie:
        x14_U.set_cookie(cookie)
    return x14_U


def x14_uc_detail_from_links(links):
    u = x14_uc_get()
    if isinstance(links, str):
        links = [links]
    play_from, play_url = [], []
    name, content = "", ""
    has_ck = bool(u.get_cookie())
    for i, link in enumerate(links):
        try:
            title, videos = u.scan_share(link)
        except Exception as e:
            x14_log("UC 链接失败", link[:60], e)
            continue
        if not videos:
            continue
        if not name:
            name = title or "UC网盘视频"
        content += link + "\n"
        vids = x14_dedup_videos(x14_sort_video_list(videos))
        urls = []
        for v in vids:
            obj = {"pan": "uc", "fid": v["fid"], "shareId": v["shareId"], "stoken": v["stoken"],
                   "share_fid_token": v["share_fid_token"]}
            urls.append("%s$%s" % (x14_fmt_video_name(v["file_name"], v["size"]), x14_jdumps(obj)))
        prefix = "UC#%d" % (i + 1) if len(links) > 1 else "UC"
        play_from.append("%s-无限" % prefix)
        play_url.append("#".join(urls))
    if not play_from:
        raise RuntimeError("UC：没解析出可播放的视频")
    return {"vod_name": name or "UC网盘视频",
            "vod_play_from": "$$$".join(play_from),
            "vod_play_url": "$$$".join(play_url),
            "vod_content": content}


x14_UA_BD = ("netdisk;13.37.3;24031PN0DC;android-android;12;JSbridge4.4.0;"
         "jointBridge;1.1.0;")


x14_BD_CHANNEL = "android_12_24031PN0DC_bd-netdisk_1026962m"


x14_SALT_A = "ebrcUYiuxaZv2XGu7KIYKxUrqfnOfpDF"


x14_SALT_B = "73CED981D0F186D12BC18CAE1684FFD5|VSRCQTF6W"


x14_SALT_C = "73CED981D0F186D12BC18CAE1684FFD5|VSRCQTF6W13.37.3ae5821440fab5e1a61a025f014bd8972"


def x14_sha1(s):
    return hashlib.sha1((s or "").encode("utf-8")).hexdigest()


def x14_userid(cookie):
    m = re.search(r"BDUSS=([^;]+)", cookie or "")
    return m.group(1) if m else ""


def x14_bd_parse_share(url):
    """解析 pan.baidu.com/s/1XXX?pwd=xxxx，返回 (surl, pwd)。surl 去掉前导 1。"""
    if not isinstance(url, str):
        return None
    m = re.search(r"/s/1([^?&#/\s]+)", url)
    if not m:
        m = re.search(r"share/init\?surl=1([^&\s]+)", url)
    if not m:
        return None
    surl = urllib.parse.unquote(m.group(1))
    pwd = ""
    m2 = re.search(r"[?&]pwd=([^&#\s]+)", url)
    if m2:
        pwd = urllib.parse.unquote(m2.group(1))
    return (surl, pwd)


x14_B = None


def x14_baidu_get(cookie=None):
    global x14_B
    if x14_B is None:
        x14_B = x14_Baidu(cookie or "")
    elif cookie:
        x14_B.set_cookie(cookie)
    return x14_B


def x14_baidu_detail_from_links(links):
    b = x14_baidu_get()
    if isinstance(links, str):
        links = [links]
    play_from, play_url = [], []
    name, content = "", ""
    for i, link in enumerate(links):
        try:
            title, videos = b.scan_share(link)
        except Exception as e:
            x14_log("百度链接失败", link[:60], e)
            continue
        if not videos:
            continue
        if not name:
            name = title or "百度网盘视频"
        content += link + "\n"
        vids = x14_dedup_videos(x14_sort_video_list(videos))
        urls = []
        for v in vids:
            obj = {"pan": "baidu", "fid": v["fid"], "shareId": v["shareId"],
                   "uk": v["uk"], "sekey": v["sekey"]}
            urls.append("%s$%s" % (x14_fmt_video_name(v["file_name"], v["size"]), x14_jdumps(obj)))
        if urls:
            play_from.append("%s-无限" % ("百度#%d" % (i + 1) if len(links) > 1 else "百度"))
            play_url.append("#".join(urls))
    if not play_from:
        raise RuntimeError("百度：没解析出可播放的视频")
    return {"vod_name": name or "百度网盘视频",
            "vod_play_from": "$$$".join(play_from),
            "vod_play_url": "$$$".join(play_url),
            "vod_content": content}


x14_SCAN_CACHE = {}


x14_SCAN_TTL = 10 * 60


def x14_scan_cached(key, fn):
    now = time.time()
    hit = x14_SCAN_CACHE.get(key)
    if hit and now - hit[0] < x14_SCAN_TTL:
        return hit[1]
    val = fn()
    x14_SCAN_CACHE[key] = (now, val)
    if len(x14_SCAN_CACHE) > 300:
        for k in [k for k, v in x14_SCAN_CACHE.items() if now - v[0] >= x14_SCAN_TTL]:
            x14_SCAN_CACHE.pop(k, None)
    return val


x14_XL_CLIENT_ID = "Xp6vsxz_7IYVw2BB"


x14_XL_VERSION = "8.31.0.9726"


x14_XL_PACKAGE = "com.xunlei.downloadprovider"


x14_XL_UA = ("ANDROID-com.xunlei.downloadprovider/25.0.6.30 netWorkType/5G appid/40 "
          "deviceName/Xiaomi_M2004j7ac deviceModel/M2004J7AC OSVersion/12 protocolVersion/301 "
          "platformVersion/10 sdkVersion/513006 Oauth2Client/0.9 "
          "(Linux 4_14_186-g844fd19c60e0) (JAVA 0)")


x14_XL_SALTS = [
    "9uJNVj/wLmdwKrJaVj/omlQ",
    "Oz64Lp0GigmChHMf/6TNfxx7O9PyopcczMsnf",
    "Eb+L7Ce+Ej48u",
    "jKY0",
    "ASr0zCl6v8W4aidjPK5KHd1Lq3t+vBFf41dqv5+fnOd",
    "wQlozdg6r1qxh0eRmt3QgNXOvSZO6q/GXK",
    "gmirk+ciAvIgA/cxUUCema47jr/YToixTT+Q6O",
    "5IiCoM9B1/788ntB",
    "P07JH0h6qoM6TSUAK2aL9T5s2QBVeY9JWvalf",
    "+oK0AN",
]


def x14_xl_extract_share(s):
    """从分享文本/链接里抠出 share_id 和 pass_code。
    支持 pan.xunlei.com/s/<id>?pwd=xxxx 与 jar 的 shareId+pass_code 形式。"""
    s = (s or "").strip()
    m = re.search(r"/s/([A-Za-z0-9_-]+)", s)
    sid = m.group(1) if m else ""
    pwd = ""
    mp = re.search(r"[?&](?:pwd|passcode|pass_code|pwd_id)=([A-Za-z0-9]+)", s, re.I)
    if mp:
        pwd = mp.group(1)
    if not sid:
        # 纯 ID / ID+提取码 形式: "VPxxx 1234" 或 "VPxxx+1234"
        m2 = re.match(r"^\s*([A-Za-z0-9]{8,})\s*[\s+]\s*([A-Za-z0-9]{4})\s*$", s)
        if m2:
            sid, pwd = m2.group(1), m2.group(2)
        elif re.match(r"^[A-Za-z0-9]{8,}\s*$", s):
            sid = s.strip()
    return sid, pwd


def x14_apk_proxy_base():
    """APK 内置 jar 的本地代理地址（do=pan 接口），默认 127.0.0.1:9978。"""
    return "http://127.0.0.1:9978/proxy"


x14_XL = None


def x14_xunlei_get(config=None):
    global x14_XL
    if x14_XL is None:
        x14_XL = x14_Thunder(config)
    elif config:
        x14_XL._load_config(config)
    return x14_XL


def x14_xunlei_detail_from_links(links):
    x = x14_xunlei_get()
    if isinstance(links, str):
        links = [links]
    play_from, play_url = [], []
    name, content = "", ""
    for i, link in enumerate(links):
        try:
            title, videos = x14_scan_cached("x|" + link, lambda: x.scan_share(link))
        except Exception as e:
            x14_log("迅雷链接失败", str(link)[:60], str(e)[:120])
            continue
        if not videos:
            continue
        if not name:
            name = title or "迅雷云盘视频"
        content += str(link) + "\n"
        vids = x14_dedup_videos(videos)
        urls = []
        for v in vids:
            obj = {"pan": "xunlei", "file_id": v["file_id"],
                   "share_id": v["share_id"], "pass_code": v.get("pass_code") or "",
                   "vod_name": v["file_name"]}
            urls.append("%s$%s" % (x14_fmt_video_name(v["file_name"], v.get("size")), x14_jdumps(obj)))
        if urls:
            play_from.append("%s-无限" % ("迅雷#%d" % (i + 1) if len(links) > 1 else "迅雷"))
            play_url.append("#".join(urls))
    if not play_from:
        raise RuntimeError("迅雷：没解析出可播放的视频")
    return {"vod_name": name or "迅雷云盘视频",
            "vod_play_from": "$$$".join(play_from),
            "vod_play_url": "$$$".join(play_url),
            "vod_content": content}


x14_TAG = "Pomo4K"


x14_POMO_SITE = "https://pomo.mom"


x14_POMO_UA = x14_UA_PC


x14_POMO_CATS = [
    ("0", "最新", ""),
    ("1", "华语热门", "huayurm"),
    ("2", "家庭影院", "jiating"),
    ("3", "动画大电影", "donghuadadiany"),
    ("4", "冷门佳片", "lengmenjiapian"),
    ("5", "TOP250", "paihangbang"),
    ("6", "蓝光原盘", "sort/12"),
    ("7", "剧集", "dianshiju"),
]


x14_CLASSES = [{"type_id": t, "type_name": n} for t, n, _ in x14_POMO_CATS]


x14_CAT_PATH = dict((t, p) for t, n, p in x14_POMO_CATS)


x14_RESULT_CACHE = {}


x14_POMO_FILTERS = [
    {"key": "pan", "name": "线路", "value": [
        {"n": "全部", "v": ""}, {"n": "夸克", "v": "quark"}]},
]


def x14_clean(s):
    s = re.sub(r"<[^>]+>", "", str(s or ""))
    s = (s.replace("&nbsp;", " ").replace("&amp;", "&")
           .replace("&quot;", '"').replace("&#39;", "'"))
    return re.sub(r"\s+", " ", s).strip()


def x14_site():
    return (x14_POMO_SITE or "https://pomo.mom").rstrip("/")


def x14_init(ext=None):
    ext = ext or {}
    try:
        raw = x14_read_site_value(ext.get("pomo_site") or ext.get("site") or
                              ext.get("base") or ext.get("domain") or "")
        raw = str(raw or "").strip().rstrip("/")
        if raw.startswith("http"):
            globals()["x14_POMO_SITE"] = raw
        x14_log(x14_TAG, "站点:", x14_site())

        ck_map = {}
        for _ckp in (os.path.join(x14_BASE_DIR, "网盘ck.json"), "/sdcard/网盘ck.json",
                     "/storage/emulated/0/网盘ck.json"):
            try:
                if os.path.isfile(_ckp):
                    with open(_ckp, encoding="utf-8") as f:
                        d = json.load(f) or {}
                    if isinstance(d, dict):
                        ck_map.update(d)
            except Exception:
                pass
        ck_file = (ext.get("ck_file") or ext.get("ckjson") or ext.get("ck")
                   or ext.get("cookie_file") or "")
        if ck_file:
            txt = x14_read_ext_value(ck_file)
            if txt and txt.lstrip().startswith("{"):
                parsed = x14_jloads(txt, None)
                if isinstance(parsed, dict):
                    ck_map.update(parsed)
        qck = ck_map.get("quarkck") or ck_map.get("quark") or x14_read_ext_value(ext.get("quarkck") or ext.get("quarkcookie"))
        uck = ck_map.get("ucck") or ck_map.get("uc") or x14_read_ext_value(ext.get("ucck") or ext.get("uccookie"))
        bck = ck_map.get("baiduck") or ck_map.get("baidu") or x14_read_ext_value(ext.get("baiduck") or ext.get("baiducookie"))
        xcfg = (ck_map.get("xunleick") or ck_map.get("xunleiconfig") or ck_map.get("xunlei")
                or x14_read_ext_value(ext.get("xunleick") or ext.get("xunleicookie")))
        buid = (ck_map.get("userId") or ck_map.get("userid") or ck_map.get("baidu_userid")
                or x14_read_ext_value(ext.get("userId") or ext.get("baidu_userid") or ""))
        if qck:
            x14_quark_get().set_cookie(qck)
        if uck:
            x14_uc_get().set_cookie(uck)
        if bck:
            x14_baidu_get().set_cookie(bck)
        if xcfg:
            try:
                x14_xunlei_get().set_config(xcfg) if hasattr(x14_xunlei_get(), "set_config") else x14_xunlei_get()._load_config(xcfg)
            except Exception:
                pass
        if buid:
            x14_kv_set("baidu_userid", str(buid).strip())
        x14_log(x14_TAG, "init ok  夸克:%s" % ("已配置" if qck else "游客(免登录可播)"))
    except Exception as e:
        x14_log(x14_TAG, "init fail", e)


def x14_fetch(path, timeout=20):
    """抓取站点 HTML。path 为 '?keyword=xx' 或 '/huayurm/page/2' 等。"""
    if path.startswith("?"):
        url = x14_site() + "/" + path
    elif path.startswith("/"):
        url = x14_site() + path
    else:
        url = x14_site() + "/" + path
    return x14_http(url, headers={"User-Agent": x14_POMO_UA,
                              "Accept": "text/html,application/xhtml+xml,*/*",
                              "Referer": x14_site() + "/"}, timeout=timeout, retry=1)


x14_CARD_A = re.compile(r'<a\s+href="(https?://[^\"]*/(\d+))"[^>]*class="[^"]*block h-full flex flex-col[^"]*"[^>]*>(.*?)</a>', re.S | re.I)


x14_IMG = re.compile(r'<img\s+[^>]*src="([^"]+)"[^>]*>', re.I)


x14_H3 = re.compile(r'<h3[^>]*>(.*?)</h3>', re.S | re.I)


x14_GRAY300 = re.compile(r'<div class="text-\[12px\] text-gray-300[^"]*">(.*?)</div>', re.S)


x14_GRAY400 = re.compile(r'<div class="text-\[12px\] text-gray-400[^"]*">(.*?)</div>', re.S)


x14_IMDB = re.compile(r'IMDB\s*<span class="highlight">([\d.]+)</span>', re.I)


def x14_parse_cards(html):
    out, seen = [], set()
    for m in x14_CARD_A.finditer(html or ""):
        gid = m.group(2)
        body = m.group(3)
        if gid in seen:
            continue
        seen.add(gid)
        name = x14_clean(x14_H3.search(body).group(1)) if x14_H3.search(body) else ""
        orig = x14_clean(x14_GRAY300.search(body).group(1)) if x14_GRAY300.search(body) else ""
        gen = x14_clean(x14_GRAY400.search(body).group(1)) if x14_GRAY400.search(body) else ""
        im = x14_IMDB.search(body)
        score = im.group(1) if im else ""
        imgm = x14_IMG.search(body)
        pic = x14_clean(imgm.group(1)) if imgm else ""
        if pic.startswith("//"):
            pic = "https:" + pic
        if not name:
            name = orig or ("Pomo-" + gid)
        remarks = " / ".join(x for x in (gen, ("IMDB " + score) if score else "") if x)
        out.append({"gid": gid, "name": name, "orig": orig, "genre": gen,
                    "score": score, "pic": pic, "remarks": remarks})
    return out


def x14_page_count(html):
    nums = [int(x) for x in re.findall(r'/page/(\d+)', html or "") if x.isdigit()]
    return max(nums) if nums else 1


def x14_card_vod(c):
    return {
        "vod_id": x14_enc_pomo(c["gid"]),
        "vod_name": c["name"][:80],
        "vod_pic": c["pic"],
        "vod_remarks": c["remarks"],
        "vod_year": "",
    }


def x14_enc_pomo(gid):
    obj = {"p": "pomo", "id": str(gid)}
    s = x14_jdumps(obj)
    try:
        return base64.urlsafe_b64encode(s.encode("utf-8")).decode("ascii").rstrip("=")
    except Exception:
        return str(gid)


def x14_dec_pomo(vid):
    s = str(vid or "")
    try:
        pad = "=" * (-len(s) % 4)
        raw = base64.urlsafe_b64decode((s + pad).encode("ascii")).decode("utf-8")
        obj = x14_jloads(raw, None)
        if isinstance(obj, dict) and obj.get("p") == "pomo":
            return str(obj.get("id") or "")
    except Exception:
        pass
    # 兼容直接传数字 ID / 旧 JSON
    if s.isdigit():
        return s
    obj = x14_jloads(s, None)
    if isinstance(obj, dict):
        return str(obj.get("id") or "")
    return ""


def x14_home(filter=False):
    return x14_jdumps({"class": x14_CLASSES,
                   "filters": dict((c["type_id"], x14_POMO_FILTERS) for c in x14_CLASSES),
                   "list": []})


def x14_homeVod():
    try:
        r = x14_fetch("/", timeout=20)
        cards = x14_parse_cards(r.content)
        return {"list": [x14_card_vod(c) for c in cards[:40]]}
    except Exception as e:
        x14_log(x14_TAG, "homeVod fail", str(e)[:100])
        return {"list": []}


def x14_category(tid="0", pg="1", filter=False, extend=None):
    try:
        tid = str(tid or "0")
        pg = str(pg or "1")
        if tid not in x14_CAT_PATH:
            tid = "0"
        path = x14_CAT_PATH.get(tid, "")
        suffix = ("/" + path) if path else ""
        url_path = (suffix + "/page/" + pg) if (pg and str(pg) != "1") else (suffix or "/")
        r = x14_fetch(url_path, timeout=20)
        cards = x14_parse_cards(r.content)
        pc = x14_page_count(r.content)
        out = [x14_card_vod(c) for c in cards]
        return {"page": int(pg) if pg.isdigit() else 1, "pagecount": pc,
                "limit": len(out), "total": pc * len(out) if out else 0, "list": out}
    except Exception as e:
        x14_log(x14_TAG, "category fail", str(e)[:120])
        return {"page": 1, "pagecount": 1, "limit": 0, "total": 0, "list": []}


def x14_search(wd="", quick=False, pg="1"):
    word = str(wd or "").strip()
    if not word:
        return x14_jdumps({"page": 1, "pagecount": 1, "limit": 0, "total": 0, "list": []})
    if "%" in word:
        try:
            dec = urllib.parse.unquote(word)
            if dec and dec != word:
                word = dec
        except Exception:
            pass
    try:
        q = urllib.parse.quote(word)
        path = "?keyword=" + q
        if pg and str(pg) != "1":
            path += "&page=" + str(pg)
        r = x14_fetch(path, timeout=20)
        cards = x14_parse_cards(r.content)
        pc = x14_page_count(r.content)
        out = [x14_card_vod(c) for c in cards]
        x14_RESULT_CACHE[word] = cards
        return x14_jdumps({"page": int(pg) if str(pg).isdigit() else 1,
                       "pagecount": max(1, pc), "limit": len(out),
                       "total": len(out), "list": out})
    except Exception as e:
        x14_log(x14_TAG, "search fail", str(e)[:120])
        return x14_jdumps({"page": 1, "pagecount": 1, "limit": 0, "total": 0,
                       "list": [], "msg": str(e)[:160]})


x14_TITLE = re.compile(r'<h2 class="x-dbjs-title">(.*?)</h2>', re.S)


x14_POSTER = re.compile(r'<div class="x-dbjs-poster"><img[^>]*src="([^"]+)"', re.S | re.I)


x14_RATING = re.compile(r'rating-badge">(?:IMDB\s*)?([\d.]+)<', re.I)


x14_META_ROW = re.compile(r'<div class="meta-row"><span>(.*?)</span>(.*?)</div>', re.S)


x14_DESC = re.compile(r'电影描述</h3><p>(.*?)</p>', re.S)


x14_QUARK = re.compile(r'pan\.quark\.cn/s/([A-Za-z0-9]+)')


def x14_quark_links(html):
    ids = list(dict.fromkeys(x14_QUARK.findall(html or "")))
    return ["https://pan.quark.cn/s/" + x for x in ids]


def x14_detail(id=None, *a, **kw):
    raw = id
    if raw is None and a:
        raw = a[0]
    if isinstance(raw, (list, tuple)):
        raw = raw[0] if raw else ""
    if isinstance(raw, dict):
        raw = raw.get("vod_id") or raw.get("id") or ""
    gid = x14_dec_pomo(raw if isinstance(raw, str) else str(raw or ""))
    if not gid:
        return x14_jdumps({"list": [{"vod_id": str(raw or ""), "vod_name": "参数错误",
                                 "vod_content": "详情 id 无效，请回上一页重新点一次。"}]})

    try:
        r = x14_fetch("/" + gid, timeout=25)
        html = r.content or ""
    except Exception as e:
        return x14_jdumps({"list": [{"vod_id": gid, "vod_name": "Pomo-" + gid,
                                 "vod_content": "详情抓取失败：%s" % str(e)[:120]}]})

    tm = x14_TITLE.search(html)
    title = x14_clean(tm.group(1)) if tm else ("Pomo-" + gid)
    pm = x14_POSTER.search(html)
    pic = x14_clean(pm.group(1)) if pm else ""
    if pic.startswith("//"):
        pic = "https:" + pic
    rm = x14_RATING.search(html)
    score = rm.group(1) if rm else ""

    meta = {}
    for mm in x14_META_ROW.finditer(html):
        k = x14_clean(mm.group(1)).rstrip("：:")
        v = x14_clean(mm.group(2))
        if k and v:
            meta[k] = v
    dm = x14_DESC.search(html)
    desc = x14_clean(dm.group(1)) if dm else ""

    links = x14_quark_links(html)
    if not links:
        content_bits = []
        if desc:
            content_bits.append(desc)
        if score:
            content_bits.append("IMDB " + score)
        content_bits.append("\n[本站该片仅提供 BT/magnet 下载，没有可直接在线播放的夸克分享，已按设置跳过。]")
        vod = {"vod_id": gid, "vod_name": title, "vod_pic": pic,
               "vod_remarks": ("IMDB " + score) if score else "",
               "vod_content": "\n".join(content_bits)}
        return x14_jdumps({"list": [vod]})

    try:
        qd = x14_quark_detail_from_links(links)
    except Exception as e:
        x14_log(x14_TAG, "quark detail fail", str(e)[:120])
        qd = {}

    def _strip_tag(s):
        return re.sub(r"\[\d{4,8}\]", "", s or "")

    content_bits = []
    if desc:
        content_bits.append(desc)
    if score:
        content_bits.append("IMDB " + score)
    for k in ("别名", "类型", "国家", "导演", "时间", "语言"):
        if meta.get(k):
            content_bits.append("%s：%s" % (k, meta[k]))
    content_bits.append("源站：%s/%s" % (x14_site(), gid))

    vod = {
        "vod_id": gid,
        "vod_name": _strip_tag(title),
        "vod_pic": pic,
        "vod_remarks": ("IMDB " + score) if score else "夸克",
        "vod_content": "\n".join(content_bits),
        "vod_play_from": qd.get("vod_play_from") or "夸克",
        "vod_play_url": _strip_tag(qd.get("vod_play_url") or ""),
    }
    return x14_jdumps({"list": [vod]})


def x14_play_impl(flag=None, id=None, vipFlags=None, *a, **kw):
    if id is None and a:
        id = a[0]
    info = x14_jloads(id, None) if isinstance(id, str) else (id or {})
    if not isinstance(info, dict):
        # 兼容 base64 编码的资源 id
        try:
            pad = "=" * (-len(str(id)) % 4)
            info = x14_jloads(base64.urlsafe_b64decode((str(id) + pad).encode("ascii")).decode("utf-8"), None)
        except Exception:
            info = None
    if not isinstance(info, dict):
        return x14_jdumps({"parse": 0, "url": "", "error": "无效的播放参数"})
    # “更多资源”：点条目时按需扫描该分享，取第一条线路首集播放
    if info.get("k") == "res":
        try:
            t = info.get("t") or ""
            url = info.get("u") or ""
            if t == "quark":
                rr = x14_quark_detail_from_links([url])
            elif t == "uc":
                rr = x14_uc_detail_from_links([url])
            elif t == "xunlei":
                rr = x14_xunlei_detail_from_links([url])
            else:
                rr = x14_baidu_detail_from_links([url])
            seg = (rr.get("vod_play_url") or "").split("$$$")[0].split("#")[0]
            if "$" in seg:
                infostr = seg.split("$", 1)[1]
                sub = x14_jloads(infostr, None)
                if isinstance(sub, dict):
                    info = sub
                else:
                    return x14_jdumps({"parse": 0, "url": "", "error": "该资源未解析出可播视频"})
            else:
                return x14_jdumps({"parse": 0, "url": "", "error": "该资源未解析出可播视频"})
        except Exception as e:
            return x14_jdumps({"parse": 0, "url": "", "error": "扫描资源失败：%s" % str(e)[:120]})
    pan = info.get("pan") or ""
    try:
        if pan == "quark":
            return x14_quark_get().play_from_info(info)
        if pan == "uc":
            return x14_uc_get().play_from_info(info)
        if pan == "baidu":
            return x14_baidu_get().play_from_info(info)
        if pan == "xunlei":
            return x14_xunlei_get().play_from_info(info)
        if info.get("share_fid_token"):
            return x14_quark_get().play_from_info(info)
        if info.get("stoken"):
            return x14_uc_get().play_from_info(info)
        if info.get("shareId"):
            return x14_baidu_get().play_from_info(info)
    except Exception as e:
        x14_log(x14_TAG, "play fail", str(e)[:160])
        return x14_jdumps({"parse": 0, "url": "", "error": str(e)[:200]})
    return x14_jdumps({"parse": 0, "url": "", "error": "不认识的播放参数"})


def x14_play(flag=None, id=None, vipFlags=None, *a, **kw):
    _r = x14_play_impl(flag, id, vipFlags, *a, **kw)
    try:
        if isinstance(_r, str):
            if x14_RAR5_SENTINEL in _r:
                return x14_jdumps({"parse": 0, "url": "", "error": x14_RAR5_TIP})
            return _r
        if isinstance(_r, dict):
            if x14_RAR5_SENTINEL in str(_r.get("url") or ""):
                return {"parse": 0, "url": "", "error": x14_RAR5_TIP}
            _emb = _r.get("_emb")
            if isinstance(_emb, dict) and x14_RAR5_SENTINEL in str(_emb.get("url") or ""):
                return {"parse": 0, "url": "", "error": x14_RAR5_TIP}
            return _r
        return _r
    except Exception:
        return _r


def x14_proxy(params=None):
    return x14_mt_proxy_handle(params)


def x14_jd(x):
    if isinstance(x, dict):
        return x
    if isinstance(x, str):
        try:
            return x14_jloads(x, {})
        except Exception:
            return {}
    return {}


class x14_Resp(object):
    __slots__ = ("code", "content", "headers", "url")

    def __init__(self, code, content, headers, url=""):
        self.code = code
        self.content = content
        self.headers = headers
        self.url = url

    def json(self, default=None):
        return x14_jloads(self.content, default)

    def __repr__(self):
        return "<Resp %s %s>" % (self.code, (self.content or "")[:80])


class x14_NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class x14_Z7Stream(object):
    """单个 7z 项的解压状态机：后台顺序下载+LZMA2 解压，落缓存文件。
    对外提供 read(start, n) 从"解压后的视频"按位置读取。"""
    def __init__(self, url, headers, packsize, dict_size, unpack_size, refresh=None):
        self.url = url
        self.headers = dict(headers or {})
        self.packsize = int(packsize)
        self.dict_size = int(dict_size)
        self.unpack_size = int(unpack_size)
        self.refresh = refresh
        self.path = os.path.join(x14_Z7_CACHE_DIR, "z7_%016x.mkv" % (hash((url, packsize)) & 0xFFFFFFFFFFFFFFFF))
        self.size = 0                 # 已解压字节数
        self.done = False
        self.err = ""
        self.lock = __import__("threading").Lock()
        self.ev = __import__("threading").Event()
        self._srange = 32             # 压缩数据读取游标（从 offset 32 开始）
        self._stop = False
        # 缓存命中：已完成且大小一致直接复用
        try:
            if os.path.exists(self.path) and os.path.getsize(self.path) == self.unpack_size:
                self.size = self.unpack_size
                self.done = True
                self.ev.set()
                return
        except Exception:
            pass
        self._gc()
        __import__("threading").Thread(target=self._run, daemon=True).start()

    def _gc(self):
        try:
            fs = [os.path.join(x14_Z7_CACHE_DIR, f) for f in os.listdir(x14_Z7_CACHE_DIR) if f.startswith("z7_")]
            fs.sort(key=lambda p: os.path.getmtime(p))
            while len(fs) >= x14_Z7_MAX_CACHE:
                os.remove(fs.pop(0))
        except Exception:
            pass

    def _run(self):
        dec = None
        fp = None
        try:
            fp = open(self.path, "wb")
            dec = _lzma7z.LZMADecompressor(format=_lzma7z.FORMAT_RAW,
                                          filters=[{"id": _lzma7z.FILTER_LZMA2, "dict_size": self.dict_size}])
            end = 32 + self.packsize
            while self._srange < end and not self._stop:
                ce = min(end - 1, self._srange + x14_Z7_CHUNK - 1)
                h = dict(self.headers)
                h["Range"] = "bytes=%d-%d" % (self._srange, ce)
                r = x14_http_stream(self.url, headers=h, max_bytes=ce - self._srange + 1, timeout=x14_Z7_TIMEOUT)
                data = r.content or b""
                if not data:
                    # 直链过期尝试刷新
                    if self.refresh:
                        try:
                            res = self.refresh() or ("", {})
                            if isinstance(res, (list, tuple)) and len(res) >= 2 and res[0]:
                                self.url, self.headers = res[0], dict(res[1] or {})
                                continue
                        except Exception:
                            pass
                    raise RuntimeError("下载 7z 数据为空")
                try:
                    out = dec.decompress(data)
                except Exception as de:
                    # 有些包尾部带结束标记，last 块解码可能报错，忽略已够数据的情况
                    if self.size >= self.unpack_size:
                        break
                    raise de
                if out:
                    fp.write(out)
                    self.size += len(out)
                    self.ev.set()
                self._srange += len(data)
                if dec.eof or self.size >= self.unpack_size:
                    break
            try:
                fp.flush()
            except Exception:
                pass
            self.done = True
        except Exception as e:
            self.err = str(e)[:160]
            self.done = True
            self.ev.set()
        finally:
            try:
                if fp: fp.close()
            except Exception:
                pass
            self.ev.set()

    def wait(self, need, timeout=None):
        """等待已解压到 need 字节（或完成/出错）。"""
        t0 = __import__("time").monotonic()
        while self.size < need and not self.done:
            self.ev.wait(0.2)
            self.ev.clear()
            if timeout and __import__("time").monotonic() - t0 > timeout:
                return False
        return self.size >= need or self.done

    def read(self, start, n):
        """从解压缓存读 n 字节；必要时等待后台解压到位。"""
        need = start + n
        if not self.wait(need, timeout=None):
            return b""
        try:
            with open(self.path, "rb") as fp:
                fp.seek(start)
                return fp.read(n)
        except Exception:
            return b""


class x14_LocalStreamProxy(object):
    _inst = None

    @classmethod
    def instance(cls):
        if cls._inst is None:
            cls._inst = cls()
        return cls._inst

    def __init__(self):
        import threading as _th
        import collections as _co
        self._th = _th
        self._co = _co
        self._srv = None
        self._port = 0
        self._items = {}
        self._seq = 0
        self._lock = _th.Lock()
        # 块级内存缓存（全局 LRU）：同一 sid 已拉过的块直接命中，来回拖动秒回。
        self._cache = _co.OrderedDict()
        self._cache_lock = _th.Lock()
        self._cache_bytes = 0

    # ---------- 服务端 ----------
    def _ensure_server(self):
        if self._srv is not None:
            return True
        try:
            import http.server as _hs
            import socketserver as _ss
            outer = self

            class _Handler(_hs.BaseHTTPRequestHandler):
                protocol_version = "HTTP/1.1"

                def log_message(self, *a):
                    pass

                def do_HEAD(self):
                    self.do_GET()

                def do_GET(self):
                    outer._handle(self)

            class _Server(_ss.ThreadingMixIn, _hs.HTTPServer):
                daemon_threads = True
                allow_reuse_address = True

            self._srv = _Server(("127.0.0.1", 0), _Handler)
            self._port = self._srv.server_address[1]
            self._th.Thread(target=self._srv.serve_forever,
                            kwargs={"poll_interval": 0.3}, daemon=True).start()
            x14_log("本地代理已启动", self.base_url())
            return True
        except Exception as e:
            x14_log("本地代理启动失败", str(e)[:120])
            self._srv = None
            return False

    def base_url(self):
        return "http://127.0.0.1:%d" % self._port

    def register(self, url, headers=None, size=0, refresh=None, threads=None):
        if not url or not self._ensure_server():
            return ""
        with self._lock:
            self._seq += 1
            sid = "%08x" % ((self._seq * 2654435761) & 0xFFFFFFFF)
            burst = int(threads or x14_MT.get("thread") or 16)
            burst = max(x14_LSP_BURST_MIN, min(x14_LSP_BURST_MAX, burst))
            self._items[sid] = {"url": url, "headers": dict(headers or {}),
                                "size": int(size or 0), "refresh": refresh,
                                "threads": burst,
                                "_adapt": {"stats": self._co.deque(maxlen=x14_LSP_ADAPT_WINDOW),
                                           "threads": burst}}
            if len(self._items) > x14_LSP_MAX_ITEMS:
                for k in list(self._items.keys())[:x14_LSP_MAX_ITEMS // 2]:
                    self._items.pop(k, None)
        return sid

    def register_z7(self, url, headers=None, meta=None, refresh=None):
        """注册一个 7z 解压项，返回 sid；播放器通过 /z/<sid> 读取解压后的视频。"""
        if not url or not meta or not self._ensure_server():
            return ""
        with self._lock:
            self._seq += 1
            sid = "z%07x" % ((self._seq * 2654435761) & 0x7FFFFFFF)
            self._items[sid] = {
                "z7": x14_Z7Stream(url, headers, meta[0], meta[1], meta[2], refresh=refresh),
                "ctype": "video/x-matroska", "url": url,
            }
            if len(self._items) > x14_LSP_MAX_ITEMS:
                for k in list(self._items.keys())[:x14_LSP_MAX_ITEMS // 2]:
                    self._items.pop(k, None)
        return sid

    def _total_size(self, it):
        if it.get("size"):
            return it["size"]
        try:
            h = dict(it["headers"])
            h["Range"] = "bytes=0-0"
            r = x14_http_stream(it["url"], headers=h, max_bytes=1,
                            timeout=int(x14_MT.get("timeout") or 30))
            m = re.search(r"/(\d+)\s*$", (r.headers or {}).get("content-range") or "")
            if m:
                it["size"] = int(m.group(1))
            else:
                cl = (r.headers or {}).get("content-length") or ""
                if cl.isdigit():
                    it["size"] = int(cl)
            ct = (r.headers or {}).get("content-type")
            if ct:
                it["ctype"] = ct
        except Exception:
            pass
        return it.get("size") or 0

    @staticmethod
    def _parse_range(hdr, total):
        start, end = 0, (total - 1 if total else 0)
        if hdr:
            m = re.search(r"bytes=(\d*)-(\d*)", hdr)
            if m:
                s, e = m.group(1), m.group(2)
                if s == "" and e:
                    n = int(e)
                    start = max(0, total - n)
                    end = total - 1
                else:
                    start = int(s or 0)
                    end = int(e) if e else (total - 1 if total else start)
        if total and end >= total:
            end = total - 1
        if end < start:
            end = start
        return start, end

    # ---------- 直链过期刷新 ----------
    def _maybe_refresh(self, it):
        if not it.get("refresh"):
            return False
        lock = it.setdefault("_rlock", self._th.Lock())
        with lock:
            if time.time() - it.get("_refreshed_at", 0) < x14_LSP_REFRESH_COOLDOWN:
                return bool(it.get("url"))
            it["_refreshed_at"] = time.time()
            try:
                res = it["refresh"]() or ("", {})
            except Exception:
                return False
            if isinstance(res, (list, tuple)) and len(res) >= 2 and res[0]:
                it["url"] = res[0]
                it["headers"] = dict(res[1] or {})
                it["size"] = 0
                it.pop("_sniffed", None)
                it["shift"] = 0
                x14_log("本地代理直链已刷新", str(res[0])[:80])
                return True
            return False

    # ---------- 上游拉流 ----------
    def _fetch_block(self, it, start, end):
        sh = int(it.get("shift") or 0)
        want = end - start + 1
        expected = start + sh
        cached = self._cache_get(it, expected, want)
        if cached is not None:
            it["_cache_hits"] = it.get("_cache_hits", 0) + 1
            self._adapt_record(it, 10 * 1024 * 1024, False)
            return cached
        t0 = time.monotonic()
        throttled = False
        timeout = int(x14_MT.get("timeout") or 30)
        for attempt in range(x14_LSP_FETCH_RETRY):
            try:
                h = dict(it["headers"])
                h["Range"] = "bytes=%d-%d" % (expected, end + sh)
                r = x14_http_stream(it["url"], headers=h, max_bytes=want, timeout=timeout)
                status = r.code or 0
                if status in (429, 503):
                    throttled = True
                    if attempt < 2:
                        time.sleep(min(5.0, 0.5 * (attempt + 1)))
                        continue
                    self._adapt_record(it, 0, True)
                    return b""
                if status != 206:
                    if status in (401, 403, 410, 412) and self._maybe_refresh(it):
                        continue
                    # 源站忽略 Range 回 200：只有从 0 开始的块能直接用前缀数据。
                    if status == 200 and expected == 0 and r.content and len(r.content) >= want:
                        data = bytes(r.content[:want])
                        self._adapt_record(it, want / max(1e-6, time.monotonic() - t0), throttled)
                        self._cache_put(it, expected, want, data)
                        return data
                    self._adapt_record(it, 0, status >= 500 or status == 429)
                    return b""
                cr = (r.headers or {}).get("content-range") or ""
                m = re.match(r"bytes\s+(\d+)-(\d+)/(\d+|\*)", cr, re.I)
                if m and int(m.group(1)) != expected:
                    return b""
                data = bytes(r.content or b"")[:want]
                if len(data) >= want:
                    elapsed = max(1e-6, time.monotonic() - t0)
                    self._adapt_record(it, want / elapsed, throttled)
                    self._cache_put(it, expected, want, data)
                    return data
                # 短包（连接中途断开）：重试补拉。
            except Exception:
                pass
        self._adapt_record(it, 0, throttled)
        return b""

    def _sniff(self, it):
        if "_sniffed" in it:
            return
        it["_sniffed"] = True
        head = b""
        try:
            need = max(x14_LSP_SNIFF_BYTES, x14_LSP_HEAD_BYTES)
            head = self._fetch_range(it, 0, need - 1) or b""
        except Exception:
            pass
        it["shift"], it["ctype"] = self._sniff_head(head, it.get("url") or "")
        it["faststart"], it["moov_end"], it["head_end"] = self._parse_head_layout(
            head, it.get("url") or "", it.get("ctype") or "")

    @staticmethod
    def _sniff_head(head, url):
        shift, ctype = 0, ""
        if head:
            i = head.find(b"\x1a\x45\xdf\xa3", 0, 48)
            j = head.find(b"ftyp", 0, 48)
            if j >= 4 and not (8 <= int.from_bytes(head[j - 4:j], "big") <= 64):
                j = -1
            if i >= 0 and (j < 4 or i <= j - 4):
                shift, ctype = i, "video/x-matroska"
            elif j >= 4:
                shift = j - 4
                ctype = "video/quicktime" if head[j + 4:j + 6] == b"qt" else "video/mp4"
            elif head[:3] == b"FLV":
                ctype = "video/x-flv"
            elif len(head) >= 377 and head[0] == 0x47 and head[188] == 0x47 and head[376] == 0x47:
                ctype = "video/mp2t"
            elif head[:3] == b"ID3" or head[:2] in (b"\xff\xfb", b"\xff\xf3", b"\xff\xf2"):
                ctype = "audio/mpeg"
        if not ctype:
            ctype = x14_LocalStreamProxy._ext_mime(url)
        return shift, ctype

    @staticmethod
    def _ext_mime(url):
        ext = os.path.splitext((url or "").split("?")[0].lower())[1]
        return {".mp4": "video/mp4", ".mkv": "video/x-matroska", ".flv": "video/x-flv",
                ".ts": "video/mp2t", ".m3u8": "application/vnd.apple.mpegurl",
                ".avi": "video/x-msvideo", ".mov": "video/quicktime"}.get(ext, "video/mp4")

    # ---------- 块级内存缓存（key 含上游实际偏移 expected，避免 shift 变化后命中错块） ----------
    def _cache_get(self, it, expected, want):
        key = (it.get("url", ""), expected, want)
        now = time.time()
        with self._cache_lock:
            ent = self._cache.get(key)
            if not ent:
                return None
            data, ts, hits = ent
            if now - ts > x14_LSP_CACHE_TTL:
                self._cache.pop(key, None)
                self._cache_bytes -= len(data)
                return None
            self._cache[key] = (data, ts, hits + 1)
            self._cache.move_to_end(key)
            return data

    def _cache_put(self, it, expected, want, data):
        if not data:
            return
        key = (it.get("url", ""), expected, want)
        now = time.time()
        limit = x14_LSP_CACHE_MAX_MB * 1024 * 1024
        with self._cache_lock:
            ent = self._cache.get(key)
            if ent:
                self._cache[key] = (data, now, ent[2] + 1)
                self._cache.move_to_end(key)
                return
            self._cache[key] = (data, now, 0)
            self._cache_bytes += len(data)
            while (self._cache_bytes > limit or len(self._cache) > x14_LSP_CACHE_MAX_BLOCKS) and self._cache:
                k, (old, _ts, _h) = self._cache.popitem(last=False)
                self._cache_bytes -= len(old)

    # ---------- 自适应并发 ----------
    def _adapt_record(self, it, speed, throttled):
        ad = it.get("_adapt")
        if not ad:
            return
        ad["stats"].append((speed, 1 if throttled else 0))

    def _adapt_threads(self, it, fallback):
        ad = it.get("_adapt")
        if not ad:
            return fallback
        stats = ad.get("stats")
        cur = int(ad.get("threads", fallback))
        if not stats or len(stats) < max(4, x14_LSP_ADAPT_WINDOW // 3):
            return max(x14_LSP_BURST_MIN, min(x14_LSP_BURST_MAX, cur))
        n = len(stats)
        thr_ratio = sum(x[1] for x in stats) / n
        avg_speed = sum(x[0] for x in stats) / n
        new = cur
        if thr_ratio > 0.20:
            new = int(cur * 0.6)
        elif thr_ratio < 0.03 and avg_speed > 65536:
            new = int(cur * 1.5)
        new = max(x14_LSP_BURST_MIN, min(x14_LSP_BURST_MAX, new))
        cur = int(round(cur * 0.6 + new * 0.4))
        cur = max(x14_LSP_BURST_MIN, min(x14_LSP_BURST_MAX, cur))
        ad["threads"] = cur
        return cur

    # ---------- 封装头解析（moov/mdat / MKV） ----------
    @staticmethod
    def _parse_head_layout(head, url, ctype):
        faststart, moov_end, head_end = False, 0, 0
        if not head:
            return faststart, moov_end, head_end
        if ctype in ("video/mp4", "video/quicktime"):
            pos, moov_pos, mdat_pos = 0, -1, -1
            n = len(head)
            while pos + 8 <= n:
                size = int.from_bytes(head[pos:pos + 4], "big")
                typ = head[pos + 4:pos + 8]
                hdr = 8
                if size == 1 and pos + 16 <= n:
                    size = int.from_bytes(head[pos + 8:pos + 16], "big")
                    hdr = 16
                if size == 0:
                    break
                if size < hdr or pos + size > n + 4096:
                    break
                if typ == b"moov" and moov_pos < 0:
                    moov_pos, moov_end = pos, pos + size
                elif typ == b"mdat" and mdat_pos < 0:
                    mdat_pos = pos
                    break
                pos += size
            if moov_pos >= 0 and (mdat_pos < 0 or moov_pos < mdat_pos):
                faststart = True
                head_end = moov_end
            elif mdat_pos >= 0:
                head_end = mdat_pos
        elif ctype == "video/x-matroska":
            head_end = min(len(head), 65536)
        return faststart, moov_end, head_end

    def _fetch_range(self, it, start, end):
        return self._fetch_block(it, start, end)

    def _pump(self, it, wfile, start, end):
        total = end - start + 1
        if total <= 0:
            return
        B = x14_LSP_BLOCK
        base_w = max(1, min(int(it.get("threads") or x14_MT.get("thread") or 16), x14_LSP_BURST_MAX))
        W = max(1, min(self._adapt_threads(it, base_w), x14_LSP_BURST_MAX))
        head = max(B, min(total, x14_LSP_SEEK_HEAD))
        if start == 0:
            hint = int(it.get("head_end") or 0)
            if hint > 0:
                head = max(B, min(head, hint + B))
        hedge_after = x14_LSP_HEDGE_AFTER
        max_rescue = x14_LSP_MAX_RESCUE

        with self._lock:
            gen = int(it.get("_pump_gen", 0)) + 1
            it["_pump_gen"] = gen
        stop_evt = self._th.Event()

        def alive():
            return not stop_evt.is_set() and int(it.get("_pump_gen", 0)) == gen

        # 阶段 1：首屏单连接一次大 Range 拉取（只 1 次 TTFB，立即起播）。
        head_end = min(end, start + head - 1)
        try:
            data = self._fetch_block(it, start, head_end) or b""
        except Exception:
            data = b""
        if not data or not alive():
            return
        try:
            wfile.write(data)
            wfile.flush()
        except Exception:
            stop_evt.set()
            return
        cur = start + len(data)
        if cur > end or not alive():
            stop_evt.set()
            return

        # 阶段 2：剩余部分 W 线程并发填缓冲（hedge/rescue + 预读窗口）。
        nblocks = (end - cur + 1 + B - 1) // B
        if nblocks <= 0:
            return
        prefetch = W * 8
        cond = self._th.Condition()
        ready = {}
        active = {}
        state = {"next": 0, "claim": 0, "stop": False, "rescues": 0}

        def claim_task():
            now = time.monotonic()
            if not alive():
                return None
            if state["claim"] < nblocks and state["claim"] < state["next"] + prefetch:
                idx = state["claim"]
                state["claim"] += 1
                active[idx] = {"running": 1, "started": now, "retried": False}
                return idx, False
            if state["rescues"] < max_rescue:
                candidates = [idx for idx, meta in active.items()
                              if idx >= state["next"] and idx not in ready
                              and not meta["retried"] and now - meta["started"] >= hedge_after]
                if candidates:
                    idx = min(candidates)
                    meta = active[idx]
                    meta["retried"] = True
                    meta["running"] += 1
                    state["rescues"] += 1
                    return idx, True
            return None

        def worker():
            try:
                while alive():
                    task = None
                    with cond:
                        while alive() and not state["stop"]:
                            task = claim_task()
                            if task is not None:
                                break
                            if state["claim"] >= nblocks and not active:
                                return
                            cond.wait(0.2)
                        if not alive() or state["stop"] or task is None:
                            return
                    idx, rescued = task
                    s = cur + idx * B
                    e = min(end, s + B - 1)
                    data = self._fetch_block(it, s, e) or b""
                    with cond:
                        if rescued:
                            state["rescues"] = max(0, state["rescues"] - 1)
                        meta = active.get(idx)
                        if meta is not None:
                            meta["running"] = max(0, meta["running"] - 1)
                        if alive() and not state["stop"] and idx not in ready:
                            if data:
                                ready[idx] = data
                                active.pop(idx, None)
                            elif meta is not None and meta["running"] <= 0:
                                ready[idx] = b""
                                active.pop(idx, None)
                        cond.notify_all()
            except Exception:
                pass

        for _ in range(min(W, nblocks)):
            self._th.Thread(target=worker, daemon=True).start()
        try:
            while alive():
                with cond:
                    while alive() and (state["next"] < nblocks and state["next"] not in ready and not state["stop"]):
                        cond.wait(0.3)
                    if not alive() or state["stop"] or state["next"] >= nblocks:
                        break
                    idx = state["next"]
                    data = ready.pop(idx)
                    state["next"] = idx + 1
                    cond.notify_all()
                if not data:
                    break
                wfile.write(data)
                wfile.flush()
        except Exception:
            pass
        finally:
            stop_evt.set()
            with cond:
                state["stop"] = True
                cond.notify_all()

    # ---------- 请求处理 ----------
    def _handle(self, handler):
        try:
            path = handler.path.split("?")[0].strip("/")
            parts = path.split("/")
            if len(parts) != 2 or parts[0] not in ("s", "probe", "z"):
                handler.send_response(404)
                handler.send_header("Content-Length", "0")
                handler.end_headers()
                return
            mode, sid = parts
            with self._lock:
                it = self._items.get(sid)
            if not it:
                handler.send_response(404)
                handler.send_header("Content-Length", "0")
                handler.end_headers()
                return
            if mode == "z":
                z7 = it.get("z7")
                if not z7:
                    handler.send_response(404); handler.send_header("Content-Length", "0"); handler.end_headers(); return
                z7.wait(x14_LSP_PROBE_BYTES, timeout=90)
                total = z7.unpack_size
                if total <= 0:
                    handler.send_response(502); handler.send_header("Content-Length", "0"); handler.end_headers(); return
                start, end = self._parse_range(handler.headers.get("Range"), total)
                length = end - start + 1
                has_range = bool(handler.headers.get("Range"))
                handler.send_response(206 if has_range else 200)
                handler.send_header("Content-Type", "video/x-matroska")
                handler.send_header("Accept-Ranges", "bytes")
                handler.send_header("Content-Length", str(length))
                if has_range:
                    handler.send_header("Content-Range", "bytes %d-%d/%d" % (start, end, total))
                handler.end_headers()
                if handler.command == "HEAD":
                    return
                # 分块从解压缓存读，边解压边吐
                pos = start
                B = x14_LSP_BLOCK
                while pos <= end and not z7._stop:
                    ce = min(end, pos + B - 1)
                    chunk = z7.read(pos, ce - pos + 1)
                    if not chunk:
                        break
                    try:
                        handler.wfile.write(chunk); handler.wfile.flush()
                    except Exception:
                        break
                    pos += len(chunk)
                return
            if mode == "probe":
                body = self._fetch_range(it, 0, x14_LSP_PROBE_BYTES - 1) or b""
                handler.send_response(200 if body else 502)
                handler.send_header("Content-Type", "application/octet-stream")
                handler.send_header("Content-Length", str(len(body)))
                handler.end_headers()
                if body and handler.command != "HEAD":
                    handler.wfile.write(body)
                return
            self._sniff(it)
            total = self._total_size(it) - int(it.get("shift") or 0)
            if total <= 0:
                handler.send_response(502)
                handler.send_header("Content-Length", "0")
                handler.end_headers()
                return
            start, end = self._parse_range(handler.headers.get("Range"), total)
            length = end - start + 1
            has_range = bool(handler.headers.get("Range"))
            handler.send_response(206 if has_range else 200)
            handler.send_header("Content-Type", it.get("ctype") or self._ext_mime(it.get("url") or ""))
            handler.send_header("Accept-Ranges", "bytes")
            handler.send_header("Content-Length", str(length))
            if has_range:
                handler.send_header("Content-Range", "bytes %d-%d/%d" % (start, end, total))
            handler.end_headers()
            if handler.command == "HEAD":
                return
            self._pump(it, handler.wfile, start, end)
        except Exception:
            try:
                handler.send_response(500)
                handler.send_header("Content-Length", "0")
                handler.end_headers()
            except Exception:
                pass


class x14_Quark(object):
    ENABLE_ALL_RESOLUTIONS = False
    RES_NAME = {"4k": "4K", "super": "超清", "high": "高清", "low": "标清"}

    def __init__(self, cookie=""):
        self._cookie = ""
        self._last = 0
        self._interval = 15 * 60
        if cookie:
            self.set_cookie(cookie)

    def set_cookie(self, cookie):
        ck = (cookie or "").replace("\r", "").replace("\n", "").strip()
        if ck:
            ck = self._refresh(ck) or ck
        self._cookie = x14_qk_prune_cookie(ck)
        self._last = int(time.time())
        x14_kv_set("quarkcookie", self._cookie)
        x14_log("夸克 cookie 长度", len(self._cookie))

    def get_cookie(self):
        if not self._cookie:
            self._cookie = x14_kv_get("quarkcookie", "")
        if not self._cookie:
            return ""
        now = int(time.time())
        if now - self._last < self._interval:
            return self._cookie
        new = self._refresh(self._cookie)
        if new:
            self._last = now
            if new != self._cookie:
                self._cookie = new
                x14_kv_set("quarkcookie", new)
            return new
        self._cookie = ""
        x14_kv_set("quarkcookie", "")
        return ""

    def _refresh(self, ck):
        if not ck:
            return ""
        r = x14_http("https://drive-pc.quark.cn/1/clouddrive/devices/ever_login"
                 "?pr=ucpro&fr=pc&uc_param_str=&device_platform=PC_APP",
                 headers={"Cookie": ck, "Referer": "https://pan.quark.cn/"})
        d = r.json({}) or {}
        if d.get("status") == 401:
            x14_log("夸克 cookie 已彻底失效 401")
            return ""
        sc = r.headers.get("set-cookie") or ""
        m = re.search(r"__puus=([^;]+)", sc)
        if m:
            new = m.group(1)
            if "__puus=" in ck:
                ck = re.sub(r"__puus=[^;]*", "__puus=" + new, ck)
            else:
                ck += "; __puus=" + new
        return x14_qk_prune_cookie(ck)

    def headers(self):
        return {"User-Agent": x14_QUARK_UA, "Cookie": self.get_cookie(), "Referer": x14_QUARK_HOST}

    def check(self):
        if not self.get_cookie():
            return (False, "未配置或已失效")
        r = x14_http("https://drive-pc.quark.cn/1/clouddrive/member?pr=ucpro&fr=pc&uc_param_str="
                 "&fetch_subscribe=true&_ch=home&fetch_identity=true", headers=self.headers())
        d = r.json({}) or {}
        if d.get("status") == 401 or d.get("code") == 401:
            return (False, "Cookie 已失效(401)")
        return (True, "有效")

    def get_stoken(self, share_link):
        sid, pwd = x14_qk_parse_share(share_link)
        if not sid:
            return ("", "", "未找到 shareId")
        r = x14_http("https://drive-h.quark.cn/1/clouddrive/share/sharepage/token?pr=ucpro&fr=pc&uc_param_str=",
                 method="POST", headers=self.headers(), data={"pwd_id": sid, "passcode": pwd})
        d = r.json({}) or {}
        st = (d.get("data") or {}).get("stoken") or ""
        return (sid, st, d.get("message") or "")

    def share_detail(self, share_id, stoken, pdir_fid="0"):
        # [分页修复] 夸克 API 每页最多返回 100 条（无视 _size=200），
        # 必须自动翻页，否则超过 100 个文件的文件夹会漏掉后面的集数。
        all_items = []
        first_data = {}
        page = 1
        while page <= 100:
            params = {"pr": "ucpro", "fr": "pc", "uc_param_str": "", "ver": "2",
                      "pwd_id": share_id, "stoken": stoken, "pdir_fid": pdir_fid,
                      "force": "0", "_page": str(page), "_size": "100",
                      "_sort": "file_type:asc,file_name:asc"}
            url = "https://drive-h.quark.cn/1/clouddrive/share/sharepage/detail?" + x14_to_query(params)
            r = x14_http(url, headers=self.headers())
            d = r.json({}) or {}
            if not first_data:
                first_data = d
            if d.get("status") != 200 or d.get("code") != 0:
                break
            lst = ((d.get("data") or {}).get("list") or [])
            all_items.extend(lst)
            # 不足一页说明到头了；同时用 total/page_count 做二次保险
            if len(lst) < 100:
                break
            page += 1
        if all_items:
            first_data.setdefault("data", {})["list"] = all_items
        return first_data

    def scan_share(self, share_link):
        sid, stoken, msg = self.get_stoken(share_link)
        if not stoken:
            if "密码" in (msg or "") or "passcode" in (msg or ""):
                raise RuntimeError("分享链接需要提取码，请带上 ?pwd=xxxx 一起发")
            raise RuntimeError(msg or "获取分享 token 失败（链接可能已失效）")
        movie = ""
        videos = []
        queue = ["0"]
        seen = set()
        while queue:
            fid = queue.pop(0)
            if fid in seen:
                continue
            seen.add(fid)
            d = self.share_detail(sid, stoken, fid)
            if d.get("status") != 200 or d.get("code") != 0:
                continue
            for it in ((d.get("data") or {}).get("list") or []):
                if it.get("dir"):
                    if not movie or fid == "0":
                        movie = it.get("file_name") or movie
                    queue.append(it.get("fid"))
                elif x14_is_video_or_music(it.get("file_name") or "", it.get("size") or 0):
                    # 移植 jar 的 iso 识别：目录列表自带 format_type
                    # （如 application/x-iso9660-image），比 file/download 阶段更早拿到。
                    _ft = str(it.get("format_type") or "").lower()
                    _fn = str(it.get("file_name") or "").lower()
                    _is_iso = ("iso" in _ft) or _fn.endswith(".iso")
                    videos.append({
                        "fid": it.get("fid"),
                        "file_name": it.get("file_name") or "",
                        "pdir_fid": it.get("pdir_fid") or "",
                        "size": it.get("size") or 0,
                        "share_fid_token": it.get("share_fid_token") or "",
                        "shareId": sid,
                        "stoken": stoken,
                        "is_iso": _is_iso,
                        "ftype": _ft,   # [整夹屏蔽] 夸克 format_type，识别 RAR 防和谐
                    })
        if not movie and videos:
            movie = re.sub(r"\.\w+$", "", videos[0]["file_name"])
        return (movie, videos)

    def _req_json(self, url, method="GET", data=None):
        r = x14_http(url, method=method, headers=self.headers(), data=data)
        d = r.json({}) or {}
        if d.get("status") == 401 or d.get("code") == 401:
            raise RuntimeError("夸克网盘 Cookie 已失效(401)，请重新登录")
        return d

    def list_files(self, pdir_fid="0", size=200, page=1):
        url = ("https://drive-pc.quark.cn/1/clouddrive/file/sort?pr=ucpro&fr=pc&uc_param_str="
               "&pdir_fid=%s&_page=%s&_size=%s&_fetch_total=1&_fetch_sub_dirs=0"
               "&_sort=file_type:asc,updated_at:desc&fetch_all_file=1&fetch_risk_file_name=1"
               % (pdir_fid, page, size))
        d = self._req_json(url)
        return (d.get("data") or {}).get("list") or []

    def find_folder(self, name, pdir_fid="0"):
        for it in self.list_files(pdir_fid):
            if it.get("dir") and it.get("file_name") == name:
                return it.get("fid")
        return ""

    def delete(self, fids):
        if not fids:
            return False
        d = self._req_json("https://drive-pc.quark.cn/1/clouddrive/file/delete?pr=ucpro&fr=pc&uc_param_str=",
                           method="POST",
                           data={"action_type": 2, "filelist": list(fids), "exclude_fids": []})
        return d.get("status") == 200 and d.get("code") == 0

    def create_folder(self, name, pdir_fid="0"):
        old = self.find_folder(name, pdir_fid)
        if old:
            self.delete([old])
        d = self._req_json("https://drive-pc.quark.cn/1/clouddrive/file?pr=ucpro&fr=pc&uc_param_str=",
                           method="POST",
                           data={"pdir_fid": pdir_fid, "file_name": name,
                                 "dir_path": "", "dir_init_lock": False})
        if d.get("status") == 200 and d.get("code") == 0 and d.get("data"):
            return d["data"].get("fid")
        raise RuntimeError("夸克创建文件夹失败: %s" % (d.get("message") or "未知"))

    def save(self, fid, share_fid_token, pdir_fid, share_id, stoken, to_pdir_fid="0"):
        d = self._req_json("https://drive-h.quark.cn/1/clouddrive/share/sharepage/save?pr=ucpro&fr=pc&uc_param_str=",
                           method="POST",
                           data={"fid_list": [fid], "fid_token_list": [share_fid_token],
                                 "pdir_fid": pdir_fid, "pwd_id": share_id, "scene": "link",
                                 "stoken": stoken, "to_pdir_fid": to_pdir_fid})
        tr = ((d.get("data") or {}).get("task_resp") or {})
        inner = tr.get("data") or {}
        sa = inner.get("save_as") or {}
        fids = sa.get("save_as_top_fids") or sa.get("save_as_select_top_fids") or []
        if fids:
            return fids[0]
        raise RuntimeError("夸克转存失败: %s" % (d.get("message") or "未知"))

    def play_urls(self, fid):
        h = self.headers()
        h["User-Agent"] = x14_UA_DL
        r = x14_http("https://drive-pc.quark.cn/1/clouddrive/file/v2/play?pr=ucpro&fr=pc&uc_param_str=",
                 method="POST", headers=h,
                 data={"fid": fid, "resolutions": "normal,low,high,super,2k,4k",
                       "supports": "fmp4,m3u8"})
        d = r.json({}) or {}
        if d.get("status") == 401 or d.get("code") == 401:
            raise RuntimeError("夸克网盘 Cookie 已失效(401)，请重新登录")
        data = d.get("data") or {}
        vl = data.get("video_list") or []
        for v in vl:
            v["file_name"] = data.get("file_name")
        return vl

    def best_url(self, fid, resolution="4k"):
        vl = self.play_urls(fid)
        if not vl:
            raise RuntimeError("夸克获取播放链接失败")
        order = ["4k", "2k", "super", "high", "normal", "low"]
        if resolution in order:
            order.remove(resolution)
            order.insert(0, resolution)
        for want in order:
            for v in vl:
                if v.get("accessable") is False:
                    continue
                if v.get("resolution") == want and (v.get("video_info") or {}).get("url"):
                    return v["video_info"]["url"]
        for v in vl:
            if v.get("accessable") is not False and (v.get("video_info") or {}).get("url"):
                return v["video_info"]["url"]
        raise RuntimeError("夸克直链为空")

    def acquire_dl_token(self):
        """从夸克会话接口换下载凭证 token（对应 CWP 原版 w.n()）。"""
        ts = int(time.time() * 1000)
        body = {"conversation_id": "300000%d" % ts,
                "conversation_type": 3,
                "msg_id": "%d000" % ts}
        h = {"User-Agent": x14_UA_DL, "Referer": "https://pan.quark.cn/",
             "Content-Type": "application/json", "Cookie": self.get_cookie()}
        r = x14_http("https://drive-social-api.quark.cn/1/clouddrive/chat/conv/file/"
                 "acquire_dl_token?pr=ucpro&fr=pc&sys=darwin&ve=3.19",
                 method="POST", headers=h, data=body)
        d = r.json({}) or {}
        if d.get("status") == 200 and d.get("code") == 0:
            return ((d.get("data") or {}).get("token") or "")
        return ""

    def download_url_direct(self, fid, share_fid_token, share_id, stoken):
        """无限直链：不转存，直接用 file/download 拿下载直链（对应 w.hh()）。"""
        body = {"fids": [fid], "fids_token": [share_fid_token],
                "pwd_id": share_id, "stoken": stoken or "",
                "speedup_session": ""}
        tk = self.acquire_dl_token()
        if tk:
            body["token"] = tk
        h = self.headers()
        h["User-Agent"] = x14_UA_DL
        r = x14_http("https://drive-pc.quark.cn/1/clouddrive/file/download?pr=ucpro&fr=pc",
                 method="POST", headers=h, data=body)
        d = r.json({}) or {}
        if d.get("status") == 401 or d.get("code") == 401:
            raise RuntimeError("夸克网盘 Cookie 已失效(401)，请重新登录")
        data = d.get("data") or []
        if isinstance(data, dict):
            data = [data]
        for it in data:
            u = it.get("download_url") or ""
            if u:
                return u
        return ""

    def refresh_share_token(self, fid, share_id, stoken, pdir_fid=""):
        """刷新一次性 share_fid_token。

        夸克的 share_fid_token 是一次性的：详情页解析时拿到的 token 等到用户真正点播放
        时往往已失效（file/download 返回 K403「token校验异常」），尤其 mp3 伪装防和谐资源
        只能走无限直链、无法靠 play_urls 兜底。播放前重新列一次目录、取当前有效 token。
        """
        if not (fid and share_id and stoken):
            return ""
        try:
            for pf in dict.fromkeys([pdir_fid or "0", "0"]):
                d = self.share_detail(share_id, stoken, pf)
                if d.get("status") != 200 or d.get("code") != 0:
                    continue
                for it in ((d.get("data") or {}).get("list") or []):
                    if it.get("fid") == fid:
                        return it.get("share_fid_token") or ""
        except Exception as e:
            x14_log("夸克刷新share_fid_token失败", str(e)[:120])
        return ""

    # ---- 免登录(游客)直链播放 ----
    def _guest_direct(self, fid, share_fid_token, share_id, stoken):
        """游客直链：先用 rich_text/preview 换公开 CDN 直链；失败回退 video/preview。

        成功返回直链 url；失败返回 ""。全程不带 Cookie，仅靠 fid + 一次性
        share_fid_token + pwd_id(stoken) 由服务端签发公开 CDN 地址。
        """
        if not (fid and share_id):
            return ""
        h = {"User-Agent": x14_QK_GUEST_UA,
             "Accept": "application/json, text/plain, */*",
             "Referer": "https://vt.quark.cn/", "Origin": "https://vt.quark.cn",
             "x-clouddrive-st": "null"}
        # 两种共存：rich_text/preview 接口带不带 Cookie 都返回可分片 dl-c-* 节点。
        # 有 Cookie 时带上，保持登录态身份（Cookie 注入真正生效）；无 Cookie 走游客。
        _ck = self.get_cookie()
        if _ck:
            h["Cookie"] = _ck
        params = {"fid": fid, "fid_token": share_fid_token or "",
                  "fr": "h5", "pr": "ucpro", "pwd_id": share_id, "stoken": stoken or ""}
        # 主通道：rich_text/preview
        try:
            url = x14_QK_RICH_PREVIEW + "?" + x14_to_query(params)
            r = x14_http(url, headers=h)
            d = r.json({}) or {}
            if d.get("code") == 0:
                u = (d.get("data") or {}).get("download_url") or ""
                if u and u.startswith("http"):
                    return u
        except Exception as e:
            x14_log("夸克游客rich预览失败", str(e)[:100])
        # 回退：video/preview（多组 host/fr/site）
        attempts = [("https://drive.quark.cn/1/clouddrive", "h5", "https://vt.quark.cn"),
                    ("https://drive.quark.cn/1/clouddrive", "pc", "https://pan.quark.cn"),
                    ("https://drive-h.quark.cn/1/clouddrive", "h5", "https://pan.quark.cn")]
        vp = dict(params)
        vp["resolution"] = "low,normal,high,super,2k,4k"
        vp["supports"] = "fmp4,m3u8,dolby_vision"
        for base, fr, site in attempts:
            try:
                hp = dict(h)
                hp["Referer"], hp["Origin"] = site + "/", site
                vp["fr"] = fr
                r = x14_http(base + "/share/sharepage/video/preview?" + x14_to_query(vp), headers=hp)
                if "text/html" in (r.headers.get("Content-Type") or "").lower():
                    continue
                d = r.json({}) or {}
                if d.get("code") != 0:
                    continue
                for u in x14_iter_video_urls(d.get("data") or {}):
                    if "drive.quark.cn" in u or "dl-c-" in u:
                        return u
            except Exception:
                continue
        return ""

    def _play_from_guest(self, info, resolution=None):
        """无 Cookie 时的播放入口：游客直链 + 6 小时到期自动刷新。"""
        fid = info.get("fid")
        sid = info.get("shareId") or ""
        st = info.get("stoken") or ""
        tok = info.get("share_fid_token") or ""
        # share_fid_token 一次性，播放前先尝试刷新一次
        fresh = self.refresh_share_token(fid, sid, st, info.get("pdir_fid") or "")
        toks = list(dict.fromkeys([t for t in (fresh, tok) if t]))
        u = ""
        used_tok = ""
        for t in (toks or [""]):
            u = self._guest_direct(fid, t, sid, st)
            if u:
                used_tok = t
                break
        if not u:
            raise RuntimeError("夸克免登录直链失败（分享可能需登录/已失效），可尝试配置 Cookie")
        def _guest_refresh(_fid=fid, _sid=sid, _st=st, _t=used_tok, _pf=info.get("pdir_fid") or ""):
            try:
                nt = self.refresh_share_token(_fid, _sid, _st, _pf) or _t
                nu = self._guest_direct(_fid, nt, _sid, _st)
                return (nu, {"User-Agent": x14_UA_DL, "Referer": "https://pan.quark.cn/"}) if nu else ("", {})
            except Exception as _e:
                x14_log("夸克游客直链刷新失败", str(_e)[:100])
                return ("", {})
        # 两种共存：dl-c-* 节点支持 Range 分片(206)，多线程有速度。
        # 有 Cookie 时带上，保持登录态身份；无 Cookie 走游客。实测带不带 Cookie 都能 206。
        ph = {"User-Agent": x14_UA_DL, "Referer": "https://pan.quark.cn/", "Accept": "*/*"}
        _ck = self.get_cookie()
        if _ck:
            ph["Cookie"] = _ck
        if not x14_should_direct(u, info):
            pu = x14_build_mt_url(u, ph, info.get("thread") or x14_QUARK_THREAD, info.get("chunk"), refresh=_guest_refresh)
            return x14_jdumps({"parse": 0, "url": pu, "header": ph, "format": x14_qk_format(info)})
        # __RAR5_DIRECT_GUARD__ 直出前也探测 RAR5，防 direct=1 绕过屏蔽
        try:
            if x14_probe_rar5(u):
                return x14_jdumps({"parse": 0, "url": "", "error": x14_RAR5_TIP})
        except Exception:
            pass
        return x14_jdumps({"parse": 0, "url": u, "header": ph, "format": x14_qk_format(info)})

    def play_from_info(self, info, resolution=None):
        if isinstance(info, str):
            info = x14_jloads(info, {}) or {}
        res = resolution or info.get("res") or "4k"
        mode = info.get("mode") or ""
        # 对齐龙龙的夸克线路逻辑：按有无 Cookie 分流。
        #   无 Cookie（或显式 guest）→「无限」线路，走游客直链（rich_text/preview 的
        #     dl-c-* 公开 CDN，206 分片、6 小时自动刷新）。
        #   有 Cookie →「原画」线路，走登录态 file/download 源直链，失败再转存兜底。
        # 注意：显示名"原画/无限"由 quark_detail_from_links 按 Cookie 切换，
        # 这里只按 Cookie 决定实际取链通道，两者保持同一判断口径。
        if info.get("guest") or not self.get_cookie():  # [换血-龙龙网盘] 有CK走file/download登录态真原画
            try:
                return self._play_from_guest(info, resolution=res)
            except Exception as e:
                x14_log("夸克免登录播放失败，尝试登录态链路", str(e)[:120])
                # 免登录失败且有 Cookie 时继续走下面登录态；无 Cookie 则直接返回错误
                if not self.get_cookie():
                    return x14_jdumps({"parse": 0, "url": "", "error": str(e)[:200]})
        if "无限" in mode:
            fid = info.get("fid")
            sid = info.get("shareId")
            st = info.get("stoken")
            def _qk_refresh(_fid=fid, _sid=sid, _st=st,
                            _pf=info.get("pdir_fid") or ""):
                # 直链过期(401/403/410/412)时本地代理调它重取新直链：先刷
                # 一次性 share_fid_token，再调 file/download；失败回 ("", {})。
                try:
                    _tok = self.refresh_share_token(_fid, _sid, _st, _pf) or info.get("share_fid_token", "")
                    if not _tok:
                        return ("", {})
                    _u = self.download_url_direct(_fid, _tok, _sid, _st)
                    if not _u:
                        return ("", {})
                    _h = self.headers()
                    _h["User-Agent"] = x14_UA_DL
                    return (_u, x14_play_header(_u, _h))
                except Exception as _e:
                    x14_log("夸克刷新直链失败", str(_e)[:120])
                    return ("", {})
            # token 候选：优先播放前实时刷新的一次性 token，其次详情页缓存的旧 token
            fresh_tok = self.refresh_share_token(fid, sid, st, info.get("pdir_fid") or "")
            toks = list(dict.fromkeys([t for t in (fresh_tok, info.get("share_fid_token", "")) if t]))
            for tok in toks:
                try:
                    u = self.download_url_direct(fid, tok, sid, st)
                    if u:
                        h = self.headers()
                        h["User-Agent"] = x14_UA_DL
                        # 默认多线程（对齐 jar 解决卡顿）；保留 Cookie 供签名直链鉴权
                        if not x14_should_direct(u, info):
                            ph = x14_play_header(u, h)
                            pu = x14_build_mt_url(u, ph, info.get("thread") or x14_QUARK_THREAD, info.get("chunk"),
                                              refresh=_qk_refresh)
                            return x14_jdumps({"parse": 0, "url": pu, "header": ph, "format": x14_qk_format(info)})
                        # __RAR5_DIRECT_GUARD__ 直出前也探测 RAR5，防 direct=1 绕过屏蔽
                        try:
                            if x14_probe_rar5(u):
                                return x14_jdumps({"parse": 0, "url": "", "error": x14_RAR5_TIP})
                        except Exception:
                            pass
                        return x14_jdumps({"parse": 0, "url": u, "header": h, "format": x14_qk_format(info)})
                except Exception as e:
                    x14_log("夸克无限直链失败(token=%s...)" % tok[:8], str(e)[:120])
            x14_log("夸克无限直链全部失败，回退转存")

        folder = self.create_folder(x14_CACHE_FOLDER)
        new_fid = self.save(info.get("fid"), info.get("share_fid_token", ""),
                            info.get("pdir_fid") or "0", info.get("shareId"),
                            info.get("stoken"), folder)
        url = self.best_url(new_fid, res)
        h = self.headers()
        h["User-Agent"] = x14_UA_DL
        if not x14_should_direct(url, info):
            def _qk_save_refresh(_fid=new_fid, _res=res):
                # 转存后的 fid 稳定，只需重调 file/v2/play 拿新直链。
                try:
                    _u = self.best_url(_fid, _res)
                    if not _u:
                        return ("", {})
                    _h = self.headers()
                    _h["User-Agent"] = x14_UA_DL
                    return (_u, x14_play_header(_u, _h))
                except Exception as _e:
                    x14_log("夸克刷新转存直链失败", str(_e)[:120])
                    return ("", {})
            ph = x14_play_header(url, h)
            pu = x14_build_mt_url(url, ph, info.get("thread") or x14_QUARK_THREAD, info.get("chunk"),
                              refresh=_qk_save_refresh)
            return x14_jdumps({"parse": 0, "url": pu, "header": ph, "format": x14_qk_format(info)})
        # __RAR5_DIRECT_GUARD__ 直出前也探测 RAR5，防 direct=1 绕过屏蔽
        try:
            if x14_probe_rar5(u):
                return x14_jdumps({"parse": 0, "url": "", "error": x14_RAR5_TIP})
        except Exception:
            pass
        return x14_jdumps({"parse": 0, "url": url, "header": h, "format": x14_qk_format(info)})


class x14_UC(object):
    def __init__(self, cookie=""):
        self._cookie = ""
        self._share_token = {}
        self._nolongin_cache = {}
        self._save_dir = None
        if cookie:
            self.set_cookie(cookie)

    def set_cookie(self, ck):
        self._cookie = x14_uc_prune_cookie((ck or "").replace("\r", "").replace("\n", "").strip())
        x14_kv_set("uc_cookie", self._cookie)
        x14_log("UC cookie 长度", len(self._cookie))

    def get_cookie(self):
        if not self._cookie:
            self._cookie = x14_kv_get("uc_cookie", "")
        return self._cookie

    def headers(self, extra=None):
        h = {"User-Agent": x14_UC_UA, "Referer": "https://drive.uc.cn",
             "Content-Type": "application/json",
             "Accept": "application/json, text/plain, */*"}
        ck = self.get_cookie()
        if ck:
            h["Cookie"] = ck
        if extra:
            h.update(extra)
        return h

    def play_headers(self):
        ck = self.get_cookie()
        if not ck:
            return {"Referer": "https://drive.uc.cn/", "User-Agent": x14_UC_UA_PLAY}
        keep = [x.strip() for x in ck.split(";") if any(k in x for k in x14_UC_KEEP)]
        return {"Cookie": "; ".join(keep), "Referer": "https://drive.uc.cn/", "User-Agent": x14_UC_UA_PLAY}

    def _share_api(self, path, data=None, method="post", retry=3):
        url = x14_UC_API + path.lstrip("/")
        for i in range(retry):
            if method == "get":
                r = x14_http(url, headers=self.headers(), timeout=25)
            else:
                r = x14_http(url, method="POST", headers=self.headers(), data=data, timeout=25)
            d = r.json({}) or {}
            if d:
                return d
            time.sleep(0.15)
        return {}

    def _api(self, path, data=None, method="post", retry=3):
        url = x14_UC_API + path.lstrip("/")
        for i in range(retry):
            if method == "get":
                r = x14_http(url, headers=self.headers(), timeout=25)
            else:
                r = x14_http(url, method="POST", headers=self.headers(), data=data, timeout=25)
            if r.code == 401:
                x14_log("UC 登录失效")
                return {}
            sc = r.headers.get("set-cookie") or ""
            m = re.search(r"__puus=([^;]+)", sc)
            if m and self.get_cookie() and "__puus=" in self.get_cookie():
                old = re.search(r"__puus=([^;]+)", self.get_cookie())
                if old and old.group(1) != m.group(1):
                    self.set_cookie(re.sub(r"__puus=[^;]+", "__puus=" + m.group(1), self.get_cookie()))
            d = r.json({}) or {}
            if d:
                return d
            time.sleep(0.15)
        return {}

    def get_share_token(self, share_id, pwd=""):
        if share_id in self._share_token:
            return self._share_token[share_id]
        d = self._share_api("share/sharepage/token?pr=UCBrowser&fr=pc",
                            {"pwd_id": share_id, "passcode": pwd or ""})
        data = d.get("data") or {}
        if data.get("stoken"):
            self._share_token[share_id] = data
            return data
        x14_log("UC token 失败", x14_jdumps(d)[:200])
        return None

    def scan_share(self, share_url):
        sid, pwd = x14_uc_parse_share(share_url)
        if not sid:
            raise RuntimeError("不是有效的 UC 分享链接")
        td = self.get_share_token(sid, pwd)
        if not td:
            raise RuntimeError("UC 分享 token 获取失败（链接失效或需要提取码）")
        stoken = td.get("stoken")
        title = td.get("title") or ""
        videos = []
        queue = ["0"]
        seen = set()
        while queue:
            fid = queue.pop(0)
            if fid in seen:
                continue
            seen.add(fid)
            page = 1
            while True:
                # 关键修复：UC 的 stoken 常含 + / = 等字符，直接拼进 query 会被
                # 当成特殊字符（+ 变空格）导致服务端报「非法 token」→ 目录列表空
                # → detail 解析不出任何视频（表现为「暂无线路数据」）。必须 URL 编码。
                path = ("share/sharepage/detail?pr=UCBrowser&fr=pc&pwd_id=%s&stoken=%s"
                        "&pdir_fid=%s&force=0&_page=%d&_size=100&_sort=file_type:asc,file_name:asc"
                        % (sid, urllib.parse.quote(stoken, safe=""), fid, page))
                d = self._share_api(path, None, "get")
                items = (d.get("data") or {}).get("list") or []
                if not items:
                    break
                for it in items:
                    if it.get("dir") is True:
                        if page == 1:
                            queue.append(it.get("fid"))
                    elif it.get("file") is True or x14_is_video(it.get("file_name") or ""):
                        if not x14_is_video(it.get("file_name") or "") and it.get("obj_category") != "video":
                            continue
                        if int(it.get("size") or 0) < 5 * 1024 * 1024:
                            continue
                        videos.append({
                            "fid": it.get("fid") or "",
                            "file_name": it.get("file_name") or "",
                            "size": it.get("size") or 0,
                            "pdir_fid": it.get("pdir_fid") or "",
                            "shareId": sid,
                            "stoken": stoken,
                            "share_fid_token": it.get("share_fid_token") or "",
                        })
                total = (d.get("metadata") or {}).get("_total") or 0
                if page >= (total + 99) // 100:
                    break
                page += 1
        return (title, videos)

    def no_login_url(self, info):
        """免登录直链（不需要 cookie）"""
        key = "%s|%s" % (info.get("shareId"), info.get("fid"))
        hit = self._nolongin_cache.get(key)
        if hit and time.time() < hit[0]:
            return hit[1]
        stoken = info.get("stoken") or ""
        if not stoken:
            td = self.get_share_token(info.get("shareId"))
            stoken = (td or {}).get("stoken") or ""
        if not stoken:
            return None
        fid_token = info.get("share_fid_token") or ""
        for q in ("pr=UCBrowser&fr=wechat", "pr=UCBrowser&fr=pc"):
            d = self._share_api("file/download?" + q, {
                "fids": [info.get("fid")],
                "fids_token": [fid_token] if fid_token else [],
                "pwd_id": info.get("shareId"),
                "stoken": stoken,
                "speedup_session": "",
            })
            o = d.get("data")
            if isinstance(o, list):
                o = o[0] if o else {}
            dl = (o or {}).get("download_url") or ""
            if dl.startswith("http"):
                res = x14_jdumps({"parse": 0, "url": dl,
                              "header": {"User-Agent": x14_UC_UA, "Referer": dl + "\\ ",
                                         "Accept-Encoding": "identity"}})
                self._nolongin_cache[key] = (time.time() + 60, res)
                return res
        return None

    def list_files(self, pdir_fid="0", page=1, size=200):
        d = self._api("file/sort?%s&uc_param_str=&pdir_fid=%s&_page=%s&_size=%s"
                      "&_fetch_total=1&_fetch_sub_dirs=0&_sort=file_type:asc,file_name:asc"
                      % (x14_UC_PR, pdir_fid, page, size), None, "get")
        return (d.get("data") or {}).get("list") or []

    def _ensure_save_dir(self):
        if self._save_dir:
            return self._save_dir
        for it in self.list_files("0"):
            if it.get("file_name") == x14_UC_SAVE_DIR_NAME:
                self._save_dir = it.get("fid")
                self._api("file/delete?%s&pdir_fid=%s&_page=1&_size=200" % (x14_UC_PR, self._save_dir),
                          {"action_type": 2, "filelist": [self._save_dir], "exclude_fids": []})
                self._save_dir = None
                break
        d = self._api("file?%s" % x14_UC_PR, {"pdir_fid": "0", "file_name": x14_UC_SAVE_DIR_NAME,
                                          "dir_path": "", "dir_init_lock": False})
        if (d.get("data") or {}).get("fid"):
            self._save_dir = d["data"]["fid"]
        return self._save_dir

    def save(self, info):
        d0 = self._ensure_save_dir()
        if not d0:
            return None
        stoken = info.get("stoken")
        if not stoken:
            stoken = (self.get_share_token(info.get("shareId")) or {}).get("stoken")
        if not stoken:
            return None
        d = self._api("share/sharepage/save?%s" % x14_UC_PR, {
            "fid_list": [info.get("fid")],
            "fid_token_list": [info.get("share_fid_token") or ""],
            "to_pdir_fid": d0,
            "pwd_id": info.get("shareId"),
            "stoken": stoken,
            "pdir_fid": "0",
            "scene": "link",
        })
        task = (d.get("data") or {}).get("task_id")
        if not task:
            return None
        for i in range(4):
            t = self._api("task?%s&task_id=%s&retry_index=%d" % (x14_UC_PR, task, i), None, "get")
            fids = ((t.get("data") or {}).get("save_as") or {}).get("save_as_top_fids") or []
            if fids:
                return fids[0]
            time.sleep(0.4)
        return None

    def download_url(self, fid):
        d = self._api("file/download?%s&uc_param_str=" % x14_UC_PR, {"fids": [fid]})
        arr = d.get("data") or []
        if isinstance(arr, dict):
            arr = [arr]
        for x in arr:
            if (x or {}).get("download_url"):
                return x["download_url"]
        return None

    def transcoding(self, fid):
        d = self._api("file/v2/play?%s" % x14_UC_PR, {"fid": fid,
                                                  "resolutions": "normal,low,high,super,2k,4k",
                                                  "supports": "fmp4"})
        nm = {"FOUR_K": "4K", "SUPER": "超清", "HIGH": "高清", "NORMAL": "流畅"}
        out = []
        for v in ((d.get("data") or {}).get("video_list") or []):
            vi = v.get("video_info") or {}
            if vi.get("url"):
                out.append({"url": vi["url"], "name": nm.get(vi.get("resoultion"), vi.get("resoultion")),
                            "w": vi.get("width") or 0})
        out.sort(key=lambda x: -x["w"])
        return out

    def play_from_info(self, info):
        if isinstance(info, str):
            info = x14_jloads(info, {}) or {}
        no = self.no_login_url(info)
        if no:
            return no
        if not self.get_cookie():
            raise RuntimeError("UC：免登录直链拿不到（链接可能失效），本线路需要配置 UC Cookie")
        fid = self.save(info)
        if not fid:
            raise RuntimeError("UC 转存失败（空间不足或 Cookie 失效）")
        raw = self.download_url(fid)
        trans = self.transcoding(fid)
        urls = []
        if raw:
            urls += ["原画", raw]
        for t in trans:
            urls += [t["name"], t["url"]]
        if not urls:
            raise RuntimeError("UC 获取直链失败")
        # __RAR5_DIRECT_GUARD__ 直出前也探测 RAR5，防 direct=1 绕过屏蔽
        try:
            _first_url = urls[1] if len(urls) >= 2 and isinstance(urls[1], str) and urls[1].startswith("http") else ""
            if _first_url and x14_probe_rar5(_first_url):
                return x14_jdumps({"parse": 0, "url": "", "error": x14_RAR5_TIP})
        except Exception:
            pass
        return x14_jdumps({"parse": 0, "url": urls[1] if len(urls) == 2 else urls,
                       "header": self.play_headers()})


class x14_Baidu(object):
    def __init__(self, cookie=""):
        self._cookie = ""
        self._bdclnd = ""
        self._shareid = ""
        self._uk = ""
        self._sekey = ""
        self._fid_map = {}
        self._get_dlink_err = ""
        if cookie:
            self.set_cookie(cookie)

    def set_cookie(self, ck):
        raw = (ck or "").strip()
        # 支持 jar 配置中心的账号 JSON：{"userId":"...","cookie":"BDUSS=...;STOKEN=...",...}
        # 自动提取 cookie 与 userId，严格对齐 jar 的配置读取方式。
        if raw.startswith("{"):
            try:
                obj = x14_jloads(raw, None) or {}
                if isinstance(obj, dict):
                    c = obj.get("cookie") or obj.get("ck") or ""
                    if c:
                        raw = c
                    uid = obj.get("userId") or obj.get("userid") or obj.get("uk") or ""
                    if uid:
                        self._account_userid = str(uid).strip()
                        x14_kv_set("baidu_userid", self._account_userid)
                        x14_log("百度 userId(账号JSON)", self._account_userid)
            except Exception:
                pass
        self._cookie = raw.replace("\r", "").replace("\n", "").strip()
        x14_kv_set("baiducookie", self._cookie)
        x14_log("百度 cookie 长度", len(self._cookie))

    def get_cookie(self):
        if not self._cookie:
            self._cookie = x14_kv_get("baiducookie", "")
        return self._cookie

    def headers(self, extra=None):
        h = {"User-Agent": x14_UA_BD, "Accept": "application/json, text/plain, */*",
             "Cookie": self.get_cookie(), "Referer": "https://pan.baidu.com/",
             "Origin": "https://pan.baidu.com",
             "Content-Type": "application/x-www-form-urlencoded"}
        if extra:
            h.update(extra)
        return h

    def _plain_headers(self):
        return {"User-Agent": x14_UA_BD, "Cookie": self.get_cookie(),
                "Referer": "https://pan.baidu.com", "Origin": "https://pan.baidu.com"}

    def verify_pwd(self, surl, pwd):
        if not pwd:
            return ""
        url = ("https://pan.baidu.com/share/verify?t=%d&surl=%s"
               "&channel=chunlei&web=1&app_id=250528&bdstoken="
               % (int(time.time() * 1000), surl))
        h = self.headers({"Content-Type": "application/x-www-form-urlencoded"})
        r = x14_http(url, method="POST", headers=h,
                 body=urllib.parse.urlencode({"pwd": pwd}))
        d = r.json({}) or {}
        if d.get("errno") == 0:
            return d.get("randsk") or ""
        return ""

    def share_list(self, surl, bdclnd=""):
        h = self.headers({"Cookie": (self.get_cookie() + "; BDCLND=" + bdclnd).strip("; ")})
        url = ("https://pan.baidu.com/share/list?web=5&app_id=250528&desc=1"
               "&showempty=0&page=1&num=100&order=name&shorturl=%s&root=1"
               "&view_mode=1&channel=chunlei&web=1&bdstoken=" % surl)
        d = x14_http(url, headers=h).json({}) or {}
        if d.get("errno") not in (0, None):
            return ("", "", [])
        items = d.get("list") or []
        shareid = str(d.get("share_id") or (items[0].get("share_id", "") if items else "") or "")
        uk = str(d.get("uk") or (items[0].get("uk", "") if items else "") or "")
        return (shareid, uk, items)

    def walk_list(self, shareid, uk, sekey, path="/"):
        h = self.headers({"Cookie": (self.get_cookie() + "; BDCLND=" + sekey).strip("; ")})
        url = ("https://pan.baidu.com/share/list?shareid=%s&uk=%s&sekey=%s"
               "&order=name&desc=1&showempty=0&view_mode=1&web=1&page=1&num=1000"
               "&dir=%s&channel=chunlei&web=1&app_id=250528&bdstoken="
               % (shareid, uk, urllib.parse.quote(sekey or ""), urllib.parse.quote(path)))
        d = x14_http(url, headers=h).json({}) or {}
        return d.get("list") or []

    def get_dlink(self, fid, shareid, uk, sekey):
        """CWP jar「百度无限」链路 getVideoUrl：share/list 签名直取 dlink，不转存、不删副本。"""
        self._get_dlink_err = ""
        try:
            ck = self.get_cookie()
            bduss = x14_userid(ck)
            # 对齐 jar: l()=r('userId') 是账号 userId，拿不到为空串；
            # 绝不能用 BDUSS 兜底（BDUSS 当 userId 会让签名必错、share/list 无 dlink）。
            uid = self._get_userid() or ""
            t = str(int(time.time() * 1000))
            # rand = sha1(sha1(BDUSS) + userId + SALT_A + time + SALT_C)
            rand = x14_sha1(x14_sha1(bduss) + uid + x14_SALT_A + t + x14_SALT_C)
            devuid = urllib.parse.quote(x14_SALT_B, safe="")
            url = ("https://pan.baidu.com/share/list?shareid=%s&uk=%s&fid=%s&sekey=%s"
                   "&origin=dlna&devuid=%s&clienttype=1&channel=%s"
                   "&version=13.37.3&time=%s&rand=%s"
                   % (shareid, uk, fid, sekey or "",
                      devuid, x14_BD_CHANNEL, t, rand))
            h = self._plain_headers()
            d = x14_http(url, headers=h).json({}) or {}
            lst = d.get("list") or []
            dlink = (lst[0].get("dlink") if lst else "") or ""
            if not dlink:
                self._get_dlink_err = "百度 share/list 无 dlink（errno=%s,%s）" % (d.get("errno"), d.get("err_msg") or d.get("show_msg") or "")
                x14_log("百度 share/list 失败", "errno=%s" % d.get("errno"), "uid=%s" % uid, "fid=%s" % fid)
                return ""
            # 对齐 jar 的 k.b.b()：不跟随重定向，读 Location 作为真实直链
            return self._resolve_dlink(dlink)
        except Exception as e:
            x14_log("百度 get_dlink 失败", str(e)[:120])
            self._get_dlink_err = str(e)[:120]
            return ""

    def _resolve_dlink(self, dlink, sekey=""):
        try:
            h = self._plain_headers()
            r = x14_http(dlink, headers=h, raw=True, retry=0, allow_redirects=False)
            loc = r.headers.get("location") or r.headers.get("Location") or ""
            if loc.startswith("http"):
                return loc
            return dlink
        except Exception:
            return dlink

    def _get_userid(self):
        """严格对齐 jar 的 l() = r(\"userId\")：只读配置里的 userId。

        重要：jar 的 userId 来自配置中心登录结果（形如 {\"userId\":\"6967755751\",...}），
        它不是百度 uk，也不是 BDUSS。签名 rand = sha1(sha1(BDUSS)+userId+SALT_A+time+SALT_C)
        必须用这个 userId，实测填错(空串/uk)会得到 errno=K8001，填对则 errno=K0。
        绝不能再用 gettemplatevariable 实时抓 uk 当 userId（那是错的，正是之前播放失败的根源）。
        """
        if getattr(self, "_userid", ""):
            return self._userid
        v = x14_kv_get("baidu_userid", "") or x14_kv_get("baiduUserId", "") or x14_kv_get("userId", "")
        if v:
            self._userid = str(v).strip()
            return self._userid
        # 兜底：尝试从 Cookie 所在账号 JSON 里已缓存的 userId（set_cookie 时解析）
        acc = getattr(self, "_account_userid", "")
        if acc:
            self._userid = acc
            return self._userid
        return ""

    def scan_share(self, share_url, max_depth=3):
        info = x14_bd_parse_share(share_url)
        if not info:
            raise RuntimeError("不是有效的百度分享链接（需要 pan.baidu.com/s/1xxx 格式）")
        surl, pwd = info
        if not self.get_cookie():
            raise RuntimeError("未配置百度 Cookie（BDUSS），请在配置 ext 的 baiduck 里填")
        sekey = self.verify_pwd(surl, pwd) if pwd else ""
        shareid, uk, root_items = self.share_list(surl, sekey)
        if not shareid or not uk:
            shareid, uk, root_items = self.share_list(surl, "")
        if not shareid or not uk:
            raise RuntimeError("百度分享解析失败（链接失效/提取码错误/账号被风控需验证）")
        self._shareid, self._uk, self._sekey = shareid, uk, sekey
        videos = []
        queue = [("/", 0)]
        seen = set()
        while queue and len(seen) < 500:
            path, depth = queue.pop(0)
            if path in seen:
                continue
            seen.add(path)
            items = root_items if path == "/" and not seen.__len__() > 1 else self.walk_list(shareid, uk, sekey, path)
            for it in items:
                is_dir = it.get("isdir") in (1, "1", True)
                if is_dir:
                    if depth < max_depth:
                        queue.append((it.get("path") or path, depth + 1))
                else:
                    fname = it.get("filename") or ""
                    if not fname:
                        p = it.get("path") or ""
                        fname = p.rsplit("/", 1)[-1] if p else ""
                    if not x14_is_video_or_music(fname, it.get("size") or 0):
                        continue
                    fid = str(it.get("fs_id") or it.get("fid") or "")
                    videos.append({
                        "fid": fid,
                        "file_name": fname,
                        "size": it.get("size") or 0,
                        "shareId": shareid, "uk": uk, "sekey": sekey,
                    })
                    self._fid_map[fid] = (shareid, uk, sekey)
        if not videos:
            raise RuntimeError("百度：没解析出可播放的视频（可能提取码错误或需登录）")
        return ("", videos)

    def play_from_info(self, info, resolution=None):
        if isinstance(info, str):
            info = x14_jloads(info, {}) or {}
        fid = info.get("fid") or ""
        shareid = info.get("shareId") or self._shareid
        uk = info.get("uk") or self._uk
        sekey = info.get("sekey") if "sekey" in info else self._sekey
        url = self.get_dlink(fid, shareid, uk, sekey)
        if not url:
            reason = getattr(self, "_get_dlink_err", "") or "Cookie 失效或文件已被清理"
            raise RuntimeError("百度：%s" % reason)
        h = self._plain_headers()  # 保留百度 UA + Cookie + Referer，dlink 鉴权必需（BDUSS/STOKEN/BTOKEN）
        # 断流优化(实测)：并发 16→8、单片 512→1024，请求压力降到约 1/4；配合分片退避重试自愈
        # 走 GO 代理时对齐 jar c.c：header 用 JSON 字符串（GO 代理从 URL 参数里解析）；
        # GO 不在线（OK影视 5.1.6）直出裸 dlink 时 header 用 dict（与 UC/夸克一致，
        # 播放器按 dict 应用鉴权头；直链时传 JSON 字符串会被忽略导致 403）。
        if not x14_should_direct(url, info):
            def _bd_refresh(_fid=fid, _sid=shareid, _uk=uk, _sk=sekey):
                # 直链过期(401/403/410/412)时本地代理调它重调 share/list 签名取新 dlink。
                try:
                    _u = self.get_dlink(_fid, _sid, _uk, _sk)
                    if not _u:
                        return ("", {})
                    return (_u, self._plain_headers())
                except Exception as _e:
                    x14_log("百度刷新直链失败", str(_e)[:120])
                    return ("", {})
            play_url = x14_build_mt_url(url, h, info.get("thread") or 8,
                                    info.get("chunk") or 1024, refresh=_bd_refresh)
            # GO 在线：header 走 GO URL 参数里的 JSON 字符串（对齐 jar）；
            # 本地代理：header 已在代理侧注册，播放器侧用 dict（JSON 字符串会被忽略致 403）。
            hdr = x14_jdumps(h) if play_url.startswith(x14_GO_BASE) else h
        else:
            play_url = url
            hdr = h
        return x14_jdumps({"parse": 0, "url": play_url,
                       "format": "application/octet-stream",
                       "header": hdr})


class x14_Thunder(object):
    """迅雷云盘驱动：严格复刻 jar X.java 的签名/取链链路。"""

    def __init__(self, config=None):
        self._cfg = {}
        self._token_resp = {}
        self._device_id = ""
        self._caps = {}          # action -> (expire_ms, token)
        self._last_err = ""
        self._title = ""
        self._load_config(config)

    # ---------- 登录态 ----------
    def _load_config(self, config=None):
        raw = config
        if raw is None:
            raw = (x14_kv_get("xunleiconfig", "") or x14_read_local_file("xunlei.txt") or "")
        if isinstance(raw, dict):
            self._cfg = raw
        elif isinstance(raw, str) and raw.strip():
            s = raw.strip()
            if s.startswith("{"):
                try:
                    self._cfg = x14_jloads(s, {}) or {}
                except Exception:
                    self._cfg = {}
            else:
                txt = x14_read_local_file(s)
                if txt:
                    try:
                        self._cfg = x14_jloads(txt.strip(), {}) or {}
                    except Exception:
                        self._cfg = {}
        # ★ 先解析登录 token，再决定 device_id。顺序关键：扫码扁平凭据缺 deviceid，
        #   必须先拿到 token 才能派生稳定设备号，否则会被误判成游客→随机 device_id。
        #   支持三种凭据形态：jar 的 token_resp / token 字符串 / 扫码扁平 access_token。
        self._token_resp = self._cfg.get("token_resp") or self._cfg.get("token") or {}
        if (not self._token_resp) and self._cfg.get("access_token"):
            self._token_resp = self._cfg
        if isinstance(self._token_resp, str):
            try:
                self._token_resp = x14_jloads(self._token_resp, {}) or {}
            except Exception:
                self._token_resp = {}
        if not isinstance(self._token_resp, dict):
            self._token_resp = {}
        # 扁平 token 规范化写回 cfg：提升成标准 token_resp 结构，
        # 供 _save_config 持久化 → 凭据字段补全（下次读就是完整的 jar 格式）。
        if self._token_resp.get("access_token"):
            self._cfg["token_resp"] = self._token_resp

        self._device_id = self._cfg.get("deviceid") or ""
        self._guest = False
        if not self._device_id:
            if self._token_resp.get("access_token"):
                # 有登录态但缺 deviceid（扫码扁平凭据）：从账号 sub 派生一个稳定的
                # 32 位 device_id，避免退化成游客随机号。captcha 签名里的 device_id
                # 只是本地设备标识，与 token 无强绑定，保持稳定即可。写回 cfg 一并持久化。
                try:
                    _seed = str(self._token_resp.get("sub") or self._token_resp.get("user_id")
                                or self._token_resp.get("access_token") or "")
                    self._device_id = hashlib.md5(("xl_" + _seed).encode("utf-8")).hexdigest()
                    self._cfg["deviceid"] = self._device_id
                except Exception:
                    self._device_id = uuid.uuid4().hex
            else:
                # 游客(device_id)免登录列目录：无配置时生成持久化的随机 device_id，
                # 使 captcha 签名可用 → scan_share 能列出剧集 → 详情页显示迅雷线路。
                self._guest = True
                self._device_id = x14_kv_get("xl_guest_deviceid", "") or ""
                if not self._device_id:
                    try:
                        self._device_id = uuid.uuid4().hex
                        x14_kv_set("xl_guest_deviceid", self._device_id)
                    except Exception:
                        self._device_id = uuid.uuid4().hex

    def _save_config(self):
        try:
            x14_kv_set("xunleiconfig", x14_jdumps(self._cfg))
        except Exception:
            pass

    def _access_token(self):
        return (self._token_resp.get("access_token") or "")

    # ---------- 扫码登录（OAuth 设备码流程，移植 jar，免验证） ----------
    # 原理：POST /v1/auth/device/code 拿 device_code + 二维码链接 → 用户手机扫码授权
    #       → POST /v1/auth/token (grant_type=device_code) 轮询拿 access_token。
    # 全程不需要账号密码、不需要短信验证。client_id 与脚本现有扫码登录一致。
    _QR_UA = ("ANDROID-com.xunlei.downloadprovider/25.0.6.30 netWorkType/WIFI appid/40 "
              "deviceName/Xiaomi_M2004j7ac deviceModel/M2004J7AC OSVersion/12 "
              "protocolVersion/301 platformVersion/10 sdkVersion/513006 "
              "Oauth2Client/0.9 (Linux 4_14_186-g844fd19c60e0) (JAVA 0)")
    _QR_CLIENT_ID = "XW-G4v1H72tgfJym"        # 申请设备码专用 client_id（jar 实测）
    _QR_TOKEN_CLIENT_ID = "Xp6vsxz_7IYVw2BB"  # 换 token 用（= _XL_CLIENT_ID）
    _QR_GRANT = "urn:ietf:params:oauth:grant-type:device_code"

    def qr_start(self):
        """生成扫码登录设备码，返回 {qr_url, verify_url, expires_in}。device_code 存 kv。"""
        url = "https://xluser-ssl.xunlei.com/v1/auth/device/code"
        h = {"User-Agent": self._QR_UA, "Content-Type": "application/json; charset=utf-8"}
        body = {"client_id": self._QR_CLIENT_ID, "scope": ""}
        try:
            d = x14_http(url, method="POST", headers=h, data=body, timeout=20).json({}) or {}
        except Exception as e:
            self._last_err = "迅雷扫码：获取设备码失败 %s" % str(e)[:100]
            return {}
        dc = d.get("device_code") or ""
        if not dc:
            self._last_err = "迅雷扫码：获取设备码失败 %s" % str(
                d.get("error_description") or d.get("error") or d)[:120]
            return {}
        verify = (d.get("verification_uri_complete") or d.get("verification_url")
                  or "https://i.xunlei.com/center/account/personal/qrcode-login/")
        short = d.get("short_uri_complete") or ""
        try:
            x14_kv_set("xunlei_qr_device_code", dc)
            x14_kv_set("xunlei_qr_ts", str(int(time.time())))
            x14_kv_set("xunlei_qr_url", verify)
            if short:
                x14_kv_set("xunlei_qr_short_url", short)
            try:
                x14_kv_set("xunlei_qr_user_code", d.get("user_code") or "")
            except Exception:
                pass
        except Exception:
            pass
        return {"qr_url": verify, "short_url": short,
                "expires_in": int(d.get("expires_in") or 120),
                "interval": int(d.get("interval") or 2), "user_code": d.get("user_code") or ""}

    def qr_check(self):
        """轮询一次：device_code → token。成功注入登录态返回 True；
        等待授权返回 'pending'；失败返回 False（错误在 _last_err）。"""
        try:
            dc = x14_kv_get("xunlei_qr_device_code", "")
        except Exception:
            dc = ""
        if not dc:
            self._last_err = "迅雷扫码：设备码不存在，请先生成二维码"
            return False
        url = "https://xluser-ssl.xunlei.com/v1/auth/token"
        h = {"User-Agent": self._QR_UA, "Content-Type": "application/json; charset=utf-8"}
        body = {"client_id": self._QR_TOKEN_CLIENT_ID, "device_code": dc,
                "grant_type": self._QR_GRANT}
        try:
            d = x14_http(url, method="POST", headers=h, data=body, timeout=20).json({}) or {}
        except Exception as e:
            self._last_err = "迅雷扫码：换 token 失败 %s" % str(e)[:100]
            return False
        if d.get("access_token"):
            tok = d
            self._token_resp = {
                "access_token": tok.get("access_token") or "",
                "refresh_token": tok.get("refresh_token") or "",
                "token_type": tok.get("token_type") or "Bearer",
                "expires_in": tok.get("expires_in") or 0,
                "expires_ts": int(time.time()),
                "sub": str(tok.get("sub") or tok.get("user_id") or ""),
                "user_id": str(tok.get("user_id") or ""),
            }
            self._guest = False
            self._cfg["token_resp"] = self._token_resp
            self._save_config()
            try:
                x14_kv_set("xunlei_live", x14_jdumps(self._token_resp))
                # 扫码登录成功：把所有二维码相关 kv 一次性清空，并打上"已扫码登录"标记。
                # 关键：只清 device_code 不够——海报生成逻辑发现 device_code 为空会
                # 误判成"还没生成过码"而重新生成一张，导致扫码后框框一直留在首页。
                for _k in ("xunlei_qr_device_code", "xunlei_qr_url",
                           "xunlei_qr_short_url", "xunlei_qr_ts"):
                    x14_kv_set(_k, "")
                x14_kv_set("xunlei_qr_logged", "1")
            except Exception:
                pass
            x14_log("迅雷扫码登录成功", "token长度", len(self._token_resp["access_token"]))
            return True
        if d.get("error") in ("authorization_pending", "slow_down") or int(d.get("error_code") or 0) == 4050:
            return "pending"
        self._last_err = "迅雷扫码：%s" % str(
            d.get("error_description") or d.get("error") or d)[:140]
        return False


    def _auth(self):
        t = self._access_token()
        return ("Bearer " + t) if t else ""

    # ---------- 请求头（对齐 jar o()/r()） ----------
    def _headers(self, auth=True, captcha=None):
        h = {
            "User-Agent": x14_XL_UA,
            "Referer": "https://pan.xunlei.com/",
            "Origin": "https://pan.xunlei.com",
            "X-Client-Id": x14_XL_CLIENT_ID,
        }
        if self._device_id:
            h["X-Device-Id"] = self._device_id
        if auth and self._auth():
            h["Authorization"] = self._auth()
        if captcha:
            h["x-captcha-token"] = captcha
        return h

    # ---------- token 自动续期（对齐 jar P()，多来源回退） ----------
    def refresh_token(self):
        """自动续期：当前 token 优先；失败时回退到历史续期缓存（xunlei_live），
        解决 ext 旧配置过期后把缓存覆盖、导致"打开即播"失效的问题。"""
        try:
            now = int(time.time())

            def _not_expired(tr):
                exp = int(tr.get("expires_end") or 0)
                if exp > 10 ** 12:
                    exp //= 1000
                if not exp:
                    ei = int(tr.get("expires_in") or 0)
                    issued = int(tr.get("expires_ts") or tr.get("issue_at") or tr.get("timestamp") or 0)
                    if issued > 10 ** 12:
                        issued //= 1000
                    if ei and issued:
                        exp = issued + ei
                # 对齐 jar：提前 1800 秒(30分钟)续期，避免临界过期
                return bool(exp and now < exp - 1800)

            # 候选来源：当前内存 → 独立续期缓存(不会被 ext 覆盖) → 常规配置缓存
            cands = []
            cur = self._token_resp or {}
            if cur.get("refresh_token"):
                cands.append(cur)
            for _key in ("xunlei_live", "xunleiconfig"):
                try:
                    _raw = x14_kv_get(_key, "")
                    if not _raw:
                        continue
                    _obj = x14_jloads(_raw, {}) or {}
                except Exception:
                    continue
                _tr = _obj.get("token_resp") or _obj
                if isinstance(_tr, dict) and _tr.get("refresh_token"):
                    cands.append(_tr)
            seen, uniq = set(), []
            for _tr in cands:
                _rt = _tr.get("refresh_token")
                if _rt in seen:
                    continue
                seen.add(_rt)
                uniq.append(_tr)

            # 1) 任一来源未过期 → 直接采用（无需网络请求）
            for _tr in uniq:
                if _not_expired(_tr):
                    if _tr is not cur:
                        self._token_resp = _tr
                        self._cfg["token_resp"] = _tr
                    return True

            # 2) 全部过期 → 逐个用各自的 refresh_token 续期，直到成功
            last_err = ""
            for _tr in uniq:
                rt = _tr.get("refresh_token") or ""
                if not rt:
                    continue
                body = {"client_id": x14_XL_CLIENT_ID, "grant_type": "refresh_token",
                        "refresh_token": rt}
                try:
                    d = x14_http("https://xluser-ssl.xunlei.com/v1/auth/token",
                             method="POST", headers=self._headers(auth=False),
                             data=body, timeout=15).json({}) or {}
                except Exception as _e:
                    last_err = str(_e)[:120]
                    continue
                if d.get("error") or not d.get("access_token"):
                    last_err = str(d.get("error_description") or d.get("error") or "")[:120]
                    continue
                self._token_resp = d
                self._cfg["token_resp"] = d
                # 关键：写独立缓存，滚动保存续期后的新 refresh_token。
                # init() 每次用 ext 覆盖的是 xunleiconfig，这里不受影响，
                # 于是 ext 过期后仍能从 xunlei_live 拿到有效的续期钥匙。
                try:
                    x14_kv_set("xunlei_live", x14_jdumps(d))
                except Exception:
                    pass
                self._save_config()
                x14_log("迅雷 token 自动续期成功")
                return True

            self._last_err = "迅雷：token 与续期缓存均已失效，请用新版 xunlei.txt 重新扫码登录"
            x14_log("迅雷 token 刷新失败", last_err[:120])
            return False
        except Exception as e:
            self._last_err = "迅雷 token 刷新异常：%s" % str(e)[:100]
            return False

    def _fallback_guest(self):
        """登录 token 失效且续期失败时切游客模式。

        实测：迅雷游客（无 Authorization）同样能列目录并取直链，而带着失效
        access_token 请求时 share/detail 直接返回空 → 详情「搜出资源但没数据」。
        故续期失败必须清掉失效 token、回退游客，保证详情页仍能出剧集。
        """
        self._token_resp = {}
        self._guest = True
        try:
            self._cfg.pop("token_resp", None)
            self._cfg.pop("token", None)
        except Exception:
            pass
        self._caps = {}
        self._last_err = ""
        if not self._device_id:
            self._device_id = x14_kv_get("xl_guest_deviceid", "") or uuid.uuid4().hex
            x14_kv_set("xl_guest_deviceid", self._device_id)
        x14_log("迅雷 token 失效，已回退游客模式列目录")

    # ---------- captcha 签名（对齐 jar i() + I.a() + C0182a.a()） ----------
    def _sign(self, action):
        ts = str(int(time.time() * 1000))
        # C0182a.a(client_id) 恒等；随后 append version + package + device_id + timestamp
        sb = x14_XL_CLIENT_ID + x14_XL_VERSION + x14_XL_PACKAGE + (self._device_id or "") + ts
        for salt in x14_XL_SALTS:
            sb = hashlib.md5((sb + salt).encode("utf-8")).hexdigest().lower()
        meta = {
            "captcha_sign": "1." + sb,
            "client_version": x14_XL_VERSION,
            "package_name": x14_XL_PACKAGE,
            "timestamp": ts,
            "user_id": str(self._token_resp.get("sub") or ""),
        }
        return {"action": action, "client_id": x14_XL_CLIENT_ID,
                "device_id": self._device_id or "", "meta": meta}

    # ---------- captcha-token（对齐 jar l(JSONObject)） ----------
    def _captcha(self, action):
        now = int(time.time() * 1000)
        hit = self._caps.get(action)
        if hit and hit[0] > now:
            return hit[1]
        d = x14_http("https://xluser-ssl.xunlei.com/v1/shield/captcha/init",
                 method="POST", headers=self._headers(auth=True),
                 data=self._sign(action), timeout=15).json({}) or {}
        ct = d.get("captcha_token") or ""
        if not ct:
            self._last_err = "迅雷：captcha_token 获取失败 %s" % str(d.get("error_description") or d.get("error") or "")[:80]
            return ""
        ttl = max(0, int(d.get("expires_in") or 300) - 30) * 1000 + now
        self._caps[action] = (ttl, ct)
        return ct

    # ---------- 列目录（对齐 jar G() share/detail） ----------
    def scan_share(self, share_url, max_depth=4):
        sid, pwd = x14_xl_extract_share(share_url)
        if not sid:
            raise RuntimeError("迅雷：识别不出 share_id（%s）" % str(share_url)[:60])
        # 总是检查 token 有效期（内部未到期会快速返回），修复"有 token 但已过期不刷新"
        # 续期失败(失效 token)必须回退游客：带失效 token 列目录会返回空 → 详情没数据
        if not self.refresh_token() and self._token_resp:
            self._fallback_guest()
        cap = self._captcha("GET:/drive/v1/share/detail")
        if not cap:
            raise RuntimeError(self._last_err or "迅雷：拿不到 captcha_token")
        videos = []
        seen = set()
        # 提取码必须先经 /drive/v1/share 换成加密 pass_code_token 才能用于列目录，
        # 直接传明文会报 "crypto/cipher: input not full blocks"。无密码分享留空即可。
        pct = self._pass_code_token(sid, pwd) if pwd else ""
        pwd_token = urllib.parse.quote(pct or "")

        def _walk(parent_id, page_token, depth):
            if depth > max_depth:
                return
            url = ("https://api-pan.xunlei.com/drive/v1/share/detail?limit=100"
                   "&thumbnail_size=SIZE_LARGE&share_id=%s&parent_id=%s"
                   "&page_token=%s&pass_code_token=%s"
                   % (sid, urllib.parse.quote(parent_id or ""),
                      urllib.parse.quote(page_token or ""), pwd_token))
            d = x14_http(url, headers=self._headers(auth=True, captcha=cap), timeout=20).json({}) or {}
            if d.get("error"):
                self._last_err = "迅雷 share/detail：%s" % str(d.get("error_description") or d.get("error"))[:100]
                x14_log("迅雷 share/detail 失败", self._last_err)
                return
            for it in (d.get("file_list") or d.get("files") or []):
                fid = str(it.get("file_id") or it.get("id") or "")
                name = it.get("name") or it.get("file_name") or ""
                if not fid:
                    continue
                kind = str(it.get("kind") or "")
                is_dir = bool(it.get("is_dir") or it.get("file_type") == "folder"
                              or "folder" in kind.lower())
                if is_dir:
                    _walk(fid, "", depth + 1)
                    continue
                if fid in seen:
                    continue
                seen.add(fid)
                size = it.get("size") or it.get("file_size") or 0
                if x14_is_video(name):
                    videos.append({"file_id": fid, "file_name": name, "size": size,
                                   "share_id": sid, "pass_code": pwd})
            next_pt = d.get("next_page_token") or ""
            if next_pt:
                _walk(parent_id, next_pt, depth)

        _walk("", "", 0)
        videos = x14_sort_video_list(videos)
        return (self._title or "迅雷云盘视频"), videos

    # ---------- 直链（对齐 jar q()->v()->u()->z()） ----------
    def _pass_code_token(self, sid, pwd):
        """s()：share 密码换 pass_code_token。"""
        cap = self._captcha("GET:/drive/v1/share")
        url = ("https://api-pan.xunlei.com/drive/v1/share?limit=100"
               "&thumbnail_size=SIZE_LARGE&share_id=%s&parent_id=&page_token=&pass_code=%s"
               % (urllib.parse.quote(sid), urllib.parse.quote(pwd or "")))
        d = x14_http(url, headers=self._headers(auth=True, captcha=cap), timeout=20).json({}) or {}
        return d.get("pass_code_token") or ""

    def get_direct_url(self, info):
        """py 自算直链：share/restore -> 轮询 tasks -> web_content_link。"""
        fid = info.get("file_id") or info.get("fid") or ""
        sid = info.get("share_id") or info.get("shareId") or ""
        pwd = info.get("pass_code") or info.get("passcode") or ""
        if not fid or not sid:
            return ""
        # 总是检查 token 有效期（内部未到期会快速返回），修复"有 token 但已过期不刷新"
        self.refresh_token()
        try:
            pct = self._pass_code_token(sid, pwd)
            cap = self._captcha("POST:/drive/v1/share/restore")
            restore = {
                "pass_code_token": pct, "share_id": sid,
                "file_ids": [fid], "parent_id": "", "specify_parent_id": True,
                "params": {"trace_file_ids": fid}, "ancestor_ids": [],
            }
            d = x14_http("https://api-pan.xunlei.com/drive/v1/share/restore",
                     method="POST", headers=self._headers(auth=True, captcha=cap),
                     data=restore, timeout=20).json({}) or {}
            if d.get("error"):
                self._last_err = "迅雷 restore：%s" % str(d.get("error_description") or d.get("error"))[:100]
                return ""
            # 实测：restore 响应直接带 restore_task_id + params.trace_file_ids（原file_id->转存后file_id映射）
            # 例: {"restore_status":"RESTORE_COMPLETE","restore_task_id":"VP7x_...",
            #      "params":{"trace_file_ids":"{\"原fid\":\"新fid\"}"}}
            task_id = str(d.get("restore_task_id") or d.get("task_id")
                          or (d.get("tasks") or [{}])[0].get("task_id") or "")
            real_fid = ""
            try:
                tf = (d.get("params") or {}).get("trace_file_ids")
                if isinstance(tf, str):
                    tf = x14_jloads(tf, {}) or {}
                if isinstance(tf, dict):
                    real_fid = str(tf.get(fid) or "")
                    if not real_fid and tf:
                        real_fid = str(list(tf.values())[0])
            except Exception:
                pass
            # 兜底：restore 没直接给映射时，轮询 tasks 到 COMPLETE 再取 trace_file_ids（对齐 jar u()）
            if not real_fid and task_id:
                for _ in range(50):
                    cap2 = self._captcha("GET:/drive/v1/tasks/" + task_id)
                    t = x14_http("https://api-pan.xunlei.com/drive/v1/tasks/" + task_id,
                             headers=self._headers(auth=True, captcha=cap2), timeout=20).json({}) or {}
                    phase = str(t.get("phase") or "")
                    try:
                        tf2 = (t.get("params") or {}).get("trace_file_ids")
                        if isinstance(tf2, str):
                            tf2 = x14_jloads(tf2, {}) or {}
                        if isinstance(tf2, dict) and tf2:
                            real_fid = str(tf2.get(fid) or list(tf2.values())[0])
                    except Exception:
                        pass
                    if real_fid or phase.upper() == "PHASE_TYPE_COMPLETE":
                        break
                    if "FAIL" in phase.upper() or "ERROR" in phase.upper():
                        break
                    time.sleep(0.2)
            if not real_fid:
                self._last_err = "迅雷：restore 未返回真实文件 id"
                return ""
            # z()/F()：files/{id}?usage=PLAY 拿 web_content_link
            cap3 = self._captcha("GET:/drive/v1/files/" + real_fid)
            f = x14_http("https://api-pan.xunlei.com/drive/v1/files/%s?_magic=2021&usage=PLAY&thumbnail_size=SIZE_LARGE" % real_fid,
                     headers=self._headers(auth=True, captcha=cap3), timeout=20).json({}) or {}
            if f.get("error"):
                return ""
            link = f.get("web_content_link") or ""
            if link:
                self._delete_task(real_fid)   # 删掉转存副本，对齐 jar j()
            return link
        except Exception as e:
            x14_log("迅雷自算直链失败", str(e)[:120])
            return ""

    def _delete_task(self, task_id):
        """对齐 jar j()：取链成功后删掉转存副本，不留痕。"""
        try:
            cap = self._captcha("POST:/drive/v1/files:batchDelete")
            x14_http("https://api-pan.xunlei.com/drive/v1/files:batchDelete",
                 method="POST", headers=self._headers(auth=True, captcha=cap),
                 data={"ids": [task_id]}, timeout=12)
        except Exception:
            pass

    def _apk_proxy_url(self, info):
        """回退路：借 APK 内置 jar 的 do=pan 代理接口出直链（OK影视/臻品有 jar 时可用）。"""
        try:
            proxy_base = x14_apk_proxy_base()
            if not proxy_base:
                return ""
            fid = info.get("file_id") or info.get("fid") or ""
            sid = info.get("share_id") or info.get("shareId") or ""
            kwargs = {"do": "pan", "site": "xunlei", "fid": fid, "share_id": sid,
                      "pass_code": info.get("pass_code") or ""}
            return proxy_base + "?" + urllib.parse.urlencode(kwargs)
        except Exception:
            return ""

    def play_from_info(self, info):
        if isinstance(info, str):
            info = x14_jloads(info, {}) or {}
        info = info or {}
        self._title = info.get("vod_name") or ""
        # 龙龙不扫码：登录态只读自多多扫码写入的共享缓存。
        # 内存无 token 时，直接从共享 kv 提取 token_resp 注入实例（不依赖续期网络请求），
        # 这是"只读多多数据"的核心——只要多多扫过码，这里一定能读到。
        if not self._access_token():
            try:
                _tok = x14_shared_login_token()
                if _tok and _tok.get("access_token"):
                    self._token_resp = _tok
                    self._guest = False
            except Exception:
                pass
        if not self._access_token():
            return x14_jdumps({"parse": 0, "url": "",
                           "error": "迅雷未登录：请先在【多多】插件首页扫码登录迅雷，登录态会自动共享；"
                                    "或在网盘ck.json配置xunleick，然后回来点本集播放"})
        # 双路：py 自算直链优先，失败回退 APK 代理接口
        url = self.get_direct_url(info)
        kind = "py自算"
        if not url:
            url = self._apk_proxy_url(info)
            kind = "APK代理回退"
        if not url:
            raise RuntimeError(self._last_err or "迅雷：直链解析失败（自算与代理均未取到）")
        h = self._headers(auth=False)
        if not x14_should_direct(url, info):
            def _xl_refresh(_info=dict(info)):
                try:
                    u = self.get_direct_url(_info)
                    return (u, self._headers(auth=False)) if u else ("", {})
                except Exception:
                    return ("", {})
            play_url = x14_build_mt_url(url, h, info.get("thread") or 10,
                                    info.get("chunk") or 1024, refresh=_xl_refresh)
            hdr = x14_jdumps(h) if play_url.startswith(x14_GO_BASE) else h
        else:
            play_url = url
            hdr = h
        x14_log("迅雷直链", kind, play_url[:100])
        return x14_jdumps({"parse": 0, "url": play_url,
                       "format": "application/octet-stream", "header": hdr})


class X14Spider(_BaseSpider):
    def __init__(self):
        try:
            super(X14Spider, self).__init__()
        except Exception:
            pass
        self._ext = {}

    def getName(self):
        return "Pomo4K (pomo.mom)"

    def init(self, extend=""):
        try:
            super(X14Spider, self).init(extend)
        except Exception:
            pass
        ext = {}
        try:
            if isinstance(extend, dict):
                ext = extend
            elif isinstance(extend, str) and extend.strip():
                s = extend.strip()
                if s.startswith("{"):
                    ext = x14_jloads(s, {}) or {}
                elif s.startswith(("http://", "https://", "./", "../", "/")) or s.endswith((".json", ".txt")):
                    ext = x14_jloads(x14_read_ext_value(s), {}) or {}
        except Exception:
            ext = {}
        self._ext = ext if isinstance(ext, dict) else {}
        try:
            x14_set_proxy_mode(self._ext.get("proxy_mode") or self._ext.get("pan_proxy"))
        except Exception:
            pass
        try:
            e = self._ext
            x14_mt_config(thread=e.get("mt_thread") or e.get("thread"),
                      chunk=e.get("mt_chunk") or e.get("chunk") or e.get("chunksize"),
                      timeout=e.get("mt_timeout"),
                      max_block=e.get("mt_max_block") or e.get("max_block"),
                      direct=e.get("mt_direct") or e.get("direct"),
                      no_infinite=e.get("no_infinite") or e.get("mt_no_infinite"),
                      stream=e.get("mt_stream") or e.get("stream"))
            x14_set_quark_thread(e.get("quark_thread") or e.get("quarkThread"))
        except Exception:
            pass
        try:
            x14_init(self._ext)
        except Exception:
            pass
        return self

    def fetch(self, url, timeout=10):
        return x14_http(url, timeout=timeout)

    def homeContent(self, filter):
        return x14_jd(x14_home(filter))

    def homeVideoContent(self):
        return x14_homeVod()

    def categoryContent(self, tid, pg, filter, extend):
        return x14_jd(x14_category(tid, pg, filter, extend))

    def searchContent(self, key, quick, pg="1"):
        return x14_jd(x14_search(key, quick, pg))

    def detailContent(self, ids):
        return x14_jd(x14_detail(ids[0] if isinstance(ids, (list, tuple)) and ids else ids))

    def playerContent(self, flag, id, vipFlags):
        return x14_jd(x14_play(flag, id, vipFlags))

    def localProxy(self, params=None):
        return x14_proxy(params)

    def proxy(self, params=None):
        return x14_proxy(params)

    def isVideoFormat(self, url):
        return False

    def manualVideoCheck(self):
        return False

    def destroy(self):
        pass


# ======================================================================
# 模块：AzSpider（由 tvtool 合并，来源：河豚）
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
    import requests
except Exception:
    requests = _REQ_SHIM
try:
    import time
except Exception:
    time = None
try:
    from Crypto.Util.Padding import unpad
except Exception:
    unpad = _pure_unpad
try:
    import uuid
except Exception:
    uuid = None


class AzSpider(_BaseSpider):
    CONFIG = {
        "appName": "河豚",
        "publicKey": "MIGfMA0GCSqGSIb3DQEBAQUAA4GNADCBiQKBgQCr8SzZhjYy+rsya1K09t8d2K50pWFoBkgUqMpKOiW+3IEVKd4eTdvg9RSOjQ82kypL6R9BnsmrS1V8s4PVDwjQbUtYhTPPC9Hz16qY7rpD6m0d2vr09/UpWQ5uOy9PR0QTrsioveZ+DIe9jc3C+zBCu/kZSY/R8stwJoiitki3gwIDAQAB",
        "mSafeCode": "V04XQZNYRWN6T0JODZFIAG5CTZB3PT0=",
        "dataIv": "OC1A06E197EF10CF3F6058CA7A803B5E",
        "pkg": "com.djlxxl.xcydzkj",
        "host": "https://az1-1456692500.cos.ap-guangzhou.myqcloud.com/az1.txt",
        "vName": "7.0.0.2",
        "from": "蓝光4k,蓝光"
    }

    # 每页条数（与接口 pagesize 保持一致）
    PAGE_SIZE = 21

    # 分类接口 converUrl 里的字段 -> (筛选键, 筛选标题)
    # 键名用中文，同时 categoryContent 兼容英文别名
    FILTER_FIELDS = (
        ("class", "剧情", "剧情"),
        ("area", "地区", "地区"),
        ("year", "年代", "年代"),
        ("lang", "语言", "语言"),
        ("star", "演员", "演员"),
        ("director", "导演", "导演"),
        ("extend_sort", "排序", "排序"),
    )

    # 源站这几个分类的 converUrl 只是占位数据，按对应条件筛会返回 0 条，
    # 所以整组不展示，避免点了出现空白页
    FILTER_SKIP = {
        "直播": ("剧情", "地区", "年代", "语言", "演员", "导演"),
        "漫剧": ("年代",),
    }

    # converUrl 是各分类共用的一套模板，个别取值实测没有内容（2026-11-19 全量抽查 442 项，空 26 项），
    # 这里隐藏掉；源站补片后想放出来，删掉对应项即可
    FILTER_HIDE = {
        "电影": {"剧情": ("经典", "微电影")},
        "剧集": {"剧情": ("乡村", "情景")},
        "动漫": {"地区": ("其他",)},
        "综艺": {"语言": ("闽南语",), "演员": ("周立波",)},
        "纪录片": {"语言": ("闽南语",)},
        "短剧": {"年代": ("2019", "2018", "2017", "2016", "2015", "2014", "2013",
                          "2012", "2011", "2010", "2008", "2007", "2006", "2004",
                          "2003", "2002", "2001", "2000")},
    }

    def getName(self):
        return self.cfg.get("appName", "河豚")

    def init(self, extend=""):
        self.cfg = dict(self.CONFIG)
        if isinstance(extend, str) and '$' in extend:
            path, key = extend.split('$', 1)
            ext = self._load_config(path.strip(), key.strip())
            if isinstance(ext, dict):
                self.cfg.update(ext)
            elif ext:
                self.cfg['host'] = str(ext).strip()
        elif isinstance(extend, dict):
            self.cfg.update(extend)
        elif isinstance(extend, str) and extend.strip():
            try:
                self.cfg.update(json.loads(extend)) if extend.startswith('{') else setattr(self, 'host', extend.strip())
            except:
                self.cfg['host'] = extend.strip()

        self.host = str(self.cfg.get("host", "")).rstrip("/")
        self.public_key = str(self.cfg.get("publicKey", ""))
        self.data_key = str(self.cfg.get("mSafeCode", ""))
        self.data_iv = str(self.cfg.get("dataIv", ""))
        self.common_key = "ed5fdsgucxumegqa"
        self.version = str(self.cfg.get("vName", "3.0.2.1"))
        self.session = requests.Session() if requests else None
        self.dynamic_key = ""

        from_config = self.cfg.get("from", "")
        self.line_order, self.line_block = [], []
        if from_config and '@' in from_config:
            parts = from_config.split('@')
            if parts[0].strip():
                self.line_order = [k.strip() for k in re.split(r',|@@', parts[0]) if k.strip()]
            if len(parts) > 1 and parts[1].strip():
                self.line_block = [k.strip() for k in re.split(r',|@@', parts[1]) if k.strip()]
        elif from_config:
            self.line_order = [k.strip() for k in re.split(r',|@@', from_config) if k.strip()]

        if self.host and self.session and self.host.endswith(('.txt', '.json')):
            try:
                domain = self.session.get(self.host, timeout=12).json().get("domain", "").strip().rstrip("/")
                if domain:
                    self.host = domain
            except:
                pass

        if self.host:
            try:
                self._load_dynamic_key()
            except:
                pass

    def _load_config(self, config_path, config_key=None):
        try:
            fetcher = self.fetch if hasattr(self, 'fetch') else lambda url, **kw: requests.get(url, timeout=12)
            content = fetcher(config_path, headers={}).text
            try:
                config = json.loads(content)
            except:
                content = re.sub(r'(export\s+default\s+|module\.exports\s*=)|//.*?$|/\*.*?\*/', '', content, flags=re.MULTILINE|re.DOTALL)
                config = json.loads(re.search(r'(\{[\s\S]*\})', content).group(1))
            return config.get(config_key) if config_key else config
        except:
            return None

    def isVideoFormat(self, url):
        return bool(re.search(r"(?i)\.(?:mp4|m3u8|flv|mkv|avi|ts|mov|mpd|m4a|wmv)(?:\?.*)?$", str(url)))

    def manualVideoCheck(self):
        return False

    @staticmethod
    def _varint(value):
        value = int(value)
        out = bytearray()
        while value > 0x7f:
            out.append((value & 0x7f) | 0x80)
            value >>= 7
        out.append(value)
        return bytes(out)

    @classmethod
    def _pb_int(cls, field, value):
        return cls._varint(field << 3) + cls._varint(value)

    @classmethod
    def _pb_bytes(cls, field, value):
        if isinstance(value, str):
            value = value.encode("utf-8")
        return cls._varint((field << 3) | 2) + cls._varint(len(value)) + value

    @staticmethod
    def _read_varint(data, pos):
        value = 0
        shift = 0
        while pos < len(data):
            b = data[pos]
            pos += 1
            value |= (b & 0x7f) << shift
            if not b & 0x80:
                return value, pos
            shift += 7
        raise ValueError("bad protobuf varint")

    @classmethod
    def _pb_parse(cls, data):
        fields = {}
        pos = 0
        while pos < len(data):
            key, pos = cls._read_varint(data, pos)
            field, wire = key >> 3, key & 7
            if wire == 0:
                value, pos = cls._read_varint(data, pos)
            elif wire == 1:
                value = data[pos:pos + 8]
                pos += 8
            elif wire == 2:
                size, pos = cls._read_varint(data, pos)
                value = data[pos:pos + size]
                pos += size
            elif wire == 5:
                value = data[pos:pos + 4]
                pos += 4
            else:
                raise ValueError("unsupported protobuf wire type: %s" % wire)
            fields.setdefault(field, []).append(value)
        return fields

    @staticmethod
    def _first(fields, number, default=b""):
        values = fields.get(number)
        return values[0] if values else default

    @staticmethod
    def _text(value):
        if isinstance(value, bytes):
            return value.decode("utf-8", "ignore")
        return str(value or "")

    @staticmethod
    def _unescape(text):
        """还原接口里的 HTML 实体（&#039; &amp; 等），否则名字/封面地址会带乱码"""
        if not text or "&" not in str(text):
            return text
        text = str(text)
        text = re.sub(r"&#x([0-9a-fA-F]+);", lambda m: chr(int(m.group(1), 16)), text)
        text = re.sub(r"&#(\d+);", lambda m: chr(int(m.group(1))), text)
        for src, dst in (("&quot;", '"'), ("&apos;", "'"), ("&nbsp;", " "),
                         ("&lt;", "<"), ("&gt;", ">"), ("&amp;", "&")):
            text = text.replace(src, dst)
        return text

    @classmethod
    def _clean(cls, value, default=""):
        return cls._unescape(cls._text(value)) or default

    @classmethod
    def _clean_area(cls, value):
        """个别条目的地区字段夹带 JSON 碎片，截掉引号/花括号后面的脏尾巴"""
        text = cls._clean(value)
        text = re.split(r'["{}&]', text, 1)[0]
        return re.sub(r"\s+", " ", text).strip()

    @staticmethod
    def _random(length):
        chars = "1234567890ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
        return "".join(random.choice(chars) for _ in range(max(0, length - 1))) + "="

    @staticmethod
    def _check_crypto():
        if AES is None or RSA is None:
            raise RuntimeError("缺少 pycryptodome")

    @classmethod
    def _aes_encrypt_ecb(cls, text, key):
        cls._check_crypto()
        cipher = AES.new(key.encode("utf-8"), AES.MODE_ECB)
        return base64.b64encode(cipher.encrypt(pad(text.encode("utf-8"), AES.block_size))).decode("utf-8")

    @classmethod
    def _aes_decrypt_ecb(cls, text, key):
        cls._check_crypto()
        raw = base64.b64decode(text)
        cipher = AES.new(key.encode("utf-8"), AES.MODE_ECB)
        return unpad(cipher.decrypt(raw), AES.block_size).decode("utf-8", "ignore")

    @classmethod
    def _aes_encrypt_cbc_hex(cls, text, key):
        cls._check_crypto()
        key_b = key.encode("utf-8")
        cipher = AES.new(key_b, AES.MODE_CBC, iv=key_b)
        return cipher.encrypt(pad(text.encode("utf-8"), AES.block_size)).hex()

    @classmethod
    def _rsa_encrypt(cls, text, public_key_b64):
        cls._check_crypto()
        der = base64.b64decode(public_key_b64)
        key = RSA.import_key(der)
        return base64.b64encode(PKCS1_v1_5.new(key).encrypt(text.encode("utf-8"))).decode("utf-8")

    def _device(self):
        uid = uuid.uuid4().hex.upper()
        return {
            "country": "CN", "vName": self.version, "cpuId": "MT6893Z%2FCZA", "young": 0,
            "facturer": "Xiaomi", "pkg": self.cfg.get("pkg", ""), "uuid": uid,
            "resolution": "1080x2272", "mac": "02%3A00%3A00%3A00%3A00%3A00", "abid": "397",
            "model": "M2012K11AC", "plat": "android", "udid": uid, "dpi": "440", "net": "1",
            "lang": "zh", "brand": "Xiaomi", "density": "2.75", "appName": self.cfg.get("appName", "橘汁"),
            "cpu": "arm64-v8a", "chid": "10000", "carrier": "%E8%81%94%E9%80%9A",
            "_vOsCode": 30, "vOs": "11", "v": 1, "tenantId": "",
            "vApp": self.version.replace(".", ""), "device": 0, "androidID": uid.lower()[:16]
        }

    def _public_headers(self, protobuf=True):
        key = self.dynamic_key or self.public_key
        device = self._device()
        timestamp = int(time.time() * 1000)
        random_str = self._random(16)
        vapp = device.get("vApp") or "3019"
        device["sig"] = self._rsa_encrypt(str(timestamp) + random_str + vapp, key)
        device["random_str"] = random_str
        device["timestamp"] = timestamp
        sig23 = self._aes_encrypt_ecb(str(timestamp) + random_str, self.data_iv)
        device["sig2"] = sig23[:8]
        device["sig3"] = sig23[8:]
        params = self._aes_encrypt_cbc_hex(json.dumps(device, ensure_ascii=False, separators=(",", ":")), self.common_key)
        ctype = "application/x-protobuf" if protobuf else "application/json; charset=utf-8"
        accept = "application/x-protobuf" if protobuf else "application/json"
        return {
            "User-Agent": "okhttp/3.12.1", "Accept": accept, "Content-Type": ctype,
            "publicParams": json.dumps({"paramsData": params}, ensure_ascii=False, separators=(",", ":"))
        }

    def _secure_body(self, params):
        timestamp = int(time.time() * 1000)
        random8 = self._random(8)
        fake20 = self._random(20)
        query = "&".join("%s=%s" % (k, v) for k, v in params.items() if v is not None and str(v) != "")
        encrypted = random8 + self._aes_encrypt_ecb(query + str(timestamp), self.data_key)
        return b"".join([
            self._pb_bytes(1, encrypted[:20]), self._pb_bytes(2, encrypted[20:]),
            self._pb_bytes(3, fake20), self._pb_int(4, timestamp), self._pb_bytes(5, random8)
        ])

    def _post(self, path, body):
        if not self.session or not self.host:
            raise RuntimeError("接口域名获取失败")
        r = self.session.post(self.host + path, data=body, headers=self._public_headers(True), timeout=18)
        r.raise_for_status()
        return r.content

    def _get_json(self, path):
        if not self.session or not self.host:
            raise RuntimeError("接口域名获取失败")
        r = self.session.get(self.host + path, headers=self._public_headers(False), timeout=18)
        r.raise_for_status()
        return r.json()

    def _api_data(self, raw):
        return self._first(self._pb_parse(raw), 3, b"")

    def _load_dynamic_key(self):
        timestamp = int(time.time() * 1000)
        random_str = self._random(16)
        sign = self._rsa_encrypt(str(timestamp) + random_str, self.public_key)
        body = b"".join([
            self._pb_int(1, timestamp), self._pb_bytes(2, sign), self._pb_bytes(3, self._random(16)),
            self._pb_bytes(4, random_str), self._pb_bytes(5, self._random(16))
        ])
        data = self._api_data(self._post("/api/v5/find/app/zone", body))
        f = self._pb_parse(data)
        self.dynamic_key = "".join(self._text(self._first(f, n)) for n in (2, 3, 4, 5))

    def _parse_cover(self, raw):
        f = self._pb_parse(raw)
        return {"path": self._clean(self._first(f, 1)), "thumb": self._clean(self._first(f, 2))}

    def _parse_drama(self, raw):
        f = self._pb_parse(raw)
        cover_raw = self._first(f, 2, b"")
        cover = self._parse_cover(cover_raw) if cover_raw else {}
        return {
            "vod_id": str(self._first(f, 3, 0)), "vod_name": self._clean(self._first(f, 5)),
            "vod_pic": cover.get("thumb") or cover.get("path", ""), "vod_remarks": self._clean(self._first(f, 13)),
            "vod_year": str(self._first(f, 14, "")), "vod_area": self._clean_area(self._first(f, 1))
        }

    def _parse_drama_page(self, raw):
        page = self._pb_parse(self._api_data(raw))
        return [self._parse_drama(v) for v in page.get(1, [])]

    @classmethod
    def _pb_total(cls, fields):
        """列表接口第 16 字段是当前筛选条件下的总条数"""
        value = cls._first(fields, 16, 0)
        if isinstance(value, bytes):
            try:
                value = cls._read_varint(value, 0)[0]
            except Exception:
                return 0
        try:
            return max(0, int(value))
        except Exception:
            return 0

    @staticmethod
    def _split_filter_values(raw):
        if isinstance(raw, (list, tuple)):
            values = [str(v).strip() for v in raw]
        else:
            values = [v.strip() for v in str(raw or "").split(",")]
        result = []
        for value in values:
            if value and value not in result:
                result.append(value)
        return result

    def _build_filters(self, items):
        """把分类接口的 converUrl 转成 TVBox 的筛选结构"""
        filters = {}
        for item in items or []:
            tid = str(item.get("id") or "").strip()
            if not tid:
                continue
            name = str(item.get("name") or "").strip()
            skip = self.FILTER_SKIP.get(name, ())
            hide = self.FILTER_HIDE.get(name, {})
            try:
                data = json.loads(item.get("converUrl") or "{}")
            except Exception:
                data = {}
            if not isinstance(data, dict):
                data = {}
            groups = []
            for field, key, label in self.FILTER_FIELDS:
                if key in skip:
                    continue
                hidden = hide.get(key, ())
                values = [v for v in self._split_filter_values(data.get(field)) if v not in hidden]
                if not values:
                    continue
                options = [] if key == "排序" else [{"n": "全部", "v": ""}]
                options.extend({"n": value, "v": value} for value in values)
                groups.append({"key": key, "name": label, "value": options})
            if groups:
                filters[tid] = groups
        return filters

    @staticmethod
    def _extend_get(extend, keys, default=""):
        """extend 里取值：兼容中文键和英文键，空值视为未选"""
        for key in keys:
            value = extend.get(key)
            if value is None:
                continue
            value = str(value).strip()
            if value and value != "全部":
                return value
        return default

    def _parse_video(self, raw):
        f = self._pb_parse(raw)
        return {
            "title": self._text(self._first(f, 2)), "path": self._text(self._first(f, 4)),
            "source": self._text(self._first(f, 9)), "source_cn": self._text(self._first(f, 10))
        }

    def _is_match_line(self, line_name, keyword):
        name = line_name.strip().lower()
        key = keyword.strip()
        try:
            if key.startswith('/') and key.endswith('/'):
                return bool(re.search(key[1:-1], name, re.IGNORECASE))
        except:
            pass
        return key.lower() in name

    def _sort_and_filter_lines(self, lines):
        if not lines:
            return lines
        if self.line_block:
            filtered = [l for l in lines if not any(self._is_match_line(l['name'], kw) for kw in self.line_block)]
            lines = filtered
        if self.line_order:
            sorted_lines = []
            remaining = lines[:]
            for keyword in self.line_order:
                matched, unmatched = [], []
                for line in remaining:
                    (matched if self._is_match_line(line['name'], keyword) else unmatched).append(line)
                sorted_lines.extend(matched)
                remaining = unmatched
            lines = sorted_lines + remaining
        return lines

    def homeContent(self, filter):
        classes, filters = [], {}
        try:
            obj = self._get_json("/api/v3/drama/getCategory?orderBy=type_id")
            data = obj.get("data") or []
            for item in data:
                if str(item.get("name", "")) == "公告":
                    continue
                tid, name = str(item.get("id", "")), str(item.get("name", ""))
                if not tid:
                    continue
                classes.append({"type_id": tid, "type_name": name})
            # 筛选项直接从同一份分类数据的 converUrl 生成，跟着源站走
            filters = self._build_filters(data)
        except Exception:
            pass
        return {"class": classes, "filters": filters}

    def homeVideoContent(self):
        try:
            obj = self._get_json("/api/ex/v3/security/tag/list")
            data = obj.get("data", "")
            if data and isinstance(data, str):
                stripped = data.strip()
                if stripped and stripped[0] not in ('[', '{'):
                    data = self._aes_decrypt_ecb(data, self.data_key)
                    data = self._aes_decrypt_ecb(data, self.data_iv)
            arr = json.loads(data) if isinstance(data, str) else data
            videos = []
            for block in arr or []:
                for section in block.get("sections") or []:
                    for vod in section.get("vodList") or []:
                        pic = (vod.get("coverImage") or {}).get("path", "")
                        videos.append({"vod_id": str(vod.get("id", "")), "vod_name": vod.get("name", ""), "vod_pic": pic, "vod_remarks": vod.get("remark", "")})
            return {"list": videos}
        except:
            return {"list": []}

    def categoryContent(self, tid, pg, filter, extend):
        ext = extend if isinstance(extend, dict) else {}
        try:
            page = max(1, int(pg or 1))
        except Exception:
            page = 1
        params = {
            "pagesize": str(self.PAGE_SIZE),
            "typeId1": str(tid),
            "page": str(page),
            "vodOrderBy": self._extend_get(ext, ("排序", "sort", "order"), "最新"),
            "vodArea": self._extend_get(ext, ("地区", "area")),
            "vodLang": self._extend_get(ext, ("语言", "lang")),
            "vodClass": self._extend_get(ext, ("剧情", "类型", "class")),
            "vodYear": self._extend_get(ext, ("年代", "年份", "year")),
            "vodActor": self._extend_get(ext, ("演员", "star", "actor")),
            "vodDirector": self._extend_get(ext, ("导演", "director")),
        }
        try:
            data = self._pb_parse(self._api_data(
                self._post("/api/proto/v5/drama/category", self._secure_body(params))))
            dramas, seen = [], set()
            for item in data.get(1, []) or []:
                if not isinstance(item, bytes):
                    continue
                vod = self._parse_drama(item)
                if not vod.get("vod_id") or vod["vod_id"] in seen:
                    continue
                seen.add(vod["vod_id"])
                dramas.append(vod)
            total = self._pb_total(data)
            pagecount = (total + self.PAGE_SIZE - 1) // self.PAGE_SIZE if total else 9999
            return {"list": dramas, "page": page, "pagecount": pagecount,
                    "limit": self.PAGE_SIZE, "total": total or len(dramas)}
        except Exception:
            return {"list": [], "page": page, "pagecount": 0,
                    "limit": self.PAGE_SIZE, "total": 0}

    def detailContent(self, ids):
        try:
            raw = self._post("/api/proto/v5/drama/getDetail", self._secure_body({"id": str(ids[0])}))
            f = self._pb_parse(self._api_data(raw))
            cover_raw = self._first(f, 2, b"")
            cover = self._parse_cover(cover_raw) if cover_raw else {}
            sources = {}
            for item in f.get(29, []):
                video = self._parse_video(item)
                quality = video.get("source_cn", "") or video.get("source", "") or "未知"
                source = video.get("source", "") or ""
                line_name = f"{quality} ({source})" if source and quality != source else quality
                path = video["path"]
                if not self.isVideoFormat(path):
                    token = base64.b64encode(json.dumps({"vodPlayFrom": video["source"], "playUrl": path}, ensure_ascii=False, separators=(",", ":")).encode()).decode()
                else:
                    token = path
                sources.setdefault(line_name, []).append((video["title"] or "播放") + "$" + token)
            
            lines = [{"name": name, "urls": urls} for name, urls in sources.items()]
            lines = self._sort_and_filter_lines(lines)
            play_from = "$$$".join([line["name"] for line in lines])
            play_url = "$$$".join(["#".join(line["urls"]) for line in lines])
            
            vod = {
                "vod_id": str(ids[0]), "vod_name": self._clean(self._first(f, 9)),
                "vod_pic": cover.get("path") or cover.get("thumb", ""),
                "vod_actor": self._clean(self._first(f, 25)), "vod_director": self._clean(self._first(f, 12)),
                "vod_area": self._clean_area(self._first(f, 1)), "vod_year": str(self._first(f, 18, "")),
                "vod_remarks": self._clean(self._first(f, 26)), "vod_content": self._clean(self._first(f, 6)),
                "vod_play_from": play_from, "vod_play_url": play_url
            }
            return {"list": [vod]}
        except:
            return {"list": []}

    def searchContent(self, key, quick, pg="1"):
        try:
            page = max(1, int(pg or 1))
        except Exception:
            page = 1
        try:
            data = self._pb_parse(self._api_data(
                self._post("/api/proto/v5/drama/search",
                           self._secure_body({"searchKeys": key, "page": str(page),
                                              "pagesize": str(self.PAGE_SIZE)}))))
            results, seen = [], set()
            for item in data.get(1, []) or []:
                if not isinstance(item, bytes):
                    continue
                vod = self._parse_drama(item)
                if not vod.get("vod_id") or vod["vod_id"] in seen:
                    continue
                seen.add(vod["vod_id"])
                results.append(vod)
            total = self._pb_total(data)
            pagecount = (total + self.PAGE_SIZE - 1) // self.PAGE_SIZE if total else (1 if results else 0)
            return {"list": results, "page": page, "pagecount": pagecount,
                    "limit": self.PAGE_SIZE, "total": total or len(results)}
        except Exception:
            return {"list": [], "page": page, "pagecount": 0, "limit": self.PAGE_SIZE, "total": 0}

    def playerContent(self, flag, id, vipFlags):
        try:
            if self.isVideoFormat(id):
                return {"parse": 0, "url": id, "header": {}}
            params = json.loads(base64.b64decode(id).decode("utf-8"))
            raw = self._post("/api/proto/v5/videoUsableUrl", self._secure_body(params))
            f = self._pb_parse(self._api_data(raw))
            headers = {}
            for entry in f.get(6, []):
                ef = self._pb_parse(entry)
                k, v = self._text(self._first(ef, 1)), self._text(self._first(ef, 2))
                if k:
                    headers[k] = v
            return {"parse": 0, "url": self._text(self._first(f, 1)), "header": headers}
        except:
            return {"parse": 1, "url": id, "header": {}}

    def localProxy(self, param):
        return [404, "text/plain", "", None]

    def destroy(self):
        if self.session:
            try:
                self.session.close()
            except:
                pass


# ======================================================================
# 模块：X13Spider（由 tvtool 合并，来源：橘汁）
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


x13_KN = b'ed5fdsgucxumegqa'          # KEY_NATIVE (jar 硬编码)


x13_SITE_FALLBACK = 'https://1848463092.cdn.123clouddisk.com/1848463092/cct/az.txt'


x13_CTX = ssl.create_default_context()


x13_HN = string.ascii_letters + string.digits


x13_VIDEO_RE = re.compile(r'(?i).*\.(mp4|m3u8|flv|mkv|avi|ts|mov|mpd|m4a|wmv)(\?.*)?$')


x13_PIC_HEADER_SUFFIX = False


def x13_enc_varint(n):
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


def x13_enc_tag(field, wt):
    return x13_enc_varint((field << 3) | wt)


def x13_enc_str(field, s):
    b = s.encode('utf-8') if isinstance(s, str) else s
    return x13_enc_tag(field, 2) + x13_enc_varint(len(b)) + b


def x13_enc_var(field, n):
    return x13_enc_tag(field, 0) + x13_enc_varint(n)


def x13_dec_fields(buf):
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


def x13_dec_msg(buf):
    """buf -> {field: [(wiretype, value), ...]}"""
    d = {}
    for f, wt, v in x13_dec_fields(buf):
        d.setdefault(f, []).append((wt, v))
    return d


def x13_fld(m, fn):
    v = m.get(fn)
    if not v:
        return ''
    val = v[0][1]
    if isinstance(val, bytes):
        return val.decode('utf-8', 'replace')
    return val


def x13_unpad(b):
    return b[:-b[-1]] if b and 0 < b[-1] <= 16 else b


class X13Spider(_BaseSpider):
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
        return ''.join(random.choice(x13_HN) for _ in range(n - 1)) + '='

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
        return AES.new(x13_KN, AES.MODE_CBC, x13_KN).encrypt(pad(pt, 16)).hex()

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
        b += x13_enc_str(1, combined[:20])
        b += x13_enc_str(2, combined[20:])
        b += x13_enc_str(3, af)
        b += x13_enc_var(4, ts)
        b += x13_enc_str(5, rs)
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
        resp = urllib.request.urlopen(req, timeout=timeout, context=x13_CTX).read()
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
        m = x13_dec_msg(raw)
        code = m.get(1, [(0, 0)])[0][1]
        msg = m.get(2, [(b'', 0)])[0][1]
        data = m.get(3, [(b'', 0)])[0][1]
        msg = msg.decode() if isinstance(msg, bytes) else msg
        data = data if isinstance(data, bytes) else b''
        return code, msg, data

    def _decrypt(self, b64str):
        s1 = x13_unpad(AES.new(self.dataKey.encode(), AES.MODE_ECB)
                    .decrypt(base64.b64decode(b64str))).decode()
        s2 = x13_unpad(AES.new(self.dataIv.encode(), AES.MODE_ECB)
                    .decrypt(base64.b64decode(s1)))
        return s2.decode('utf-8', 'replace')

    # ---------- 握手 ----------
    def _zone(self, timeout=12):
        ts = int(time.time() * 1000)
        rnd = self._f(16)
        sign = self._rsa(str(ts) + rnd, self.publicKey)
        b = bytearray()
        b += x13_enc_var(1, ts)
        b += x13_enc_str(2, sign)
        b += x13_enc_str(3, self._f(16))
        b += x13_enc_str(4, rnd)
        b += x13_enc_str(5, self._f(16))
        raw = self._request(self.host + '/api/v5/find/app/zone', data=bytes(b),
                            headers=self._c_headers(self.publicKey), timeout=timeout, raw=True)
        _, _, data = self._api(raw)
        m = x13_dec_msg(data)
        s2 = x13_fld(m, 2)
        s3 = x13_fld(m, 3)
        s4 = x13_fld(m, 4)
        s5 = x13_fld(m, 5)
        return (s2 + s3 + s4 + s5)

    def _resolve_domain(self):
        """从配置分发文件取当前 API 域名。

        站点会不定期换域名（juziapp → juziappcc），分发文件是唯一稳定入口；
        读不到就退回内置候选，保证离线也能起。
        """
        sites = []
        for u in (self.site, x13_SITE_FALLBACK):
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
        for wt, v in x13_dec_msg(raw).get(1, []):
            b = x13_dec_msg(v)
            cid = str(x13_fld(b, 3))
            name = x13_fld(b, 5)
            ci = b.get(2, [(b'', 0)])[0][1]
            pic = ''
            if ci:
                ci2 = x13_dec_msg(ci)
                if ci2.get(2):
                    pic = x13_fld(ci2, 2)
                elif ci2.get(1):
                    pic = x13_fld(ci2, 1)
            rem = x13_fld(b, 13)
            if cid and name:
                out.append({'vod_id': cid, 'vod_name': name, 'vod_pic': self._pic(pic), 'vod_remarks': rem})
        return out

    def _paged(self, path, params, pg, size=21):
        """发分页请求并解析真实总数（响应 field 16 就是 total，实测 43642/24360）。"""
        raw = self._proto_post(path, params)
        code, _, data = self._api(raw)
        items = self._beans(data)
        total = 0
        v = x13_dec_msg(data).get(16)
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
        if x13_VIDEO_RE.match(path or ''):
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
        if not x13_PIC_HEADER_SUFFIX:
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
        return bool(x13_VIDEO_RE.match(url or ''))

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

        ★返回必须是 dict 契约 {'code','content','headers'}(K71模板/FongMi 实证);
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
            with urllib.request.urlopen(req, timeout=15, context=x13_CTX) as resp:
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
            dm = x13_dec_msg(data)
        except Exception:
            pass
        name = x13_fld(dm, 9)
        actor = x13_fld(dm, 25)
        area = x13_fld(dm, 1)
        year = x13_fld(dm, 18)
        remark = x13_fld(dm, 26)
        intro = x13_fld(dm, 6)
        ci = dm.get(2, [(b'', 0)])[0][1]
        pic = ''
        if ci:
            ci2 = x13_dec_msg(ci)
            if ci2.get(1):
                pic = x13_fld(ci2, 1)
            elif ci2.get(2):
                pic = x13_fld(ci2, 2)
        groups = {}
        for wt, v in dm.get(29, []):
            vm = x13_dec_msg(v)
            title = x13_fld(vm, 2) or '1'
            path = x13_fld(vm, 4)
            source = x13_fld(vm, 9)
            source_cn = x13_fld(vm, 10) or '橘子'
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
                with urllib.request.urlopen(req, timeout=8, context=x13_CTX) as resp:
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
        if x13_VIDEO_RE.match(fid):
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
                pm = x13_dec_msg(data)
                url = x13_fld(pm, 1)
                for wt, hv in pm.get(6, []):
                    hm = x13_dec_msg(hv)
                    k = x13_fld(hm, 1)
                    if k:
                        header[k] = x13_fld(hm, 2)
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
# 模块：ZhSpider（由 tvtool 合并，来源：找剧）
# ======================================================================

try:
    import json
except Exception:
    json = None
try:
    import os
except Exception:
    os = None
try:
    import re
except Exception:
    re = None
try:
    import time
except Exception:
    time = None
try:
    import urllib.request
except Exception:
    urllib = None
try:
    import uuid
except Exception:
    uuid = None


def zh_read_text(fp):
    """读响应体：服务端没理会 identity 照样压 gzip 的情况自己解，
    否则 decode 出来是乱码，正则一条都匹配不上。
    """
    b = fp.read()
    try:
        if b[:2] == b'\x1f\x8b':
            import gzip
            b = gzip.decompress(b)
        elif b[:2] in (b'\x78\x9c', b'\x78\x01'):
            import zlib
            b = zlib.decompress(b)
    except Exception:
        pass
    try:
        return b.decode('utf-8', 'ignore')
    except Exception:
        return ''


def zh_ssl_ctx():
    """手机壳里没有 CA 证书：默认上下文会 CERTIFICATE_VERIFY_FAILED，
    请求全变空。这里统一返回不校验的上下文，失败就退回默认值。
    """
    try:
        import ssl
        return ssl._create_unverified_context()
    except Exception:
        return None


zh_HOSTS = [
    'https://zhaoju4.com',
]


zh_API = ''


zh_PATH_LIST = '/v1/browse/catalog?kind={tid}&page={pg}&offset={off}&limit={lim}&sort=heat_desc'


zh_PATH_DETAIL = '/v1/catalog/{id}'


zh_PATH_SEARCH = '/v1/browse/catalog?q={key}'


zh_PLAY_RESOLVE = '/v1/playback/resolve/{token}'        # 形如 /v1/playback/resolve/{token}


zh_PLAY_RESOLVE_Q = '?view=compact'    # 第一段的 query，形如 ?view=compact


zh_PLAY_LINE_API = '/v1/playback/resolve-line'      # 形如 /v1/playback/resolve-line


zh_PLAY_LINE_Q = '?view=compact'


zh_PLAY_LINES_KEY = 'line_options'   # 线路表在响应里的键


zh_PLAY_LINE_KEY = 'line'            # 第二段结果里真实地址所在的键


zh_PLAY_TICKET = 'resolve://'        # 线路 url 的 ticket 前缀


zh_PLAY_LINE_SEP = '@@'  # 详情里 token<分隔>线路id，留空表示不分


zh_UA = 'Mozilla/5.0 (Linux; Android 12; SM-G991B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Mobile Safari/537.36'


zh_REFERER = 'https://zhaoju4.com/'


zh_COOKIE = ''              # 空则不带头；WAF/登录站把采到的 cookie 粘这里


zh_USE_REQUESTS = True


zh_TIMEOUT = 8


zh_NAME = '向导源'


zh_EXTRA_HEADERS = {'x-ai-movie-build-version': 'zhaoju-ai-v2026.12.13.1-five-site-5d02107abf08-web', 'x-ai-movie-protocol-version': '2026-07-05.library-v2.playback-v1', 'x-ai-movie-client-version': '1.0.0', 'x-ai-movie-site-host': '{host}', 'x-ai-movie-client-name': 'movie-search-frontend'}


zh_SIGN_MODE = 'header'          # '' 不签；'query' 拼到 URL；'header' 放请求头


zh_SIGN_KEY = '8f18c8e472a9fefbab7108f5c447f69b48a4b5d34f662ed83163167fc10fb3b8'           # 签名密钥


zh_SIGN_FIELDS = 'method,path+search,ts,nonce'        # 参数字段，逗号分隔按源码顺序；path+query 表示中间不加分隔


zh_SIGN_ALGO = 'hmac-sha256'       # md5 / sha1 / sha256 / hmac_sha256 / hmac_sha1


zh_SIGN_SEP = '\n'           # 字段分隔符：'' 直连；'\n' 换行；'&'


zh_SIGN_HEADERS = 'x-ai-movie-signature=sign,x-ai-movie-timestamp=ts,x-ai-movie-nonce=nonce'       # header 模式：真名=逻辑名，如 X-Sign=sign,X-Timestamp=ts


zh_SIGN_TS_UNIT = 'ms'     # 时间戳：ms 毫秒 / s 秒


zh_SIGN_NONCE_LEN = 32     # nonce 的十六进制长度（站点会校验长度的改这里）


zh_KEY_LIST = 'data.list'


zh_KEY_CLASS = 'data.class'


zh_KEY_PAGE = 'data.pagecount'


zh_PATH_EPISODES = '/v1/catalog/{id}/episodes'


zh_EPISODES_LIMIT = 48


zh_PAGE_LIMIT = 30


zh_DETAIL_LINES = True     # 详情里拉线路表做多列（官方线可切换）；resolve 有 3 秒上限


zh_FILTERS = []


zh_FILTERS_TID = {'movie': [{'key': 'genre', 'name': '分类', 'value': [{'n': '喜剧', 'v': '喜剧'}, {'n': '爱情', 'v': '爱情'}, {'n': '动作', 'v': '动作'}, {'n': '犯罪', 'v': '犯罪'}, {'n': '科幻', 'v': '科幻'}, {'n': '奇幻', 'v': '奇幻'}, {'n': '冒险', 'v': '冒险'}, {'n': '灾难', 'v': '灾难'}, {'n': '恐怖', 'v': '恐怖'}, {'n': '惊悚', 'v': '惊悚'}, {'n': '剧情', 'v': '剧情'}, {'n': '战争', 'v': '战争'}, {'n': '歌舞', 'v': '歌舞'}, {'n': '经典', 'v': '经典'}, {'n': '悬疑', 'v': '悬疑'}, {'n': '动画', 'v': '动画'}, {'n': '同性', 'v': '同性'}, {'n': '网络电影', 'v': '网络电影'}]}, {'key': 'area', 'name': '地区', 'value': [{'n': '大陆', 'v': '中国大陆'}, {'n': '香港', 'v': '中国香港'}, {'n': '台湾', 'v': '中国台湾'}, {'n': '日本', 'v': '日本'}, {'n': '韩国', 'v': '韩国'}, {'n': '欧美', 'v': '欧美'}, {'n': '英国', 'v': '英国'}, {'n': '泰国', 'v': '泰国'}, {'n': '其它', 'v': '其它'}]}, {'key': 'language', 'name': '语言', 'value': [{'n': '国语', 'v': '国语'}, {'n': '粤语', 'v': '粤语'}, {'n': '英语', 'v': '英语'}, {'n': '韩语', 'v': '韩语'}, {'n': '日语', 'v': '日语'}, {'n': '西班牙语', 'v': '西班牙语'}, {'n': '法语', 'v': '法语'}, {'n': '德语', 'v': '德语'}, {'n': '意大利语', 'v': '意大利语'}, {'n': '泰国语', 'v': '泰国语'}, {'n': '其它', 'v': '其它'}]}, {'key': 'year', 'name': '年份', 'value': [{'n': '今年', 'v': '2026'}, {'n': '去年', 'v': '2025'}, {'n': '更早', 'v': 'year_lte=2024'}, {'n': '90年代', 'v': 'year_gte=1990&year_lte=1999'}, {'n': '80年代', 'v': 'year_gte=1980&year_lte=1989'}, {'n': '1980年以前', 'v': 'year_lte=1979'}]}, {'key': 'sort', 'name': '排序', 'value': [{'n': '最新', 'v': 'updated_desc'}, {'n': '最热', 'v': 'heat_desc'}]}], 'series': [{'key': 'genre', 'name': '分类', 'value': [{'n': '偶像', 'v': '偶像'}, {'n': '爱情', 'v': '爱情'}, {'n': '言情', 'v': '言情'}, {'n': '古装', 'v': '古装'}, {'n': '历史', 'v': '历史'}, {'n': '玄幻', 'v': '玄幻'}, {'n': '谍战', 'v': '谍战'}, {'n': '历险', 'v': '历险'}, {'n': '都市', 'v': '都市'}, {'n': '科幻', 'v': '科幻'}, {'n': '军旅', 'v': '军旅'}, {'n': '喜剧', 'v': '喜剧'}, {'n': '武侠', 'v': '武侠'}, {'n': '江湖', 'v': '江湖'}, {'n': '罪案', 'v': '罪案'}, {'n': '青春', 'v': '青春'}, {'n': '家庭', 'v': '家庭'}, {'n': '战争', 'v': '战争'}, {'n': '悬疑', 'v': '悬疑'}, {'n': '穿越', 'v': '穿越'}, {'n': '宫廷', 'v': '宫廷'}, {'n': '神话', 'v': '神话'}, {'n': '商战', 'v': '商战'}, {'n': '警匪', 'v': '警匪'}, {'n': '动作', 'v': '动作'}, {'n': '惊悚', 'v': '惊悚'}, {'n': '剧情', 'v': '剧情'}, {'n': '同性', 'v': '同性'}, {'n': '奇幻', 'v': '奇幻'}]}, {'key': 'area', 'name': '地区', 'value': [{'n': '大陆', 'v': '中国大陆'}, {'n': '香港', 'v': '中国香港'}, {'n': '台湾', 'v': '中国台湾'}, {'n': '日本', 'v': '日本'}, {'n': '韩国', 'v': '韩国'}, {'n': '欧美', 'v': '欧美'}, {'n': '英国', 'v': '英国'}, {'n': '泰国', 'v': '泰国'}, {'n': '其它', 'v': '其它'}]}, {'key': 'language', 'name': '语言', 'value': [{'n': '国语', 'v': '国语'}, {'n': '粤语', 'v': '粤语'}, {'n': '英语', 'v': '英语'}, {'n': '韩语', 'v': '韩语'}, {'n': '日语', 'v': '日语'}, {'n': '西班牙语', 'v': '西班牙语'}, {'n': '法语', 'v': '法语'}, {'n': '德语', 'v': '德语'}, {'n': '意大利语', 'v': '意大利语'}, {'n': '泰国语', 'v': '泰国语'}, {'n': '其它', 'v': '其它'}]}, {'key': 'year', 'name': '年份', 'value': [{'n': '今年', 'v': '2026'}, {'n': '去年', 'v': '2025'}, {'n': '更早', 'v': 'year_lte=2024'}, {'n': '90年代', 'v': 'year_gte=1990&year_lte=1999'}, {'n': '80年代', 'v': 'year_gte=1980&year_lte=1989'}, {'n': '1980年以前', 'v': 'year_lte=1979'}]}, {'key': 'sort', 'name': '排序', 'value': [{'n': '最新', 'v': 'updated_desc'}, {'n': '最热', 'v': 'heat_desc'}]}], 'anime': [{'key': 'genre', 'name': '分类', 'value': [{'n': '热血', 'v': '热血'}, {'n': '格斗', 'v': '格斗'}, {'n': '机战', 'v': '机战'}, {'n': '少女', 'v': '少女'}, {'n': '竞技', 'v': '竞技'}, {'n': '科幻', 'v': '科幻'}, {'n': '魔幻', 'v': '魔幻'}, {'n': '爆笑', 'v': '爆笑'}, {'n': '推理', 'v': '推理'}, {'n': '冒险', 'v': '冒险'}, {'n': '恋爱', 'v': '恋爱'}, {'n': '校园', 'v': '校园'}, {'n': '治愈', 'v': '治愈'}, {'n': '泡面', 'v': '泡面'}, {'n': '穿越', 'v': '穿越'}, {'n': '灵异', 'v': '灵异'}, {'n': '耽美', 'v': '耽美'}, {'n': '剧场版', 'v': '剧场版'}, {'n': '其它', 'v': '其它'}]}, {'key': 'area', 'name': '地区', 'value': [{'n': '大陆', 'v': '中国大陆'}, {'n': '香港', 'v': '中国香港'}, {'n': '台湾', 'v': '中国台湾'}, {'n': '日本', 'v': '日本'}, {'n': '韩国', 'v': '韩国'}, {'n': '欧美', 'v': '欧美'}, {'n': '英国', 'v': '英国'}, {'n': '泰国', 'v': '泰国'}, {'n': '其它', 'v': '其它'}]}, {'key': 'language', 'name': '语言', 'value': [{'n': '国语', 'v': '国语'}, {'n': '粤语', 'v': '粤语'}, {'n': '英语', 'v': '英语'}, {'n': '韩语', 'v': '韩语'}, {'n': '日语', 'v': '日语'}, {'n': '西班牙语', 'v': '西班牙语'}, {'n': '法语', 'v': '法语'}, {'n': '德语', 'v': '德语'}, {'n': '意大利语', 'v': '意大利语'}, {'n': '泰国语', 'v': '泰国语'}, {'n': '其它', 'v': '其它'}]}, {'key': 'year', 'name': '年份', 'value': [{'n': '今年', 'v': '2026'}, {'n': '去年', 'v': '2025'}, {'n': '更早', 'v': 'year_lte=2024'}, {'n': '90年代', 'v': 'year_gte=1990&year_lte=1999'}, {'n': '80年代', 'v': 'year_gte=1980&year_lte=1989'}, {'n': '1980年以前', 'v': 'year_lte=1979'}]}, {'key': 'sort', 'name': '排序', 'value': [{'n': '最新', 'v': 'updated_desc'}, {'n': '最热', 'v': 'heat_desc'}]}], 'variety': [{'key': 'genre', 'name': '分类', 'value': [{'n': '真人秀', 'v': '真人秀'}, {'n': '选秀', 'v': '选秀'}, {'n': '网综', 'v': '网综'}, {'n': '脱口秀', 'v': '脱口秀'}, {'n': '搞笑', 'v': '搞笑'}, {'n': '竞技', 'v': '竞技'}, {'n': '情感', 'v': '情感'}, {'n': '访谈', 'v': '访谈'}, {'n': '演唱会', 'v': '演唱会'}, {'n': '晚会', 'v': '晚会'}, {'n': '其它', 'v': '其它'}]}, {'key': 'area', 'name': '地区', 'value': [{'n': '大陆', 'v': '中国大陆'}, {'n': '香港', 'v': '中国香港'}, {'n': '台湾', 'v': '中国台湾'}, {'n': '日本', 'v': '日本'}, {'n': '韩国', 'v': '韩国'}, {'n': '欧美', 'v': '欧美'}, {'n': '英国', 'v': '英国'}, {'n': '泰国', 'v': '泰国'}, {'n': '其它', 'v': '其它'}]}, {'key': 'language', 'name': '语言', 'value': [{'n': '国语', 'v': '国语'}, {'n': '粤语', 'v': '粤语'}, {'n': '英语', 'v': '英语'}, {'n': '韩语', 'v': '韩语'}, {'n': '日语', 'v': '日语'}, {'n': '西班牙语', 'v': '西班牙语'}, {'n': '法语', 'v': '法语'}, {'n': '德语', 'v': '德语'}, {'n': '意大利语', 'v': '意大利语'}, {'n': '泰国语', 'v': '泰国语'}, {'n': '其它', 'v': '其它'}]}, {'key': 'year', 'name': '年份', 'value': [{'n': '今年', 'v': '2026'}, {'n': '去年', 'v': '2025'}, {'n': '更早', 'v': 'year_lte=2024'}, {'n': '90年代', 'v': 'year_gte=1990&year_lte=1999'}, {'n': '80年代', 'v': 'year_gte=1980&year_lte=1989'}, {'n': '1980年以前', 'v': 'year_lte=1979'}]}, {'key': 'sort', 'name': '排序', 'value': [{'n': '最新', 'v': 'updated_desc'}, {'n': '最热', 'v': 'heat_desc'}]}], 'short_drama': [{'key': 'genre', 'name': '分类', 'value': [{'n': '真人剧', 'v': 'exclude_genres=AI漫剧'}, {'n': '漫剧', 'v': 'AI漫剧'}, {'n': '偶像', 'v': '偶像'}, {'n': '爱情', 'v': '爱情'}, {'n': '言情', 'v': '言情'}, {'n': '古装', 'v': '古装'}, {'n': '历史', 'v': '历史'}, {'n': '玄幻', 'v': '玄幻'}, {'n': '谍战', 'v': '谍战'}, {'n': '都市', 'v': '都市'}, {'n': '历险', 'v': '历险'}, {'n': '科幻', 'v': '科幻'}, {'n': '军旅', 'v': '军旅'}, {'n': '喜剧', 'v': '喜剧'}, {'n': '武侠', 'v': '武侠'}, {'n': '江湖', 'v': '江湖'}, {'n': '罪案', 'v': '罪案'}, {'n': '青春', 'v': '青春'}, {'n': '家庭', 'v': '家庭'}, {'n': '战争', 'v': '战争'}, {'n': '悬疑', 'v': '悬疑'}, {'n': '穿越', 'v': '穿越'}, {'n': '宫廷', 'v': '宫廷'}, {'n': '神话', 'v': '神话'}, {'n': '商战', 'v': '商战'}, {'n': '警匪', 'v': '警匪'}, {'n': '动作', 'v': '动作'}, {'n': '惊悚', 'v': '惊悚'}, {'n': '剧情', 'v': '剧情'}, {'n': '同性', 'v': '同性'}, {'n': '奇幻', 'v': '奇幻'}, {'n': '女性', 'v': '女性'}, {'n': '系统', 'v': '系统'}, {'n': '逆袭', 'v': '逆袭'}, {'n': '无敌', 'v': '无敌'}, {'n': '乡村', 'v': '乡村'}, {'n': '古风', 'v': '古风'}, {'n': '赘婿', 'v': '赘婿'}, {'n': '萌宝', 'v': '萌宝'}, {'n': '种田', 'v': '种田'}, {'n': '犯罪', 'v': '犯罪'}, {'n': '年代', 'v': '年代'}, {'n': '志怪', 'v': '志怪'}, {'n': '战神', 'v': '战神'}, {'n': '婚姻', 'v': '婚姻'}, {'n': '现言', 'v': '现言'}, {'n': '宫斗', 'v': '宫斗'}, {'n': '友情', 'v': '友情'}, {'n': '职场', 'v': '职场'}, {'n': '民国', 'v': '民国'}, {'n': '法律', 'v': '法律'}, {'n': '抗战', 'v': '抗战'}, {'n': '时空', 'v': '时空'}, {'n': '反转', 'v': '反转'}, {'n': '仙侠', 'v': '仙侠'}, {'n': '末世', 'v': '末世'}, {'n': '体育', 'v': '体育'}, {'n': '刑侦', 'v': '刑侦'}, {'n': '成长', 'v': '成长'}, {'n': '游戏', 'v': '游戏'}, {'n': '脑洞', 'v': '脑洞'}, {'n': '冒险', 'v': '冒险'}, {'n': '恐怖', 'v': '恐怖'}, {'n': '古代', 'v': '古代'}, {'n': '医疗', 'v': '医疗'}, {'n': '推理', 'v': '推理'}, {'n': '灾难', 'v': '灾难'}, {'n': '搞笑', 'v': '搞笑'}, {'n': '玄学', 'v': '玄学'}, {'n': '轻喜剧', 'v': '轻喜剧'}, {'n': '家族', 'v': '家族'}, {'n': '超凡', 'v': '超凡'}, {'n': '日常', 'v': '日常'}, {'n': '伦理', 'v': '伦理'}, {'n': '重生', 'v': '重生'}, {'n': '经营', 'v': '经营'}, {'n': '温情', 'v': '温情'}, {'n': '横屏', 'v': '横屏'}, {'n': '竖屏', 'v': '竖屏'}]}, {'key': 'area', 'name': '地区', 'value': [{'n': '大陆', 'v': '中国大陆'}, {'n': '香港', 'v': '中国香港'}, {'n': '台湾', 'v': '中国台湾'}, {'n': '日本', 'v': '日本'}, {'n': '韩国', 'v': '韩国'}, {'n': '欧美', 'v': '欧美'}, {'n': '英国', 'v': '英国'}, {'n': '泰国', 'v': '泰国'}, {'n': '其它', 'v': '其它'}]}, {'key': 'language', 'name': '语言', 'value': [{'n': '国语', 'v': '国语'}, {'n': '粤语', 'v': '粤语'}, {'n': '英语', 'v': '英语'}, {'n': '韩语', 'v': '韩语'}, {'n': '日语', 'v': '日语'}, {'n': '西班牙语', 'v': '西班牙语'}, {'n': '法语', 'v': '法语'}, {'n': '德语', 'v': '德语'}, {'n': '意大利语', 'v': '意大利语'}, {'n': '泰国语', 'v': '泰国语'}, {'n': '其它', 'v': '其它'}]}, {'key': 'year', 'name': '年份', 'value': [{'n': '今年', 'v': '2026'}, {'n': '去年', 'v': '2025'}, {'n': '更早', 'v': 'year_lte=2024'}, {'n': '90年代', 'v': 'year_gte=1990&year_lte=1999'}, {'n': '80年代', 'v': 'year_gte=1980&year_lte=1989'}, {'n': '1980年以前', 'v': 'year_lte=1979'}]}, {'key': 'status', 'name': '状态', 'value': [{'n': '全集', 'v': '全集'}, {'n': '连载中', 'v': '连载中'}]}, {'key': 'orientation', 'name': '形式', 'value': [{'n': '横屏', 'v': '横屏'}, {'n': '竖屏', 'v': '竖屏'}]}, {'key': 'sort', 'name': '排序', 'value': [{'n': '最新', 'v': 'updated_desc'}, {'n': '最热', 'v': 'heat_desc'}]}]}


zh_FILTER_DEFAULT = ''


zh_SELFTEST = True         # 列表第一张卡角标显示详情链路自检（查完改 False）


zh_SELFTEST_DONE = []


zh_GUEST_PATHS = ('/v1/users/anonymous', '/api/users/anonymous', '/v1/anonymous',
               '/users/anonymous', '/anonymous')


zh_FIELD = {
    "id": "id",
    "name": "title",
    "year": "year",
    "area": "area",
    "lang": "language",
    "actor": "actors",
    "pic": "poster_url",
    "remarks": "remarks"
}


zh_CLASSES = [
    ('all', '全部'),
    ('movie', '电影'),
    ('series', '剧集'),
    ('short_drama', '短剧'),
    ('anime', '动漫'),
    ('variety', '综艺'),
]


def zh_sign_ctx(url, method='GET'):
    """按顶部规则算出 (ts, nonce, sign)。"""
    import hashlib
    import hmac
    import time
    p = urllib.parse.urlsplit(url)
    _pth = (p.path or '/').rstrip('/') or '/'
    ts = str(int(time.time() * (1000 if zh_SIGN_TS_UNIT == 'ms' else 1)))
    if zh_SIGN_NONCE_LEN == 12:
        nonce = '%012x' % (int(time.time() * 1e6) & 0xffffffffffff)
    else:
        # 站点校验 nonce 长度时按配置生成（dongpian17 是 16 字节 = 32 位 hex）
        nonce = os.urandom(48).hex()[:max(6, zh_SIGN_NONCE_LEN)]
    vals = {
        'method': method.upper(), 'path': _pth, 'url': _pth, 'uri': _pth,
        'query': p.query or '', 'qs': p.query or '',
        # search 带问号：站点多半按 path+search 拼，少了 ? 签名就对不上
        'search': ('?' + p.query) if p.query else '',
        'ts': ts, 'timestamp': ts, 'time': ts,
        'nonce': nonce, 'secret': zh_SIGN_KEY, 'key': zh_SIGN_KEY,
    }
    sep = zh_SIGN_SEP.replace('\\n', '\n').replace('\\t', '\t')
    parts = []
    for grp in [x.strip().lower() for x in zh_SIGN_FIELDS.split(',') if x.strip()]:
        # path+query 这种写法表示两段直接相连，中间不加分隔符（找剧/懂片帝就是这样）
        if '+' in grp:
            parts.append(''.join(str(vals.get(g.strip(), zh_SIGN_KEY))
                                 for g in grp.split('+')))
        else:
            parts.append(str(vals.get(grp, zh_SIGN_KEY)))
    raw = sep.join(parts) or (zh_SIGN_KEY + _pth + ts)
    algo = (zh_SIGN_ALGO or 'md5').lower()
    if algo.startswith('hmac'):
        h = algo.split('_')[-1] if '_' in algo else 'sha256'
        sign = hmac.new(zh_SIGN_KEY.encode(), raw.encode(),
                        getattr(hashlib, h, hashlib.sha256)).hexdigest()
    else:
        sign = getattr(hashlib, algo, hashlib.md5)(raw.encode()).hexdigest()
    return ts, nonce, sign


def zh_signed(url, method='GET'):
    """query 模式：把 ts/nonce/sign 拼到 URL 上；没配就原样返回。"""
    if zh_SIGN_MODE != 'query' or not zh_SIGN_KEY:
        return url
    ts, nonce, sign = zh_sign_ctx(url, method)
    kv = []
    for f in [x.strip().lower() for x in zh_SIGN_FIELDS.split(',') if x.strip()]:
        if f in ('ts', 'timestamp', 'time'):
            kv.append('ts=' + ts)
        elif f == 'nonce':
            kv.append('nonce=' + nonce)
    kv.append('sign=' + sign)
    p = urllib.parse.urlsplit(url)
    sep = '&' if p.query else '?'
    return url + sep + '&'.join(kv)


def zh_signed_headers(url, method='GET'):
    """header 模式：返回要加的请求头（sign 在头里，不在 URL）。"""
    if zh_SIGN_MODE != 'header' or not zh_SIGN_KEY:
        return {}
    ts, nonce, sign = zh_sign_ctx(url, method)
    pool = {'ts': ts, 'timestamp': ts, 'nonce': nonce, 'sign': sign}
    out = {}
    for item in (zh_SIGN_HEADERS or '').split(','):
        item = item.strip()
        if '=' not in item:
            continue
        real, logical = item.split('=', 1)
        out[real.strip()] = pool.get(logical.strip().lower(), sign)
    if not out:
        out['X-Sign'] = sign
    return out


def zh_cur_dom():
    """当前域名，给 {host} 占位用。不触发探活 —— 探活本身要发请求、
    请求要带请求头，这里再调 _host() 就是死循环。"""
    try:
        if zh_CUR and zh_CUR[0]:
            return zh_CUR[0].split('://')[-1].rstrip('/')
    except Exception:
        pass
    return (zh_HOSTS[0] if zh_HOSTS else '').split('://')[-1].rstrip('/')


zh_PARSE_API = ''    # 外挂解析站：http://解析站/api/index?appid=10001&videoUrl=


def zh_parse_wrap(u):
    # 最终地址若是网页、或站点自定义协议（lvdou+xxx 这种壳不认的），
    # 就交给第三方解析服务；PARSE_API 留空则完全保持原行为。
    if not zh_PARSE_API or not u:
        return None
    s = str(u)
    if re.search(r'\.(m3u8|mp4|flv|mkv|mov|avi|wmv|webm|ts|m4v|m4s|mp3|m4a|aac|ogg)(\?|$)', s, re.I):
        return None
    return {'parse': 1, 'jx': 1,
            'url': zh_PARSE_API + urllib.parse.quote(s, ''),
            'header': zh_play_header()}


def zh_play_header():
    # 播放器只该拿到 UA（原版 playerContent 返回的就是 {"User-Agent": ua}）。
    # 复用 _headers() 会把 x-ai-movie-* 站点头、Cookie、Referer 全塞给播放器，
    # 壳端 Exo/IJK 拿这些头请求 CDN，容易 403 或被限速（能起播但一直 240K/s）。
    return {'User-Agent': zh_UA}


def zh_headers():
    h = {'Accept-Language': 'zh-CN,zh;q=0.9', 'Accept-Encoding': 'identity', 'User-Agent': zh_UA, 'Accept': 'application/json, text/plain, */*'}
    if zh_COOKIE:
        h['Cookie'] = zh_COOKIE
    if zh_REFERER:
        h['Referer'] = zh_REFERER
    if zh_EXTRA_HEADERS:
        h.update(zh_EXTRA_HEADERS)
        # site-host 这类头写的是"我是哪个域名"：生成时留 {host}，运行时按
        # 当前域名填。写死成抓包那天的域名，换域名/多域名就全被服务端
        # 当成另一个站，详情直接回前端页面
        for _k, _v in list(h.items()):
            if isinstance(_v, str) and '{host}' in _v:
                h[_k] = _v.replace('{host}', zh_cur_dom())
    return h


zh_LAST = {'err': ''}      # 最后一次请求为什么没成，详情页空了要能说出原因


def zh_raw(url, timeout=None):
    to = timeout or zh_TIMEOUT
    url = zh_signed(url)                    # query 模式：签名拼到 URL 上
    _hd = zh_headers()
    _hd.update(zh_signed_headers(url))      # header 模式：签名放请求头
    if zh_USE_REQUESTS:
        try:
            import requests
            zh_s = zh_sess()
            r = zh_s.get(url, headers=_hd, timeout=to)
            if r.status_code == 200:
                zh_LAST['err'] = ''
                return r.text
            zh_LAST['err'] = 'HTTP %s' % r.status_code
        except Exception as _e:
            zh_LAST['err'] = '%s: %s' % (type(_e).__name__, str(_e)[:80])
            # 超时别再拿 urllib 重试一遍：那等于把超时翻倍（实测详情 1 秒
            # 变 6.7 秒），壳端 5 秒就判"没找到数据"。只有证书/协议这类
            # 换实现真有可能好的，才继续往下走
            if 'Timeout' in type(_e).__name__:
                return ''
    try:
        req = urllib.request.Request(url, headers=_hd)
        with urllib.request.urlopen(req, timeout=to, context=zh_ssl_ctx()) as r:
            zh_LAST['err'] = ''
            return zh_read_text(r)
    except Exception as _e:
        if not zh_LAST['err']:
            zh_LAST['err'] = '%s: %s' % (type(_e).__name__, str(_e)[:80])
        return ''


def zh_json(url, timeout=None):
    txt = zh_raw(url, timeout)
    if not txt:
        return {}
    try:
        j = json.loads(txt)
        return j if isinstance(j, dict) else {}
    except Exception:
        return {}


def zh_dig(obj, path):
    """按 'a.b.c' 取嵌套值，取不到返回 None。"""
    cur = obj
    for part in str(path or '').split('.'):
        if not part:
            continue
        if isinstance(cur, dict):
            cur = cur.get(part)
        elif isinstance(cur, list) and part.isdigit():
            i = int(part)
            cur = cur[i] if i < len(cur) else None
        else:
            return None
        if cur is None:
            return None
    return cur


def zh_looks_vod(d):
    """一条记录像不像"影片"：有名字字段 + 有 id 字段。"""
    if not isinstance(d, dict):
        return False
    ks = set(k.lower() for k in d.keys())
    has_name = bool(ks & set(['name', 'title', 'vod_name', 'subject', '显示名']))
    has_id = bool(ks & set(['id', 'vid', 'vod_id', 'key', 'slug', 'uuid']))
    return has_name and has_id


def zh_find_list(obj, depth=0):
    """不认死 KEY_LIST：递归找出响应里第一个"影片数组"。

    站点各接口结构不一样（首页是 sections[0].cards、分类是 cards、详情是单个对象），
    写死一个键路径换个接口就空。这里是自动兜底，KEY_LIST 配对了仍然优先用它。
    """
    if depth > 5 or obj is None:
        return []
    if isinstance(obj, list):
        if obj and zh_looks_vod(obj[0]):
            return obj
        for x in obj[:3]:
            r = zh_find_list(x, depth + 1)
            if r:
                return r
        return []
    if isinstance(obj, dict):
        for v in obj.values():
            r = zh_find_list(v, depth + 1)
            if r:
                return r
    return []


def zh_items(j):
    """列表接口的条目：先按配置的 KEY_LIST 取，取不到就自适应找。"""
    try:
        got = zh_dig(j, zh_KEY_LIST)
    except Exception:
        got = None
    if isinstance(got, list) and got:
        return got
    return zh_find_list(j)


def zh_is_official(ln):
    """官方线路判定：label 含"官方"，或 provider_id 是 official-*/bytevod-*。"""
    label = str(ln.get('label') or '')
    prov = str(ln.get('provider_id') or '').lower()
    return ('官方' in label or prov.startswith('official')
            or prov.startswith('bytevod'))


def zh_line_name(ln):
    """线路名简化：'1080P-官方Z · 普通话' → '官方Z'；带 4K 的保留 4K 前缀。"""
    label = str(ln.get('label') or ln.get('play_from')
                or ln.get('provider_id') or '线路').strip()
    if '官方' in label:
        base = label.split('·')[0].strip()
        for seg in reversed(base.split('-')):
            if '官方' in seg:
                nm = seg.strip()
                if '4K' in base.upper() and not nm.upper().startswith('4K'):
                    nm = '4K' + nm
                return nm
    return label


zh_LINES_CACHE = {}     # 集 token → 线路表（同一集重复进详情不再请求）


def zh_multi_lines(eps, budget=None):
    """整季按"线路"克隆成多列，让影视仓能切线路。

    真站详情只给一串 token，线路在 GET PLAY_RESOLVE 的 line_options 里。
    取前几条（官方/K4K 优先），每列写成 第N集$token@@线路id，播放时按 id 选线。
    线路少或没配 PLAY_LINE_SEP 就返回 None，沿用单列。
    """
    if not (zh_PLAY_RESOLVE and zh_PLAY_LINE_SEP) or not eps:
        return None
    t0 = zh_ep_url(eps[0])
    if not t0:
        return None
    if budget is not None and budget < 0.6:
        # 只剩不到 0.6 秒就别试了；只要还有 0.6 秒以上就值得拉一次 ——
        # 实测热连接 0.3~0.6 秒能回，冷启动失败也只是这一次没线路 tab，不影响打开
        return None
    # 冷启动第一次要握手 1.5 秒，给 1.2 秒必失败；失败就老实回单列 ——
    # 单列照播（playerContent 自己换票），只是详情页少几个线路 tab。
    # 网络热了（第二次进、或缓存命中）自然就全出来
    _to_l = min(zh_TIMEOUT, 3) if budget is None else max(0.8, min(1.2, budget - 0.3))
    j = zh_LINES_CACHE.get(t0) if len(zh_LINES_CACHE) < 60 else None
    if j is None:
        for _att in (0, 1):
            try:
            # 这里多一次请求只为拿到"线路表"。详情页本来 0.3 秒能出，被这条
            # 拖到 4 秒以上壳端就超时了（实测抖动 0.6~4.3s），所以给短超时，
            # 慢就退回单列 —— 少几个线路 tab 也比详情页空白强
                j = zh_json(zh_url(zh_PLAY_RESOLVE, token=t0) + zh_PLAY_RESOLVE_Q,
                          timeout=_to_l)
                if j:
                    break
            except Exception:
                j = None
            if _att == 0:
                # 冷启动第一次要握手，偶尔卡满 3 秒；再给一次就稳了。一次失败
                # 直接退回单列，壳里少七八条线路，看着像"多源没了"
                try:
                    time.sleep(0.2)
                except Exception:
                    pass
        if not j:
            return None
        if j and len(zh_LINES_CACHE) < 60:
            zh_LINES_CACHE[t0] = j      # 同一集再进详情不再拉线路表
    lines = zh_dig(j, zh_PLAY_LINES_KEY)
    if not isinstance(lines, list):
        return None
    pre = zh_PLAY_TICKET or 'resolve://'
    pick = [x for x in lines
            if isinstance(x, dict) and x.get('id')
            and str(x.get('url') or '').startswith(pre)]
    if len(pick) < 1:
        return None
    # 官方线路优先：够两条就只留官方的（普通资源站线路码率低、常 503）
    _off = [x for x in pick if zh_is_official(x)]
    if len(_off) >= 2:
        pick = _off

    def _sc(ln):
        zh_s = 2
        if zh_is_official(ln):
            zh_s -= 2
        if '4K' in str(ln.get('label') or '').upper():
            zh_s -= 1
        return zh_s

    pick.sort(key=_sc)
    froms, urls = [], []
    _used = {}
    for ln in pick:          # 线路全部按实展现（13 条就列 13 条），不截断
        lid = str(ln.get('id'))
        nm = zh_line_name(ln)
        if nm in _used:                 # 同名线路加序号，壳端才分得清
            _used[nm] += 1
            nm = '%s%d' % (nm, _used[nm])
        else:
            _used[nm] = 1
        parts = []
        for i, e in enumerate(eps):
            u = zh_ep_url(e)
            if u:
                parts.append('%s$%s%s%s' % (zh_ep_name(e, i), u, zh_PLAY_LINE_SEP, lid))
        if parts:
            froms.append(nm or '线路%d' % (len(froms) + 1))
            urls.append('#'.join(parts))
    if not froms:
        return None
    while len('$$$'.join(urls)) > 150000 and len(urls) > 3:
        # 壳端要把整串 vod_play_url 塞进详情页的线段表。长番（200 集以上）
        # 乘十几条线路能到 300KB，解析明显发卡，所以设个上限；但**至少保 3 条**，
        # 不能砍成单列 —— 用户要的就是能切线路。150KB 约等于 250 集 × 3 线。
        froms.pop()
        urls.pop()
    return '$$$'.join(froms), '$$$'.join(urls)


def zh_vod_score(d):
    """给一个 dict 打"像不像影片详情"的分。

    详情响应常见 {"card": {...}} / {"data": {...}}；如果只找"第一个数组"，
    会落进剧集数组（{title, token}），详情直接空 —— dongpian17 就是这样丢的。
    """
    ks = set(k.lower() for k in d.keys())
    s = 0
    if ks & set(['episodes', 'lines', 'play_url', 'plays', 'sources', 'videos']):
        s += 4
    if ks & set(['pic', 'poster', 'cover', 'image', 'thumb']):
        s += 3
    if ks & set(['remarks', 'score', 'year', 'area', 'actors', 'director']):
        s += 2
    if ks & set(['content', 'desc', 'description', 'intro', 'blurb']):
        s += 2
    return s


def zh_bad(vid, why=''):
    """详情取不到时回一条"说清原因"的记录。

    以前直接回空 list，壳里就是"没找到数据"，用户只能截图问人；
    现在片名位置会写着具体原因（超时/HTTP 401/字段不对），一看就知道下一步该改哪。
    """
    return {'vod_id': str(vid or ''),
            'vod_name': zh_s('⚠ ' + str(why or '详情为空')),
            'vod_pic': '',
            'vod_content': '详情没取到：%s' % (why or ''),
            # 给一条"用 id 直接换票"的播放项：壳端只要看到 vod_play_url 非空
            # 就照常渲染详情页，不会整页判空；播放时 _play_two_step 拿这个 id
            # 去 resolve 照样能换出真地址。
            'vod_play_from': '线路',
            'vod_play_url': ('正片$%s' % vid) if vid else '',
            'vod_remarks': '详情超时'}


def zh_one(j):
    """详情接口：本身是影片对象，或藏在 card/data/... 里的那一条。"""
    if zh_looks_vod(j):
        return j
    best, bs = {}, -1

    def walk(o, depth=0):
        nonlocal best, bs
        if depth > 5 or o is None:
            return
        if isinstance(o, dict):
            if zh_looks_vod(o):
                sc = zh_vod_score(o)
                if sc > bs:
                    best, bs = o, sc
            for v in o.values():
                walk(v, depth + 1)
        elif isinstance(o, list):
            for x in o[:6]:
                walk(x, depth + 1)

    walk(j)
    return best


def zh_unwrap(v):
    """外层记录套着内层卡片时，自动下钻一层。

    真站上一条影片常长这样（前端自己拍平，接口并不拍平）：
        {"variant_id":"av_x","card":{"title":"...","poster_url":"..."}}
    若 FIELD 记的是外层键名（name=title），取值永远是空 —— 影视仓里就是
    一片灰框、没名字没图。这里在名字取不到时往常见容器键钻一层救回来；
    FIELD 已经带点号（card.title）时原样放行。
    """
    if not isinstance(v, dict):
        return {}
    _fn = zh_FIELD.get('name') or ''
    if not _fn:
        return v
    if zh_pick(v, _fn, '') not in ('', None):
        return v
    _leaf = _fn.split('.')[-1]
    for _k in ('card', 'subject', 'item', 'info', 'data', 'vod', 'movie',
               'video', 'variant'):
        _in = v.get(_k)
        if isinstance(_in, dict) and zh_pick(_in, _leaf, '') not in ('', None):
            return _in
    return v


def zh_pick(v, key, dft=''):
    if not key:
        return dft
    got = zh_dig(v, key)
    return dft if got is None else got


def zh_post_json(url, obj):
    """POST JSON（签名按 POST 算）。两段式播放的第二段要用。"""
    _body = json.dumps(obj).encode('utf-8')
    url2 = zh_signed(url, 'POST')
    hd = zh_headers()
    hd['Content-Type'] = 'application/json'
    hd.update(zh_signed_headers(url, 'POST'))
    if zh_USE_REQUESTS:
        try:
            import requests
            r = zh_sess().post(url2, headers=hd, data=_body, timeout=zh_TIMEOUT)
            if 200 <= r.status_code < 300:
                return json.loads(r.text)
            # 401/403 也要把 body 交回去：站点用
            # {"code":"playback_user_session_required"} 表示"缺游客会话"。
            # 以前这里吞掉返回 {}，调用方看不到 code 就永远不会去开游客会话，
            # 换票一直失败 → 只能拿直链兜底 → 点 4K 播出来是 1080P
            try:
                _e = json.loads(r.text)
                if isinstance(_e, dict):
                    return _e
            except Exception:
                pass
        except Exception:
            pass
    try:
        req = urllib.request.Request(url2, data=_body, headers=hd, method='POST')
        with urllib.request.urlopen(req, timeout=zh_TIMEOUT, context=zh_ssl_ctx()) as r:
            return json.loads(zh_read_text(r))
    except Exception as _ex:
        _bd = getattr(_ex, 'read', None)
        if _bd:
            try:
                _j = json.loads(_bd().decode('utf-8', 'ignore'))
                if isinstance(_j, dict):
                    return _j
            except Exception:
                pass
        return {}


zh_GUEST_TRIED = [False, 0.0]   # [是否开过, 上次尝试时间]


def zh_guest():
    """站点要游客会话时，POST 一次匿名会话，把 cookie 存回 COOKIE。

    官方线路按游客配额计费，有会话就能免登录拿到 m3u8；换票返回
    playback_user_session_required 时靠它自动恢复，不用人去粘 cookie。
    """
    global zh_COOKIE
    if zh_COOKIE:
        return True
    # 以前是一次性开关：第一次开会话失败（网络抖动/503/429）就永久放弃，
    # 整个进程剩下的时间只能走直链 → 清晰度一直 1080P。原版 _logged_in 是
    # 失败还能再来，这里改成"20 秒内不连打，过了就重试"。
    _now = time.time()
    if zh_GUEST_TRIED[1] and _now - zh_GUEST_TRIED[1] < 20:
        return False
    zh_GUEST_TRIED[1] = _now
    zh_GUEST_TRIED[0] = True
    for p in zh_GUEST_PATHS:
        _u = zh_host() + zh_API + p
        # 先用 requests.Session：站点一次回三条 Set-Cookie，第一条是清除指令
        # （ai_movie_session= 空值），只认第一条等于会话没建，换票依旧 401，
        # 最后退直链 → 4K 掉成 1080P。Session 的 jar 会取到最后那条有效 JWT；
        # 另外 urllib 打这个端点会被 nginx 回 405。
        if zh_USE_REQUESTS:
            try:
                hd = zh_headers()
                hd['Content-Type'] = 'application/json'
                hd.update(zh_signed_headers(_u, 'POST'))
                zh_s = zh_sess()
                r = zh_s.post(_u, headers=hd,
                            json={'anonymous_id': 'web_%s' % uuid.uuid4()},
                            timeout=min(zh_TIMEOUT, 15))
                if 200 <= r.status_code < 300:
                    _ck = ''
                    try:
                        _ck = zh_s.cookies.get('ai_movie_session') or ''
                    except Exception:
                        _ck = ''
                    if not _ck:
                        for _v in (r.headers.get('set-cookie') or '').split(','):
                            if _v.strip().startswith('ai_movie_session=') and len(_v.strip()) > 40:
                                _ck = _v.strip().split(';')[0]
                    if _ck:
                        zh_COOKIE = _ck if '=' in _ck else ('ai_movie_session=' + _ck)
                    return True
            except Exception:
                pass
        try:
            body = json.dumps({'anonymous_id': 'web_%s' % uuid.uuid4()}).encode('utf-8')
            hd = zh_headers()
            hd['Content-Type'] = 'application/json'
            hd.update(zh_signed_headers(_u, 'POST'))
            req = urllib.request.Request(_u, data=body, headers=hd, method='POST')
            with urllib.request.urlopen(req, timeout=zh_TIMEOUT, context=zh_ssl_ctx()) as r:
                ck = ''
                for k, v in r.headers.items():
                    if k.lower() == 'set-cookie' and len(v) > 40:
                        ck = v.split(';')[0]
                        break
                if ck:
                    zh_COOKIE = (zh_COOKIE + '; ' + ck) if zh_COOKIE else ck
                    return True
                if 200 <= r.status < 300:
                    return True
        except Exception:
            continue
    return False


def zh_pagecount(j, pg, n):
    """翻页上限：响应给 pagecount 就用它，其次看 pagination.has_more，
    最后按"这页塞满了就还有下一页"兜底。

    以前只认 KEY_PAGE，REST 站根本没有这个字段 → pagecount 恒 K1，
    影视仓只能翻一页，后面几万条内容全看不到。
    """
    v = zh_dig(j, zh_KEY_PAGE)
    try:
        if v:
            return int(v)
    except Exception:
        pass
    pm = j.get('pagination') if isinstance(j, dict) else None
    if isinstance(pm, dict) and ('has_more' in pm):
        return pg + 1 if pm.get('has_more') else pg
    if isinstance(j, dict):
        # 有的站把 pageCount 放在最外层（323433ssdfd 的 filter/vod）。
        # 但它这个字段只按"当次请求"算（total 24 / pageCount 1），照抄就只剩
        # 一页；这页塞满了就至少还有下一页，按满页往前放一格。
        for k in ('pageCount', 'page_count', 'pagecount', 'pages'):
            if isinstance(j.get(k), int) and j.get(k) > 0:
                _pc = j[k]
                if _pc <= pg and n >= zh_PAGE_LIMIT:
                    return pg + 1
                return _pc
        for k in ('total', 'count', 'total_count'):
            if isinstance(j.get(k), int) and j.get(k) > 0:
                return (j[k] + max(1, n) - 1) // max(1, n)
    return pg + 1 if n >= zh_PAGE_LIMIT else pg


def zh_fill_episodes(v, vid, budget=None):
    """详情内嵌剧集不全时补页：/catalog/{id}/episodes?limit=48&offset=N 一直拉到没有。

    长剧（几十上百集）详情只内嵌前 N 集，不补齐后面几集的 token 全是空的。
    """
    if not zh_PATH_EPISODES or not vid:
        return v
    eps = v.get('episodes') or v.get('playlist') or []
    if not isinstance(eps, list):
        return v
    try:
        total = int(v.get('episode_count') or v.get('total_episode_count') or 0)
    except Exception:
        total = 0
    if not total or total <= len(eps):
        return v
    out = list(eps)
    off = len(out)
    _t_f = time.time()
    for _ in range(4):      # 上限 4 页：几十集够补，别让一部长剧把详情拖成 20 秒
        if budget is not None and (budget - (time.time() - _t_f)) < 0.9:
            break           # 余量不够就带着现有集数先回去
        u = zh_url(zh_PATH_EPISODES, id=vid)
        u += ('&' if '?' in u else '?') + 'limit=%d&offset=%d' % (zh_EPISODES_LIMIT, off)
        try:
            j = zh_json(u)
        except Exception:
            break
        more = None
        for k in ('episodes', 'list', 'items'):
            if isinstance(j.get(k), list):
                more = j[k]
                break
        if not isinstance(more, list) or not more:
            break
        out.extend(more)
        pgm = j.get('episode_pagination') or j.get('pagination') or {}
        if isinstance(pgm, dict) and pgm.get('has_more') is False:
            break
        off += len(more)
    v['episodes'] = out
    return v


zh_TLS = []


def zh_sess():
    """每个线程各复用一个 requests.Session。

    以前是全局一个 Session。电脑上单线程自测没事，但影视仓会同时拉几个
    分类、又在详情页并发请求，Session 的连接池是共享的，多线程一起用会串号
    或直接抛异常 —— 表现就是"栏目能出来，点进影片没数据"。
    改成线程局部：连接照样复用，线程之间互不干扰。
    """
    try:
        import threading
        if not zh_TLS:
            zh_TLS.append(threading.local())
        tls = zh_TLS[0]
        s = getattr(tls, 'sess', None)
        if s is not None:
            return s
        import requests
        s = requests.Session()
        s.verify = False
        tls.sess = s
        return s
    except Exception:
        return None


zh_CUR = []


def zh_host():
    """直接用 HOSTS[0]，不为"探活"多发一个请求（省一个来回）。"""
    if zh_CUR:
        return zh_CUR[0]
    zh_CUR.append(zh_HOSTS[0] if zh_HOSTS else '')
    return zh_CUR[0]


def zh_clean(s):
    return re.sub(r'<[^>]+>', '', str(s or '')).strip()


def zh_s(x):
    """把任何值收敛成字符串。

    TVBox 的 vod_* 字段是强类型字符串：接口给的 actors/directors 是数组，
    原样塞进 vod_actor，壳端反序列化遇到 BEGIN_ARRAY 会整个详情解析失败 ——
    表现正是"列表能翻、点进去没找到数据"。列表卡片不带这两个字段，所以列表
    一直是好的，只有详情崩。原版懂片帝用 "、".join() 处理过，模板漏了。
    """
    if isinstance(x, (list, tuple)):
        return '、'.join(zh_s(i) for i in x if i not in (None, '', []))
    if isinstance(x, dict) or x is None:
        return ''
    return str(x)


def zh_vod(v, full=False, budget=None):
    _outer = v
    v = zh_unwrap(v)
    # id 常留在外层（variant_id），下钻后取不到就往回找一次
    _vid = zh_pick(v, zh_FIELD.get('id'), '') or zh_pick(_outer, zh_FIELD.get('id'), '')
    d = {
        'vod_id': zh_s(_vid),
        'vod_name': zh_s(zh_pick(v, zh_FIELD.get('name'), '')),
        'vod_pic': zh_s(zh_pick(v, zh_FIELD.get('pic'), '')),
        'vod_remarks': zh_s(zh_pick(v, zh_FIELD.get('remarks'), '')),
        'vod_year': zh_s(zh_pick(v, zh_FIELD.get('year'), '')),
        'vod_area': zh_s(zh_pick(v, zh_FIELD.get('area'), '')),
    }
    if full:
        # 简介：接口上是 description，原版就是 content→description→blurb 三级
        # 兜底；模板只认 FIELD['content']，这站 FIELD 里没这一项，简介一直空
        d['vod_content'] = zh_s(zh_clean(
            zh_pick(v, zh_FIELD.get('content'), '') or zh_pick(v, 'description', '')
            or zh_pick(v, 'blurb', '') or zh_pick(v, 'summary', '')))
        d['vod_actor'] = zh_s(zh_pick(v, zh_FIELD.get('actor'), ''))
        d['vod_director'] = zh_s(zh_pick(v, zh_FIELD.get('director'), '')
                               or zh_pick(v, 'directors', ''))
        pf = zh_pick(v, zh_FIELD.get('play_from'), '')
        pu = zh_pick(v, zh_FIELD.get('play_url'), '')
        if not pu:
            # 顺序很关键：先拉线路表，再补页。
            # 以前补页在前，长剧（26 集要补 2~3 页）把预算吃光，线路表那步挂着
            # budget<1.1 的闸门直接跳过 —— 详情页就只剩一个"线路"tab，而播放
            # 本身是好的。线路表只依赖第 1 集 token，第 1 集一定在详情内嵌里。
            _eps0 = v.get('episodes') or v.get('playlist') or []
            _ml = zh_multi_lines(_eps0, budget=budget) if zh_DETAIL_LINES else None
            # 补页要给长剧翻好几页，没有余量就跳过：详情先能打开最重要
            if budget is None or budget > 0.9:
                try:
                    v = zh_fill_episodes(v, str(zh_pick(v, zh_FIELD.get('id'), '')),
                                       budget=budget)
                except Exception:
                    pass
            _eps1 = v.get('episodes') or v.get('playlist') or []
            if _ml and len(_eps1) > len(_eps0):
                # 补页后集数变多，用补全的列表重拼一遍；线路表已在 _LINES_CACHE
                # 里，这一遍不再发请求，纯本地拼装
                _ml2 = zh_multi_lines(_eps1, budget=None)
                if _ml2:
                    _ml = _ml2
            if _ml:
                pf, pu = _ml
            else:
                _pf2, _pu2 = zh_play_of(v)
                pf = pf or _pf2
                pu = pu or _pu2
        d['vod_play_from'] = pf
        d['vod_play_url'] = pu
    return d


def zh_ep_url(ep):
    for k in ('url', 'token', 'link', 'play_url', 'src', 'file', 'video_url'):
        v = ep.get(k)
        if v:
            return str(v)
    return ''


def zh_ep_name(ep, i=0):
    for k in ('name', 'title', 'display_name', 'episode_name'):
        if ep.get(k):
            return str(ep[k])
    n = ep.get('number')
    return ('第%s集' % n) if n not in (None, '') else ('第%d集' % (i + 1))


def zh_seg_of(eps):
    parts = []
    for i, e in enumerate(eps):
        u = zh_ep_url(e)
        if u:
            parts.append('%s$%s' % (zh_ep_name(e, i), u))
    return '#'.join(parts)


def zh_play_of(v):
    """没配 play_url 时的兜底：从 lines / episodes / playlist 拼出 TVBox 的两列。

    真站（dongpian17 这类）详情返回的是 lines[].episodes[].token，不是苹果CMS的
    vod_play_url 字符串，拼一下才能被影视仓认。
    """
    froms, urls = [], []
    lines = v.get('lines') or v.get('play_lines') or v.get('line_list') or []
    if isinstance(lines, dict):
        lines = [lines]
    if isinstance(lines, list):
        for ln in lines:
            if not isinstance(ln, dict):
                continue
            eps = ln.get('episodes') or ln.get('list') or ln.get('items') or []
            if not isinstance(eps, list) or not eps:
                continue
            seg = zh_seg_of([e for e in eps if isinstance(e, dict)])
            if seg:
                froms.append(str(ln.get('name') or ln.get('label')
                                 or ln.get('title') or '线路%d' % (len(froms) + 1)))
                urls.append(seg)
    if not froms:
        eps = (v.get('episodes') or v.get('playlist') or v.get('sources')
               or v.get('videos') or v.get('play_list') or [])
        if isinstance(eps, dict):
            eps = [x for x in eps.values() if isinstance(x, dict)] or []
        if isinstance(eps, list) and eps:
            seg = zh_seg_of([e for e in eps if isinstance(e, dict)])
            if seg:
                froms, urls = ['线路'], [seg]
    return '$$$'.join(froms), '$$$'.join(urls)


def zh_ext_q(ext):
    """壳端选中的筛选项拼成 query。空 extend 返回空串，等于老行为不变。

    这类站的筛选就是普通 query（genre=喜剧&area=大陆），不像苹果CMS 那样把
    条件塞进路径段。以前 categoryContent 只看 window，extend 里的条件一条都
    没发出去 —— UI 上有下拉、点了没反应，就是这里。
    """
    if not isinstance(ext, dict):
        return ''
    out = []
    for k, v in sorted(ext.items()):
        if v in (None, ''):
            continue
        k = str(k)
        if k in ('window', 'page', 'off', 'lim', 'pg'):   # 模板自己用的键，别带到接口上
            continue
        _sv = str(v)
        if '=' in _sv:
            # 筛选项本身就是参数串（年份"更早" = year_lte=2024），原样带过去；
            # 拼成 "year=year_lte%3D2024" 服务端不认，等于点了没反应
            out.append(_sv)
        else:
            out.append('%s=%s' % (urllib.parse.quote(k), urllib.parse.quote(_sv)))
    return ('&' + '&'.join(out)) if out else ''


def zh_url(path, **kw):
    p = path
    for k, v in kw.items():
        p = p.replace('{%s}' % k, urllib.parse.quote(str(v)))
    return zh_host() + zh_API + p


def zh_merge_q(u, extra):
    """把筛选条件并到 URL 上，同名的以筛选为准。

    路径模板里常写死一个默认值（sort=heat_desc）。不剔掉就变成
    `?sort=heat_desc&...&sort=updated_desc`，服务端取哪个全看实现 ——
    用户在下拉里选"最新"却没反应，就是这么来的。
    """
    if not extra:
        return u
    base, _, q = u.partition('?')
    ek = set(e.split('=', 1)[0] for e in extra.lstrip('&').split('&') if e)
    keep = [seg for seg in (q or '').split('&')
            if seg and seg.split('=', 1)[0] not in ek]
    return base + '?' + '&'.join(keep + [extra.lstrip('&')])


def zh_search_url(key, pg):
    """搜索结果的分页：路径里没写 {pg} 就自己补 page/limit。

    以前搜索只带 q，结果只有第一页，等于搜不到老片。
    """
    # {off}/{lim} 也一起给：offset 分页的站没有这两个就永远只回第一页
    _lim = zh_PAGE_LIMIT
    try:
        _pg = int(pg or 1)
    except Exception:
        _pg = 1
    u = zh_url(zh_PATH_SEARCH, key=key, pg=pg,
             off=max(0, (_pg - 1) * _lim), lim=_lim)
    if '{pg}' not in zh_PATH_SEARCH:
        u += ('&' if '?' in u else '?') + 'page=%d&limit=%d' % (_pg, _lim)
    return u


def zh_line_url(d2):
    """从换票响应里取真实播放地址。

    站点额度耗尽、或某条线路挂掉时会回一张 .jpg 占位图（url_kind 仍写 mp4），
    那种地址壳端播不了，必须换下一条线；反过来 bytetos/onews 这类对象存储
    直链没有扩展名，不能只认 .m3u8，否则真地址也被丢掉。
    """
    ln = zh_dig(d2, zh_PLAY_LINE_KEY)
    if not isinstance(ln, dict):
        return ''
    for k in ('play_url', 'url', 'src', 'file', 'm3u8'):
        u = str(ln.get(k) or '')
        if not u.startswith('http'):
            continue
        low = u.split('?')[0].lower()
        if low.endswith(('.jpg', '.jpeg', '.png', '.webp', '.gif', '.bmp')) \
                or 'byteimg.com' in low:
            continue
        if low.endswith(('.m3u8', '.mp4', '.flv', '.ts', '.mkv')) \
                or ln.get('url_kind') in ('mp4', 'm3u8', 'hls', 'video') \
                or any(x in low for x in ('/vid/', '/video/', '/hls/', '/tos-cn-v-')):
            return u
    return ''


def zh_play_two_step(raw, flag=''):
    """两段式换票：token → 线路表 → ticket → 真实地址。

    dongpian 的形状：GET /v1/playback/resolve/{token}?view=compact
    拿到 33 条 line_options（url 是 resolve://<ticket>），
    再 POST /v1/playback/resolve-line?view=compact {"ticket": ...}
    换出 mp4/m3u8。选线顺序：详情指定的 id → selected → 官方 → 其余。
    """
    token, line_id = str(raw or ''), ''
    if zh_PLAY_LINE_SEP and zh_PLAY_LINE_SEP in token:
        token, line_id = token.split(zh_PLAY_LINE_SEP, 1)
    if '$' in token:
        # 壳端传过来的是 vod_play_url 里的一整段："第1集$av_xxx@@线路id"。
        # 不剥掉"第1集$"这层，token 就带着中文集名去 resolve，服务端直接
        # 400 invalid_public_playback_id —— 表现就是"详情能开、点播放没反应"。
        token = token.split('$', 1)[1]
    try:
        j = zh_json(zh_url(zh_PLAY_RESOLVE, token=token) + zh_PLAY_RESOLVE_Q)
    except Exception:
        return ''
    lines = zh_dig(j, zh_PLAY_LINES_KEY)
    if not isinstance(lines, list) or not lines:
        lines = zh_find_list(j)
    if not lines:
        return ''
    order = []
    if line_id:
        for ln in lines:
            if isinstance(ln, dict) and str(ln.get('id') or '') == str(line_id):
                order.append(ln)
    order += [x for x in lines if isinstance(x, dict) and x.get('selected')]
    order += [x for x in lines if isinstance(x, dict)]
    direct, tickets, spec_tk, spec_direct = [], [], '', ''
    for ln in order:
        url = str(ln.get('url') or '')
        need = bool(ln.get('resolve_required'))
        if url.startswith('http') and not need:
            if line_id and str(ln.get('id') or '') == str(line_id):
                spec_direct = url
            direct.append(url)
            continue
        if not zh_PLAY_LINE_API:
            if url.startswith('http'):
                direct.append(url)
            continue
        tk = ''
        if zh_PLAY_TICKET and url.startswith(zh_PLAY_TICKET):
            tk = url[len(zh_PLAY_TICKET):]
        elif url.startswith('resolve://'):
            tk = url.split('://', 1)[1]
        if tk and tk not in tickets:
            tickets.append(tk)
        if line_id and tk and not spec_tk and str(ln.get('id') or '') == str(line_id):
            # 记住用户点的那条线的 ticket：它必须优先，不能让别人顶上
            spec_tk = tk
    if spec_direct:
        # 用户点的那条线本身就是直链，直接给，别被别的线的直链顶掉
        return spec_direct
    tickets = tickets[:3]

    def zh_one(tk):
        for _att in (0, 1):
            try:
                d2 = zh_post_json(zh_host() + zh_API + zh_PLAY_LINE_API + zh_PLAY_LINE_Q,
                                {'ticket': tk})
            except Exception:
                return ''
            if _att == 0 and str(d2.get('code') or '') == 'playback_user_session_required':
                # 官方线路要先有会话：开一次游客会话，带上 cookie 再换一次
                if zh_guest():
                    continue
            return zh_line_url(d2)
        return ''

    if not tickets:
        return ''
    _spec = spec_tk
    if not _spec and direct:
        # 没点具体线路（或该线没有 ticket）：直链优先，省一次换票
        return direct[0]
    if _spec:
        # 用户点的是哪条线就给哪条线的地址。以前这里直接并发抢票，10 条线
        # 谁的 ticket 先回来用谁 —— 点"专享4K-Y"实际播的是"官方B"（1080P），
        # 表现就是"同一线路原版 4K、这个源 1080P"。所以指定的先单独试。
        u = zh_one(_spec)
        if u:
            return u
        # 指定线路换票失败（额度/线路挂）才允许拿别的线顶上，保证能播
    # 串行换票，一次一张。原版就是一次播放只换用户选的那一条，所以永远不会
    # 撞限流；而这里原先并发 4 路去抢十几张票 —— 站点对并发换票直接回
    # 429 rate_limit_exceeded（实测 6 并发里 2 个 429），一旦撞上大部分线路
    # 就换不出来，最后退到直链，4K 又变成 1080P。
    for tk in tickets:
        u = zh_one(tk)
        if u:
            return u
        try:
            time.sleep(0.25)
        except Exception:
            pass
    return ''


def zh_nest_cats(j):
    """首页把"分类和片单套在一起"的形态：data.categories[].videos。

    这类 web 接口一次就回 {"data":{"categories":[{"type_id":1,
    "type_name":"电影","videos":[…]}, …]}}：分类在 data.categories，片单在
    每个分类的 videos 里。不单独认这个形状，homeContent 就只能捡到第一个
    分类的几条片子、分类列表空着（影视仓首页一片空白）。
    返回 (分类列表, 片单)。
    """
    d = j.get('data') if isinstance(j, dict) else None
    if not isinstance(d, dict):
        return [], []
    for v in d.values():
        if not (isinstance(v, list) and v and isinstance(v[0], dict)):
            continue
        c0 = v[0]
        if not ('type_id' in c0 or 'type_name' in c0):
            continue
        if not any(isinstance(x, list) and x for x in c0.values()):
            continue
        cls, vods = [], []
        for c in v:
            if not isinstance(c, dict):
                continue
            tid = c.get('type_id')
            if tid in (None, ''):
                tid = c.get('type_en') or ''
            nm = c.get('type_name') or c.get('name') or ''
            if str(tid) and nm:
                cls.append((str(tid), str(nm)))
            for x in c.values():
                if isinstance(x, list) and x and zh_looks_vod(x[0]):
                    vods.extend(x)
        return cls, vods
    return [], []


class ZhSpider(object):
    def __init__(self):
        self.extend = ''

    def init(self, extend=''):
        self.extend = extend or ''
        # 预热：壳里第一次点详情时，DNS 解析 + TLS 握手常常一次吃掉 1.5~2 秒，
        # 加上详情本体和线路表就顶到壳端 5 秒判空线上，页面直接全白。
        # 放到 init 里先把这一步做掉 —— 壳启动本来就慢，这段不占详情的时间预算。
        # 全程 try：预热失败绝不能影响正常使用。
        try:
            import socket
            _h = (zh_host() or '').replace('https://', '').replace('http://', '')
            _h = _h.split('/')[0].split(':')[0]
            if _h:
                socket.getaddrinfo(_h, 443)
        except Exception:
            pass
        if zh_USE_REQUESTS:
            try:
                zh_sess()
            except Exception:
                pass

    def getName(self):
        return zh_NAME

    def homeContent(self, filter=False):
        cls = [{'type_id': str(t), 'type_name': n} for t, n in zh_CLASSES]
        _nest = []
        if not cls:
            j = zh_json(zh_url(zh_PATH_LIST, tid=1, pg=1, off=0, lim=zh_PAGE_LIMIT))
            raw = zh_dig(j, zh_KEY_CLASS) or []
            cls = [{'type_id': str(zh_pick(c, 'type_id', '')),
                    'type_name': zh_pick(c, 'type_name', '')} for c in raw]
            if not cls:
                _nc, _nest = zh_nest_cats(j)
                cls = [{'type_id': t, 'type_name': n} for t, n in _nc]
        out = {'class': cls}
        # 壳不一定用 filter=True 调 homeContent（有的只调 homeContent()）：
        # 只在 filter 时给的话界面里连筛选条都不出现。这里是纯内存拼装，零开销。
        out['filters'] = {}
        if zh_FILTERS_TID:                     # 每个分类各自的筛选行（形状不一样时必须用它）
            for c in cls:
                g = zh_FILTERS_TID.get(c['type_id']) or []
                if g:
                    out['filters'][c['type_id']] = [dict(f) for f in g]
        if zh_FILTERS:                         # 榜单/地区这类，壳端渲染成下拉
            for c in cls:
                if out['filters'].get(c['type_id']):
                    continue
                out['filters'][c['type_id']] = [dict(f) for f in zh_FILTERS]
        # 首页推荐：真拉一页，打开就有内容。取不到就空着，不影响分类
        try:
            _l = [zh_vod(x) for x in (_nest or [])][:zh_PAGE_LIMIT]
            if not _l:
                # 走 categoryContent 的取数路径，别在这里自己拼 URL：
                # 它的第一段分类常是 all，而真站 kind=all 直接 400（dongpian20、
                # zhaoju4 都是），自己拼就只能拿回空白 —— 进壳后首页一片空，
                # 看着像"栏目加载不出来"。categoryContent 里已把 kind=all 剔掉。
                _cand = ([cls[0]['type_id']] if cls else []) + \
                        [t for t, _ in zh_CLASSES[1:3]]
                for _t in _cand:
                    try:
                        _l = self.categoryContent(_t, 1, False, {}).get('list') or []
                    except Exception:
                        _l = []
                    if _l:
                        break
            if _l:
                out['list'] = _l
        except Exception:
            pass
        return out

    def homeVideoContent(self):
        try:
            return {'list': self.homeContent(False).get('list') or []}
        except Exception:
            return {'list': []}

    def categoryContent(self, tid, pg, filter, extend):
        try:
            pg = int(pg or 1)
        except Exception:
            pg = 1
        _win = ''
        if isinstance(extend, dict):
            _win = str(extend.get('window') or '')
        # 分页三件套：{pg} 页码、{off} 偏移、{lim} 每页条数。
        # 有的站（zhaoju4 这类 REST）只认 offset+limit，page 反而可以不看；
        # 筛选条件走 _ext_q 拼到 query 上，不然下拉选了也不发出去
        _lim = zh_PAGE_LIMIT
        u = zh_url(zh_PATH_LIST, tid=tid, pg=pg, window=_win or zh_FILTER_DEFAULT,
                 off=max(0, (pg - 1) * _lim), lim=_lim)
        # "全部"不是合法的 kind 值：真站 kind=all 直接 400。原版的做法是
        # tid=all 时干脆不带 kind，服务端就按全部出。这里把 kind=all 剔掉。
        if str(tid).lower() == 'all':
            u = re.sub(r'([?&])kind=all(&|$)', r'\1', u).replace('?&', '?').replace('&&', '&')
            u = u.rstrip('?&')
        u = zh_merge_q(u, zh_ext_q(extend))
        j = zh_json(u)
        items = zh_items(j)
        _out = [zh_vod(x) for x in items]
        if zh_SELFTEST and _out and not zh_SELFTEST_DONE:
            # 详情页在壳里可能整页判空，那时一点线索都没有。这里跑一次真实
            # 详情，把耗时/线路数/集数写进第一张卡的角标，列表页截图即可定位
            zh_SELFTEST_DONE.append(1)
            try:
                _t0 = time.time()
                _d = self._detail([_out[0].get('vod_id')])
                _el = time.time() - _t0
                _x = (_d.get('list') or [{}])[0]
                _pf = str(_x.get('vod_play_from') or '')
                _pu = str(_x.get('vod_play_url') or '')
                _ln = len(_pf.split('$$$')) if _pf else 0
                _ep = len(_pu.split('$$$')[0].split('#')) if _pu else 0
                if _ln and _ep:
                    _out[0]['vod_remarks'] = '自检 %.1fs 线路%d 集%d' % (_el, _ln, _ep)
                else:
                    _out[0]['vod_remarks'] = '自检 %.1fs 空:%s' % (
                        _el, str(_x.get('vod_name') or '无返回')[:14])
            except Exception as _e:      # noqa: BLE001
                _out[0]['vod_remarks'] = '自检崩:%s' % type(_e).__name__
        return {
            'page': pg,
            'pagecount': zh_pagecount(j, pg, len(items)),
            'limit': len(items),
            'total': len(items),
            'list': _out,
        }

    def searchContent(self, key, quick, pg='1'):
        try:
            pg = int(pg or 1)
        except Exception:
            pg = 1
        j = zh_json(zh_search_url(key, pg))
        items = zh_items(j)
        if not items and pg == 1 and '{pg}' not in zh_PATH_SEARCH:
            # 有的站带了 page/limit 就 0 条：退回"只带关键字"再问一次
            items = zh_items(zh_json(zh_url(zh_PATH_SEARCH, key=key, pg=1)))
        return {'list': [zh_vod(x) for x in items], 'page': pg}

    def detailContent(self, ids):
        # 壳里只要这层抛一个异常，界面就只剩空页，一点线索都没有（0.18.12 现场：
        # 详情里 _multi_lines 抖一下就整页空白）。整段兜住，出问题也回一条
        # 写着异常名的记录，用户截图就能定位到底哪一步炸的。
        try:
            return self._detail(ids)
        except Exception as _e:
            _v = ids[0] if isinstance(ids, (list, tuple)) and ids else ids
            return {'list': [zh_bad(str(_v or ''), '详情异常 %s: %s'
                                  % (type(_e).__name__, str(_e)[:80]))]}

    def _detail(self, ids):
        vid = ids[0] if isinstance(ids, (list, tuple)) and ids else ids
        vid = str(vid or '').strip()
        _t0 = time.time()
        # 壳端点详情只等 5 秒左右。补页、拉线路表这些都是"可选的"，剩余时间不够
        # 就跳过，但片名/集数/单列地址必须先回来 —— 详情页必须能打开
        _budget = 3.6
        # 详情是整个源里最容易"点进去一片空白"的一步：网络抖一下、服务端限流
        # 一下就返回空，壳里只显示"没找到数据"，看不出是超时还是字段不对。
        # 这里重试一次；还是拿不到就回一条写明原因的记录，壳里直接能看见。
        j = {}
        for _i in (0, 1):
            # 每次 1.8 秒：壳端点详情只等 5 秒左右，冷启动握手就要 1.5 秒。
            # 两次机会 = 3.6 秒封顶，正好在判空线内；再给更久只会变成"长时间的空白"
            _left = max(0.8, _budget - (time.time() - _t0))
            j = zh_json(zh_url(zh_PATH_DETAIL, id=vid),
                      timeout=min(zh_TIMEOUT, 1.8, _left))
            if j:
                break
            if (time.time() - _t0) > _budget - 0.8:
                break
            try:
                time.sleep(0.15)
            except Exception:
                pass
        one = zh_one(j)
        if one:
            d = zh_vod(one, full=True,
                     budget=max(0.0, _budget - (time.time() - _t0)))
            if d.get('vod_name'):
                return {'list': [d]}
            return {'list': [zh_bad(vid, '详情有响应，但取不到片名（字段映射要改）')]}
        if not vid:
            return {'list': [zh_bad('', '壳没把影片 id 传进来')]}
        return {'list': [zh_bad(vid, '详情接口没返回内容：%s' % (zh_LAST.get('err') or '空响应'))]}


    def playerContent(self, flag, id, vipFlags=None):
        u = str(id or '')
        if u.startswith('http') and re.search(r'\.(m3u8|mp4|flv|mkv|mov|avi|wmv|webm|ts|m4v|m4s|mp3|m4a|aac|ogg)(\?|$)', u, re.I):
            return {'parse': 0, 'url': u, 'header': zh_play_header()}
        if zh_PLAY_RESOLVE:
            got = zh_play_two_step(u, flag)
            if got:
                return {'parse': 0, 'url': got, 'header': zh_play_header()}
        _pw = zh_parse_wrap(u)
        if _pw:
            return _pw
        return {'parse': 1, 'url': u, 'jx': 1, 'header': zh_play_header()}


# ======================================================================
# 模块：DoSpider（由 tvtool 合并，来源：懂片帝）
# ======================================================================

try:
    import hashlib
except Exception:
    hashlib = None
try:
    import hmac
except Exception:
    hmac = None
try:
    import json
except Exception:
    json = None
try:
    import os
except Exception:
    os = None
try:
    import requests
except Exception:
    requests = _REQ_SHIM
try:
    import time
except Exception:
    time = None


class DoSpider(_BaseSpider):

    # 请求签名密钥（硬编码于前端 movie-card-runtime，HMAC-SHA256，消息为 方法\n路径+查询\n时间戳\n随机数）
    SIGN_KEY = "8b9a908a05eac640e1ee06f52acaa741bfe4ba9e004eeffdbeb635e532e06666"

    # 分类映射：tab名 → kind 参数
    KINDS = [
        ("all", "全部"),
        ("movie", "电影"),
        ("series", "剧集"),
        ("short_drama", "短剧"),
        ("anime", "动漫"),
        ("variety", "综艺"),
    ]

    # 榜单映射
    WINDOWS = [
        ("day", "日榜"),
        ("week", "周榜"),
        ("month", "月榜"),
        ("total", "总榜"),
    ]

    def __init__(self):
        try:
            super().__init__()
        except Exception:
            pass
        self.host = "https://dongpian20.com"
        self.name = "懂片帝"
        self.ua = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/151.0.0.0 Safari/537.36"
        self.session = requests.Session()
        self.account = ""
        self.password = ""
        self.cookie_str = ""
        self._logged_in = False

    def init(self, extend=""):
        try:
            super().init(extend)
        except Exception:
            pass
        try:
            if not extend:
                extend = getattr(self, 'extend', '')
            if isinstance(extend, str):
                try:
                    ext = json.loads(extend) if extend.strip() else {}
                except Exception:
                    ext = {}
            elif isinstance(extend, dict):
                ext = extend
            else:
                ext = {}
            self.host = ext.get("host", self.host).rstrip("/")
            self.name = ext.get("name", self.name)
            self.ua = ext.get("ua", self.ua)
            # 账号配置：官方线路需登录播放，支持 account/password 或直接给 cookie
            self.account = ext.get("account", self.account)
            self.password = ext.get("password", self.password)
            self.cookie_str = ext.get("cookie", self.cookie_str)
            if self.cookie_str:
                self._apply_cookie(self.cookie_str)
                self._logged_in = True
            print("懂片帝 init: host={}, name={}".format(self.host, self.name))
        except Exception as e:
            print("懂片帝 init error: {}".format(e))

    # ================= 登录会话 =================

    def _apply_cookie(self, cookie_str):
        try:
            for kv in cookie_str.split(";"):
                kv = kv.strip()
                if "=" in kv:
                    k, v = kv.split("=", 1)
                    self.session.cookies.set(k.strip(), v.strip())
        except Exception as e:
            print("懂片帝 apply cookie error: {}".format(e))

    def _login(self):
        """账号密码登录，成功后会话cookie保存在 session 中"""
        if not self.account or not self.password:
            return False
        try:
            path = "/v1/users/password/login"
            headers = self._headers("POST", path, "")
            headers["Content-Type"] = "application/json"
            resp = self.session.post(self.host + path, headers=headers,
                                     json={"account": self.account, "password": self.password},
                                     timeout=15, verify=False)
            data = json.loads(resp.text)
            if resp.status_code == 200 and not data.get("error"):
                self._logged_in = True
                print("懂片帝 login ok: {}".format(self.account))
                return True
            print("懂片帝 login fail: {}".format(resp.text[:200]))
        except Exception as e:
            print("懂片帝 login error: {}".format(e))
        return False

    def _anonymous_login(self):
        """注册匿名(游客)会话：POST /v1/users/anonymous，服务端种 ai_movie_session cookie。
        官方线路按游客账号配额计费，有游客会话即可免登录播放。"""
        try:
            import uuid
            path = "/v1/users/anonymous"
            headers = self._headers("POST", path, "")
            headers["Content-Type"] = "application/json"
            anon_id = "web_{}".format(uuid.uuid4())
            resp = self.session.post(self.host + path, headers=headers,
                                     json={"anonymous_id": anon_id},
                                     timeout=15, verify=False)
            if resp.status_code in (200, 201):
                self._logged_in = True
                print("懂片帝 anonymous session ok: {}".format(anon_id))
                return True
            print("懂片帝 anonymous fail: {} {}".format(resp.status_code, resp.text[:200]))
        except Exception as e:
            print("懂片帝 anonymous error: {}".format(e))
        return False

    def _ensure_login(self):
        if self._logged_in:
            return True
        # 优先账号密码登录（配额更高），否则注册匿名游客会话
        if self.account and self.password:
            return self._login()
        return self._anonymous_login()

    # ================= 签名请求 =================

    def _headers(self, method, path, search):
        ts = str(int(time.time() * 1000))
        nonce = os.urandom(16).hex()
        msg = "{}\n{}{}\n{}\n{}".format(method, path, search, ts, nonce)
        sign = hmac.new(self.SIGN_KEY.encode(), msg.encode(), hashlib.sha256).hexdigest()
        return {
            "User-Agent": self.ua,
            "Accept": "application/json",
            "x-ai-movie-client-name": "movie-search-frontend",
            "x-ai-movie-client-version": "1.0.0",
            "x-ai-movie-build-version": "dongpiandi-v2026.10.04.1-episode-resume-efd9a7f2e87e-web",
            "x-ai-movie-protocol-version": "2026-07-05.library-v2.playback-v1",
            "x-ai-movie-timestamp": ts,
            "x-ai-movie-nonce": nonce,
            "x-ai-movie-signature": sign,
        }

    def _get(self, path, search=""):
        try:
            resp = self.session.get(self.host + path + search,
                                    headers=self._headers("GET", path, search),
                                    timeout=15, verify=False)
            return json.loads(resp.text)
        except Exception as e:
            print("懂片帝 _get error {}: {}".format(path, e))
            return {}

    def _post(self, path, search, body):
        try:
            headers = self._headers("POST", path, search)
            headers["Content-Type"] = "application/json"
            resp = self.session.post(self.host + path + search, headers=headers,
                                     json=body, timeout=15, verify=False)
            return json.loads(resp.text)
        except Exception as e:
            print("懂片帝 _post error {}: {}".format(path, e))
            return {}

    def _resolve_line(self, ticket, retried=False):
        """resolve-line 二次解析，遇登录要求时自动登录重试一次"""
        d2 = self._post("/v1/playback/resolve-line", "?view=compact", {"ticket": ticket})
        if d2.get("code") == "playback_user_session_required" and not retried:
            if self._ensure_login():
                d2 = self._post("/v1/playback/resolve-line", "?view=compact", {"ticket": ticket})
        return d2.get("line", {}) or {}

    # ================= TVBox 接口 =================

    def homeContent(self, filter):
        classes = []
        for tid, tname in self.KINDS:
            classes.append({"type_id": tid, "type_name": tname})

        filters = {}
        if filter:
            window_values = [{"n": n, "v": v} for v, n in self.WINDOWS]
            for tid, _ in self.KINDS:
                filters[tid] = [{
                    "key": "window",
                    "name": "榜单",
                    "value": window_values,
                }]
        return {"class": classes, "filters": filters}

    def homeVideoContent(self):
        # 首页推荐：大家都在看（日榜快照）
        data = self._get("/v1/feed/home", "?scope=public&mode=preview&sections=3&cards=12")
        videos = []
        for sec in data.get("sections", []):
            if sec.get("id") == "feed_sec_everyone_watching" or sec.get("type") == "trend":
                for card in sec.get("cards", []):
                    videos.append(self._parse_card(card))
                break
        if not videos:
            for sec in data.get("sections", []):
                for card in sec.get("cards", []):
                    videos.append(self._parse_card(card))
                if videos:
                    break
        return {"list": videos}

    def categoryContent(self, tid, pg, filter, extend):
        window = "day"
        if extend and extend.get("window"):
            window = extend["window"]

        search = "?sort=trending&window={}&page={}&limit=20".format(window, pg)
        if tid and tid != "all":
            search += "&kind=" + tid

        data = self._get("/v1/browse/catalog", search)

        videos = []
        for card in data.get("cards", []):
            videos.append(self._parse_card(card))

        pagination = data.get("pagination", {}) or {}
        has_more = bool(pagination.get("has_more"))
        try:
            page = int(pg)
        except Exception:
            page = 1
        pagecount = page + 1 if has_more else page

        return {
            "page": page,
            "pagecount": pagecount,
            "limit": 20,
            "total": pagecount * 20,
            "list": videos,
        }

    def detailContent(self, ids):
        vid = ids[0] if isinstance(ids, list) else ids
        data = self._get("/v1/catalog/" + vid)
        card = data.get("card", data) if isinstance(data, dict) else {}

        episodes = card.get("episodes") or []
        # 详情内嵌剧集不全时，走剧集分页接口补齐
        episode_count = card.get("episode_count") or len(episodes)
        if episode_count > len(episodes):
            episodes = self._fetch_all_episodes(vid, episodes)

        play_urls = []
        for ep in episodes:
            title = ep.get("title") or ep.get("display_name") or "第{}集".format(ep.get("number", ""))
            token = ep.get("token", "")
            if token:
                play_urls.append("{}${}".format(title, token))

        vod = self._parse_card(card)
        vod["vod_id"] = vid

        # 用第1集 token 拉取线路列表，把官方线路写到播放来源，可切换播放
        lines = []
        if episodes:
            first_token = episodes[0].get("token", "")
            if first_token:
                rdata = self._get("/v1/playback/resolve/" + first_token, "?view=compact")
                lines = rdata.get("line_options", []) or []
        # 只保留官方线路，屏蔽普通资源站线路
        lines = [ln for ln in lines if self._is_official_line(ln)]
        # 4K线路排到最前面（稳定排序，其余保持接口返回顺序）
        lines.sort(key=lambda ln: 0 if "4K" in (ln.get("label") or "").upper() else 1)

        if lines and play_urls:
            froms = []
            urls_per_line = []
            used_names = {}
            for ln in lines:
                line_id = ln.get("id", "")
                if not line_id:
                    continue
                label = ln.get("label") or ln.get("play_from") or ln.get("provider_id") or "线路"
                label = self._short_line_name(label)
                # 同名线路去重（加序号）
                if label in used_names:
                    used_names[label] += 1
                    label = "{}{}".format(label, used_names[label])
                else:
                    used_names[label] = 1
                froms.append(label)
                eps_urls = []
                for pu in play_urls:
                    title, token = pu.split("$", 1)
                    eps_urls.append("{}${}@@{}".format(title, token, line_id))
                urls_per_line.append("#".join(eps_urls))
            if froms:
                vod["vod_play_from"] = "$$$".join(froms)
                vod["vod_play_url"] = "$$$".join(urls_per_line)
            else:
                vod["vod_play_from"] = self.name
                vod["vod_play_url"] = "#".join(play_urls)
        else:
            vod["vod_play_from"] = self.name
            vod["vod_play_url"] = "#".join(play_urls)
        return {"list": [vod]}

    def searchContent(self, key, quick):
        try:
            from urllib.parse import quote
            q = quote(key)
        except Exception:
            q = key
        data = self._get("/v1/browse/catalog", "?q={}&page=1&limit=20".format(q))
        videos = []
        for card in data.get("cards", []):
            videos.append(self._parse_card(card))
        return {"list": videos}

    def playerContent(self, flag, id, vipFlags):
        token = id
        line_id = ""
        # 详情页写入的格式：token@@线路ID（用于切换播放来源）
        if "@@" in id:
            token, line_id = id.split("@@", 1)

        data = self._get("/v1/playback/resolve/" + token, "?view=compact")
        lines = data.get("line_options", []) or []

        play_url = ""
        url_kind = ""

        # 指定线路：按 line_id（或 flag 匹配 label）精确选中
        target = None
        if line_id:
            for ln in lines:
                if ln.get("id") == line_id:
                    target = ln
                    break
        if target is None and flag and flag != self.name:
            for ln in lines:
                if (ln.get("label") or "") == flag or (ln.get("play_from") or "") == flag \
                        or self._short_line_name(ln.get("label") or "") == flag:
                    target = ln
                    break

        if target is not None:
            if target.get("url_kind") == "m3u8" and not target.get("resolve_required") and target.get("url"):
                play_url = target["url"]
                url_kind = "m3u8"
            else:
                ticket = (target.get("url") or "").replace("resolve://", "")
                if ticket:
                    line = self._resolve_line(ticket)
                    if line.get("url"):
                        play_url = line["url"]
                        url_kind = line.get("url_kind", "")

        # 回退候选：官方线路优先，全部失败才轮到普通线路（保证能播）
        official_lines = [ln for ln in lines if self._is_official_line(ln)]
        fallback_lines = official_lines + [ln for ln in lines if ln not in official_lines]

        # 未指定线路或指定线路失败：先试官方线路 resolve-line 二次解析
        if not play_url:
            candidates = [ln for ln in fallback_lines if ln.get("selected")] or fallback_lines
            for ln in candidates:
                ticket = (ln.get("url") or "").replace("resolve://", "")
                if not ticket:
                    continue
                line = self._resolve_line(ticket)
                if line.get("url"):
                    play_url = line["url"]
                    url_kind = line.get("url_kind", "")
                    break

        # 最后兜底：免解析的 m3u8 直链线路（普通线路，按返回顺序）
        if not play_url:
            for ln in fallback_lines:
                if ln.get("url_kind") == "m3u8" and not ln.get("resolve_required") and ln.get("url"):
                    play_url = ln["url"]
                    url_kind = "m3u8"
                    break

        return {
            "parse": 0,
            "playUrl": "",
            "url": play_url,
            "header": {"User-Agent": self.ua},
        }

    # ↓↓↓ TVBox 框架 base.spider 抽象方法必须实现，缺失会导致实例化失败 ↓↓↓
    def getName(self):
        return self.name

    def localProxy(self, param):
        pass

    def isVideoFormat(self, url):
        pass

    def manualVideoCheck(self):
        pass

    def destroy(self):
        pass

    # ================= 工具方法 =================

    def _short_line_name(self, label):
        """线路显示名简化：'1080P-官方Z · 普通话' -> '官方Z'；
        含4K的保留4K前缀以区分（'4K海外-官方C' -> '4K官方C'）；其他原样返回"""
        if "官方" in label:
            base = label.split("·")[0].strip()
            for seg in reversed(base.split("-")):
                if "官方" in seg:
                    name = seg.strip()
                    if "4K" in base.upper() and not name.upper().startswith("4K"):
                        name = "4K" + name
                    return name
        return label

    def _is_official_line(self, ln):
        """官方线路：label含"官方"，或 provider_id 为 official-*/bytevod-*"""
        label = ln.get("label") or ""
        provider = (ln.get("provider_id") or "").lower()
        if "官方" in label:
            return True
        if provider.startswith("official") or provider.startswith("bytevod"):
            return True
        return False

    def _fetch_all_episodes(self, vid, inline_eps):
        episodes = list(inline_eps)
        try:
            offset = len(episodes)
            while True:
                data = self._get("/v1/catalog/{}/episodes".format(vid),
                                 "?limit=48&offset={}".format(offset))
                eps = data.get("episodes", []) or []
                if not eps:
                    break
                episodes.extend(eps)
                page_info = data.get("episode_pagination", {}) or {}
                if not page_info.get("has_more"):
                    break
                offset += len(eps)
        except Exception as e:
            print("懂片帝 fetch episodes error: {}".format(e))
        return episodes

    def _parse_card(self, card):
        remarks = card.get("remarks", "") or ""
        heat = card.get("heat_value")
        return {
            "vod_id": str(card.get("id", "")),
            "vod_name": card.get("title", "") or card.get("normalized_title", ""),
            "vod_pic": card.get("poster_url", "") or card.get("backdrop_url", ""),
            "vod_remarks": remarks,
            "vod_year": str(card.get("year", "") or ""),
            "vod_area": card.get("area", "") or "",
            "vod_director": "、".join(card.get("directors", []) or []),
            "vod_actor": "、".join(card.get("actors", []) or []),
            "vod_content": card.get("content", "") or card.get("description", "") or card.get("blurb", ""),
        }


# ======================================================================
# 模块：KzSpider（由 tvtool 合并，来源：影探）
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


kz_KEY = 'yingtan4k'


kz_HOST = 'http://fkcms.lyyytv.cn'


kz_CMS_KEY = 'z0afJ8wfCMEuLwDMJCFHwFQmaxCzC5zM'


kz_PARSE_API = 'http://4kzj.lyyytv.cn/api/index?appid=10001&videoUrl='


kz_PARSE_ID_WEB = 9


kz_PARSE_FALLBACK_WEB = (9, 8, 7, 5)


kz_PARSE_FALLBACK_4K = (10, 9, 8, 7, 6, 5)


kz_HEADERS = {'User-Agent': 'okhttp/4.12.0'}


kz_PARSE_HEADERS = {'User-Agent': 'okhttp/4.12.0', 'Accept-Encoding': 'identity'}


kz_PLAYER_HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Linux; Android 13; SM-S918B) AppleWebKit/537.36 '
                  '(KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36',
    'Accept': '*/*',
}


kz_DEC_PREFIX = 'https://baidu.con/'


kz_PARSE_ROUNDS = 3


kz_PARSE_BACKOFF = 0.35


kz_PLAY_CACHE_TTL = 120


kz_PAGE_LIMIT = 20


kz_FILTER_NAMES = {
    'class': '类型', 'area': '地区', 'lang': '语言', 'year': '年份',
    'letter': '字母', 'by': '排序', 'sort': '顺序',
}


kz_HOME_CACHE_TTL = 6 * 3600


kz_BASE64_RE = re.compile(r'(?:[A-Za-z0-9+/]{4})*(?:[A-Za-z0-9+/]{2}==|[A-Za-z0-9+/]{3}=)?')


kz_LDMAX_RE = re.compile(r'^https?://ldmax\.cooom/', re.I)


kz_MEDIA_RE = re.compile(r'\.(?:mp4|m3u8?|flv|avi|mkv|ts|mov|wmv|webm|m4v|mpd)$', re.I)


kz_STREAM_RE = re.compile(r'\.(?:m3u8?|mpd)$', re.I)


kz_4K_HOST_RE = re.compile(r'(?:^|\.)(?:ym4kjx|hd4kjx|sd4kjx|mm4kjx|mv4kjx|vk4kjx)\.lyyyt(?:v|w)\.cn$', re.I)


kz_DOMAIN_SWAP = (('lyyytw.cn', 'lyyytv.cn'), ('lyyytv.cn', 'lyyytw.cn'))


kz_dns_cache = {}


kz_home_cache = {}


kz_play_cache = {}


def kz_dns_ok(host):
    now = time.time()
    hit = kz_dns_cache.get(host)
    if hit and hit[1] > now:
        return hit[0]
    ok = False
    try:
        socket.getaddrinfo(host, 80)
        ok = True
    except Exception:
        pass
    kz_dns_cache[host] = (ok, now + 300)
    return ok


def kz_fix_4k_host(url):

    if not kz_is_http_url(url):
        return url
    parsed = urllib.parse.urlparse(kz_text(url))
    host = (parsed.hostname or '').lower()
    if not kz_4K_HOST_RE.search(host):
        return url
    for bad, good in kz_DOMAIN_SWAP:
        if host.endswith('.' + bad) or host == bad:
            if not kz_dns_ok(host) and kz_dns_ok(host[:-len(bad)] + good):
                return url.replace(host, host[:-len(bad)] + good, 1)
    return url


def kz_text(value):
    return '' if value is None else str(value).strip()


def kz_page_of(value):
    m = re.match(r'\s*[+-]?\d+', '' if value is None else str(value))
    n = int(m.group(0)) if m else 0
    return max(1, n) if n else 1


def kz_list_of(value):
    return value if isinstance(value, list) else []


def kz_object_of(value):
    if isinstance(value, dict):
        return value
    if isinstance(value, str):
        try:
            parsed = json.loads(value)
        except Exception:
            return {}
        return parsed if isinstance(parsed, dict) else {}
    return {}


def kz_get_json(url, headers=None, timeout=15):
    headers = kz_HEADERS if headers is None else headers
    rsp = requests.get(url, headers=headers, timeout=timeout, allow_redirects=True)
    try:
        data = kz_object_of(rsp.json())
    except Exception:
        data = {}
    if not data:
        raise Exception('影探4K：接口未返回有效 JSON')
    return data


def kz_cms(path, params=None):
    params = params or {}
    query = urllib.parse.urlencode(params)
    data = kz_get_json('%s/api.php/app/%s?%s' % (kz_HOST, path, query))
    code = data.get('code')
    if code is not None:
        try:
            ok = int(code) in (1, 200)
        except (TypeError, ValueError):
            ok = False
        if not ok:
            raise Exception('影探4K：CMS 请求失败')
    return data


def kz_decode_base64(value):
    clean = re.sub(r'\s+', '', kz_text(value))
    if not clean or not kz_BASE64_RE.fullmatch(clean):
        return None
    try:
        return base64.b64decode(clean)
    except Exception:
        return None


def kz_decrypt_lvdou(value):

    original = kz_text(value)
    if not original.startswith('lvdou+'):
        return original
    if not kz_CMS_KEY:
        return original
    try:
        encrypted = kz_decode_base64(original[6:])
        if not encrypted:
            return original
        key = kz_CMS_KEY[:16].encode('utf-8')
        iv = kz_CMS_KEY[16:32].encode('utf-8') if len(kz_CMS_KEY) >= 32 else key
        cipher = AES.new(key, AES.MODE_CBC, iv)
        plain = unpad(cipher.decrypt(encrypted), AES.block_size)
        result = plain.decode('utf-8', errors='replace').strip()
        if result.startswith('http'):
            return result
    except Exception:
        pass
    return original


def kz_is_http_url(value):
    try:
        parsed = urllib.parse.urlparse(kz_text(value))
        return parsed.scheme in ('http', 'https') and bool(parsed.netloc)
    except Exception:
        return False


def kz_is_ldmax_url(value):
    return bool(kz_LDMAX_RE.match(kz_text(value)))


def kz_decrypt_ldmax(value, depth=0):

    if depth > 5:
        return ''
    url = kz_text(value)
    decoded = kz_decode_base64(url)
    if decoded:
        url = re.sub(r'\s+', '', decoded.decode('utf-8', errors='replace'))
    if not kz_is_ldmax_url(url):
        return url
    path = kz_LDMAX_RE.sub('', url)
    if len(path) <= 16:
        return ''
    try:
        key = path[:16][::-1].encode('utf-8')
        encrypted = kz_decode_base64(path[16:])
        if not encrypted or len(encrypted) % 16:
            return ''
        cipher = AES.new(key, AES.MODE_CBC, key)
        plain = bytearray(cipher.decrypt(encrypted))
        pad = plain[-1]
        if 0 < pad <= 16:
            del plain[-pad:]
        result = bytes(plain).decode('utf-8', errors='replace').strip()
        return kz_decrypt_ldmax(result, depth + 1) if kz_is_ldmax_url(result) else result
    except Exception:
        return ''


def kz_find_url(value):

    if not isinstance(value, dict):
        return ''
    for key in ('url', 'playUrl', 'link'):
        v = value.get(key)
        if v:
            return kz_text(v)
    return kz_find_url(value.get('data'))


def kz_resolve_parse(body):

    body = kz_text(body)
    if not body:
        return ''

    candidate = body
    if body.startswith('{'):
        try:
            parsed = json.loads(body)
            found = kz_find_url(parsed)
            if found:
                candidate = found
        except Exception:
            pass

    if candidate.startswith(kz_DEC_PREFIX):
        rest = candidate[len(kz_DEC_PREFIX):]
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


def kz_parse_url(raw, parse_id=kz_PARSE_ID_WEB):

    if not raw:
        return ''

    raw = re.sub(r'(lyyyt(?:v|w)\.cn/d/file/)[0-9a-fA-F]*([0-9a-fA-F]{32})(?=/|$|\?)', r'\1\2', raw, count=1)
    target = '%s%s&parsesId=%d' % (kz_PARSE_API, urllib.parse.quote(raw, safe="!'()*"), parse_id)
    for rnd in range(kz_PARSE_ROUNDS):
        if rnd > 0:
            time.sleep(rnd * kz_PARSE_BACKOFF)
        try:
            rsp = requests.get(target, headers=kz_PARSE_HEADERS, timeout=30)
            if rsp.status_code == 200 and rsp.text:
                resolved = kz_resolve_parse(rsp.text)
                if resolved and resolved.startswith('http'):
                    return resolved
        except Exception:
            pass
    return ''


def kz_is_media_url(url):
    if not kz_is_http_url(url):
        return False
    return bool(kz_MEDIA_RE.search(urllib.parse.urlparse(kz_text(url)).path))


def kz_is_stream_url(url):

    if not kz_is_http_url(url):
        return False
    return bool(kz_STREAM_RE.search(urllib.parse.urlparse(kz_text(url)).path))


def kz_is_4k_source(url):

    if not kz_is_http_url(url):
        return False
    host = (urllib.parse.urlparse(kz_text(url)).hostname or '').lower()
    if host and kz_4K_HOST_RE.search(host):
        return True

    return kz_is_media_url(url) and not kz_is_stream_url(url)


def kz_home(extend=''):
    cache_key = '%s_home_%s' % (kz_KEY, kz_text(extend))
    cached = kz_home_cache.get(cache_key)
    if cached and cached[0] > time.time():
        return cached[1]
    data = kz_cms('nav', {'token': ''})
    classes = []
    filters = {}
    for item in kz_list_of(data.get('list')):
        if not isinstance(item, dict):
            continue
        if item.get('type_id') is None or not kz_text(item.get('type_name')):
            continue
        tid = kz_text(item['type_id'])
        classes.append({'type_id': tid, 'type_name': kz_text(item['type_name'])})
        ext = kz_object_of(item.get('type_extend'))
        groups = []
        for key, name in kz_FILTER_NAMES.items():
            values = [v for v in (kz_text(x) for x in kz_text(ext.get(key)).split(',')) if v]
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
        kz_home_cache[cache_key] = (time.time() + kz_HOME_CACHE_TTL, result)
    return result


def kz_home_vod():
    data = kz_cms('index_video', {'token': ''})
    vlist = []
    for item in kz_list_of(data.get('list')):
        if isinstance(item, dict):
            vlist.extend(kz_list_of(item.get('vlist')))
    return {'list': vlist}


def kz_paginated(data, requested_page):
    lst = kz_list_of(data.get('list'))
    raw_page = data.get('page')
    page = kz_page_of(raw_page if raw_page is not None else requested_page)
    try:
        limit = int(data.get('limit') or 0)
    except (TypeError, ValueError):
        limit = 0
    if limit <= 0:
        limit = kz_PAGE_LIMIT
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


def kz_category(tid, pg, extend):
    page = kz_page_of(pg)
    tid = kz_text(tid)
    if not tid:
        return kz_paginated({'list': []}, page)
    extend = extend if isinstance(extend, dict) else {}
    params = {'tid': tid, 'pg': str(page), 'limit': '18'}
    for key in kz_FILTER_NAMES:
        value = kz_text(extend.get(key))
        if value and value != 'all':
            params[key] = value
    return kz_paginated(kz_cms('video', params), page)


def kz_playlist(value):
    parts = []
    for entry in kz_text(value).split('#'):
        sep = entry.find('$')
        if sep <= 0 or not kz_text(entry[sep + 1:]):
            continue
        parts.append('%s$%s' % (kz_text(entry[:sep]), kz_decrypt_lvdou(entry[sep + 1:])))
    return '#'.join(parts)


def kz_detail(ids):
    if not isinstance(ids, (list, tuple)):
        ids = [ids]
    lst = []
    for vid in ids:
        vid = kz_text(vid)
        if not vid:
            continue
        data = kz_cms('video_detail', {'id': vid}).get('data')
        if not isinstance(data, dict):
            continue
        players = data.get('vod_url_with_player')
        vod = {k: v for k, v in data.items() if k != 'vod_url_with_player'}
        names = kz_text(vod.get('vod_play_from')).split('$$$')
        if isinstance(players, list):
            sources = players
        else:
            sources = [
                {'name': names[i] if i < len(names) else '', 'url': u}
                for i, u in enumerate(kz_text(vod.get('vod_play_url')).split('$$$'))
            ]
        froms = []
        urls = []
        for index, source in enumerate(sources):
            if not isinstance(source, dict):
                continue
            url = kz_playlist(source.get('url'))
            if not url:
                continue
            name = kz_text(source.get('name')) or kz_text(source.get('code')) or '线路%d' % (index + 1)
            froms.append(re.sub(r'[$#]', ' ', name))
            urls.append(url)
        vod['vod_play_from'] = '$$$'.join(froms)
        vod['vod_play_url'] = '$$$'.join(urls)
        lst.append(vod)
    return {'list': lst}


def kz_search(key, pg):
    wd = kz_text(key)
    page = kz_page_of(pg)
    if not wd:
        return kz_paginated({'list': []}, page)
    data = kz_cms('search', {'text': wd, 'pg': str(page)})
    lst = []
    for item in kz_list_of(data.get('list')):
        if isinstance(item, dict):
            lst.append({k: v for k, v in item.items() if k != 'type'})
    data['list'] = lst
    return kz_paginated(data, page)


def kz_play(play_id):

    original = kz_decrypt_lvdou(play_id)
    if not original:
        return {'parse': 0, 'url': '', 'header': dict(kz_PLAYER_HEADERS)}

    if kz_is_ldmax_url(original):
        decrypted = kz_decrypt_ldmax(original)
        if decrypted:
            original = decrypted

    now = time.time()
    cached = kz_play_cache.get(original)
    if cached and cached[0] > now:
        return {'parse': 0, 'url': cached[1], 'header': dict(kz_PLAYER_HEADERS)}

    if kz_is_4k_source(original) and not kz_is_stream_url(original):

        resolved = ''
        for pid in kz_PARSE_FALLBACK_4K:
            resolved = kz_parse_url(original, pid)
            if resolved:
                break
        if not resolved:
            resolved = kz_fix_4k_host(original)   
    elif kz_is_media_url(original) or kz_is_stream_url(original):
        resolved = kz_fix_4k_host(original)   
    else:
        resolved = ''
        for pid in kz_PARSE_FALLBACK_WEB:
            resolved = kz_parse_url(original, pid)
            if resolved:
                break

    if resolved:
        kz_play_cache[original] = (now + kz_PLAY_CACHE_TTL, resolved)

    return {'parse': 0, 'url': resolved or '', 'header': dict(kz_PLAYER_HEADERS)}


class KzSpider(_BaseSpider):
    def getName(self):
        return '🎬 影探4K'

    def init(self, extend=''):
        self.extend = extend or ''

    def isVideoFormat(self, url):
        return kz_is_media_url(url)

    def manualVideoCheck(self):
        return False

    def homeContent(self, filter):
        return kz_home(self.extend)

    def homeVideoContent(self):
        return kz_home_vod()

    def categoryContent(self, tid, pg, filter, extend):
        return kz_category(tid, pg, extend)

    def detailContent(self, ids):
        return kz_detail(ids)

    def searchContent(self, key, quick, pg='1'):
        return kz_search(key, pg)

    def playerContent(self, flag, id, vipFlags):
        return kz_play(id)

    def localProxy(self, param):
        return None

    def destroy(self):
        pass


# ======================================================================
# 模块：X12Spider（由 tvtool 合并，来源：山楂）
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
    import hashlib
except Exception:
    hashlib = None
try:
    import hmac
except Exception:
    hmac = None
try:
    import json
except Exception:
    json = None
try:
    from urllib.parse import quote
except Exception:
    quote = None
try:
    import requests
except Exception:
    requests = _REQ_SHIM
try:
    import secrets
except Exception:
    secrets = None
try:
    import ssl
except Exception:
    ssl = None
try:
    import struct
except Exception:
    struct = None
try:
    import threading
except Exception:
    threading = None
try:
    import time
except Exception:
    time = None
try:
    from urllib.request import urlopen
except Exception:
    urlopen = None


x12_UA = "okhttp/4.12.0"


x12_APP_VERSION = "1.0.13"


x12_VERSION_CODE = "13"


x12_DEVICE_RISK = "5"


x12_APP_VERIFY_SIGN = "9D3F7BAD0E160DD63437A1D3267AE87C426700E376D505809E1055BBA42C15E9"


x12_DEFAULT_HOST = "http://43.248.128.122:578"


x12_P = 0xffffffff00000001000000000000000000000000ffffffffffffffffffffffff


x12_A = x12_P - 3


x12_N = 0xffffffff00000000ffffffffffffffffbce6faada7179e84f3b9cac2fc632551


x12_GX = 0x6b17d1f2e12c4247f8bce6e563a440f277037d812deb33a0f4a13945d898c296


x12_GY = 0x4fe342e2fe1a7f9b8ee7eb4a7c0f9e162bce33576b315ececbb6406837bf51f5


def x12_add(p1, p2):
    if p1 is None:
        return p2
    if p2 is None:
        return p1
    x1, y1 = p1
    x2, y2 = p2
    if x1 == x2 and (y1 + y2) % x12_P == 0:
        return None
    if p1 == p2:
        lam = (3 * x1 * x1 + x12_A) * pow(2 * y1, x12_P - 2, x12_P) % x12_P
    else:
        lam = (y2 - y1) * pow(x2 - x1, x12_P - 2, x12_P) % x12_P
    x3 = (lam * lam - x1 - x2) % x12_P
    return x3, (lam * (x1 - x3) - y1) % x12_P


def x12_mul(k, pt):
    r = None
    while k:
        if k & 1:
            r = x12_add(r, pt)
        pt = x12_add(pt, pt)
        k >>= 1
    return r


def x12_ec_keypair():
    # 私钥必须来自 CSPRNG（random 模块是梅森旋转，可预测）
    d = secrets.randbelow(x12_N - 1) + 1
    x, y = x12_mul(d, (x12_GX, x12_GY))
    return d, b"\x04" + x.to_bytes(32, "big") + y.to_bytes(32, "big")


def x12_ecdh(d, peer):
    x = int.from_bytes(peer[1:33], "big")
    y = int.from_bytes(peer[33:65], "big")
    sx, _ = x12_mul(d, (x, y))
    return sx.to_bytes(32, "big")


def x12_hkdf(ikm, salt, info, n=32):
    prk = hmac.new(salt, ikm, hashlib.sha256).digest()
    out, t, i = b"", b"", 1
    while len(out) < n:
        t = hmac.new(prk, t + info + bytes([i]), hashlib.sha256).digest()
        out += t
        i += 1
    return out[:n]


def x12_xt(a):
    return ((a << 1) ^ 0x1B) & 0xFF if a & 0x80 else a << 1


def x12_gmul(a, b):
    r = 0
    for _ in range(8):
        if b & 1:
            r ^= a
        b >>= 1
        a = x12_xt(a)
    return r


def x12_gen_sbox():
    exp = [0] * 512
    log = [0] * 256
    x = 1
    for i in range(255):
        exp[i] = x
        log[x] = i
        x ^= x12_xt(x)
    for i in range(255, 512):
        exp[i] = exp[i - 255]
    sbox = [0x63] * 256
    for i in range(1, 256):
        inv = exp[255 - log[i]]
        s = inv
        for sh in range(1, 5):
            s ^= ((inv << sh) | (inv >> (8 - sh))) & 0xFF
        sbox[i] = s ^ 0x63
    return sbox


x12_SBOX = x12_gen_sbox()


x12_M2 = [x12_gmul(i, 2) for i in range(256)]


x12_M3 = [x12_gmul(i, 3) for i in range(256)]


x12_RCON = [0x01, 0x02, 0x04, 0x08, 0x10, 0x20, 0x40, 0x80, 0x1B, 0x36, 0x6C, 0xD8, 0xAB]


def x12_aes_expand(key):
    nk = len(key) // 4
    nr = nk + 6
    w = [list(key[4 * i:4 * i + 4]) for i in range(nk)]
    for i in range(nk, 4 * (nr + 1)):
        t = list(w[i - 1])
        if i % nk == 0:
            t = [x12_SBOX[b] for b in t[1:] + t[:1]]
            t[0] ^= x12_RCON[i // nk - 1]
        elif nk > 6 and i % nk == 4:
            t = [x12_SBOX[b] for b in t]
        w.append([w[i - nk][j] ^ t[j] for j in range(4)])
    return w, nr


def x12_aes_block(sched, block):
    w, nr = sched
    st = list(block)
    for i in range(16):
        st[i] ^= w[i >> 2][i & 3]
    for rnd in range(1, nr + 1):
        for i in range(16):
            st[i] = x12_SBOX[st[i]]
        t = list(st)
        for r in range(1, 4):
            for c in range(4):
                st[4 * c + r] = t[4 * ((c + r) % 4) + r]
        if rnd != nr:
            for c in range(4):
                b = 4 * c
                a0, a1, a2, a3 = st[b], st[b + 1], st[b + 2], st[b + 3]
                st[b] = x12_M2[a0] ^ x12_M3[a1] ^ a2 ^ a3
                st[b + 1] = a0 ^ x12_M2[a1] ^ x12_M3[a2] ^ a3
                st[b + 2] = a0 ^ a1 ^ x12_M2[a2] ^ x12_M3[a3]
                st[b + 3] = x12_M3[a0] ^ a1 ^ a2 ^ x12_M2[a3]
        rk = 4 * rnd
        for i in range(16):
            st[i] ^= w[rk + (i >> 2)][i & 3]
    return bytes(st)


x12_R128 = 0xE1000000000000000000000000000000


def x12_gcm_reduce(v, n):
    for _ in range(n):
        v = (v >> 1) ^ x12_R128 if v & 1 else v >> 1
    return v


def x12_ghash(h, data):
    # 4-bit 窗口表：每 16 字节块 32 次查表，替代逐位 128 次循环（约快 4 倍）
    m = [0] * 16
    for j in range(1, 16):
        v = 0
        for k in range(4):
            if (j >> k) & 1:
                v ^= x12_gcm_reduce(h, 3 - k)
        m[j] = v
    f = [x12_gcm_reduce(j, 4) for j in range(16)]
    y = 0
    for i in range(0, len(data), 16):
        y ^= int.from_bytes(data[i:i + 16], "big")
        acc = 0
        for n in range(31, -1, -1):
            acc = m[(y >> (124 - 4 * n)) & 0xF] ^ (acc >> 4) ^ f[acc & 0xF]
        y = acc
    return y


def x12_aes_gcm_decrypt(sched, iv, blob):
    """blob = 密文 || 16 字节 tag，返回明文；tag 不匹配返回 None"""
    h = int.from_bytes(x12_aes_block(sched, b"\x00" * 16), "big")
    c, tag = blob[:-16], blob[-16:]
    j0 = iv + b"\x00\x00\x00\x01"
    ctr = int.from_bytes(j0, "big")
    out = bytearray()
    for i in range(0, len(c), 16):
        ctr = (ctr & ~0xFFFFFFFF) | ((ctr + 1) & 0xFFFFFFFF)
        ks = x12_aes_block(sched, ctr.to_bytes(16, "big"))
        out += bytes(a ^ b for a, b in zip(c[i:i + 16], ks))
    pad = c + b"\x00" * ((16 - len(c) % 16) % 16)
    s = x12_ghash(h, pad + struct.pack(">QQ", 0, len(c) * 8))
    calc = int.from_bytes(x12_aes_block(sched, j0), "big") ^ s
    if calc != int.from_bytes(tag, "big"):
        return None
    return bytes(out)


class X12Spider(_BaseSpider):
    host = x12_DEFAULT_HOST
    page_size = 20

    _dev = ""
    _sid = ""
    _sk = b""
    _bk = b""
    _sched = None
    _exp = 0.0
    _rotate = 1
    _fallback = 1
    _last_ok = {}          # ★ 接口级兜底缓存 {(method, path, query, body): 解密后的响应}
    _search_cache = {}     # ★ 搜索结果缓存 {(kw,quick): (ts, result)}
    _play_cache = {}       # ★ token → (ts, real, fallback)：票据有效期内重播/重试秒出
    _session = None        # requests.Session（keep-alive，比 urllib 每次新建连接快很多）
    _lock = threading.Lock()   # 握手串行化：并发 _ensure 只允许一个线程真正发起握手

    classes = [
        {"type_id": "1", "type_name": "电影"},
        {"type_id": "2", "type_name": "连续剧"},
        {"type_id": "3", "type_name": "综艺"},
        {"type_id": "4", "type_name": "动漫"},
        {"type_id": "20", "type_name": "短剧"},
        {"type_id": "21", "type_name": "少儿"},
        {"type_id": "22", "type_name": "漫剧"},
        {"type_id": "23", "type_name": "纪录片"},
    ]

    sort_list = [("", "默认"), ("hits", "最热"), ("score", "评分")]
    area_list = [("", "全部"), ("内地", "内地"), ("中国香港", "中国香港"), ("中国台湾", "中国台湾"),
                 ("美国", "美国"), ("韩国", "韩国"), ("日本", "日本"), ("英国", "英国"),
                 ("法国", "法国"), ("泰国", "泰国"), ("印度", "印度")]
    lang_list = [("", "全部"), ("国语", "国语"), ("英语", "英语"), ("日语", "日语"),
                 ("韩语", "韩语"), ("粤语", "粤语")]
    year_list = [("", "全部")] + [(str(y), str(y)) for y in range(2026, 2009, -1)]

    # ---------- 基础 ----------
    def getName(self):
        return "MiNO秒播4K"

    def getDependence(self):
        return []

    def setExtendInfo(self, extend):
        return None

    def isVideoFormat(self, url):
        u = (url or "").lower()
        return ".m3u8" in u or ".mp4" in u or ".flv" in u or "cmecloud" in u

    def manualVideoCheck(self):
        return False

    def localProxy(self, param):
        return None

    def init(self, extend=""):
        try:
            cfg = {}
            s_ext = extend
            if isinstance(s_ext, dict):
                cfg = s_ext
            elif isinstance(s_ext, str) and s_ext.strip().startswith("{"):
                cfg = json.loads(s_ext)
            base = str(cfg.get("base") or "").strip().rstrip("/")
            if base.startswith("http"):
                self.host = base
            dev = str(cfg.get("device_id") or "").strip()
            if dev:
                X12Spider._dev = dev
            # 显式传 0 必须生效，不能用 "or 默认值"（0 or 1 == 1）
            if cfg.get("rotate_device") is not None:
                self._rotate = int(cfg.get("rotate_device") or 0)
            if cfg.get("auto_fallback") is not None:
                self._fallback = int(cfg.get("auto_fallback") or 0)
            self.page_size = max(5, int(cfg.get("page_size") or 20))
        except Exception:
            pass
        if not self._dev:
            X12Spider._dev = secrets.token_hex(16)
        # ★ 握手失败重试一次（服务器偶发不可达）
        for _ in range(2):
            try:
                if self._ensure():
                    break
            except Exception:
                pass
            time.sleep(0.5)

    # ---------- 网络 ----------
    @staticmethod
    def _http(url, method="GET", data=None, headers=None, timeout=20):
        # 优先 requests.Session：keep-alive 复用连接，握手/搜索/取票/解析都明显更快
        if requests is not None:
            sess = X12Spider._session
            if sess is None:
                sess = X12Spider._session = requests.Session()
            try:
                r = sess.request(method, url, data=data, headers=headers, timeout=timeout)
            except requests.exceptions.SSLError:
                # 证书异常降级（自建证书/网关环境；有中间人风险，仅限取流场景）
                r = sess.request(method, url, data=data, headers=headers,
                                 timeout=timeout, verify=False)
            return r.content
        req = Request(url, data=data if method == "POST" else None, method=method)
        for k, v in (headers or {}).items():
            req.add_header(k, v)
        try:
            ctx = ssl.create_default_context()
            with urlopen(req, timeout=timeout, context=ctx) as r:
                return r.read()
        except ssl.SSLError:
            # 证书异常时降级为不校验（自建证书/网关环境兜底；有中间人风险，仅限取流场景）
            ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
            ctx.check_hostname = False
            ctx.verify_mode = ssl.CERT_NONE
            with urlopen(req, timeout=timeout, context=ctx) as r:
                return r.read()

    # ---------- 会话 ----------
    def _ensure(self):
        if self._sid and time.time() < self._exp:
            return True
        with self._lock:
            # double-check：等锁期间可能已有别的线程完成了握手
            if self._sid and time.time() < self._exp:
                return True
            if not self._dev:
                X12Spider._dev = secrets.token_hex(16)
            d, pub = x12_ec_keypair()
            body = json.dumps({
                "platform": "android",
                "version": x12_APP_VERSION,
                "device_id": self._dev,
                "client_pub": base64.b64encode(pub).decode(),
                "device_brand": "Xiaomi",
                "device_manufacturer": "Xiaomi",
                "device_model": "MI 8",
                "sig_src": "java",
                "so_version": 13,
            }, separators=(",", ":")).encode("utf-8")
            raw = self._http(self.host + "/api/v1/security/init", "POST", body,
                             {"User-Agent": x12_UA, "Content-Type": "application/json"})
            j = json.loads(raw.decode("utf-8", "ignore"))
            data = j.get("data") or {}
            sid = data.get("session_id") or ""
            pub_s = data.get("server_pub") or ""
            if not sid or not pub_s:
                return False
            peer = base64.b64decode(pub_s)
            if len(peer) != 65 or peer[0] != 4:
                return False
            secret = x12_ecdh(d, peer)
            X12Spider._sid = sid
            X12Spider._sk = x12_hkdf(secret, sid.encode(), b"bwv/apisec/ecdh-signkey/v1")
            X12Spider._bk = x12_hkdf(secret, sid.encode(), b"bwv/apisec/ecdh-bodykey/v1")
            X12Spider._sched = x12_aes_expand(X12Spider._bk)
            ttl = int(data.get("expires_in") or 600)
            X12Spider._exp = time.time() + max(60, ttl - 60)
            return True

    # ---------- 签名请求 ----------
    def _api(self, path, query="", method="GET", body=""):
        # ★ 接口级"上次成功响应"缓存（按 method+path+query+body 区分）：任何接口
        #   偶发失败时不要返回空 dict，否则影视仓会拿空结果覆盖已有列表（表现为
        #   "搜索出来下一秒又消失"）。缓存的是【解密后】的响应；auto_fallback=0 可关闭。
        key = (method.upper(), path, query or "", body or "")
        cached = X12Spider._last_ok.get(key) or {}
        fb = int(getattr(self, "_fallback", 1) or 0)
        last = cached
        for attempt in (0, 1):
            if not (self._sid and time.time() < self._exp):
                try:
                    ok = self._ensure()
                except Exception:
                    ok = False   # 握手本身也可能网络异常，不能让异常逃出兜底逻辑
                if not ok:
                    return dict(cached) if (fb and cached) else {}
            ts = str(int(time.time()))
            nonce = secrets.token_hex(16)
            raw = (body or "").encode("utf-8")
            bhash = hashlib.sha256(raw).hexdigest()
            q = ""
            if query:
                parts = [p for p in query.split("&") if p]
                parts.sort(key=lambda s: s.split("=")[0])
                q = "&".join(parts)
            src = "\n".join([method.upper(), path, q, bhash, ts, nonce,
                             self._dev, self._sid, x12_APP_VERSION])
            sign = hmac.new(self._sk, src.encode("utf-8"), hashlib.sha256).hexdigest()
            headers = {
                "User-Agent": x12_UA,
                "X-Session-Id": self._sid,
                "X-Device-Id": self._dev,
                "X-Version-Code": x12_VERSION_CODE,
                "X-Device-Risk": x12_DEVICE_RISK,
                "app-os": "android",
                "app-api-verify-sign": x12_APP_VERIFY_SIGN,
                "X-App-Version": x12_APP_VERSION,
                "X-Timestamp": ts,
                "X-Nonce": nonce,
                "X-Sign": sign,
                "X-Body-Sha256": bhash,
            }
            if raw:
                headers["Content-Type"] = "application/json; charset=utf-8"
            url = self.host + path + (("?" + q) if q else "")
            try:
                txt = self._http(url, method, raw if raw else None, headers).decode("utf-8", "ignore")
                last = json.loads(txt)
                if not isinstance(last, dict):
                    last = {}
            except Exception:
                # ★ 网络抖动/超时：重试一次（原来直接返回空，导致分类页整页空白）
                if attempt == 0:
                    X12Spider._exp = 0.0
                    continue
                return dict(cached) if (fb and cached) else (last or {})
            code = last.get("code")
            # ★ 限流退避（search 接口限流严格）：提示"频繁"/rate 时睡 1.5s 重试一次
            msg = str(last.get("msg") or "")
            if attempt == 0 and ("频繁" in msg or "rate" in msg.lower()):
                time.sleep(1.5)
                continue
            if code in (4600, 4601, 401) and attempt == 0:
                X12Spider._exp = 0.0
                continue
            if code == 4805 and attempt == 0:
                # 设备被风控：rotate_device=1 时换 device_id 重新握手
                if int(getattr(self, "_rotate", 1) or 0):
                    X12Spider._dev = secrets.token_hex(16)
                X12Spider._exp = 0.0
                continue
            data = last.get("data")
            if isinstance(data, dict) and data.get("enc") == 1 and data.get("payload"):
                try:
                    blob = base64.b64decode(data["payload"])
                    plain = x12_aes_gcm_decrypt(self._sched, blob[:12], blob[12:])
                    if plain:
                        last["data"] = json.loads(plain.decode("utf-8", "ignore"))
                except Exception:
                    pass
            # ★ 解密【之后】再缓存（旧版在解密前做浅拷贝，缓存里永远是密文，兜底无效）；
            #   只缓存成功响应，限量 128 条按插入顺序淘汰
            if last.get("code") in (0, 1) and isinstance(last.get("data"), (dict, list)):
                try:
                    X12Spider._last_ok[key] = dict(last)
                    while len(X12Spider._last_ok) > 128:
                        X12Spider._last_ok.pop(next(iter(X12Spider._last_ok)))
                except Exception:
                    pass
            return last
        return dict(cached) if (fb and cached) else (last or {})

    # ---------- 数据映射 ----------
    @staticmethod
    def _pic(u):
        u = (u or "").strip()
        if u.startswith("//"):
            u = "https:" + u
        return u

    def _vod(self, v):
        # ★ 防御：服务端偶尔在 hits 里塞 null / 非 dict / 缺字段，
        #   原实现直接 v.get() 会抛 AttributeError ⇒ 整页搜索结果为空
        if not isinstance(v, dict):
            return None
        vid = str(v.get("vod_id") or "").strip()
        name = (v.get("vod_name") or "").strip()
        if not vid or not name:
            return None
        remarks = (v.get("vod_remarks") or "").strip()
        if not remarks:
            bits = [str(x) for x in (v.get("vod_year"), v.get("vod_area")) if x]
            remarks = "·".join(bits)
        if not remarks and v.get("vod_score"):
            remarks = "评分%s" % v.get("vod_score")
        return {
            "vod_id": vid,
            "vod_name": name,
            "vod_pic": self._pic(v.get("vod_pic")),
            "vod_remarks": remarks,
        }

    def _list(self, videos):
        out = []
        for v in videos or []:
            item = self._vod(v)
            if item:
                out.append(item)
        return out

    # ---------- 六方法 ----------
    def homeContent(self, filter):
        filters = {}
        if filter:
            def opts(pairs):
                return [{"n": n, "v": v} for v, n in pairs]
            for c in self.classes:
                filters[c["type_id"]] = [
                    {"key": "sort", "name": "排序", "value": opts(self.sort_list)},
                    {"key": "area", "name": "地区", "value": opts(self.area_list)},
                    {"key": "year", "name": "年份", "value": opts(self.year_list)},
                    {"key": "lang", "name": "语言", "value": opts(self.lang_list)},
                ]
        return {"class": self.classes, "filters": filters}

    def homeVideoContent(self):
        try:
            j = self._api("/api/v1/category/videos", "page=1&page_size=%d&type_id=2" % self.page_size)
            return {"list": self._list(((j.get("data") or {}).get("videos")) or [])}
        except Exception:
            return {"list": []}

    def categoryContent(self, tid, pg, filter, extend):
        try:
            pg = max(1, int(pg or 1))
        except Exception:
            pg = 1
        query = "type_id=%s&page=%d&page_size=%d" % (quote(str(tid), safe=""), pg, self.page_size)
        if isinstance(extend, dict):
            for k in ("sort", "area", "year", "lang", "class"):
                v = extend.get(k)
                if v and str(v) != "全部":
                    query += "&%s=%s" % (k, quote(str(v), safe=""))
        try:
            j = self._api("/api/v1/category/videos", query)
            data = j.get("data") or {}
            videos = data.get("videos") or []
            pag = data.get("pagination") or {}
            total = int(pag.get("total") or 0)
            pages = int(pag.get("total_pages") or 0)
            if pages <= 0:
                pages = pg + 1 if videos else pg
            return {
                "list": self._list(videos),
                "page": pg,
                "pagecount": pages,
                "limit": self.page_size,
                "total": total,
            }
        except Exception:
            return {"list": [], "page": pg, "pagecount": pg, "limit": self.page_size, "total": 0}

    def detailContent(self, ids):
        try:
            vid = str(ids[0]).strip() if ids else ""
            if not vid:
                return {"list": []}
            j = self._api("/api/v1/video/detail", "id=" + quote(vid, safe=""))
            info = ((j.get("data") or {}).get("vod_info")) or {}
            if not info:
                return {"list": []}
            froms, urls = [], []
            for line in info.get("vod_url_with_player") or []:
                code = (line.get("code") or "").strip()
                name = (line.get("name") or "").strip() or code
                raw = (line.get("url") or "").strip()
                if not raw:
                    continue
                eps, seen = [], set()
                for seg in raw.split("#"):
                    seg = seg.strip()
                    if not seg or "$" not in seg:
                        continue
                    ep, token = seg.split("$", 1)
                    ep, token = ep.strip(), token.strip()
                    if not ep or not token or token in seen:
                        continue
                    seen.add(token)
                    eps.append("%s$%s|%s" % (ep.replace("$", " "), code, token))
                if eps:
                    froms.append(name.replace("$", " ").replace("#", " "))
                    urls.append("#".join(eps))
            if not froms:
                return {"list": []}
            year = str(info.get("vod_year") or "").strip()[:4]
            remarks = (info.get("vod_remarks") or "").strip()
            if not remarks and info.get("vod_score"):
                remarks = "评分%s" % info.get("vod_score")
            vod = {
                "vod_id": str(info.get("vod_id") or vid),
                "vod_name": (info.get("vod_name") or "").strip(),
                "vod_pic": self._pic(info.get("vod_pic")),
                "type_name": (info.get("vod_class") or info.get("type_name") or "").strip(),
                "vod_year": year,
                "vod_area": (info.get("vod_area") or "").strip(),
                "vod_actor": (info.get("vod_actor") or "").strip(),
                "vod_director": (info.get("vod_director") or "").strip(),
                "vod_remarks": remarks,
                "vod_content":'【琉🔹芸❤广告勿信👉剧情】📢'+ (info.get("vod_content") or info.get("vod_blurb") or "").strip(),
                "vod_play_from": "$$$".join(froms),
                "vod_play_url": "$$$".join(urls),
            }
            return {"list": [vod]}
        except Exception:
            return {"list": []}

    def searchContent(self, key, quick, pg="1"):
        """搜索。

        ★ 服务端 /api/v1/search 是【宽分词】（搜"庆余年"出 709 条：连"武松斗杀西门庆"
          "林总的三十年庆"都会命中），且【限流严格】，不接受 match/exact 等精确化参数。
          ⇒ 完整搜索只做页内相关性重排（片名含关键词的排前），不丢结果；
            quick=True（联想）只留片名含关键词的，一个都匹配不到时回退原始结果。
        ★ 同关键词同页 120 秒内直接返回缓存：多源 App 点选源 Tab 会触发重搜，
          重复请求打到限流严格的服务端 → 空结果 → 列表"秒消失"；缓存直出从根上避开。
        ★ _api 故障返回 {} 或无命中时，回退缓存的上次结果，而不是返回空列表。
        """
        try:
            page = max(1, int(pg or 1))
        except Exception:
            page = 1
        kw = str(key or "").strip()
        size = 10 if quick else 20
        try:
            ent = X12Spider._search_cache.get((kw, bool(quick), page))
            if ent and time.time() - ent[0] < 120:
                return dict(ent[1])          # ★ 缓存直出，不触发限流
            j = self._api("/api/v1/search",
                          "page=%d&page_size=%d&wd=%s" % (page, size, quote(kw, safe="")))
            data = j.get("data") or {}
            if not data:
                # _api 内部故障（网络/握手失败且该接口无缓存）会返回 {}：
                # 必须视为失败走缓存兜底，否则空 list 会清空已有结果
                raise RuntimeError("empty search response")
            hits = list(data.get("hits") or [])
            if kw:
                low = kw.lower()
                # hits 里可能混入非 dict 脏数据，排序 key 也要防御（否则抛异常直接走兜底）
                hits.sort(key=lambda h: 0 if isinstance(h, dict)
                          and low in str(h.get("vod_name") or "").lower() else 1)
            if quick:
                # 联想：只留名称里含关键词的；
                # ★ 但若一个都没有（搜的是演员/类型等片名里没有的词），回退到原始结果，
                #   否则联想会是空的（回归风险）
                matched = [h for h in hits if isinstance(h, dict)
                           and kw.lower() in str(h.get("vod_name") or "").lower()]
                hits = matched if matched else hits[:size]
            if kw and not hits:
                # 成功响应但无命中：回退缓存旧结果，避免"结果秒消失"
                raise RuntimeError("empty hits")
            res = {"list": self._list(hits), "page": page,
                   "limit": int(data.get("limit") or size),
                   "total": int(data.get("total") or len(hits))}
            pages = int(data.get("total_pages") or 0)
            if pages:
                res["pagecount"] = pages
            try:
                cache = X12Spider._search_cache
                cache[(kw, bool(quick), page)] = (time.time(), res)
                if len(cache) > 100:   # 限量：先清过期，再按插入顺序淘汰
                    now = time.time()
                    for ck in [k for k, v in cache.items() if now - v[0] > 300]:
                        cache.pop(ck, None)
                    while len(cache) > 100:
                        cache.pop(next(iter(cache)))
            except Exception:
                pass
            return res
        except Exception:
            # ★ 失败时回退到上次成功的结果，而不是返回空列表
            #   （影视仓拿到空 list 会直接清空搜索结果页 ⇒ "出来下一秒又消失"）
            cache = getattr(X12Spider, "_search_cache", {}) or {}
            ent = cache.get((kw, bool(quick), page))          # 同页优先
            if not ent:                                        # 退而求其次：同关键词任意页（不分联想/完整搜索）
                same = [(ts, r) for (k, ts, r) in
                        ((k, v[0], v[1]) for k, v in cache.items())
                        if k[0] == kw]
                if same:
                    same.sort(key=lambda x: -x[0])
                    ent = (same[0][0], same[0][1])
            if ent and time.time() - ent[0] < 300:
                out = dict(ent[1])
                out["page"] = page                            # 页码按本次请求修正
                return out
            return {"list": [], "page": page, "limit": size}

    # ---------- 播放 ----------
    def _ticket(self, token):
        try:
            body = json.dumps({"token": token}, separators=(",", ":"))
            j = self._api("/api/v1/vod/ticket", "", "POST", body)
            if str(j.get("code")) != "1":
                return ""
            return ((j.get("data") or {}).get("ticket")) or ""
        except Exception:
            return ""

    @staticmethod
    def _b64json(s):
        raw = s.replace("-", "+").replace("_", "/")
        raw += "=" * ((4 - len(raw) % 4) % 4)
        try:
            return json.loads(base64.b64decode(raw).decode("utf-8", "ignore"))
        except Exception:
            return {}

    def _resolve(self, ticket):
        """ticket → (真实地址, 解析接口兜底地址)"""
        data = (self._b64json(ticket.split(".")[0]) or {}).get("data") or {}
        url = (data.get("url") or "").strip()
        api = (data.get("parse_api") or "").strip()
        api = api.replace("\\u00026", "&").replace("\u0002", "").replace("\\u0002", "")
        if not url:
            return "", ""
        cands = []
        if api:
            if api.startswith("/"):
                api = self.host + api
            if "{md5}" in api:
                cands.append(api.replace("{md5}", hashlib.md5(url.encode()).hexdigest()))
                cands.append(api.replace("{md5}", quote(url, safe="")))
            else:
                cands.append(api + quote(url, safe=""))
        for target in cands:
            for _ in range(2):
                try:
                    # 超时 10s（原 25s×2×2 候选的链条太长，是"播放慢"的主因）；
                    # 带 Referer：部分解析站无 Referer 会拒绝或空转
                    txt = self._http(target, "GET", None,
                                     {"User-Agent": x12_UA, "Referer": "https://www.google.com/"},
                                     timeout=10).decode("utf-8", "ignore").strip()
                except Exception:
                    continue
                if not txt:
                    continue
                if txt.startswith("{"):
                    try:
                        obj = json.loads(txt)
                        real = obj.get("url") or (obj.get("data") or {}).get("url") or ""
                        if isinstance(real, dict):
                            real = real.get("url") or ""
                        real = str(real).strip()
                        if real.startswith("http"):
                            return real, target
                    except Exception:
                        pass
                elif txt.startswith("http"):
                    return txt.split("\n")[0].strip(), target
        return "", cands[0] if cands else ""

    def playerContent(self, flag, id, vipFlags):
        pid = (id or "").strip()
        token = pid
        if "|" in pid:
            _, token = pid.split("|", 1)
            token = token.strip()
        if not token:
            return {"parse": 1, "url": "", "header": {"User-Agent": x12_UA}}
        ent = X12Spider._play_cache.get(token)   # ★ 同一集重播/重试：直接用缓存的真实地址
        if ent and time.time() - ent[0] < 600 and str(ent[1]).startswith("http"):
            return {"parse": 0, "url": ent[1], "header": {"User-Agent": x12_UA}}
        ticket = self._ticket(token)
        if ticket:
            real, fallback = self._resolve(ticket)
            if real.startswith("http"):
                try:
                    X12Spider._play_cache[token] = (time.time(), real, fallback)
                    while len(X12Spider._play_cache) > 200:
                        X12Spider._play_cache.pop(next(iter(X12Spider._play_cache)))
                except Exception:
                    pass
                return {"parse": 0, "url": real, "header": {"User-Agent": x12_UA}}
            if fallback.startswith("http"):
                return {"parse": 1, "url": fallback, "header": {"User-Agent": x12_UA}}
        # 取票/解析全失败：不要把 tk:xxx 当 URL 丢给播放器
        return {"parse": 0, "url": "", "header": {"User-Agent": x12_UA}}


# ======================================================================
# 模块：X1Spider（由 tvtool 合并，来源：咕噜）
# ======================================================================

try:
    from Crypto.Cipher import AES as _PAES
except Exception:
    _PAES = _PureAES
try:
    import base64
except Exception:
    base64 = None
try:
    import hashlib
except Exception:
    hashlib = None
try:
    import hmac
except Exception:
    hmac = None
try:
    import json
except Exception:
    json = None
try:
    import os
except Exception:
    os = None
try:
    import re
except Exception:
    re = None
try:
    import secrets
except Exception:
    secrets = None
try:
    import time
except Exception:
    time = None
try:
    import urllib.parse
except Exception:
    urllib = None
try:
    import zlib
except Exception:
    zlib = None


x1_BASE = "http://103.45.132.22:19987/app/bn"


x1_UA = "Dalvik/2.1.0 (Linux; U; Android 11; Pixel 4)"


x1_BACKEND = None


x1_BACKEND = "pycryptodome"


x1_SBOX = None


def x1_init_sbox():
    global x1_SBOX, _INV_SBOX, _MUL2, _MUL3, _MUL9, _MUL11, _MUL13, _MUL14
    if x1_SBOX is not None: return
    p = q = 1
    sb = [0]*256
    while True:
        p = (p ^ ((p << 1) & 0xFF) ^ (0x1B if p & 0x80 else 0))
        q ^= q << 1; q ^= q << 2; q ^= q << 4
        q &= 0xFF
        if q & 0x80: q ^= 0x09
        x = q ^ ((q << 1) | (q >> 7)) ^ ((q << 2) | (q >> 6)) ^ ((q << 3) | (q >> 5)) ^ ((q << 4) | (q >> 4))
        sb[p] = x & 0xFF ^ 0x63
        if p == 1: break
    sb[0] = 0x63
    x1_SBOX = sb
    _INV_SBOX = [0]*256
    for i in range(256): _INV_SBOX[sb[i]] = i
    def xt(a):
        a <<= 1
        return (a ^ 0x1B) & 0xFF if a & 0x100 else a
    _MUL2 = [xt(i) for i in range(256)]
    _MUL3 = [_MUL2[i] ^ i for i in range(256)]
    _MUL9 = [0]*256; _MUL11 = [0]*256; _MUL13 = [0]*256; _MUL14 = [0]*256
    for i in range(256):
        m2 = _MUL2[i]; m4 = _MUL2[m2]; m8 = _MUL2[m4]
        _MUL9[i] = m8 ^ i; _MUL11[i] = m8 ^ m2 ^ i
        _MUL13[i] = m8 ^ m4 ^ i; _MUL14[i] = m8 ^ m4 ^ m2


x1_RCON = [0x01,0x02,0x04,0x08,0x10,0x20,0x40,0x80,0x1B,0x36,0x6C,0xD8,0xAB,0x4D]


def x1_aes128_key_expand(key):
    x1_init_sbox()
    w = [list(key[i*4:i*4+4]) for i in range(4)]
    for i in range(4, 44):
        t = list(w[i-1])
        if i % 4 == 0:
            t = t[1:] + t[:1]
            t = [x1_SBOX[b] for b in t]
            t[0] ^= x1_RCON[i//4-1]
        w.append([w[i-4][j] ^ t[j] for j in range(4)])
    return w


def x1_aes256_key_expand(key):
    x1_init_sbox()
    w = [list(key[i*4:i*4+4]) for i in range(8)]
    for i in range(8, 60):
        t = list(w[i-1])
        if i % 8 == 0:
            t = t[1:] + t[:1]
            t = [x1_SBOX[b] for b in t]
            t[0] ^= x1_RCON[i//8-1]
        elif i % 8 == 4:
            t = [x1_SBOX[b] for b in t]
        w.append([w[i-8][j] ^ t[j] for j in range(4)])
    return w


def x1_aes_encrypt_block(w, block):
    s = [[block[r + 4*c] for c in range(4)] for r in range(4)]
    def add_round_key(rnd):
        for c in range(4):
            for r in range(4):
                s[r][c] ^= w[rnd*4 + c][r]
    def sub_shift():
        for r in range(4):
            row = [x1_SBOX[s[r][(c + r) % 4]] for c in range(4)]
            for c in range(4): s[r][c] = row[c]
    def mix():
        for c in range(4):
            a = [s[r][c] for r in range(4)]
            s[0][c] = _MUL2[a[0]] ^ _MUL3[a[1]] ^ a[2] ^ a[3]
            s[1][c] = a[0] ^ _MUL2[a[1]] ^ _MUL3[a[2]] ^ a[3]
            s[2][c] = a[0] ^ a[1] ^ _MUL2[a[2]] ^ _MUL3[a[3]]
            s[3][c] = _MUL3[a[0]] ^ a[1] ^ a[2] ^ _MUL2[a[3]]
    nr = len(w)//4 - 1
    add_round_key(0)
    for rnd in range(1, nr):
        sub_shift(); mix(); add_round_key(rnd)
    sub_shift(); add_round_key(nr)
    out = bytearray(16)
    for c in range(4):
        for r in range(4): out[r + 4*c] = s[r][c]
    return bytes(out)


def x1_aes_ecb_encrypt(w, data):
    return b"".join(x1_aes_encrypt_block(w, data[i:i+16]) for i in range(0, len(data), 16))


def x1_pkcs7_pad(d):
    n = 16 - len(d) % 16
    return d + bytes([n])*n


def x1_cbc_encrypt(key, iv, data):
    w = x1_aes128_key_expand(key) if len(key) == 16 else x1_aes256_key_expand(key)
    data = x1_pkcs7_pad(data)
    out = bytearray(); prev = iv
    for i in range(0, len(data), 16):
        blk = bytes(a ^ b for a, b in zip(data[i:i+16], prev))
        prev = x1_aes_ecb_encrypt(w, blk)
        out += prev
    return bytes(out)


def x1_cbc_decrypt(key, iv, data):
    x1_init_sbox()
    w = x1_aes128_key_expand(key) if len(key) == 16 else x1_aes256_key_expand(key)
    nr = len(w)//4 - 1
    inv_sbox = _INV_SBOX
    def dec_block(blk):
        s = [[blk[r + 4*c] for c in range(4)] for r in range(4)]
        def inv_shift():
            for r in range(4):
                row = [s[r][(c - r) % 4] for c in range(4)]
                for c in range(4): s[r][c] = row[c]
        def add_rk(rnd):
            for c in range(4):
                for r in range(4): s[r][c] ^= w[rnd*4 + c][r]
        def inv_sub():
            for r in range(4):
                for c in range(4): s[r][c] = inv_sbox[s[r][c]]
        def inv_mix():
            for c in range(4):
                a = [s[r][c] for r in range(4)]
                s[0][c] = _MUL14[a[0]] ^ _MUL11[a[1]] ^ _MUL13[a[2]] ^ _MUL9[a[3]]
                s[1][c] = _MUL9[a[0]] ^ _MUL14[a[1]] ^ _MUL11[a[2]] ^ _MUL13[a[3]]
                s[2][c] = _MUL13[a[0]] ^ _MUL9[a[1]] ^ _MUL14[a[2]] ^ _MUL11[a[3]]
                s[3][c] = _MUL11[a[0]] ^ _MUL13[a[1]] ^ _MUL9[a[2]] ^ _MUL14[a[3]]
        add_rk(nr)
        for rnd in range(nr-1, 0, -1):
            inv_shift(); inv_sub(); add_rk(rnd); inv_mix()
        inv_shift(); inv_sub(); add_rk(0)
        out = bytearray(16)
        for c in range(4):
            for r in range(4): out[r + 4*c] = s[r][c]
        return bytes(out)
    out = bytearray(); prev = iv
    for i in range(0, len(data), 16):
        blk = data[i:i+16]
        out += bytes(a ^ b for a, b in zip(dec_block(blk), prev))
        prev = blk
    return bytes(out)


def x1_ghash(h, data):
    def gmul(a, b):
        r = 0; v = b
        for i in range(127, -1, -1):
            if (a >> i) & 1: r ^= v
            v = (v >> 1) ^ (0xE1 << 120 if v & 1 else 0)
        return r
    def b2i(b): return int.from_bytes(b, "big")
    def i2b(i): return i.to_bytes(16, "big")
    y = 0
    for i in range(0, len(data), 16):
        blk = data[i:i+16]
        if len(blk) < 16: blk = blk + b"\x00" * (16 - len(blk))
        y = gmul(y ^ b2i(blk), b2i(h))
    return i2b(y)


def x1_gcm_encrypt(key, nonce, plain):
    w = x1_aes256_key_expand(key)
    h = x1_aes_ecb_encrypt(w, b"\x00"*16)
    j0 = nonce + b"\x00\x00\x00\x01"
    ct = bytearray(); counter = 2
    for i in range(0, len(plain), 16):
        ctr_blk = nonce + counter.to_bytes(4, "big")
        ks = x1_aes_ecb_encrypt(w, ctr_blk)
        blk = plain[i:i+16]
        ct += bytes(a ^ b for a, b in zip(blk, ks[:len(blk)]))
        counter += 1
    pad_ct = ct + b"\x00" * ((16 - len(ct) % 16) % 16)
    lenblk = (0).to_bytes(8, "big") + (len(plain) * 8).to_bytes(8, "big")
    s = x1_ghash(h, pad_ct + lenblk)
    ekj0 = x1_aes_ecb_encrypt(w, j0)
    tag = bytes(a ^ b for a, b in zip(s, ekj0))
    return bytes(ct), tag


def x1_gcm_decrypt(key, nonce, ct_tag):
    nonce = ct_tag[:12] if nonce is None else nonce
    w = x1_aes256_key_expand(key)
    ct = ct_tag[:-16] if len(ct_tag) > 16 else ct_tag
    pt = bytearray(); counter = 2
    for i in range(0, len(ct), 16):
        ctr_blk = nonce + counter.to_bytes(4, "big")
        ks = x1_aes_ecb_encrypt(w, ctr_blk)
        blk = ct[i:i+16]
        pt += bytes(a ^ b for a, b in zip(blk, ks[:len(blk)]))
        counter += 1
    return bytes(pt)


def x1_aes_cbc_encrypt(key, iv, data):
    if x1_BACKEND == "pycryptodome":
        return _PAES.new(key, _PAES.MODE_CBC, iv).encrypt(
            data + bytes([16 - len(data) % 16]) * (16 - len(data) % 16))
    if x1_BACKEND == "cryptography":
        from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
        enc = Cipher(algorithms.AES(key), modes.CBC(iv)).encryptor()
        pad = 16 - len(data) % 16
        return enc.update(data + bytes([pad])*pad) + enc.finalize()
    return x1_cbc_encrypt(key, iv, data)


def x1_aes_cbc_decrypt(key, iv, data):
    if x1_BACKEND == "pycryptodome":
        return _PAES.new(key, _PAES.MODE_CBC, iv).decrypt(data)
    if x1_BACKEND == "cryptography":
        from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
        dec = Cipher(algorithms.AES(key), modes.CBC(iv)).decryptor()
        return dec.update(data) + dec.finalize()
    return x1_cbc_decrypt(key, iv, data)


def x1_pkcs7_unpad(d):
    return d[:-d[-1]] if d and 1 <= d[-1] <= 16 else d


def x1_aes_gcm_encrypt(key, nonce, data):
    if x1_BACKEND == "pycryptodome":
        ci = _PAES.new(key, _PAES.MODE_GCM, nonce, mac_len=16)
        ct = ci.encrypt(data)
        return nonce + ct + ci.digest()
    if x1_BACKEND == "cryptography":
        ct = AESGCM(key).encrypt(nonce, data, None)
        return nonce + ct
    ct, tag = x1_gcm_encrypt(key, nonce, data)
    return nonce + ct + tag


def x1_aes_gcm_decrypt(key, nonce, ct):
    if x1_BACKEND == "pycryptodome":
        return _PAES.new(key, _PAES.MODE_GCM, nonce, mac_len=16).decrypt(ct)
    if x1_BACKEND == "cryptography":
        return AESGCM(key).decrypt(nonce, ct, None)
    return x1_gcm_decrypt(key, nonce, ct)


x1_P = 0xFFFFFFFF00000001000000000000000000000000FFFFFFFFFFFFFFFFFFFFFFFF


x1_A = x1_P_A = x1_P - 3


x1_GX = 0x6B17D1F2E12C4247F8BCE6E563A440F277037D812DEB33A0F4A13945D898C296


x1_GY = 0x4FE342E2FE1A7F9B8EE7EB4A7C0F9E162BCE33576B315ECECBB6406837BF51F5


x1_N = 0xFFFFFFFF00000000FFFFFFFFFFFFFFFFBCE6FAADA7179E84F3B9CAC2FC632551


def x1_pt_add(p1, p2):
    if p1 is None: return p2
    if p2 is None: return p1
    x1, y1 = p1; x2, y2 = p2
    if x1 == x2:
        if (y1 + y2) % x1_P == 0: return None
        lam = (3 * x1 * x1 + x1_A) * pow(2 * y1, x1_P - 2, x1_P) % x1_P
    else:
        lam = (y2 - y1) * pow((x2 - x1) % x1_P, x1_P - 2, x1_P) % x1_P
    x3 = (lam * lam - x1 - x2) % x1_P
    y3 = (lam * (x1 - x3) - y1) % x1_P
    return (x3, y3)


def x1_pt_mul(k, pt):
    r = None
    while k:
        if k & 1: r = x1_pt_add(r, pt)
        pt = x1_pt_add(pt, pt)
        k >>= 1
    return r


def x1_ecdh_keypair():
    priv = secrets.randbelow(x1_N - 1) + 1
    pub = x1_pt_mul(priv, (x1_GX, x1_GY))
    pub65 = b"\x04" + pub[0].to_bytes(32, "big") + pub[1].to_bytes(32, "big")
    return priv, pub65


def x1_ecdh_shared(priv, server_pub65):
    sx = int.from_bytes(server_pub65[1:33], "big")
    sy = int.from_bytes(server_pub65[33:65], "big")
    shared = x1_pt_mul(priv, (sx, sy))
    return shared[0].to_bytes(32, "big")


def x1_pb_varint(n):
    out = b""
    while True:
        b = n & 0x7F; n >>= 7
        out += bytes([b | (0x80 if n else 0)])
        if not n: return out


def x1_pb_read_varint(data, i):
    r, s = 0, 0
    while True:
        b = data[i]; i += 1
        r |= (b & 0x7F) << s
        if not (b & 0x80): return r, i
        s += 7


def x1_pb_field(fnum, wire, payload):
    tag = x1_pb_varint((fnum << 3) | wire)
    if wire == 0: return tag + x1_pb_varint(payload)
    if wire == 2: return tag + x1_pb_varint(len(payload)) + payload
    raise ValueError("wire")


def x1_pb_var(fnum, val):  return x1_pb_field(fnum, 0, val)


def x1_pb_bytes(fnum, b):  return x1_pb_field(fnum, 2, b)


def x1_pb_str(fnum, s):    return x1_pb_field(fnum, 2, s.encode("utf-8") if isinstance(s, str) else s)


def x1_pb_decode(data):
    out, i, n = [], 0, len(data)
    while i < n:
        try:
            tag, i = x1_pb_read_varint(data, i)
            fnum, wire = tag >> 3, tag & 7
            if wire == 0:
                val, i = x1_pb_read_varint(data, i)
                out.append((fnum, 0, val))
            elif wire == 2:
                ln, i = x1_pb_read_varint(data, i)
                out.append((fnum, 2, data[i:i+ln])); i += ln
            elif wire == 1:
                out.append((fnum, 1, data[i:i+8])); i += 8
            elif wire == 5:
                out.append((fnum, 5, data[i:i+4])); i += 4
            else:
                break
        except (IndexError, ValueError):
            break
    return out


def x1_deflate_raw(data, level=6):
    c = zlib.compressobj(level, zlib.DEFLATED, -15)
    return c.compress(data) + c.flush()


def x1_inflate_raw(data):
    return zlib.decompressobj(-15).decompress(data)


x1_LINE_NAMES = {"dyttm3u8": "电影天堂", "bfzym3u8": "暴风资源",
              "lzm3u8": "量子资源", "ffm3u8": "非凡资源",
              "qq": "腾讯视频", "qiyi": "爱奇艺", "youku": "优酷",
              "newxfyun": "咕噜4K", "xfyun": "咕噜4K二线",
              "CO4K": "咖啡4K超清", "jplink": "金牌极速",
              "rose": "玫瑰4K", "NBY": "蚂蚁资源",
              "qsvip": "旋风VIP", "qingshan": "青山资源"}


x1_CIPHER_API = {
    "CO4K_":     "咖啡4K",
    "rose_":     "咖啡4K",
    "NBY-":      "蚂蚁",
    "qsvip-":    "熊出没",
    "qingshan-": "熊出没",
    "JP-":       "旋风金牌",
    "xfy-":      "新咕噜4K",
}


x1_API_FALLBACK = {
    "咖啡4K":   "https://co4k.1ljx.com:32010/api/?key=6db7285d-c228-4cee-918e-67a01ef7c3f8&url=",
    "蚂蚁":     "https://api.nbyjson.top:7788/api/?key=8LJohkjTZHC2F9ct48&url=",
    "熊出没":   "https://jf.hxx2023.cc/api?key=Uw5rZokFSAywqcLN&url=",
    "旋风金牌": "http://111.170.58.215:4470/api.php?id=",
    "咕噜金牌": "http://111.170.58.215:4470/api.php?id=",
    "新咕噜4K": "http://172.247.189.48:7788/dsxt/api.php?user=xt&key=969632c8da19b3ef8c56e5b51011d5e0&j=19227eae77225a30&url=",
    "咕噜4K":   "http://172.247.189.48:7788/dsxt/api.php?user=xt&key=e1234a9df0358c6d78f20721a1b7b055&j=b8582063bca37121&url=",
}


def x1_cipher_prefix(url):
    for p in x1_CIPHER_API:
        if url.startswith(p):
            return p
    return None


x1_CATEGORIES = [
    {"type_id": "movie",    "type_name": "电影"},
    {"type_id": "tv",       "type_name": "电视剧"},
    {"type_id": "variety",  "type_name": "综艺"},
    {"type_id": "anime",    "type_name": "动漫"},
    {"type_id": "short",    "type_name": "短剧"},
    {"type_id": "live",     "type_name": "直播"},
    {"type_id": "cn",       "type_name": "大陆剧"},
    {"type_id": "hk",       "type_name": "港剧"},
    {"type_id": "tw",       "type_name": "台剧"},
    {"type_id": "us",       "type_name": "美剧"},
    {"type_id": "kr",       "type_name": "韩剧"},
    {"type_id": "jp",       "type_name": "日剧"},
    {"type_id": "th",       "type_name": "泰剧"},
    {"type_id": "uk",       "type_name": "英剧"},
    {"type_id": "ru",       "type_name": "俄剧"},
]


x1_TYPE_MAP = {
    "movie":    8,   "tv":       9,   "variety":  10,  "anime":    11,
    "short":    12,  "cn":       34,  "hk":       41,  "tw":       42,
    "us":       35,  "kr":       36,  "jp":       38,  "th":       39,
    "uk":       37,  "ru":       45,
}


def x1_get(client):
    global x1_CLIENT
    if x1_CLIENT is None:
        x1_CLIENT = x1_GuluClient()
    if not x1_CLIENT.ensure():
        x1_CLIENT = x1_GuluClient()
        if not x1_CLIENT.ensure():
            return None
    return x1_CLIENT


x1_CLIENT = None


def x1_safe_str(b):
    try:
        return b.decode("utf-8")
    except Exception:
        return ""


def x1_parse_vod_item(item_bytes):
    fields = x1_pb_decode(item_bytes)
    d = {}
    actors, directors, genres = [], [], []
    for f, w, v in fields:
        if w == 0:
            if f == 1: d["id"] = v
            elif f == 2: d["year"] = v
            elif f == 4: d["type"] = v
            elif f == 8: d["update_ts"] = v
        elif w == 5 and f == 12:
            try:
                import struct as _st
                d["hot"] = round(_st.unpack("<f", v)[0], 1)
            except Exception:
                pass
        elif w == 2:
            if f == 3: d["name"] = x1_safe_str(v)
            elif f == 6: d["pic"] = x1_safe_str(v)
            elif f == 9: d["remark_alt"] = x1_safe_str(v)
            elif f == 11: d["remark"] = x1_safe_str(v)
            elif f == 14: actors.append(x1_safe_str(v))
            elif f == 15: directors.append(x1_safe_str(v))
            elif f == 16: d["area"] = x1_safe_str(v)
            elif f == 17: genres.append(x1_safe_str(v))
            elif f == 18: d["date"] = x1_safe_str(v)
            elif f == 20: d["desc"] = x1_safe_str(v)
            elif f == 26: d["status"] = x1_safe_str(v)
    if actors: d["actors"] = actors
    if directors: d["directors"] = directors
    if genres: d["genres"] = genres
    return d


def x1_vod_list_from_payload(payload):
    if not payload: return []
    items = []
    for f, w, v in x1_pb_decode(payload):
        if w != 2 or len(v) < 30: continue
        try:
            sub = x1_pb_decode(v)
        except Exception:
            continue
        f66s = [vv for ff, ww, vv in sub if ff == 66 and ww == 2]
        if f66s:
            for vv in f66s:
                d = x1_parse_vod_item(vv)
                if d.get("id") and d.get("name"):
                    items.append(d)
            continue
        f2_is_int = any(ff == 2 and ww == 0 for ff, ww, _ in sub)
        if f2_is_int:
            d = x1_parse_vod_item(v)
            if d.get("id") and d.get("name"):
                items.append(d)
        else:
            for ff, ww, vv in sub:
                if ff == 3 and ww == 2 and len(vv) > 30:
                    d = x1_parse_vod_item(vv)
                    if d.get("id") and d.get("name"):
                        items.append(d)
    return items


def x1_parse_live_channels(line_bytes):
    """解析 f75 线路中的频道列表"""
    channels = []
    line_fields = x1_pb_decode(line_bytes)
    for lf, lw, lv in line_fields:
        if lf == 2 and lw == 2:
            ch = x1_pb_decode(lv)
            ch_url = next((x1_safe_str(v) for f, w, v in ch if f == 3 and w == 2), "")
            ch_name = next((x1_safe_str(v) for f, w, v in ch if f == 4 and w == 2), "")
            if ch_url and ch_name:
                channels.append((ch_name, ch_url))
    return channels


def x1_parse_live_from_payload(payload):
    """解析 m=76 直播接口返回的数据"""
    if not payload: return []
    result = []
    fields = x1_pb_decode(payload)
    for f, w, v in fields:
        if f != 2 or w != 2: continue
        try:
            wrapper = x1_pb_decode(v)
            sf1 = next((sv for sf, sw, sv in wrapper if sf == 1 and sw == 2), None)
            if not sf1: continue
            inner = x1_pb_decode(sf1)
            cat_name = next((x1_safe_str(sv) for sf, sw, sv in inner if sf == 5 and sw == 2), "")
            cat_pic = next((x1_safe_str(sv) for sf, sw, sv in inner if sf == 13 and sw == 2), "")
            # 获取所有 f75 线路，取第一个有频道的
            f75_list = [sv2 for sf2, sw2, sv2 in inner if sf2 == 75 and sw2 == 2]
            all_channels = []
            for line_bytes in f75_list:
                chs = x1_parse_live_channels(line_bytes)
                if chs:
                    all_channels = chs
                    break
            if all_channels:
                # 用分类名作为条目名，vod_id 用特殊前缀 live://分类名
                result.append({
                    "id": f"live://{cat_name}",
                    "name": cat_name,
                    "pic": cat_pic,
                    "channels": all_channels,
                })
        except Exception:
            continue
    return result


class x1_GuluClient:
    def __init__(self):
        self.session_id = None
        self.key = None
        self.android_id = secrets.token_hex(8).encode()
        self._booted = False
        self._last_search = 0
        self.parse_apis = {}

    def _post(self, body, session_id="", handshake_key=""):
        req = urllib.request.Request(x1_BASE + "/v2", data=body, method="POST")
        req.add_header("Content-Type", "application/x-protobuf")
        req.add_header("User-Agent", x1_UA)
        req.add_header("X-Player-Page-Protection", "1")
        if session_id: req.add_header("X-Session-Id", session_id)
        if handshake_key: req.add_header("X-Handshake-Key", handshake_key)
        with urllib.request.urlopen(req, timeout=25) as r:
            return r.read()

    def ensure(self):
        if self.key is not None and self._booted:
            return True
        if not self.handshake():
            return False
        return self.boot()

    def handshake(self):
        priv, pub65 = x1_ecdh_keypair()
        inner = x1_pb_var(1, 1) + x1_pb_var(2, 1) + x1_pb_var(3, 1)
        outer = x1_pb_bytes(1, pub65) + x1_pb_str(2, "1.0.0") + x1_pb_bytes(3, inner)
        hex_key = secrets.token_hex(16)
        iv = os.urandom(16)
        ct = x1_aes_cbc_encrypt(hex_key.encode(), iv, zlib.compress(outer, 5))
        body = base64.b64encode(iv + ct)
        try:
            resp = self._post(body, handshake_key=hex_key)
        except Exception:
            return False
        raw = base64.b64decode(resp)
        plain = x1_pkcs7_unpad(x1_aes_cbc_decrypt(hex_key.encode(), raw[:16], raw[16:]))
        data = zlib.decompress(plain)
        fields = {}
        for f, w, v in x1_pb_decode(data):
            fields.setdefault(f, v)
        if 1 not in fields or 2 not in fields: return False
        self.session_id = fields[1].decode()
        spub = fields[2]
        shared = x1_ecdh_shared(priv, spub)
        prk = hmac.new(self.session_id.encode(), shared, hashlib.sha256).digest()
        okm = b""; t = b""; i = 1
        while len(okm) < 32:
            t = hmac.new(prk, t + b"v2-session" + bytes([i]), hashlib.sha256).digest()
            okm += t; i += 1
        self.key = okm[:32]
        return True

    def boot(self):
        aid = self.android_id.decode()
        device_info = x1_pb_str(1, "咕噜咕噜") + x1_pb_str(2, "2.3.0") \
                    + x1_pb_str(3, "com.jymqfh.xee") + x1_pb_str(4, aid) + x1_pb_str(5, "212")
        device_state = x1_pb_str(1, aid) + x1_pb_var(2, 0) + x1_pb_str(3, "11") \
                     + x1_pb_str(4, "Pixel 4") + x1_pb_str(5, "google/redfin/redfin:11/RQ3A.211001.001") \
                     + x1_pb_str(6, "google") + x1_pb_str(7, "redfin") + x1_pb_var(8, 0) \
                     + x1_pb_str(9, "unknown") + x1_pb_str(10, "unknown") + x1_pb_var(11, 0) \
                     + x1_pb_var(12, 30)
        boot_body = x1_pb_str(1, "v1") + x1_pb_str(2, "Android 11") + x1_pb_str(3, "gulu") \
                  + x1_pb_bytes(4, device_info) + x1_pb_bytes(5, device_state)
        r = self.api(1, 0, boot_body)
        self._booted = r is not None
        if r and r.get("payload"):
            try:
                self.parse_apis = {}
                for f, w, v in x1_pb_decode(r["payload"]):
                    if f == 7 and w == 2:
                        name = url = None
                        for sf, sw, sv in x1_pb_decode(v):
                            if sf == 2 and sw == 2: name = x1_safe_str(sv)
                            elif sf == 3 and sw == 2: url = x1_safe_str(sv)
                        if name and url:
                            self.parse_apis[name] = url
            except Exception:
                pass
        return self._booted

    def api(self, service, method, body=b""):
        if self.key is None: return None
        req_id = int(time.time() * 1000)
        ts = req_id
        inner = x1_pb_var(1, req_id) + x1_pb_var(2, service) + x1_pb_var(3, method) \
              + x1_pb_bytes(4, self.android_id) + x1_pb_bytes(5, b"") \
              + x1_pb_bytes(6, body) + x1_pb_var(7, ts)
        compressed = x1_deflate_raw(inner, 6)
        blob = x1_aes_gcm_encrypt(self.key, os.urandom(12), compressed)
        outer = x1_pb_var(1, ts) + x1_pb_bytes(2, blob)
        try:
            resp = self._post(outer, session_id=self.session_id)
        except Exception:
            return None
        fields = x1_pb_decode(resp)
        enc = next((v for f, w, v in fields if f == 2 and w == 2), None)
        if enc is None or len(enc) < 28: return None
        plain = x1_aes_gcm_decrypt(self.key, enc[:12], enc[12:])
        try:
            data = x1_inflate_raw(plain)
        except Exception:
            return None
        out = x1_pb_decode(data)
        code = next((v for f, w, v in out if f == 2 and w == 0), None)
        msg = next((v for f, w, v in out if f == 3 and w == 2), None)
        payload = next((v for f, w, v in out if f == 4 and w == 2), None)
        return {"code": code, "msg": msg, "payload": payload}


class X1Spider(_BaseSpider):
    HOST = "http://103.45.132.22:22670"

    def getName(self):
        return "咕噜咕噜"

    def init(self, extend=""):
        pass

    def isVideoFormat(self, url):
        return False

    def manualVideoCheck(self):
        return False

    # ---------- 首页 ----------
    def homeContent(self, filter):
        c = x1_get(None)
        result = {"class": x1_CATEGORIES, "list": [], "filters": {}}
        # 筛选配置 (直播不需要筛选)
        years = [{"n": "全部", "v": ""}] + [{"n": str(y), "v": str(y)} for y in range(2026, 2009, -1)] + [{"n": "更早", "v": "2009"}]
        sorts = [
            {"n": "最热", "v": "vod_hits_week"},
            {"n": "最新", "v": "vod_time"},
            {"n": "评分", "v": "vod_score"},
        ]
        for cat in x1_CATEGORIES:
            tid = cat["type_id"]
            if tid == "live":
                continue  # 直播不需要筛选
            result["filters"][tid] = [
                {"key": "year", "name": "年份", "init": "", "value": years},
                {"key": "sort", "name": "排序", "init": "vod_hits_week", "value": sorts},
            ]
        # 首页推荐: 电视剧第一页
        try:
            r = c.api(3, 66, x1_pb_var(1, 9) + x1_pb_var(2, 1))
            if r and r.get("payload"):
                for d in x1_vod_list_from_payload(r["payload"])[:24]:
                    result["list"].append(self._item_to_home(d))
        except Exception:
            pass
        return result

    def homeVideoContent(self):
        c = x1_get(None)
        try:
            r = c.api(3, 66, x1_pb_var(1, 9) + x1_pb_var(2, 1))
            if r and r.get("payload"):
                lst = [self._item_to_home(d) for d in x1_vod_list_from_payload(r["payload"])[:24]]
                return {"list": lst}
        except Exception:
            pass
        return {}

    def _item_to_home(self, d):
        out = {
            "vod_id": str(d["id"]),
            "vod_name": d.get("name", ""),
            "vod_pic": d.get("pic", ""),
            "vod_remark": d.get("remark") or d.get("remark_alt") or "",
        }
        if d.get("area"): out["vod_area"] = d["area"]
        if d.get("actors"): out["vod_actor"] = "、".join(d["actors"][:6])
        if d.get("year"): out["vod_year"] = str(d["year"])
        return out

    # ---------- 分类 ----------
    def categoryContent(self, tid, pg, filter, extend):
        c = x1_get(None)
        try:
            page = int(pg) if pg else 1
        except (ValueError, TypeError):
            page = 1

        # 直播分类单独处理
        if str(tid) == "live":
            return self._liveContent(c, page)

        f1 = x1_TYPE_MAP.get(str(tid), 9)
        # 解析 extend
        ext = {}
        if isinstance(extend, str) and extend:
            try:
                ext = json.loads(extend)
            except Exception:
                ext = {}
        elif isinstance(extend, dict):
            ext = extend
        # 构建请求体
        body = x1_pb_var(1, f1) + x1_pb_var(2, page)
        year = ext.get("year", "")
        if year and year != "":
            body += x1_pb_str(3, str(year))
        sort = ext.get("sort", "")
        if sort and sort != "":
            sort_pb = x1_pb_var(1, 1) + x1_pb_var(2, 0) + x1_pb_str(3, sort)
            body += x1_pb_bytes(5, sort_pb)
        r = c.api(3, 66, body)
        items = []
        total = 0
        if r and r.get("payload"):
            lst = x1_vod_list_from_payload(r["payload"])
            items = [self._item_to_home(d) for d in lst]
            total = len(lst)
        # 翻页阈值
        if f1 in (8, 9, 10, 11, 12):
            threshold = 10
        elif f1 == 6:
            threshold = 3
        else:
            threshold = 2
        hasmore = 1 if len(items) >= threshold else 0
        return {"list": items, "page": page, "pagecount": page + 1 if hasmore else page,
                "limit": max(total, 12), "total": total}

    def _liveContent(self, c, page):
        """直播分类内容 — m=76 接口"""
        r = c.api(3, 76, b"")
        items = []
        if r and r.get("payload"):
            live_list = x1_parse_live_from_payload(r["payload"])
            for d in live_list:
                # 把所有频道拼成 vod_play_url 格式
                pairs = [f"{nm}${url}" for nm, url in d["channels"]]
                items.append({
                    "vod_id": d["id"],
                    "vod_name": d["name"],
                    "vod_pic": d["pic"],
                    "vod_remark": f"{len(d['channels'])}个频道",
                    "vod_play_from": "直播源",
                    "vod_play_url": "#".join(pairs),
                })
        # 直播只有一页
        return {"list": items, "page": 1, "pagecount": 1,
                "limit": len(items), "total": len(items)}

    # ---------- 详情 ----------
    def detailContent(self, ids):
        c = x1_get(None)
        # TVBox 传入的是 dict（{"vod_id": ...}），但老版传 list，这里两种都兼容
        if isinstance(ids, dict):
            vid = str(ids.get("vod_id") or ids.get("id") or "")
        elif isinstance(ids, (list, tuple)):
            vid = str(ids[0]) if ids else ""
        else:
            vid = str(ids)
        # 直播详情直接返回
        if vid.startswith("live://"):
            return self._liveDetail(vid)

        vid_int = int(vid)
        body = x1_pb_var(1, vid_int) + x1_pb_str(4, "APP_PLATFORM_ANDROID_TV") + x1_pb_var(5, 0)
        r = c.api(3, 62, body)
        if not r or not r.get("payload"):
            return {}
        detail = x1_pb_decode(r["payload"])
        vod = {
            "vod_id": str(vid_int),
            "vod_name": "", "vod_pic": "", "vod_actor": "",
            "vod_director": "", "vod_area": "", "vod_year": "",
            "vod_content": "", "vod_remarks": "", "type_name": "",
        }
        genres, actors, directors = [], [], []
        sources = []
        for f, w, v in detail:
            if w == 0: continue
            if f == 5: vod["vod_name"] = x1_safe_str(v)
            elif f == 13: vod["vod_pic"] = x1_safe_str(v)
            elif f == 17: actors.append(x1_safe_str(v))
            elif f == 18: directors.append(x1_safe_str(v))
            elif f == 12: genres.append(x1_safe_str(v))
            elif f == 21: vod["vod_content"] = x1_safe_str(v)
            elif f == 22: vod["vod_remarks"] = x1_safe_str(v)
            elif f == 28: vod["vod_area"] = x1_safe_str(v)
            elif f == 30: vod["vod_year"] = x1_safe_str(v)
            elif f == 75 and w == 2:
                src = x1_pb_decode(v)
                src_name = ""
                eps = []
                for sf, sw, sv in src:
                    if sf == 1 and sw == 2:
                        src_name = x1_safe_str(sv)
                    elif sf == 2 and sw == 2 and len(sv) > 10:
                        ep = x1_pb_decode(sv)
                        ep_idx = next((x for ef, ew, x in ep if ef == 1 and ew == 0), None)
                        ep_url = next((x for ef, ew, x in ep if ef == 3 and ew == 2), b"")
                        ep_name = next((x for ef, ew, x in ep if ef == 4 and ew == 2), None)
                        if ep_url:
                            url = x1_safe_str(ep_url)
                            nm = x1_safe_str(ep_name) if ep_name else (f"第{ep_idx}集" if ep_idx is not None else "")
                            eps.append((nm, url))
                if eps:
                    sources.append((src_name, eps))
        vod["vod_actor"] = "、".join(actors[:12])
        vod["vod_director"] = "、".join(directors)
        vod["type_name"] = "/".join([g for g in genres if g][:4])
        flags = []
        seen = set()
        for src_name, eps in sources:
            keep = []
            for nm, url in eps:
                if url.startswith("http"):
                    keep.append((nm, url))
                elif x1_cipher_prefix(url):
                    keep.append((nm, url))
            if not keep:
                continue
            fname = x1_LINE_NAMES.get(src_name, src_name)
            if fname in seen: fname += "2"
            seen.add(fname)
            pairs = [f"{nm}${u}" for nm, u in keep]
            flags.append((fname, "#".join(pairs)))
        if not flags:
            return {"list": [vod]}
        vod["vod_play_from"] = "$$$".join(f for f, _ in flags)
        vod["vod_play_url"] = "$$$".join(u for _, u in flags)
        return {"list": [vod]}

    def _liveDetail(self, vid):
        """直播详情 — 重新获取并组装"""
        c = x1_get(None)
        cat_name = vid.replace("live://", "")
        r = c.api(3, 76, b"")
        if r and r.get("payload"):
            live_list = x1_parse_live_from_payload(r["payload"])
            for d in live_list:
                if d["id"] == vid:
                    pairs = [f"{nm}${url}" for nm, url in d["channels"]]
                    vod = {
                        "vod_id": vid,
                        "vod_name": d["name"],
                        "vod_pic": d["pic"],
                        "vod_actor": "", "vod_director": "", "vod_area": "",
                        "vod_year": "", "vod_content": f"{d['name']} 直播频道", "vod_remarks": "",
                        "type_name": "直播", "vod_play_from": "直播源",
                        "vod_play_url": "#".join(pairs),
                    }
                    return {"list": [vod]}
        return {}

    # ---------- 搜索 ----------
    def searchContent(self, key, quick, pg="1"):
        return self.searchContentPage(key, quick, pg)

    # 主要分类 id（用于搜索兜底时翻页拉取）
    _SEARCH_CATS = (9, 2, 12, 34, 41, 42, 35)

    def _search_fallback(self, key, max_pages=2):
        """列表接口(method 66)多页拉取 + 本地关键词过滤，作为原生搜索的兜底"""
        c = x1_get(None)
        if not c:
            return []
        kw = str(key).strip()
        if not kw:
            return []
        out = []
        seen = set()
        for f1 in self._SEARCH_CATS:
            for pg in range(1, max_pages + 1):
                try:
                    r = c.api(3, 66, x1_pb_var(1, f1) + x1_pb_var(2, pg))
                except Exception:
                    break
                if not r or not r.get("payload"):
                    break
                try:
                    lst = x1_vod_list_from_payload(r["payload"])
                except Exception:
                    break
                if not lst:
                    break
                new = 0
                for d in lst:
                    vid = str(d.get("id") or "")
                    if not vid or vid in seen:
                        continue
                    seen.add(vid)
                    new += 1
                    nm = d.get("name") or ""
                    if kw in nm or kw in (d.get("remark_alt") or ""):
                        out.append(self._item_to_home(d))
                if new == 0:
                    break
        return out

    def searchContentPage(self, key, quick, pg="1"):
        c = x1_get(None)
        if not key:
            return {"list": [], "page": 1, "pagecount": 1, "limit": 0, "total": 0}
        key = str(key).strip()
        if not key:
            return {"list": [], "page": 1, "pagecount": 1, "limit": 0, "total": 0}
        try:
            page = int(pg) if pg else 1
        except (ValueError, TypeError):
            page = 1
        if page < 1:
            page = 1

        now = time.time()
        wait = 1.2 - (now - c._last_search)
        if wait > 0 and c._last_search > 0:
            time.sleep(wait)
        c._last_search = time.time()

        sort = x1_pb_var(1, 1) + x1_pb_var(2, 0) + x1_pb_str(3, "vod_hits_week")
        body = x1_pb_str(1, key) + x1_pb_var(2, page) + x1_pb_bytes(5, sort)

        r = None
        for attempt, delay in enumerate((0.5, 1.0, 2.0, 3.0)):
            try:
                r = c.api(3, 61, body)
            except Exception:
                r = None
            if not r:
                if attempt == 3:
                    break
                time.sleep(delay)
                c._last_search = time.time()
                continue
            payload = r.get("payload")
            if payload and len(payload) > 200:
                break
            if attempt == 3:
                break
            time.sleep(delay)
            c._last_search = time.time()

        if not r or not r.get("payload") or len(r.get("payload", b"")) < 200:
            # ★ 服务端原生搜索(method 61)偶发返回空 payload(6 字节)，
            #   兜底：改用列表接口多页拉取 + 本地关键词过滤
            fb = self._search_fallback(key)
            if fb:
                hasmore = 1 if len(fb) >= 10 else 0
                return {"list": fb, "page": page, "pagecount": page + 1 if hasmore else page,
                        "limit": len(fb), "total": len(fb)}
            return {"list": [], "page": page, "pagecount": page, "limit": 0, "total": 0}

        lst = x1_vod_list_from_payload(r["payload"])
        items = [self._item_to_home(d) for d in lst if d.get("name")]
        hasmore = 1 if len(items) >= 10 else 0
        return {
            "list": items,
            "page": page,
            "pagecount": page + 1 if hasmore else page,
            "limit": max(len(items), 12),
            "total": len(items)
        }

    # ---------- 播放 ----------
    def playerContent(self, flag, id, vipFlags):
        if not id:
            return {"parse": 0, "url": "", "header": {"User-Agent": x1_UA}}
        # 直播直链
        if id.startswith("http") and ".m3u8" in id:
            return {"parse": 0, "url": id, "header": {"User-Agent": x1_UA}}
        if id.startswith("http"):
            is_stream = (".m3u8" in id) or ("m.php" in id)
            return {"parse": 0 if is_stream else 1,
                    "url": id, "header": {"User-Agent": x1_UA}}
        # 直播密文：zb- 前缀 → boot 下发的直播模板直换 m3u8
        if id.startswith("zb-"):
            cli = x1_get(None)
            live_tmpl = (cli.parse_apis.get("直播") if cli else None)
            if live_tmpl:
                for _attempt in range(2):
                    try:
                        api_url = live_tmpl + urllib.parse.quote(id, safe="")
                        req = urllib.request.Request(api_url)
                        req.add_header("User-Agent", x1_UA)
                        with urllib.request.urlopen(req, timeout=15) as r:
                            j = json.loads(r.read(4096).decode("utf-8", "replace"))
                        got = (j.get("url") or "").strip().replace("\/", "/")
                        if got:
                            return {"parse": 0, "url": got, "header": {"User-Agent": x1_UA}}
                    except Exception:
                        pass
                    time.sleep(0.5)
            return {"parse": 0, "url": "", "header": {"User-Agent": x1_UA}}
        cid = id
        if cid.startswith(("CO4K_", "rose_")) and "+" in cid and "%2B" not in cid:
            cid = cid.replace(" ", "+")
            cid = urllib.parse.quote(cid, safe=":,_-")
        prefix = x1_cipher_prefix(cid)
        # 未知密文前缀(tmdb-/vod_1080-/zy1080_01-/pylg/PAN/zijian 等) → 咖啡4K 万能兜底
        api_name = x1_CIPHER_API.get(prefix) if prefix else "咖啡4K"
        if not api_name:
            api_name = "咖啡4K"
        c = x1_get(None)
        # 下发模板有 IP 白名单，被挡后回退硬编码 API_FALLBACK 再试
        tmpls = []
        _t1 = c.parse_apis.get(api_name) if c else None
        _t2 = x1_API_FALLBACK.get(api_name)
        if _t1:
            tmpls.append(_t1)
        if _t2 and _t2 != _t1:
            tmpls.append(_t2)
        if not tmpls:
            return {"parse": 0, "url": "", "header": {"User-Agent": x1_UA}}
        for tmpl in tmpls:
            for _attempt in range(2):
                try:
                    api_url = tmpl + urllib.parse.quote(cid, safe="")
                    req = urllib.request.Request(api_url)
                    req.add_header("User-Agent", x1_UA)
                    with urllib.request.urlopen(req, timeout=15) as r:
                        txt = r.read(4096).decode("utf-8", errors="replace")
                    got = ""
                    try:
                        j = json.loads(txt)
                        got = (j.get("url") or "").strip()
                    except Exception:
                        m = re.search(r'"url"\s*:\s*"([^"]+)"', txt)
                        got = m.group(1) if m else ""
                    if got:
                        got = got.replace("\\/", "/")
                        return {"parse": 0, "url": got,
                                "header": {"User-Agent": x1_UA}}
                except Exception:
                    pass
                time.sleep(0.6)
        return {"parse": 0, "url": "", "header": {"User-Agent": x1_UA}}

    def localProxy(self, param):
        return {"list": [], "parse": 0, "url": ""}

    def liveContent(self, url):
        return {"list": []}


# ======================================================================
# 模块：FoSpider（由 tvtool 合并，来源：FoFo）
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
    import time
except Exception:
    time = None


fo_NOTE_MAX = 60


fo_ERRS = []


def fo_note(kind, where='', detail=''):
    try:
        fo_ERRS.append((time.time(), str(kind)[:40], str(where)[:80],
                      str(detail)[:200]))
        if len(fo_ERRS) > fo_NOTE_MAX:
            del fo_ERRS[:fo_NOTE_MAX // 3]
    except Exception:
        pass


class FoSpider(_BaseSpider):

    HOST = 'https://www.fofo33.com'
    UA = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
          '(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
    TIMEOUT = 15

    # 旧配置 tid(1/2/3/4) → 站点真实分类路径
    TID_MAP = {'1': 'dianying', '2': 'dianshiju', '3': 'zongyi', '4': 'dongman'}
    CATS = [
        {'type_id': 'dianying', 'type_name': '电影'},
        {'type_id': 'dianshiju', 'type_name': '剧集'},
        {'type_id': 'zongyi', 'type_name': '综艺'},
        {'type_id': 'dongman', 'type_name': '动漫'},
    ]
    TYPE_MAP = {
        'dianying': [('0', '全部'), ('1', '剧情'), ('2', '喜剧'), ('3', '动作'), ('4', '爱情'),
                     ('5', '科幻'), ('6', '悬疑'), ('7', '惊悚'), ('8', '恐怖'), ('9', '犯罪'),
                     ('10', '同性'), ('11', '音乐'), ('12', '歌舞'), ('13', '传记'), ('14', '历史'),
                     ('15', '战争'), ('16', '西部'), ('17', '奇幻'), ('18', '冒险'), ('19', '灾难'),
                     ('20', '武侠'), ('21', '伦理')],
        'dianshiju': [('0', '全部'), ('1', '剧情'), ('2', '喜剧'), ('3', '动作'), ('4', '爱情'),
                      ('5', '科幻'), ('6', '悬疑'), ('7', '惊悚'), ('8', '恐怖'), ('9', '犯罪'),
                      ('10', '同性'), ('11', '音乐'), ('12', '歌舞'), ('13', '传记'), ('14', '历史'),
                      ('15', '战争'), ('16', '西部'), ('17', '奇幻'), ('18', '冒险'), ('19', '灾难'),
                      ('20', '武侠'), ('21', '伦理')],
        'zongyi': [('0', '全部'), ('1', '真人秀'), ('2', '脱口秀'), ('3', '纪录片'),
                   ('4', '传记'), ('5', '歌舞')],
        'dongman': [('0', '全部'), ('1', '剧情'), ('2', '喜剧'), ('3', '动作'), ('4', '爱情'),
                    ('5', '科幻'), ('6', '悬疑'), ('7', '惊悚'), ('8', '恐怖'), ('9', '犯罪'),
                    ('10', '同性'), ('11', '音乐'), ('12', '歌舞'), ('13', '传记'), ('14', '历史'),
                    ('15', '战争'), ('16', '西部'), ('17', '奇幻'), ('18', '冒险'), ('19', '灾难'),
                    ('20', '武侠'), ('21', '伦理')],
    }
    AREA_MAP = [('0', '全部'), ('1', '中国大陆'), ('2', '美国'), ('3', '香港'), ('4', '台湾'),
                ('5', '日本'), ('6', '韩国'), ('7', '英国'), ('8', '法国'), ('9', '德国'),
                ('10', '意大利'), ('11', '西班牙'), ('12', '印度'), ('13', '泰国'), ('14', '俄罗斯'),
                ('15', '伊朗'), ('16', '加拿大'), ('17', '澳大利亚'), ('18', '爱尔兰'),
                ('19', '瑞典'), ('20', '巴西'), ('21', '丹麦')]
    YEARS = [('0', '全部')] + [(str(y), str(y)) for y in range(2026, 2004, -1)] + [('1', '其他')]
    SORTS = [('0', '最新'), ('1', '热门'), ('2', '高分')]

    def __init__(self):
        self.host = self.HOST
        self.extend = ''
        self._line_cache = {}   # detail path -> 解析后的线路数据
        self._detail_cache = {} # detail path -> vod 基础信息

    # ------------------------------------------------------------------
    # 生命周期
    # ------------------------------------------------------------------
    def init(self, extend=""):
        try:
            self.extend = extend or ''
            if isinstance(extend, str) and extend.strip().startswith('{'):
                ext = json.loads(extend)
                if isinstance(ext, dict) and ext.get('host'):
                    self.host = str(ext['host']).strip().rstrip('/')
        except Exception as _e:
            fo_note('swallow', 'Spider.init', _e)

    def getName(self):
        return 'FoFo影院'

    def destroy(self):
        try:
            self._line_cache.clear()
            self._detail_cache.clear()
        except Exception as _e:
            fo_note('swallow', 'Spider.destroy', _e)

    def isVideoFormat(self, url):
        # 选集字符串可能带 # 后缀（如 .m3u8#下一集），先剥离再判断
        try:
            url = str(url or '').split('#')[0].split('?')[0].lower()
            return any(url.endswith(ext) for ext in
                       ('.m3u8', '.mp4', '.mkv', '.flv', '.avi', '.ts', '.webm'))
        except Exception:
            return False

    def manualVideoCheck(self):
        return False

    def localProxy(self, param):
        return []

    # ------------------------------------------------------------------
    # 基础网络封装
    # ------------------------------------------------------------------
    def _headers(self, referer='', web_sign=''):
        h = {
            'User-Agent': self.UA,
            'Accept': 'text/html,application/xhtml+xml,application/json;q=0.9,*/*;q=0.8',
            'Referer': referer or (self.host + '/'),
            'x-platform': 'web',
            'x-requested-with': 'XMLHttpRequest',
        }
        # 站点当前不需要 web-sign；若后续启用，在此注入
        if web_sign:
            h['web-sign'] = web_sign
        return h

    def _api_get(self, url, referer=''):
        """GET + JSON 解析，容错返回 {}"""
        try:
            import urllib.request
            req = urllib.request.Request(url, headers=self._headers(referer))
            with urllib.request.urlopen(req, timeout=self.TIMEOUT) as resp:
                return json.loads(resp.read().decode('utf-8', 'ignore'))
        except Exception:
            return {}

    def _html_get(self, url, referer=''):
        try:
            import urllib.request
            req = urllib.request.Request(url, headers=self._headers(referer))
            with urllib.request.urlopen(req, timeout=self.TIMEOUT) as resp:
                return resp.read().decode('utf-8', 'ignore')
        except Exception:
            return ''

    def _source_post(self, sid, referer=''):
        """POST /source/ 取 m3u8/mp4 直链（纯文本返回）"""
        try:
            import urllib.request
            data = urllib.parse.urlencode({'id': str(sid)}).encode('utf-8')
            h = self._headers(referer)
            h['Content-Type'] = 'application/x-www-form-urlencoded; charset=UTF-8'
            req = urllib.request.Request(self.host + '/source/', data=data, headers=h)
            with urllib.request.urlopen(req, timeout=self.TIMEOUT) as resp:
                return resp.read().decode('utf-8', 'ignore').strip()
        except Exception:
            return ''

    # ------------------------------------------------------------------
    # 恺撒解密（站点 decryptDict 逻辑：字符 charCode -1）
    # ------------------------------------------------------------------
    def _shift(self, s):
        try:
            return ''.join(chr(ord(c) - 1) for c in s)
        except Exception:
            return s

    def _decrypt_dict(self, val):
        try:
            if isinstance(val, list):
                return [self._decrypt_dict(x) for x in val]
            if isinstance(val, dict):
                return {self._shift(k): self._decrypt_dict(v) for k, v in val.items()}
            if isinstance(val, str):
                s = self._shift(val)
                # 与站点 JS 一致：对解密结果尝试 JSON.parse
                # （字符串值多为 "\uXXXX" 形式的 JSON 字符串字面量，需解码为中文）
                if s[:1] in ('"', '[', '{'):
                    try:
                        return json.loads(s)
                    except Exception:
                        return s
                return s
            return val
        except Exception:
            return val

    def _extract_urllist(self, html):
        """从详情页提取并解密内嵌线路数据"""
        try:
            m = re.search(r'var\s+urlList\s*=\s*decryptDict\((\{.*?\})\)', html, re.S)
            if not m:
                return {'source': [], 'url_list': []}
            raw = m.group(1).replace("'", '"')
            data = json.loads(raw)
            out = {}
            for k, v in data.items():
                out[self._shift(k)] = self._decrypt_dict(v)
            sources = out.get('source') or []
            url_list = out.get('url_list') or []
            if not isinstance(url_list, list):
                url_list = []
            return {'source': sources, 'url_list': url_list}
        except Exception:
            return {'source': [], 'url_list': []}

    # ------------------------------------------------------------------
    # HTML 列表解析
    # ------------------------------------------------------------------
    def _parse_items(self, html):
        """解析列表页/搜索页 <li> 条目，返回 vod 列表"""
        result = []
        try:
            for block in re.findall(r'<li>(.*?)</li>', html, re.S):
                if 'class="thumbnail"' not in block:
                    continue
                m = re.search(
                    r'href="/(dianying|dianshiju|zongyi|dongman)/(\d+)"[^>]*class="thumbnail"',
                    block)
                if not m:
                    continue
                cat, vid = m.group(1), m.group(2)
                img = ''
                mi = re.search(r'src="([^"]+)"[^>]*class="thumb"', block)
                if not mi:
                    mi = re.search(r'class="thumb"[^>]*src="([^"]+)"', block)
                if mi:
                    img = mi.group(1)
                note = ''
                mn = re.search(r'class="note"[^>]*>\s*<span>([^<]*)</span>', block)
                if mn:
                    note = mn.group(1).strip()
                title = ''
                mt = re.search(r'<h2><a[^>]*>([^<]+)</a></h2>', block)
                if mt:
                    title = mt.group(1).strip()
                if not title:
                    mt = re.search(r'alt="([^"]+)"', block)
                    if mt:
                        title = mt.group(1).strip()
                if not title or not vid:
                    continue
                result.append({
                    'vod_id': cat + '/' + vid,
                    'vod_name': title,
                    'vod_pic': img,
                    'vod_remarks': note,
                })
        except Exception as _e:
            fo_note('swallow', 'Spider._parse_items', _e)
        return result

    def _parse_pagecount(self, html, cur_pg, per_page=24):
        try:
            pages = [int(x) for x in re.findall(r'[?&]page=(\d+)', html)]
            if pages:
                return max(pages)
            # 无分页链接时按是否满页外推
            return cur_pg + 1 if html.count('class="thumbnail"') >= per_page else cur_pg
        except Exception:
            return cur_pg

    def _strip_tags(self, s):
        try:
            return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', s or '')).strip()
        except Exception:
            return (s or '').strip()

    # ------------------------------------------------------------------
    # 内容方法
    # ------------------------------------------------------------------
    def homeContent(self, filter):
        classes = [{'type_id': c['type_id'], 'type_name': c['type_name']} for c in self.CATS]
        filters = {}
        for c in self.CATS:
            filters[c['type_id']] = [
                {'key': 'type', 'name': '类型',
                 'value': [{'n': n, 'v': v} for v, n in self.TYPE_MAP[c['type_id']]]},
                {'key': 'area', 'name': '地区',
                 'value': [{'n': n, 'v': v} for v, n in self.AREA_MAP]},
                {'key': 'year', 'name': '年代',
                 'value': [{'n': n, 'v': v} for v, n in self.YEARS]},
                {'key': 'sort', 'name': '排序',
                 'value': [{'n': n, 'v': v} for v, n in self.SORTS]},
            ]
        return {'class': classes, 'filters': filters}

    def homeVideoContent(self):
        try:
            html = self._html_get(self.host + '/')
            items = self._parse_items(html)
            seen, result = set(), []
            for it in items:
                if it['vod_id'] in seen:
                    continue
                seen.add(it['vod_id'])
                result.append(it)
            return {'list': result[:30]}
        except Exception:
            return {'list': []}

    def _norm_tid(self, tid):
        try:
            tid = str(tid or '1').strip()
            if tid in self.TID_MAP:
                return self.TID_MAP[tid]
            if tid in self.TID_MAP.values():
                return tid
            names = {c['type_name']: c['type_id'] for c in self.CATS}
            return names.get(tid, 'dianying')
        except Exception:
            return 'dianying'

    def categoryContent(self, tid, pg, filter, extend):
        pg = int(pg) if str(pg).strip().isdigit() else 1
        cat = self._norm_tid(tid)
        ext = {}
        try:
            if isinstance(extend, str) and extend.strip():
                ext = json.loads(extend)
            elif isinstance(extend, dict):
                ext = extend
        except Exception:
            ext = {}
        t = str(ext.get('type') or '0')
        a = str(ext.get('area') or '0')
        y = str(ext.get('year') or '0')
        s = str(ext.get('sort') or '0')
        path = '%s-%s-%s-%s' % (re.sub(r'\D', '', t) or '0',
                                re.sub(r'\D', '', a) or '0',
                                re.sub(r'\D', '', y) or '0',
                                re.sub(r'\D', '', s) or '0')
        result = {'list': [], 'total': 0, 'page': pg, 'pagecount': pg}
        try:
            url = '%s/%s/%s?page=%d' % (self.host, cat, path, pg)
            html = self._html_get(url)
            items = self._parse_items(html)
            # 本地二次过滤：仅保留当前分类条目（防接口混类）
            items = [it for it in items if it['vod_id'].startswith(cat + '/')]
            # 过滤后条目 < 8 时补抓后续 2 页
            extra_pages = []
            if len(items) < 8:
                fetch_pg = pg
                for _ in range(2):
                    fetch_pg += 1
                    html2 = self._html_get('%s/%s/%s?page=%d' % (self.host, cat, path, fetch_pg))
                    items2 = [it for it in self._parse_items(html2)
                              if it['vod_id'].startswith(cat + '/')]
                    extra_pages.append(html2)
                    items.extend(items2)
                    if len(items) >= 8:
                        break
            seen = set()
            uniq = []
            for it in items:
                if it['vod_id'] in seen:
                    continue
                seen.add(it['vod_id'])
                uniq.append(it)
            pagecount = self._parse_pagecount(html, pg)
            for h2 in extra_pages:
                pagecount = max(pagecount, self._parse_pagecount(h2, pg))
            result = {
                'list': uniq,
                'total': max(pagecount, pg) * 24,
                'page': pg,
                'pagecount': max(pagecount, pg),
            }
        except Exception as _e:
            fo_note('swallow', 'Spider.categoryContent', _e)
        return result

    def searchContent(self, key, quick, pg="1"):
        pg = int(pg) if str(pg).strip().isdigit() else 1
        try:
            url = '%s/search?q=%s&page=%d' % (
                self.host, urllib.parse.quote(str(key or '').strip()), pg)
            html = self._html_get(url)
            items = self._parse_items(html)
            # 站点搜索无结果时会回吐推荐列表，必须本地关键词过滤
            kw = str(key or '').strip().lower()
            if kw:
                items = [it for it in items if kw in it['vod_name'].lower()]
            pagecount = pg + 1 if html.count('class="thumbnail"') >= 24 else pg
            return {'list': items, 'total': pagecount * 24,
                    'page': pg, 'pagecount': pagecount}
        except Exception:
            return {'list': [], 'total': 0, 'page': pg, 'pagecount': pg}

    def detailContent(self, ids):
        try:
            raw = ids[0] if isinstance(ids, list) and ids else str(ids)
            raw = str(raw).strip().strip('/')
            paths = []
            if '/' in raw:
                paths.append(raw)
            else:
                # 旧配置纯数字 id：轮询四个分类定位详情页
                for cat in ('dianying', 'dianshiju', 'zongyi', 'dongman'):
                    paths.append(cat + '/' + raw)
            html, path = '', paths[0]
            for p in paths:
                html = self._html_get('%s/%s' % (self.host, p))
                if html and 'urlList' in html:
                    path = p
                    break
            if not html:
                return {'list': []}
            cat = path.split('/')[0]
            vid = path.split('/')[1] if '/' in path else path

            # ---- 基础信息 ----
            title, year = '', ''
            mt = re.search(r'<h1 class="product-title">(.*?)</h1>', html, re.S)
            if mt:
                raw_t = mt.group(1)
                my = re.search(r'<span>\s*\((\d{4})\)\s*</span>', raw_t)
                if my:
                    year = my.group(1)
                title = self._strip_tags(re.sub(r'<span.*?</span>', ' ', raw_t, flags=re.S))
            mi = re.search(r'class="product-header">\s*<img[^>]*src="([^"]+)"', html)
            cover = mi.group(1) if mi else ''

            director, actor, vod_class, area, desc = '', '', '', '', ''
            for label, holder in (('导演', 'director'), ('主演', 'actor'),
                                  ('类型', 'cls'), ('制片国家/地区', 'area'), ('剧情简介', 'desc')):
                mm = re.search(r'class="product-excerpt">\s*' + re.escape(label) +
                               r'：\s*<span>(.*?)</span>', html, re.S)
                if not mm:
                    continue
                val = self._strip_tags(mm.group(1))
                if holder == 'director':
                    director = val
                elif holder == 'actor':
                    actor = val
                elif holder == 'cls':
                    vod_class = val.replace(' ', '')
                elif holder == 'area':
                    area = val
                elif holder == 'desc':
                    desc = val

            # ---- 线路数据（聚合解密） ----
            data = self._extract_urllist(html)
            play_from, play_urls, remarks = self._build_sources(data, path)
            if not remarks and year:
                remarks = year

            vod = {
                'vod_id': path,
                'vod_name': title or vid,
                'vod_pic': cover,
                'type_name': vod_class,
                'vod_year': year,
                'vod_area': area,
                'vod_director': director,
                'vod_actor': actor,
                'vod_content': desc,
                'vod_remarks': remarks,
                'vod_play_from': play_from,
                'vod_play_url': play_urls,
            }
            self._detail_cache[path] = vod
            return {'list': [vod]}
        except Exception:
            return {'list': []}

    def _build_sources(self, data, path):
        """
        组装播放线路：
        1) 优先取内嵌线路数据（每集 sid 经 POST /source/ 兑换 m3u8/mp4 直链），
           线路按名称排序，最多 4 条；
        2) 无任何直链线路时兜底详情页；
        3) 最后追加一条解析线路（交由壳内 webview 播放详情页）。
        """
        try:
            sources = data.get('source') or []
            url_list = data.get('url_list') or []
            lines = []
            for i, name in enumerate(sources):
                if i >= len(url_list):
                    break
                eps = url_list[i]
                if not isinstance(eps, list) or not eps:
                    continue
                clean = re.sub(r'\(\d+\)\s*$', '', str(name or ('线路%d' % (i + 1)))).strip()
                lines.append((clean or ('线路%d' % (i + 1)), eps))
            lines.sort(key=lambda x: x[0])
            lines = lines[:4]

            play_from, play_urls, remarks = [], [], ''
            for name, eps in lines:
                flags = []
                for ep in eps:
                    try:
                        # 解密后键名为 title/sid/name，兼容加密原名 ujumf/tje/obnf
                        ep_title = str(ep.get('title') or ep.get('ujumf') or '播放').strip()
                        sid = str(ep.get('sid') or ep.get('tje') or '').strip()
                    except Exception:
                        ep_title, sid = '播放', ''
                    if not sid:
                        continue
                    flags.append('%s$%s@%s' % (ep_title, sid, path))
                if flags:
                    play_from.append(name)
                    play_urls.append('#'.join(flags))
                    if not remarks:
                        first = eps[0]
                        try:
                            remarks = str(first.get('title') or first.get('ujumf') or '').strip()
                            if len(eps) > 1:
                                remarks = '全%d集' % len(eps)
                        except Exception:
                            remarks = ''
            if not play_from:
                play_from.append('网页解析')
                play_urls.append('立即播放$web@%s' % path)
            else:
                play_from.append('网页解析')
                play_urls.append('立即播放$web@%s' % path)
            return '$$$'.join(play_from), '$$$'.join(play_urls), remarks
        except Exception:
            return '网页解析', '立即播放$web@%s' % path, ''

    def playerContent(self, flag, id, vipFlags):
        play_id = str(id or '').strip()
        result = {
            'parse': 1, 'jx': 1, 'url': '',
            'header': json.dumps({'User-Agent': self.UA, 'Referer': self.host + '/'}),
        }
        try:
            if '@' in play_id:
                sid, path = play_id.split('@', 1)
            else:
                sid, path = play_id, ''
            detail_url = '%s/%s' % (self.host, path) if path else self.host + '/'
            # 站外/网页解析线路 → 交壳解析
            if sid == 'web' or not sid:
                result['parse'] = 1
                result['jx'] = 1
                result['url'] = detail_url
                return result
            # 直链：POST /source/ 兑换 m3u8/mp4
            text = self._source_post(sid, referer=detail_url)
            text = text.strip().strip('"')
            if text and self.isVideoFormat(text):
                result['parse'] = 0
                result['jx'] = 0
                result['url'] = text
                result['header'] = json.dumps({
                    'User-Agent': self.UA,
                    'Referer': detail_url,
                    'x-platform': 'web',
                    'x-requested-with': 'XMLHttpRequest',
                })
                return result
            # 兑换失败 → 兜底交壳解析详情页
            result['parse'] = 1
            result['jx'] = 1
            result['url'] = detail_url
        except Exception:
            try:
                result['parse'] = 1
                result['jx'] = 1
                result['url'] = self.host + '/'
            except Exception as _e:
                fo_note('swallow', 'Spider.playerContent', _e)
        return result


class Spider(_BaseSpider):
    """五源合一：影探 / 稀饭 / 小鸡看看 / FoFo / 小山。

    分类与搜索按 '<tag>|' 前缀派发；详情页拿到主源数据后，再并发去其余源按
    标题模糊匹配，把匹配到的线路追加在后面。播放时按线路 id 里编码的 tag 派发回原源。
    """

    NAME = 'Kishuto'
    ORDER = ('fo', 'x1', 'x12', 'kz', 'do', 'zh', 'x13', 'az', 'x14', 'ka', 'x15')          # 空模板：源由 tvtool 合并写入
    LABELS = {'fo': 'FoFo', 'x1': '咕噜', 'x12': '山楂', 'kz': '影探', 'do': '懂片帝', 'zh': '找剧', 'x13': '橘汁', 'az': '河豚', 'x14': '珀末', 'ka': '看剧', 'x15': '看客'}         # 空模板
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
    HOME_SHOW = ('kz',)      # 首页顶上要不要挂某个源的栏目：默认全不挂，只留「通用·xx」
    HOME_NUM = {'kz': 8}       # 每个源挂几个栏目：tag 到个数的映射，没写的或 0 = 全部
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
            ('fo', FoSpider),
            ('x1', X1Spider),
            ('x12', X12Spider),
            ('kz', KzSpider),
            ('do', DoSpider),
            ('zh', ZhSpider),
            ('x13', X13Spider),
            ('az', AzSpider),
            ('x14', X14Spider),
            ('ka', KaSpider),
            ('x15', X15Spider),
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
        ('movie', '新电影', ('最新电影', '新电影', '电影', '影片', '华语热门', '外语片', '好莱坞', '片库', '家庭影院')),
        ('tv', '新剧集', ('新剧', '热播国剧', '电视剧', '连续剧', '剧集', '国剧', '大陆剧', '港台剧', '港剧', '欧美剧', '韩剧', '美剧', '日剧', '泰剧', '海外剧', '台剧', '英剧', '俄剧')),
        ('variety', '综艺', ('综艺', '真人秀', '国综')),
        ('doc', '纪录片', ('纪录', '记录')),
        ('u1', '经典', ('经典国产', '邵氏武侠', '明星专辑', '恐怖片', 'TOP250', '国产老片', '冷门佳片', '蓝光原盘')),
        ('short', '短剧', ('短剧', '竖屏', '微短')),
        ('anime', '动漫', ('动漫', '动画', '番剧', '国漫', 'OVA', '日漫', '漫剧')),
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
    UF_PG_TTL = 420        # 合并结果缓存时长（0.18.76：SW 模式下它同时是「多久允许后台刷一次」的旋钮）
    UF_SRC = 8             # 够 8 个源都出了片就提前返回；实测 2.5s 时已有 10 源回来，基本不额外等
    UF_CARRY = True        # 0.18.75 目录重建时，本次没响应的源沿用上一轮栏目号
    UF_SW = True           # 0.18.76 通用页缓存「先给旧、后台再刷」（stale-while-revalidate）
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
        lacks = lacks[:4]      # 单次最多补 4 个：mapping 全空时不能一次打满 11 个源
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

    def _uf_ranked(self, lst):
        """把一源的一页按「新鲜度」归位，让 _uf_pos 真正代表「这个源里的名次」。

        有源（咕噜）的首页首条就是 2015 的老片、第 3 条是 2008 的钢铁侠，
        而版面优先排序会把 pos=0 直接顶到首屏 —— 老片就占据了第一行。
        这里先用年份序列判一次：逆序对超过 35% 就认为是乱序，按年份降序重排。
        没年份的源判断不了，信任源站自己的顺序（多数站是按更新时间倒序）。
        """
        if not isinstance(lst, list) or len(lst) < 4:
            return lst if isinstance(lst, list) else []
        try:
            times = [self._item_time(x) for x in lst]
        except Exception:
            return lst
        known = [t for t in times if t and t[0]]
        if len(known) < 4:
            return lst
        up = sum(1 for a, b in zip(known, known[1:]) if b > a)
        if up <= max(1, int(len(known) * 0.35)):
            return lst
        try:
            return sorted(lst, key=lambda x: tuple(-v for v in self._item_time(x)))
        except Exception:
            return lst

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
        # UF_SW：刷新线程自己不受缓存约束，否则会自己命中自己、永远刷不动。
        # 用集合而不是单值：两个不同的页同时刷新时，单值会互相覆盖，先跑的那个白做。
        if ck in (self.__dict__.get('_uf_pg_bypass') or ()):
            hit = None
        if hit:
            # 参与源越少的结果越不值钱，缓存也不能给太长时间（0.18.79）：
            # 8 个源吃满 TTL；3~5 个源 2 分钟就重算；只有 1~2 个源 30 秒，
            # 用户回看就触发重算。不这么分档的话「某次只回来 2 个源」会被锁 7 分钟，
            # 表现出来就是「片忽然变少了」「2026 只剩两三部」。
            _ns = int(hit[2] or 0)
            ttl = (self.UF_PG_TTL if _ns >= 6
                   else (120.0 if _ns >= 3 else 30.0))
            age = time.time() - hit[0]
            if age < ttl:
                # UF_SW（0.18.76）：过了一半寿命就先给旧的、后台再刷一次（stale-while-revalidate）。
                # 这一屏永远秒开，下次进来看到的是新的。关掉：UF_SW=False 即退回纯 TTL 缓存。
                if (getattr(self, 'UF_SW', False) and age > ttl * 0.5
                        and not self.__dict__.get('_uf_pg_busy_' + ck)):
                    # 全局只允许一个刷新线程：壳会逐个预取多个栏目，几页可能同时过半，
                    # 不限流就是「几页 × 11 源」并发砸源站（每页的 NET_MAX 信号量互不相干）。
                    _gl = self.__dict__.setdefault('_uf_pg_lock', threading.Lock())
                    if _gl.acquire(False):
                        self.__dict__['_uf_pg_busy_' + ck] = True

                        def _uf_pg_refresh(ck=ck, ucat=ucat, pg=pg, extend=extend, _gl=_gl):
                            try:
                                time.sleep(1.2)   # 让前台这一屏的请求先跑完，别跟它抢 NET_MAX 的槽
                                _bp = self.__dict__.setdefault('_uf_pg_bypass', set())
                                _bp.add(ck)
                                try:
                                    self._uf_category(ucat, pg, extend)
                                finally:
                                    _bp.discard(ck)
                            except Exception as _e:
                                _note('swallow', 'uf-pg-refresh', _e)
                            finally:
                                self.__dict__.pop('_uf_pg_busy_' + ck, None)
                                try:
                                    _gl.release()
                                except Exception:
                                    pass

                        _th = threading.Thread(target=_uf_pg_refresh)
                        _th.daemon = True
                        _th.start()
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
            _el = time.time() - start
            # 两段式放行：够 UF_SRC 个源且过了 2.5s 就走；4 秒还没够就按老规矩（≥3 源）走，
            # 免得「今天只有 5 个源醒着」把整页拖到 UF_BUDGET（6.5s）。
            if not yt_alive and _el >= 2.5 and n_src >= self.UF_SRC:
                break
            if not yt_alive and _el >= 4.0 and n_src >= 3:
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
        # 两段式去重（0.18.79）：同一部剧在不同源「一边给年份、一边给空」时，旧 sig
        # (base, year) 会当成两部（实测 145 条里 31 条重复）。改成先把有年份的全
        # 收进来、再收没年份的，且没年份的同名片直接跳过 —— 一部剧只留一张卡，
        # 而且留下的是带年份那张（排序里不会沉底）。
        _rows = []
        for tag in tags:
            _got = box.get(tag) or {}
            for _p, _it in enumerate(self._uf_ranked(_got.get('list'))[:40]):
                if isinstance(_it, dict) and str(_it.get('vod_name') or '').strip():
                    _rows.append((0 if str(_it.get('vod_year') or '').strip() else 1,
                                  tag, _p, _it))
        _rows.sort(key=lambda r: r[0])
        _seen_base = set()
        for _ord, tag, _pos, it in _rows:
                name = str(it.get('vod_name') or '').strip()
                base = self._base_name(name)
                _yr = str(it.get('vod_year') or '')
                sig = (base, _yr)
                if sig in seen:
                    continue
                if not _yr and base in _seen_base:
                    continue
                seen.add(sig)
                _seen_base.add(base)
                it = dict(it)
                it['vod_id'] = self._enc_vid(tag, it.get('vod_id'))
                _memo_title(it['vod_id'], name)
                _idx_put(base, [tag])
                it['_uf_base'] = base
                it['_uf_yr0'] = str(it.get('vod_year') or '')
                note = str(it.get('vod_remarks') or '')
                it['_uf_rmk0'] = ('[%s] %s'
                                  % (self.LABELS.get(tag, tag), note)).strip()
                it['_uf_ytless'] = bool(yt_absent and tag != 'yt')
                it['_uf_pos'] = _pos          # 源内位置：交错排序用
                it['_uf_tag'] = tag
                items.append(it)
        # 先按源优先级稳定排序（决定同一天的先后），再按更新时间倒序整体排，
        # 结果是「各源的片按时间穿插」，最新更新的排在最前面。
        # 第二级用源内位置，让「各源第 1 条、各源第 2 条…」交错，而不是一个源
        # 堆满一屏才轮到下一个（这些源 95% 的片没有日期，一级 key 全是 (0,0,0)）。
        idx = {id(x): i for i, x in enumerate(items)}
        try:
            # 版面优先（0.18.80）：先「各源第 1 条、各源第 2 条…」交错，同一版面里新片在前。
            # 原来年份排第一，某一年会把 40 条名额整个占满（实测 2026 占 51 条、
            # 2025 只有 4 条被压到第 52 位之后，壳只看前 40 → 2025 的片等于消失）。
            # 而多数源的第一页本身就是「从新到旧」，按版面交错相当于按各源自己的
            # 新鲜度均匀铺开，各年份都能在前 40 里露面；无年份的片也只是在
            # 「自己那个版面」内靠后，不会跨版面沉底。
            items.sort(key=lambda x: (int(x.get('_uf_pos') or 0),
                                      tuple(-v for v in self._item_time(x)),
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
        pgcache.pop(ck, None)   # 先摘再插，排到末尾；不然刚刷新的这条会被「删最早 10 个」当老的清掉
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
    CARD_PRI = {'fo': 9, 'x1': 9, 'x12': 9, 'kz': 9, 'do': 9, 'zh': 9, 'x13': 9, 'az': 9, 'x14': 9, 'ka': 9, 'x15': 9}       # 空模板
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

    REAL4K = frozenset(['影探·联通云', '影探·移动云', '影探·天翼云', '影探·高码云', '影探·腾讯', '橘汁·新咕噜4K', '橘汁·鲸宝4K', '橘汁新·自建4K-4', '橘汁新·自建4K-3', '橘汁新·VIP4K', '橘汁新·JD4K-可下载', '四源4K·天堂·高清蓝光4K', '四源4K·布布·zijianm3u8', '四源4K·华谊·蓝光4K', '四源4K·苹果·高清蓝光4K', '咕噜·新咕噜4K', '咕噜·鲸宝4K', '枫奇·至臻4K', '找剧·4K海外-官方C'])
    BAD_LINES = frozenset(['咕噜·iyf4k', '咕噜·小熊', '影探·优酷', '影探·爱奇艺', '找剧·1080P-官方Z', '稀饭·次元城·CYC_Main(需登录)'])
    LINE_FIRST = ('影探', '珀末', '河豚', '橘汁', '山楂', '咕噜', '看客', '看剧', '找剧', 'FoFo')   # 线路优先级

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
    TOP3 = ('移动云', '天翼云', '联通云', '高码云')
    # --- KISH_LINE_KW BEGIN ---
    # 线路关键词排序：每项一档，| 分隔同义词，越靠前越优先；空表 = 不启用。
    # 由 tvtool「线路」页写入，改完重启影视仓才能生效。
    KEYWORDS = ('移动云|联通云|天翼云', '夸克', '4k|高码|2160|UHD', '腾讯|腾讯视频|小腾|qq', '蓝光', '1080|超高清|高清|超清')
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
        # 目录预热放这儿而不是首页开头：_tpl_pull 刚把结果写进 _TPL_CACHE，
        # 目录构建直接吃它（0 请求），把「首次进通用页等 3 秒建目录」挪到首页后台
        try:
            self._uf_prewarm()
        except Exception as _e:
            try:
                _note('swallow', '_tpl_home.prewarm', _e)
            except Exception:
                pass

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
    # HOME_SHOW 点名的源：got 里本来就带着它的栏目（_home_best/_home_all 抽出来的），
    # 按 HOME_NUM 截断直接留下。以前这里无条件只留 U|，等于把「设了 8 个栏目」的
    # 命中率押在下面 join(1.5) 秒里 _tpl_pull 能不能回来 —— 它实测要 5 秒，
    # 于是同样设 8 个，这次显示 8 个、下次 5 个、再下次 0 个，全看网速。
    try:
        _show = tuple(getattr(self, 'HOME_SHOW', ()) or ())
        _order = tuple(getattr(self, 'ORDER', ()) or ())
        _seen_cid = set(c.get('type_id') for c in cl)
        for _tag in _show:
            if _tag not in _order:
                continue
            try:
                _num = int((getattr(self, 'HOME_NUM', {}) or {}).get(_tag) or 0)
            except Exception:
                _num = 0
            _rows = [c for c in (got.get('class') or [])
                     if isinstance(c, dict)
                     and str(c.get('type_id') or '').startswith(_tag + '|')]
            for c in (_rows[:_num] if _num else _rows):
                if c['type_id'] not in _seen_cid:
                    cl.append(c)
                    _seen_cid.add(c['type_id'])
    except Exception as _e:
        _note('swallow', '_tpl_home.show', _e)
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
        # 【推荐位修复·lite 同步】homeContent 的 list 一旦非空，壳就只渲染它、
        # 不再调 homeVideoContent。以前这里无条件塞一张「空模板」占位卡，等于把
        # homeVideoContent 能拉到的几十条推荐全挡在门外 —— 表现就是
        # 「源都接好了，首页推荐栏只有一张空模板图」。
        # 现在先向 homeVideoContent 要真推荐（它内部并发各源、并把 vod_id
        # 加密成壳能解的形状），要到了就用它并写回首页缓存；一条都没有才退回占位卡。
        _hv = []
        _ob = self.HOME_BUDGET
        try:
            # 这里只为「首页首屏有内容」，别等满 8 秒：临时把并发预算压到 3.5s，
            # 拿到多少算多少（限量 40 条，3.5s 通常已够铺满一屏）。
            try:
                self.HOME_BUDGET = min(float(_ob or 8.0), 3.5)
            except Exception:
                pass
            _hv = [x for x in ((self.homeVideoContent() or {}).get('list') or [])
                   if isinstance(x, dict)
                   and not str(x.get('vod_id') or '').startswith('tpl|')]
        except Exception:
            _hv = []
        finally:
            try:
                self.HOME_BUDGET = _ob
            except Exception:
                pass
        if _hv:
            got['list'] = _hv
            try:
                self._home = (time.time(), dict(got))
            except Exception:
                pass
        else:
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

_TPL_ORIG_HV = Spider.homeVideoContent


def _tpl_hv(self):
    """推荐位兜底：最近一次真有内容的 list 一直留着。

    homeVideoContent 内部是「11 个源并发 + 3.5 秒预算」，网慢的那次一条都
    回不来，壳就把推荐栏渲染成空模板卡或干脆空白 —— 同一份代码这次 40 条、
    下次 1 条、再下次 0 条。这里把最近一次成功的结果存在实例上，本次拉不到
    直接给它，拉到新的再覆盖。只有进程刚起、第一次就没拉到时才会真的空。
    """
    lst = []
    try:
        got = _TPL_ORIG_HV(self) or {}
        lst = [x for x in (got.get('list') or [])
               if isinstance(x, dict)
               and not str(x.get('vod_id') or '').startswith('tpl|')]
    except Exception as _e:
        _note('swallow', 'Spider.homeVideoContent', _e)
        lst = []
    if lst:
        self.__dict__['_hv_last'] = lst
        return {'list': lst}
    return {'list': self.__dict__.get('_hv_last') or []}


Spider.homeVideoContent = _tpl_hv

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
        return (4, len(t), -1)
    best = None
    for wi, w in enumerate(words):
        w2 = str(w or '').strip().lower()
        if not w2:
            continue
        if n == w2:
            cand = (3, len(w2), wi)
        elif n.startswith(w2):
            cand = (2, len(w2), wi)
        elif w2 in n:
            cand = (1, len(w2), wi)
        else:
            continue
        if best is None or cand[:2] > best[:2]:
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
        # 首页 _tpl_pull 已经把各源 homeContent(True) 并发拉过一遍（11 源/5 秒），
        # 5 分钟内直接吃那份结果，别再打一轮源站（影探/找剧 WAF 对重复请求很敏感）
        _hit = (globals().get('_TPL_CACHE') or {}).get(tag)   # 老产物没有这个缓存也不许崩
        if _hit and time.time() - _hit[0] < 300.0:
            box[tag] = _hit[1]
            return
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
                # 第 4 项是命中词在词表里的下标：同强度同词长时按「你排的词表顺序」
                # 决定谁先进名额，而不是按源站 class 返回的先后（否则词表顺序白排）。
                rows.append((best[0], best[1][0], best[1][1],
                             best[1][2] if len(best[1]) > 2 else -1, seq, cid))
        for key, _n, _w in self.UCATS:
            mine = [r for r in rows if r[0] == key]
            if not mine:
                continue
            mine.sort(key=lambda r: (-r[1], -r[2], r[3], r[4]))
            tidmap[key][tag] = '|'.join(r[5] for r in mine[:cap])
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
    # UF_CARRY（0.18.75）：本次没响应的源，沿用上一轮的栏目号，免得它一次超时就在
    # 所有通用类下集体消失。只在「该源这次一点数据都没回来」时继承；它回来了但没这一类
    # = 源真没有，绝不硬塞（否则会多出一个点进去空空的假栏目）。关掉：UF_CARRY=False。
    _carry = 0
    if getattr(self, 'UF_CARRY', True):
        _ucs = dict((k, 1) for k, _n, _w in self.UCATS)
        for _uc, _mp in (cat.get('tid') or {}).items():
            if _uc not in _ucs:      # 配置里已删掉的通用类别给塞回来
                continue
            _tgt = live.setdefault(_uc, {})
            for _tag, _cid in (_mp or {}).items():
                if _tag in _tgt or _tag not in self.ORDER:
                    continue
                if isinstance(box.get(_tag), dict):
                    continue
                _tgt[_tag] = _cid
                _carry += 1
        live = dict((k, v) for k, v in live.items() if v)
    if opts or live:
        self._uf = {'at': now, 'opts': opts, 'tid': live,
                    'building': False, 'b_at': 0}
    else:
        self._uf = {'at': now - self.UF_TTL + 120.0, 'opts': {}, 'tid': {},
                    'building': False, 'b_at': 0}
    _note('uf-catalog', 'new',
          '%d 类 / %d 源有事 / carry=%d / cap=%d'
          % (len(live), len(live and list(live.values())[0] or ()), _carry, cap))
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
    # 以前 new 模式直接 return mapping（等于“从不补识别”）：某个源某次 homeContent
    # 超时/失败，它在这个栏目里就一直缺席，只能等 UF_TTL(900s) 全量重建。
    # 现在恢复旧版思路：只对“已缓存里缺的源”补问，冷却 120 秒，单次最多 4 个。
    if not _uf_is_new(self):
        return _uf_ORIG_ENSURE(self, ucat, mapping)
    try:
        extra = tuple(getattr(self, 'UF_EXTRA', ()) or ())
        order = tuple(getattr(self, 'ORDER', ()) or ())
        if len(order) > len(extra):
            # 新配置下模板补丁区在 _new 分支就早退了，sp.UF_EXTRA 从没被赋成真源，
            # 一直是模板默认的 4 个占位 tag（补了也是 _src→None）。真源清单在 ORDER。
            extra = order
        lacks = [t for t in extra if t not in (mapping or {})]
        if not lacks:
            return mapping
        now = time.time()
        stamp = getattr(self, '_uf_try', None)
        if not isinstance(stamp, dict):
            stamp = self.__dict__['_uf_try'] = {}
        lacks = [t for t in lacks if now - stamp.get(t, 0) > 120.0]
        if not lacks:
            return mapping
        keep = self.UF_EXTRA
        self.UF_EXTRA = tuple(lacks[:4])      # 临时收窄，_ORIG_ENSURE 只问这几个
        try:
            return _uf_ORIG_ENSURE(self, ucat, mapping) or mapping
        finally:
            self.UF_EXTRA = keep
    except Exception as _e:
        _note('swallow', 'Spider._uf_ensure_catchup', _e)
        return mapping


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
