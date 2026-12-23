# -*- coding: utf-8 -*-

# >>> tvtool 说明 BEGIN
# ====================================================================
# 本文件由 tvtool 合并生成。下面是「合了哪些源」和「常用开关」，
# 改数值就能调行为，不用改逻辑。整段会在下次合并时被替换。
# ====================================================================
#
# 【合并了哪些源】
#   去向       tag        类名                     来源文件
#   外层       69         69Spider               69吃瓜网.py
#   外层       91         91Spider               91ccr.py
#   外层       912        912Spider              91成人.py
#   外层       ww         WwSpider               人妖影视.py
#   外层       tl         TlSpider               富强文明.py
#   外层       x1         XiaoMaMuGouSpider      小马xmg.py
#   外层       ww2        Ww2Spider              换妻网.py
#   外层       jf         JfSpider               海角¹.py
#   外层       xn         XnSpider               淫兽穴院.py
#   外层       ee         EeSpider               熊猫视频.py
#   外层       wb         WbSpider               熟妇天堂.py
#   外层       ma         MaSpider               看日片.py
#   外层       ab         AbSpider               花都影视.py
#   外层       gh         GhSpider               草榴社区.py
#   外层       md         MdSpider               麻豆影院.py
#   外层       da         DaSpider               麻豆社.py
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
# 模块：DaSpider（由 tvtool 合并，来源：麻豆社）
# ======================================================================

try:
    import re
except Exception:
    re = None
try:
    import requests
except Exception:
    requests = _REQ_SHIM
try:
    import urllib.parse
except Exception:
    urllib = None


class DaSpider(_BaseSpider):
    BASE_URL = "https://madou.club"
    DASH_URL = "https://dash.madou.club"
    HEADERS = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Referer": BASE_URL + "/",
    }

    def __init__(self):
        super().__init__()
        self.name = "麻豆社"
        self.session = requests.Session()
        self.session.headers.update(self.HEADERS)
        self._class_cache = None

    def init(self, extend="{}"):
        return None

    def getName(self):
        return self.name

    def homeContent(self, filter):
        html = self._get(self.BASE_URL + "/")
        return {"class": self._classes(html), "filters": {}, "list": self._parse_list(html), "parse": 0, "jx": 0}

    def homeVideoContent(self):
        return {"list": self._parse_list(self._get(self.BASE_URL + "/"))}

    def categoryContent(self, tid, pg, filter, extend):
        page = self._to_int(pg, 1)
        base = tid if str(tid).startswith("http") else self.BASE_URL + "/category/" + str(tid).strip("/")
        url = base.rstrip("/") if page <= 1 else base.rstrip("/") + "/page/" + str(page)
        data = self._parse_list(self._get(url))
        return {"page": page, "pagecount": page if len(data) < 10 else page + 1, "limit": 20, "total": 99999, "list": data, "parse": 0, "jx": 0}

    def detailContent(self, ids):
        result = {"list": [], "parse": 0, "jx": 0}
        if not ids:
            return result
        url = ids[0]
        html = self._get(url)
        name = self._clean(self._match(html, r'<h1[^>]*class=["\']article-title["\'][^>]*>(.*?)</h1>') or self._match(html, r'<title>(.*?)</title>').split("-")[0])
        pic = self._match(html, r'shareimage\s*:\s*["\']([^"\']+)') or self._match(html, r'<img[^>]+data-src=["\']([^"\']+)') or self._match(html, r'<img[^>]+src=["\']([^"\']+)')
        cate = self._clean(self._match(html, r'分类：\s*<a[^>]*>(.*?)</a>'))
        remarks = self._clean(self._match(html, r'观看\((.*?)\)'))
        tag_block = self._match(html, r'<div[^>]+class=["\']article-tags["\'][^>]*>(.*?)</div>')
        tags = ",".join([self._clean(x) for x in re.findall(r'<a[^>]*>(.*?)</a>', tag_block, re.S)])
        iframe = self._match(html, r'<iframe[^>]+src=["\']?([^"\'\s>]+)')
        play_id = urllib.parse.urljoin(self.BASE_URL, iframe or url)
        result["list"].append({"vod_id": url, "vod_name": name, "vod_pic": urllib.parse.urljoin(self.BASE_URL, pic), "type_name": cate, "vod_year": "", "vod_area": "", "vod_remarks": remarks, "vod_actor": tags, "vod_director": "", "vod_content": name, "vod_play_from": "DPlayer", "vod_play_url": name + "$" + play_id})
        return result

    def searchContent(self, key, quick, pg="1"):
        page = self._to_int(pg, 1)
        q = urllib.parse.quote(str(key))
        url = self.BASE_URL + "/?s=" + q if page <= 1 else self.BASE_URL + "/page/" + str(page) + "?s=" + q
        data = self._parse_list(self._get(url))
        return {"page": page, "pagecount": page if len(data) < 10 else page + 1, "limit": 20, "total": 99999, "list": data, "parse": 0, "jx": 0}

    def playerContent(self, flag, id, vipFlags):
        result = {"parse": 0, "playUrl": "", "url": id or "", "jx": 0, "header": {"User-Agent": self.HEADERS["User-Agent"], "Referer": self.BASE_URL + "/"}}
        if not id:
            return result
        play_page = id
        if "dash.madou.club/share/" not in play_page:
            html = self._get(play_page)
            play_page = urllib.parse.urljoin(self.BASE_URL, self._match(html, r'<iframe[^>]+src=["\']?([^"\'\s>]+)') or play_page)
        html = self._get(play_page, {"Referer": self.BASE_URL + "/"})
        token = self._match(html, r'var\s+token\s*=\s*["\']([^"\']*)')
        m3u8 = self._match(html, r'var\s+m3u8\s*=\s*["\']([^"\']+\.m3u8)["\']')
        if m3u8:
            url = urllib.parse.urljoin(self.DASH_URL, m3u8)
            result["url"] = url + (("&" if "?" in url else "?") + "token=" + token if token else "")
            result["header"] = {"User-Agent": self.HEADERS["User-Agent"], "Referer": play_page, "Origin": self.BASE_URL}
        return result

    def _classes(self, html=None):
        if self._class_cache:
            return self._class_cache
        html = html or self._get(self.BASE_URL + "/")
        classes, seen = [], set()
        for href, name in re.findall(r'<a[^>]+href=["\'](https://madou\.club/category/[^"\']+)["\'][^>]*>(.*?)</a>', html, re.S):
            name = self._clean(name)
            key = href.rstrip("/")
            if key not in seen and name:
                seen.add(key)
                classes.append({"type_id": href, "type_name": name})
        self._class_cache = classes
        return classes

    def _parse_list(self, html):
        data = []
        blocks = re.findall(r'<article\b.*?</article>', html, re.S) or re.findall(r'<li>.*?</li>', html, re.S)
        for item in blocks:
            href = self._match(item, r'<a[^>]+href=["\']([^"\']+\.html)["\']')
            name = self._clean(self._match(item, r'<h2[^>]*>.*?<a[^>]*>(.*?)</a>') or self._match(item, r'<a[^>]*>(?:<span.*?</span>)?\s*(.*?)</a>'))
            pic = self._match(item, r'<img[^>]+data-src=["\']([^"\']+)') or self._match(item, r'<img[^>]+src=["\']([^"\']+)')
            remarks = self._clean(self._match(item, r'<time[^>]*>(.*?)</time>') or self._match(item, r'观看\((.*?)\)'))
            if href and name:
                data.append({"vod_id": urllib.parse.urljoin(self.BASE_URL, href), "vod_name": name, "vod_pic": urllib.parse.urljoin(self.BASE_URL, pic), "vod_remarks": remarks})
        return data

    def _get(self, url, headers=None):
        h = dict(self.HEADERS)
        if headers:
            h.update(headers)
        try:
            return self.session.get(url, headers=h, timeout=15, verify=False).text
        except Exception:
            return ""

    def _match(self, text, pattern):
        m = re.search(pattern, text or "", re.S | re.I)
        return m.group(1).strip() if m else ""

    def _clean(self, text):
        text = re.sub(r'<.*?>', '', text or '')
        text = text.replace('&nbsp;', ' ').replace('&amp;', '&').replace('&#038;', '&').replace('"', '"')
        return re.sub(r'\s+', ' ', text).strip()

    def _to_int(self, value, default=0):
        try:
            return int(value)
        except Exception:
            return default


# ======================================================================
# 模块：MdSpider（由 tvtool 合并，来源：麻豆影院）
# ======================================================================

try:
    import re
except Exception:
    re = None
try:
    import ssl
except Exception:
    ssl = None
try:
    import urllib.request
except Exception:
    urllib = None


def md_unescape_js(text):
    if not text:
        return ""
    text = re.sub(r"%u([0-9a-fA-F]{4})", lambda m: chr(int(m.group(1), 16)), text)
    text = urllib.parse.unquote(text)
    return text


class MdSpider(_BaseSpider):
    def __init__(self):
        super(MdSpider, self).__init__()
        self.site_url = "https://mdyy627887c0.1010953.xyz"
        self.ua = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"

    def init(self, extend=""):
        pass

    def homeContent(self, filter):
        classes = [
            {"type_id": "1", "type_name": "麻豆传媒"},
            {"type_id": "2", "type_name": "高清国产"},
            {"type_id": "3", "type_name": "日韩无码"},
            {"type_id": "4", "type_name": "亚洲有码"},
            {"type_id": "5", "type_name": "中文字幕"},
            {"type_id": "7", "type_name": "岛国女优"},
            {"type_id": "8", "type_name": "明星换脸"},
            {"type_id": "9", "type_name": "美女主播"},
            {"type_id": "10", "type_name": "萝莉少女"},
            {"type_id": "11", "type_name": "网曝黑料"},
            {"type_id": "12", "type_name": "变态调教"},
            {"type_id": "13", "type_name": "网红头条"},
            {"type_id": "14", "type_name": "极品媚黑"},
            {"type_id": "15", "type_name": "激情动漫"},
            {"type_id": "16", "type_name": "熟女人妻"},
            {"type_id": "20", "type_name": "强奸乱伦"},
            {"type_id": "21", "type_name": "淫妻作乐"},
            {"type_id": "22", "type_name": "足浴撩妹"},
            {"type_id": "23", "type_name": "反差母狗"},
            {"type_id": "24", "type_name": "多人群交"}
        ]
        return {
            "class": classes,
            "filters": {},
            "list": []
        }

    def homeVideoContent(self):
        return {"list": []}

    def categoryContent(self, tid, pg, filter, extend):
        page_num = int(pg) if str(pg).isdigit() else 1
        if page_num <= 1:
            url = "%s/index.php/vod/type/id/%s.html" % (self.site_url, tid)
        else:
            url = "%s/index.php/vod/type/id/%s/page/%d.html" % (self.site_url, tid, page_num)

        raw_html = self._fetch_url(url)
        unpacked_html = self._extract_unpacked_html(raw_html)
        videos, pagecount = self._parse_card_list(unpacked_html, page_num)

        return {
            "page": page_num,
            "pagecount": pagecount,
            "limit": len(videos),
            "total": pagecount * len(videos) if len(videos) > 0 else 0,
            "list": videos
        }

    def detailContent(self, ids):
        vod_id = ids[0] if ids else ""
        if not vod_id:
            return {"list": []}

        role_url = "%s/index.php/vod/role/id/%s.html" % (self.site_url, vod_id)
        role_raw = self._fetch_url(role_url)
        role_html = self._extract_unpacked_html(role_raw)

        title_match = re.search(r'<title>(.*?)</title>', role_html)
        vod_name = title_match.group(1).replace("-麻豆影院", "").strip() if title_match else ("视频_%s" % vod_id)

        pic_match = re.search(r'(?:data-src|data-original|src)=["\']([^"\']+\.(?:jpg|jpeg|png|webp)[^"\']*)["\']', role_html, re.IGNORECASE)
        vod_pic = pic_match.group(1) if pic_match else ""
        if vod_pic and not vod_pic.startswith("http"):
            vod_pic = urllib.parse.urljoin(self.site_url, vod_pic)

        desc_match = re.search(r'<meta\s+name=["\']description["\']\s+content=["\']([^"\']+)["\']', role_html)
        raw_desc = desc_match.group(1).strip() if desc_match else ""
        vod_content = "🦋 蝴蝶影视 独家呈现 | TG群: @tvshare23\n%s" % raw_desc

        real_play_url = "%s/index.php/vod/detail/id/%s.html" % (self.site_url, vod_id)

        return {
            "list": [
                {
                    "vod_id": vod_id,
                    "vod_name": vod_name,
                    "vod_pic": vod_pic,
                    "vod_type": "正片",
                    "vod_year": "2026",
                    "vod_area": "国产",
                    "vod_remarks": "蝴蝶影视",
                    "vod_actor": "🦋 TG群: @tvshare23",
                    "vod_director": "🦋 蝴蝶影视",
                    "vod_content": vod_content,
                    "vod_play_from": "蝴蝶秒播",
                    "vod_play_url": "正片$%s" % real_play_url
                }
            ]
        }

    def playerContent(self, flag, id, vipFlags):
        stream_url = ""
        if ".m3u8" in id or ".mp4" in id:
            stream_url = id
        else:
            raw_play_html = self._fetch_url(id)
            play_html = self._extract_unpacked_html(raw_play_html)

            bfz_match = re.search(r'id=["\']bfz["\'][^>]+data-user-name=["\']([^"\']+)["\']', play_html, re.IGNORECASE)
            if not bfz_match:
                bfz_match = re.search(r'data-user-name=["\']([^"\']+)["\'][^>]+id=["\']bfz["\']', play_html, re.IGNORECASE)

            if bfz_match:
                raw_bfz_str = bfz_match.group(1)
                url_match = re.search(r'(https?://[^\s"\'<>]+\.m3u8[^\s"\'<>]*)', raw_bfz_str, re.IGNORECASE)
                if not url_match:
                    url_match = re.search(r'(https?://[^\s"\'<>]+)', raw_bfz_str, re.IGNORECASE)
                if url_match:
                    stream_url = url_match.group(1)

            if not stream_url:
                m3u8_matches = re.findall(r'["\'](https?://[^"\']+\.m3u8[^"\']*)["\']', play_html, re.IGNORECASE)
                if m3u8_matches:
                    for u in m3u8_matches:
                        if "http" in u:
                            stream_url = u
                            break

            if not stream_url:
                any_stream = re.findall(r'https?://[a-zA-Z0-9_\-\./%]+\.m3u8', play_html, re.IGNORECASE)
                if any_stream:
                    stream_url = any_stream[0]

        return {
            "parse": 0,
            "playUrl": "",
            "url": stream_url if stream_url else id,
            "header": {
                "User-Agent": self.ua,
                "Referer": self.site_url
            }
        }

    def searchContent(self, key, quick, pg="1"):
        page_num = int(pg) if str(pg).isdigit() else 1
        search_url = "%s/index.php/vod/search.html" % self.site_url
        post_data = urllib.parse.urlencode({"wd": key}).encode("utf-8")

        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE

        req = urllib.request.Request(
            search_url,
            data=post_data,
            headers={
                "User-Agent": self.ua,
                "Content-Type": "application/x-www-form-urlencoded",
                "Referer": self.site_url,
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8"
            }
        )
        try:
            with urllib.request.urlopen(req, timeout=10.0, context=ctx) as resp:
                raw_bytes = resp.read()
                raw_html = raw_bytes.decode("utf-8", errors="ignore")
        except Exception:
            raw_html = ""

        unpacked_html = self._extract_unpacked_html(raw_html)
        videos, pagecount = self._parse_card_list(unpacked_html, page_num)

        return {
            "page": page_num,
            "pagecount": pagecount,
            "limit": len(videos),
            "total": pagecount * len(videos) if len(videos) > 0 else 0,
            "list": videos
        }

    def action(self, action):
        return None

    def liveContent(self):
        return None

    def localProxy(self, params):
        return [200, "text/plain", b"OK"]

    def manualVideoCheck(self):
        return False

    def isVideoFormat(self, url):
        return False

    def destroy(self):
        pass

    def _fetch_url(self, url):
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        req = urllib.request.Request(
            url,
            headers={
                "User-Agent": self.ua,
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
                "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8"
            }
        )
        try:
            with urllib.request.urlopen(req, timeout=10.0, context=ctx) as resp:
                raw_bytes = resp.read()
                return raw_bytes.decode("utf-8", errors="ignore")
        except Exception:
            return ""

    def _extract_unpacked_html(self, raw_html):
        match = re.search(r'var\s+Words\s*=\s*["\']([^"\']+)["\']', raw_html)
        if match:
            return md_unescape_js(match.group(1))
        return raw_html

    def _parse_card_list(self, html_text, page_num):
        menu_end = html_text.find("</menu>")
        search_scope = html_text[menu_end + 7:] if menu_end != -1 else html_text

        videos = []
        card_matches = re.findall(
            r'(<a[^>]+href=["\']([^"\']*/vod/(?:detail|play|role)/id/(\d+)[^"\']*)["\'][^>]*>(.*?)</a>)',
            search_scope,
            re.IGNORECASE | re.DOTALL
        )

        seen_ids = set()
        for full_tag, href, vod_id, inner_html in card_matches:
            if vod_id in seen_ids:
                continue

            title_m = re.search(r'alt=["\']([^"\']+)["\']', inner_html)
            if not title_m:
                title_m = re.search(r'<cite[^>]*>(.*?)</cite>', inner_html, re.IGNORECASE | re.DOTALL)
            if not title_m:
                title_m = re.search(r'title=["\']([^"\']+)["\']', full_tag)

            raw_name = title_m.group(1) if title_m else ""
            clean_name = re.sub(r'<[^>]+>', '', raw_name).strip()
            if not clean_name:
                continue

            pic_m = re.search(r'(?:data-src|data-original|src)=["\']([^"\']+)["\']', inner_html)
            vod_pic = pic_m.group(1).strip() if pic_m else ""
            if vod_pic and not vod_pic.startswith("http"):
                vod_pic = urllib.parse.urljoin(self.site_url, vod_pic)

            seen_ids.add(vod_id)
            videos.append({
                "vod_id": vod_id,
                "vod_name": clean_name,
                "vod_pic": vod_pic,
                "vod_remarks": "蝴蝶影视",
                "style": {"type": "rect", "ratio": 1.78}
            })

        pagecount = page_num + 1 if len(videos) >= 10 else page_num
        max_page_match = re.search(r'page/(\d+)\.html["\'][^>]*>尾页</a>', search_scope)
        if max_page_match:
            pagecount = int(max_page_match.group(1))

        return videos, pagecount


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
# 模块：AbSpider（由 tvtool 合并，来源：花都影视）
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
    import re
except Exception:
    re = None
try:
    import requests
except Exception:
    requests = None
try:
    import urllib.parse
except Exception:
    urllib = None


ab_pub_urls = ["https://abc.hdfby.com","https://b.hdfby.com","https://b.hdfby.net","https://b.hdfby.org"]


ab_domain_list = ["https://hd28.huadutx.com/","https://rb.huaduys.org/"]


class AbSpider(_BaseSpider):
    def getName(self): return "花都影视"
    def init(self, extend=""):
        self.ua = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/129.0.0.0 Safari/537.36 Edg/129.0.0.0"
        self.session = requests.Session()
        self.cache = {}
        self.headers = {"User-Agent":self.ua,"Accept":"text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8","Referer":"https://hd28.huadutx.com/","Accept-Language":"zh-CN,zh;q=0.9"}
        self.host = self._domain()
        self.headers["Referer"] = self.host
        self.mheaders = {"User-Agent":"Linux; Android 12; Pixel 3 XL) AppleWebKit/537.36 Chrome/98.0.4758.101 Mobile Safari/537.36"}
        self.fallback = [
            {"type_id":"/vodshow/1-----------.html","type_name":"中文字幕"},
            {"type_id":"/vodshow/2-----------.html","type_name":"无字幕"},
            {"type_id":"/vodshow/3-----------.html","type_name":"国产"},
            {"type_id":"/vodshow/4-----------.html","type_name":"动漫"},
            {"type_id":"/vodshow/5-----------.html","type_name":"欧美"},
            {"type_id":"/vodshow/6-----------.html","type_name":"中字无码"},
            {"type_id":"/vodshow/7-----------.html","type_name":"中字有码"},
            {"type_id":"/vodshow/8-----------.html","type_name":"步兵无码"},
            {"type_id":"/vodshow/9-----------.html","type_name":"骑兵有码"},
            {"type_id":"/vodshow/10-----------.html","type_name":"国产精品"},
            {"type_id":"/vodshow/11-----------.html","type_name":"国产传媒"},
            {"type_id":"/vodshow/12-----------.html","type_name":"糖心Vlog"},
            {"type_id":"/vodshow/13-----------.html","type_name":"欧美中字"},
            {"type_id":"/vodshow/14-----------.html","type_name":"中字里番"},
            {"type_id":"/vodshow/15-----------.html","type_name":"3D动漫"},
            {"type_id":"/vodshow/16-----------.html","type_name":"AI短剧"}
        ]
    def _get(self, url):
        if url in self.cache: return self.cache[url]
        try:
            r = self.session.get(url, headers=self.headers, timeout=8, verify=False, allow_redirects=True)
            r.encoding = "utf-8"
            self.cache[url] = r.text
            return r.text
        except Exception:
            self.cache[url] = ""
            return ""
    def _fix(self, u):
        return "https:" + u if u.startswith("//") else self.host.rstrip("/") + u if u.startswith("/") else u
    def _ok(self, u):
        t = self._get(u if u.endswith("/") else u + "/")
        return len(t) > 200 and any(x in t for x in ["花都","huadu","vodtype","voddetail","stui"])
    def _domain(self):
        for u in ab_domain_list:
            if self._ok(u): return u
        for p in ab_pub_urls:
            t = self._get(p)
            for u in dict.fromkeys([x if x.endswith("/") else x + "/" for x in re.findall(r'https?://[a-zA-Z0-9.-]+\.(?:com|net|org|top|cc|vip)/?', t)]):
                if self._ok(u): return u
        return ab_domain_list[0]
    def _mid(self, text, a, b):
        i = text.find(a)
        if i < 0: return ""
        j = text.find(b, i + len(a))
        return "" if j < 0 else text[i + len(a):j].replace("\\","")
    def _txt(self, s):
        return re.sub(r'\s+'," ",re.sub(r'<[^>]+>',"",html.unescape(s))).strip()
    def _pic(self, s):
        for k in ["data-original","data-src","data-lazyload","data-lazy-src","src"]:
            m = re.search(r'<img[^>]+%s=["\']([^"\']+)' % k, s)
            if m:
                u = m.group(1).strip()
                if u and "blank" not in u.lower() and "loading" not in u.lower() and "default" not in u.lower():
                    return self._fix(u)
        return ""
    def _videos(self, text):
        out, seen = [], set()
        for b in re.findall(r'<li[\s\S]*?</li>', text):
            if "stui-vodlist__thumb" not in b and "voddetail" not in b: continue
            if any(x in b for x in ["广告点赞","开元棋牌","澳门新葡京","好色直播","注册送","棋牌","赌场","葡京","博彩"]): continue
            hm = re.search(r'<h4[^>]*class=["\'][^"\']*title[^"\']*["\'][\s\S]*?<a[^>]+href=["\']([^"\']+)["\'][^>]*>([\s\S]*?)</a>', b)
            am = re.search(r'<a[^>]+class=["\'][^"\']*stui-vodlist__thumb[^"\']*["\'][^>]+href=["\']([^"\']+)["\']', b)
            href = hm.group(1) if hm else am.group(1) if am else ""
            if "voddetail" not in href: continue
            name = self._txt(hm.group(2)) if hm else ""
            if not name:
                tm = re.search(r'title=["\']([^"\']+)["\']', b)
                name = tm.group(1).strip() if tm else ""
            if not href or not name or href in seen or len(name) < 2: continue
            pic = self._pic(b)
            if not pic: continue
            seen.add(href)
            rm = re.search(r'<span[^>]+class=["\'][^"\']*pic-text[^"\']*["\'][^>]*>([\s\S]*?)</span>', b)
            remark = self._txt(rm.group(1)) if rm else ""
            out.append({"vod_id":href,"vod_name":name,"vod_pic":pic,"vod_remarks":remark})
        return out
    def homeContent(self, filter):
        text = self._get(self.host)
        arr, seen = [], set()
        for href, name in re.findall(r'<a[^>]+href=["\']([^"\']*(?:vodtype|vodshow)[^"\']+)["\'][^>]*>([\s\S]*?)</a>', text):
            name = self._txt(name)
            if not name or name in ["首页","发布页","VPN下载"]: continue
            href = href.replace("vodtype","vodshow")
            cid = href.split(".html")[0] + "-----------.html" if ".html" in href and "-----------" not in href else href.rstrip("/") + "-----------.html" if ".html" not in href else href
            if cid not in seen:
                seen.add(cid)
                arr.append({"type_id":cid,"type_name":name})
        for href, name in re.findall(r'<a[^>]+href=["\'](/vodshow/\d+-----------\.html)["\'][^>]*>([\s\S]*?)</a>', text):
            name = self._txt(name)
            if name and href not in seen:
                seen.add(href)
                arr.append({"type_id":href,"type_name":name})
        return {"class":arr if arr else self.fallback,"list":self._videos(text),"filters":{}}
    def homeVideoContent(self):
        return {"list":self._videos(self._get(self.host))}
    def categoryContent(self, cid, pg, filter, ext):
        pg = int(pg or 1)
        base = cid.split("---.html")[0] if "---.html" in cid else cid.replace(".html","")
        items = self._videos(self._get(self._fix(f"{base}{pg}---.html")))
        return {"page":pg,"pagecount":9999,"limit":90,"total":999999,"list":items}
    def detailContent(self, ids):
        did = self._fix(ids[0])
        text = html.unescape(self._get(did))
        name = self._txt(self._mid(text, "<h1", "</h1>")) or self._txt(self._mid(text, "标题：", "</span>"))
        pic = self._pic(text)
        content = name or ""
        director = " ".join(re.findall(r'分类：[\s\S]*?target=["\'][^"\']*["\']>(.*?)</a>', text))
        actor = " ".join(re.findall(r'演员：[\s\S]*?target=["\'][^"\']*["\']>(.*?)</a>', text))
        remarks = " ".join(re.findall(r'类别：[\s\S]*?target=["\'][^"\']*["\']>(.*?)</a>', text))
        year = self._txt(self._mid(text, "日期：", "p>"))
        area = self._txt(self._mid(text, "时长：", "p>"))
        pm = re.search(r'class=["\']btn btn-primary["\'][^>]+href=["\']([^"\']+)["\']', text)
        play = self._fix(pm.group(1)) if pm else did
        return {"list":[{"vod_id":did,"vod_name":name,"vod_pic":pic,"vod_director":director,"vod_actor":actor,"vod_remarks":remarks,"vod_year":year,"vod_area":area,"vod_content":content,"vod_play_from":"花都专线","vod_play_url":"播放$" + play}]}
    def searchContentPage(self, key, quick, pg):
        items = self._videos(self._get(self._fix("/vodsearch/-------------.html?wd=" + urllib.parse.quote(key))))
        return {"list":items,"page":int(pg),"pagecount":9999,"limit":90,"total":999999}
    def searchContent(self, key, quick, pg="1"):
        return self.searchContentPage(key, quick, pg)
    def playerContent(self, flag, id, vipFlags):
        text = self._get(id)
        u = self._mid(text, '"","url":"', '"') or self._mid(text, '"url":"', '"')
        if u:
            try: u = urllib.parse.unquote(base64.b64decode(u).decode("utf-8"))
            except Exception: u = urllib.parse.unquote(u)
        return {"parse":0 if u else 1,"playUrl":"","url":u or id,"header":self.mheaders}


# ======================================================================
# 模块：MaSpider（由 tvtool 合并，来源：看日片）
# ======================================================================

try:
    from concurrent.futures import ThreadPoolExecutor
except Exception:
    ThreadPoolExecutor = None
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
    import time
except Exception:
    time = None
try:
    import urllib.request
except Exception:
    urllib = None


ma_HOSTS = [
    "https://macapi1.com",
    "https://macapi2.com",
    "https://macapi3.com",
    "https://macapi1.top",
    "https://macapi2.top",
    "https://macapi3.top",
]


ma_UA = ("Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Mobile Safari/537.36")


ma_HEADERS = {
    "User-Agent": ma_UA,
    "Accept": "application/json, text/plain, */*",
    "Accept-Encoding": "gzip",
    "Referer": "https://macapi1.com/",
}


ma_TAG_RE = re.compile(r"<[^>]+>")


ma_WS_RE = re.compile(r"\s+")


def ma_clean(text):
    if not text:
        return ""
    text = ma_TAG_RE.sub(" ", str(text))
    return ma_WS_RE.sub(" ", text).strip()


class MaSpider(_BaseSpider):
    # ------------------------------------------------------------------ 基础
    def __init__(self):
        self.name = "看日片"
        self.extend = ""
        self._host = 0
        self._cache = {}
        self._db_cache = (0, [])

    def init(self, extend=""):
        self.extend = extend or ""
        try:
            self._cfg = json.loads(extend) if extend and extend.strip().startswith("{") else {}
        except Exception:  # noqa: BLE001
            self._cfg = {}
        return None

    def getName(self):
        return self.name

    # ------------------------------------------------------------------ HTTP
    def _http_json(self, path, params=None, timeout=15, cache=0):
        key = path + "?" + urllib.parse.urlencode(params or {})
        if cache:
            hit = self._cache.get(key)
            if hit and time.time() - hit[0] < cache:
                return hit[1]

        query = urllib.parse.urlencode(params) if params else ""
        last = None
        for i in range(len(ma_HOSTS)):
            idx = (self._host + i) % len(ma_HOSTS)
            url = ma_HOSTS[idx] + path + (("?" + query) if query else "")
            try:
                req = urllib.request.Request(url, headers=ma_HEADERS)
                with urllib.request.urlopen(req, timeout=timeout) as resp:
                    raw = resp.read()
                    if resp.headers.get("Content-Encoding") == "gzip":
                        raw = gzip.decompress(raw)
                data = json.loads(raw.decode("utf-8", "ignore"))
                self._host = idx
                if cache and isinstance(data, dict):
                    self._cache[key] = (time.time(), data)
                return data
            except Exception as exc:  # noqa: BLE001
                last = exc
                continue
        if last:
            pass
        return None

    # ------------------------------------------------------------------ 数据
    def _dbs(self, refresh=False):
        ts, data = self._db_cache
        if not refresh and data and time.time() - ts < 3600:
            return data
        j = self._http_json("/maccms/databases", timeout=15, cache=1800)
        dbs = []
        if isinstance(j, dict):
            for d in j.get("databases") or []:
                db = (d.get("dbname") or "").strip()
                if not db or not re.match(r"^[A-Za-z0-9_]+$", db):
                    continue
                if int(d.get("data_count") or 0) <= 0:
                    continue
                name = (d.get("name") or db).strip()
                count = int(d.get("data_count") or 0)
                dbs.append({
                    "db": db,
                    "name": name,
                    "count": count,
                    "type": d.get("type") or "av",
                })
        if not dbs:  # 兜底，接口挂了也能用
            dbs = [{"db": "155", "name": "155", "count": 0, "type": "av"}]
        dbs.sort(key=lambda x: -x["count"])
        self._db_cache = (time.time(), dbs)
        return dbs

    @staticmethod
    def _kind_of(group_key):
        return "movies" if str(group_key).startswith("wk:movies:") else "av"

    def _make_vid(self, item, db=""):
        gk = item.get("group_key") or (item.get("detail") or {}).get("id") or ""
        vid = item.get("vod_id") or ""
        return "%s|%s|%s" % (db, vid, gk)

    def _item(self, x, db=""):
        pic = x.get("vod_pic") or x.get("vod_pic_thumb") or x.get("vod_pic_original") or ""
        return {
            "vod_id": self._make_vid(x, db),
            "vod_name": ma_clean(x.get("vod_name")),
            "vod_pic": pic,
            "vod_remarks": ma_clean(x.get("vod_remarks") or x.get("vod_duration")),
            "vod_year": str(x.get("vod_year") or ""),
            "vod_area": ma_clean(x.get("vod_area")),
            "type_name": ma_clean(x.get("type_name")),
        }

    # ------------------------------------------------------------------ 接口
    def homeContent(self, filter=False):
        # 分类和首页推荐并发拉，减少首屏等待
        with ThreadPoolExecutor(max_workers=2) as pool:
            f_db = pool.submit(self._dbs)
            f_home = pool.submit(self._http_json, "/maccms/meili/v2/list/av",
                                 {"page": 1}, 15, 600)
            try:
                dbs = f_db.result(timeout=20)
            except Exception:  # noqa: BLE001
                dbs = []
            try:
                j = f_home.result(timeout=20)
            except Exception:  # noqa: BLE001
                j = None

        classes = [
            {"type_id": "av", "type_name": "🔞 日片 最新"},
            {"type_id": "movies", "type_name": "🎬 影视 最新"},
        ]
        for d in dbs:
            label = d["name"]
            if d["count"]:
                label += "(%s)" % self._fmt_count(d["count"])
            classes.append({"type_id": d["db"], "type_name": label})

        home_list = []
        if isinstance(j, dict):
            home_list = [self._item(x) for x in (j.get("list") or [])]

        return {"class": classes, "filters": {}, "list": home_list}

    def homeVideoContent(self):
        j = self._http_json("/maccms/meili/v2/list/av", {"page": 1}, timeout=15, cache=600)
        if not isinstance(j, dict):
            return {"list": []}
        return {"list": [self._item(x) for x in (j.get("list") or [])]}

    def categoryContent(self, tid, pg, filter=False, extend=None):
        tid = str(tid or "").strip()
        extend = extend or {}
        try:
            page = max(1, int(pg))
        except Exception:  # noqa: BLE001
            page = 1

        if tid in ("av", "movies"):
            j = self._http_json("/maccms/meili/v2/list/" + tid,
                                {"page": page}, timeout=20, cache=300)
            db = ""
        else:
            params = {"page": page}
            cat = str(extend.get("cat") or "").strip()
            if cat.isdigit():
                params["t"] = cat
            j = self._http_json("/maccms/json/" + tid, params, timeout=20, cache=300)
            db = tid

        if not isinstance(j, dict):
            return {"page": page, "pagecount": 1, "limit": 20, "total": 0, "list": []}

        items = [self._item(x, db) for x in (j.get("list") or [])]
        total = int(j.get("total") or len(items))
        limit = int(j.get("limit") or 20)
        pagecount = int(j.get("pagecount") or 0) or max(1, (total + limit - 1) // limit)
        return {"page": page, "pagecount": pagecount, "limit": limit,
                "total": total, "list": items}

    def searchContent(self, key, quick=False, pg=1, category=""):
        try:
            page = max(1, int(pg))
        except Exception:  # noqa: BLE001
            page = 1
        key = (key or "").strip()
        if not key:
            return {"list": []}

        out, seen = [], set()

        def _one(kind):
            j = self._http_json("/maccms/meili/v2/search/" + kind,
                                {"wd": key, "page": page}, timeout=20, cache=120)
            return kind, j

        with ThreadPoolExecutor(max_workers=2) as pool:
            futs = [pool.submit(_one, k) for k in ("av", "movies")]
            for fut in futs:
                try:
                    kind, j = fut.result(timeout=25)
                except Exception:  # noqa: BLE001
                    continue
                if not isinstance(j, dict):
                    continue
                for x in j.get("list") or []:
                    gk = x.get("group_key") or ""
                    if gk and gk in seen:
                        continue
                    seen.add(gk)
                    out.append(self._item(x))

        return {"list": out[:60], "page": page}

    def detailContent(self, ids):
        try:
            raw = ids[0] if isinstance(ids, (list, tuple)) else ids
        except Exception:  # noqa: BLE001
            raw = ""
        raw = str(raw or "")
        parts = raw.split("|")
        db = parts[0] if len(parts) > 0 else ""
        vid = parts[1] if len(parts) > 1 else ""
        gk = parts[2] if len(parts) > 2 else ""

        j = None
        if gk:
            kind = self._kind_of(gk)
            j = self._http_json("/maccms/meili/v2/detail/" + kind,
                                {"group_key": gk}, timeout=20, cache=600)
        if (not isinstance(j, dict) or not j.get("list")) and db and vid:
            j = self._http_json("/maccms/json/" + db,
                                {"ac": "detail", "ids": vid}, timeout=20, cache=600)
        if not isinstance(j, dict) or not j.get("list"):
            return {"list": []}

        d = j["list"][0]
        play_from, play_url = self._normalize_plays(d)

        vod = {
            "vod_id": raw,
            "vod_name": ma_clean(d.get("vod_name")),
            "vod_pic": d.get("vod_pic") or d.get("vod_pic_thumb") or "",
            "vod_remarks": ma_clean(d.get("vod_remarks")),
            "vod_year": str(d.get("vod_year") or ""),
            "vod_area": ma_clean(d.get("vod_area")),
            "vod_lang": ma_clean(d.get("vod_lang")),
            "vod_actor": ma_clean(d.get("vod_actor")),
            "vod_director": ma_clean(d.get("vod_director")),
            "vod_content": ma_clean(d.get("vod_content") or d.get("vod_blurb")),
            "type_name": ma_clean(d.get("type_name")),
            "vod_play_from": play_from,
            "vod_play_url": play_url,
            "vod_score": str(d.get("vod_score") or ""),
            "vod_duration": str(d.get("vod_duration") or ""),
        }
        return {"list": [vod]}

    def playerContent(self, flag, id, vipFlags=None):
        url = str(id or "").strip()
        if url.startswith("//"):
            url = "https:" + url
        return {
            "parse": 0,
            "jx": 0,
            "url": url,
            "header": {"User-Agent": ma_UA},
        }

    # ------------------------------------------------------------------ 工具
    @staticmethod
    def _normalize_plays(d):
        frm = str(d.get("vod_play_from") or "").strip()
        urls = str(d.get("vod_play_url") or "").strip()
        if not urls:
            return frm or "默认", ""

        lines_from = frm.split("$$$") if frm else []
        lines_url = urls.split("$$$")
        out_from, out_url = [], []
        for i, line in enumerate(lines_url):
            episodes = []
            for ep in line.split("#"):
                ep = ep.strip()
                if not ep:
                    continue
                if "$" in ep:
                    name, addr = ep.split("$", 1)
                else:
                    name, addr = "正片", ep
                addr = addr.strip()
                if not addr:
                    continue
                episodes.append("%s$%s" % (name.strip() or "正片", addr))
            if not episodes:
                continue
            name = lines_from[i].strip() if i < len(lines_from) else "线路%d" % (i + 1)
            out_from.append(name or "线路%d" % (i + 1))
            out_url.append("#".join(episodes))

        return "$$$".join(out_from), "$$$".join(out_url)

    @staticmethod
    def _fmt_count(n):
        try:
            n = int(n)
        except Exception:  # noqa: BLE001
            return str(n)
        if n >= 10000:
            return "%.1f万" % (n / 10000.0)
        return str(n)

    def isVideoFormat(self, url):
        u = str(url or "").lower()
        return ".m3u8" in u or ".mp4" in u or ".flv" in u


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
# 模块：JfSpider（由 tvtool 合并，来源：海角¹）
# ======================================================================

try:
    import base64
except Exception:
    base64 = None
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
    import time
except Exception:
    time = None
try:
    from html import unescape
except Exception:
    unescape = None
try:
    from urllib.parse import unquote
except Exception:
    unquote = None
try:
    from urllib.parse import urljoin
except Exception:
    urljoin = None


class JfSpider(_BaseSpider):
    UA = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
          '(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36')
    IMAGE_ALPHABET = 'ABCD*EFGHIJKLMNOPQRSTUVWX#YZabcdefghijklmnopqrstuvwxyz1234567890'

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.ext, self.cookie, self.user_token, self.user_id = '', '', '', ''
        self.username, self.password = '', ''
        self.host = 'https://j818754ac1fdc8.xyz'
        self.fallback_host = self.host
        self.bootstrap_hosts = (
            'https://j818754ac1fdc8.xyz',
            'https://j8789198fa66b8.xyz',
            'https://j741f6c110b3cf.xyz',
            'https://www.haijiao.com',
        )
        self._host_resolved = False
        self._host_resolved_at = 0
        self._host_retry_at = 0
        self._host_manual = False
        self._init_signature = None
        self._detail_cache = {}
        self.session = requests.Session()
        self.headers = {}
        self.classes = [
            {'type_id': 'hot', 'type_name': '热门'},
            {'type_id': '888', 'type_name': '热门专区'},
            {'type_id': '1001', 'type_name': '收费视频'},
            {'type_id': '972', 'type_name': '销魂视频'},
            {'type_id': '971', 'type_name': '耳目盛宴'},
            {'type_id': '973', 'type_name': '激情时刻'},
            {'type_id': '962', 'type_name': '图情画意'},
            {'type_id': '961', 'type_name': '美伦精品'},
        ]
        self.filters = {}
        self._apply_headers()

    def getName(self): return '海角社区'
    def getDependence(self): return []
    def homeLayout(self): return 0
    def manualVideoCheck(self): return False

    def setExtendInfo(self, extend):
        self.ext = extend or ''
        return None

    def isVideoFormat(self, url):
        return bool(re.search(r'\.(?:m3u8|mp4|flv)(?:$|[?#])', str(url or ''), re.I))

    def _parse_extend(self, extend):
        if isinstance(extend, dict): return extend
        text = str(extend or '').strip()
        if not text: return {}
        try: return json.loads(text)
        except Exception: pass
        try:
            return json.loads(base64.b64decode(text + '=' * (-len(text) % 4)).decode())
        except Exception: pass
        return {'cookie': text} if '=' in text else {}

    def _apply_headers(self):
        self.headers = {'User-Agent': self.UA, 'Accept': 'application/json, text/plain, */*',
                        'Referer': self.host + '/home', 'Origin': self.host, 'pcVer': '2'}
        if self.cookie: self.headers['Cookie'] = self.cookie
        if self.user_token: self.headers['X-User-Token'] = self.user_token
        if self.user_id: self.headers['X-User-Id'] = self.user_id
        self.session.headers.clear()
        self.session.headers.update(self.headers)

    def init(self, extend=''):
        incoming = extend if extend not in (None, '') else getattr(self, 'ext', '')
        self.ext = incoming or ''
        cfg = self._parse_extend(self.ext)
        configured_host = str(cfg.get('site') or cfg.get('host') or '').strip().rstrip('/')
        cookie = str(cfg.get('cookie') or '')
        user_token = str(cfg.get('token') or cfg.get('user_token') or cfg.get('X-User-Token') or '')
        user_id = str(cfg.get('id') or cfg.get('user_id') or cfg.get('X-User-Id') or '')
        username = str(cfg.get('username') or cfg.get('user') or '')
        password = str(cfg.get('password') or cfg.get('pass') or '')
        signature = (configured_host, cookie, user_token, user_id, username, password)
        if signature == self._init_signature and self._host_resolved:
            return None

        self._init_signature = signature
        self._host_manual = bool(configured_host)
        if configured_host:
            self.host = configured_host
            self.fallback_host = configured_host
            self._host_resolved = True
            self._host_resolved_at = time.time()
        else:
            self.host = self.fallback_host
            self._host_resolved = False
            self._host_resolved_at = 0
        self._host_retry_at = 0
        self.cookie, self.user_token, self.user_id = cookie, user_token, user_id
        self.username, self.password = username, password
        self._detail_cache.clear()
        self._apply_headers()
        if not (self.user_token and self.user_id) and self.username and self.password:
            self._login()
        return None

    def _login(self):
        payload = {'Username': self.username, 'Password': self.password,
                   'CaptchaCode': '', 'CaptchaId': '', 'Ref': '', 'Sign': ''}
        obj = self._json('POST', '/api/login/signin', data=payload,
                         referer=self.host + '/login')
        data = self._data(obj)
        if not isinstance(data, dict):
            return False
        user = data.get('user') if isinstance(data.get('user'), dict) else {}
        token = str(data.get('token') or '')
        user_id = str(user.get('id') or data.get('userId') or data.get('user_id') or '')
        if not token or not user_id:
            try: self.log('海角登录失败: ' + str(obj.get('message') or '未返回 token/id'))
            except Exception: pass
            return False
        domain = str(data.get('domain') or '').strip()
        if domain.startswith(('http://', 'https://')):
            self.host = domain.rstrip('/')
        self.user_token, self.user_id = token, user_id
        self._apply_headers()
        return True

    def destroy(self):
        try: self.session.close()
        except Exception: pass

    def _valid_host(self, value):
        value = str(value or '').strip().rstrip('/')
        return value if re.match(r'^https?://[A-Za-z0-9.-]+(?::\d+)?$', value, re.I) else ''

    def _host_has_api(self, host):
        try:
            resp = self.session.get(host + '/api/topic/hot/topics', params={'page': 1}, headers={
                'User-Agent': self.UA, 'Accept': 'application/json, text/plain, */*',
                'Referer': host + '/home', 'Origin': host, 'pcVer': '2'
            }, timeout=12, verify=False)
            if resp.status_code != 200 or 'json' not in str(resp.headers.get('Content-Type', '')).lower():
                return False
            obj = resp.json()
            return isinstance(obj, dict) and obj.get('success') is True and bool(obj.get('data'))
        except Exception:
            return False

    def _resolve_host(self, force=False):
        now = time.time()
        if self._host_manual:
            return self.host
        if self._host_resolved and not force and now - self._host_resolved_at < 1800:
            return self.host
        if not force and now < self._host_retry_at:
            return self.host

        sources = []
        for value in (self.host, self.fallback_host) + tuple(self.bootstrap_hosts):
            value = self._valid_host(value)
            if value and value not in sources:
                sources.append(value)
        candidates = []
        for source in sources:
            try:
                resp = self.session.get(source + '/api/login/conf', headers={
                    'User-Agent': self.UA, 'Accept': 'application/json, text/plain, */*',
                    'Referer': source + '/home', 'Origin': source, 'pcVer': '2'
                }, timeout=8, verify=False)
                obj = resp.json() if resp.status_code == 200 else {}
                data = self._decode_payload(obj.get('data')) if isinstance(obj, dict) else {}
                if isinstance(data, dict):
                    # 国内业务域优先；跳转和备用域次之，海外域最后。
                    candidates.extend((data.get('domain'), data.get('redirectTo'),
                                       data.get('backupDomain'), data.get('domainAbroad')))
                    if any(candidates):
                        break
            except Exception:
                continue
        candidates.extend(sources)
        seen = set()
        for value in candidates:
            candidate = self._valid_host(value)
            if not candidate or candidate in seen:
                continue
            seen.add(candidate)
            if self._host_has_api(candidate):
                old_host = self.host
                self.host = candidate
                self._host_resolved = True
                self._host_resolved_at = now
                self._host_retry_at = 0
                self._apply_headers()
                try:
                    self.log('海角国内域名已刷新: %s%s' % (
                        self.host, '' if old_host == self.host else '（原 %s）' % old_host))
                except Exception:
                    pass
                return self.host
        self.host = self._valid_host(self.fallback_host) or (sources[0] if sources else self.host)
        self._host_resolved = False
        self._host_resolved_at = 0
        self._host_retry_at = now + 30
        self._apply_headers()
        return self.host

    def _request(self, method, path, params=None, data=None, referer=None):
        absolute = str(path).startswith(('http://', 'https://'))
        if not absolute:
            self._resolve_host()
        for attempt in range(2):
            url = path if absolute else self.host + path
            headers = dict(self.headers)
            if referer:
                headers['Referer'] = referer
            try:
                response = self.session.request(method, url, params=params, json=data,
                                                headers=headers, timeout=15, verify=False)
                if absolute or response.status_code not in (403, 404, 502, 503, 504) or attempt:
                    return response
            except Exception as e:
                if absolute or attempt:
                    try: self.log('海角请求失败: %s | %s' % (url, e))
                    except Exception: pass
                    return None
            self._host_resolved = False
            self._host_resolved_at = 0
            old_host = self.host
            self._resolve_host(force=True)
            if self.host == old_host:
                return response if 'response' in locals() else None
        return None

    def _decode_payload(self, value):
        current = value
        for _ in range(3):
            if not isinstance(current, str): break
            try:
                text = current.strip()
                current = base64.b64decode(text + '=' * (-len(text) % 4)).decode('utf-8')
            except Exception: return value
        if isinstance(current, str):
            try: return json.loads(current)
            except Exception: return current
        return current

    def _json(self, method, path, params=None, data=None, referer=None):
        resp = self._request(method, path, params, data, referer)
        if resp is None or resp.status_code != 200: return {}
        try: obj = resp.json()
        except Exception: return {}
        if isinstance(obj, dict) and obj.get('isEncrypted') and obj.get('data'):
            obj['data'] = self._decode_payload(obj['data'])
        return obj

    def _data(self, obj):
        return obj.get('data') if isinstance(obj, dict) and 'data' in obj else obj

    def _fix_url(self, url):
        url = str(url or '').strip()
        return urljoin(self.host + '/', url) if url else ''
    def _preview_url(self, topic_id, attachment):
        attachment_id = attachment.get('id') if isinstance(attachment, dict) else attachment
        try:
            payload = {
                'id': int(attachment_id),
                'resource_id': int(topic_id),
                'resource_type': 'topic',
                'line': '',
            }
        except Exception:
            return ''
        obj = self._json(
            'POST', '/api/attachment', data=payload,
            referer=self.host + '/post/details?pid=' + str(topic_id)
        )
        data = self._data(obj)
        if isinstance(data, dict):
            value = self._fix_url(data.get('remoteUrl') or data.get('url'))
            if value:
                return value

        # 匿名详情会隐藏 remoteUrl，但 coverUrl 保留真实视频目录与媒体编号。
        cover = str(attachment.get('coverUrl') or '') if isinstance(attachment, dict) else ''
        match = re.match(
            r'https?://[^/]+(/hjstore/video/\d{8}/[0-9a-f]+/)(\d+)\.jpeg(?:\.txt)?(?:[?#].*)?$',
            cover, re.I
        )
        if not match:
            return ''
        preview = 'https://ts10.hj260302818.top%s%s_i_preview.m3u8' % match.groups()
        try:
            response = self.session.get(preview, headers={'User-Agent': self.UA},
                                        timeout=12, verify=False)
            text = response.text if response.status_code == 200 else ''
            if '#EXTM3U' not in text[:256]:
                return ''
            key_match = re.search(r'URI=["\']([^"\']+\.key[^"\']*)', text, re.I)
            resources = [line.strip() for line in text.splitlines()
                         if line.strip() and not line.lstrip().startswith('#')]
            if not key_match or not resources:
                return ''
            # KEY 名含当前附件 ID，可避免把同目录无关资源误当成该视频预览。
            if str(attachment_id) not in key_match.group(1):
                return ''
            return preview
        except Exception:
            return ''


    def _image_proxy(self, url):
        url = self._fix_url(url)
        if not url: return ''
        try: return self.getProxyUrl() + '&url=' + quote(url, safe='')
        except Exception: return url

    def _image_mime(self, content):
        if content.startswith(b'\xff\xd8\xff'): return 'image/jpeg'
        if content.startswith(b'\x89PNG\r\n\x1a\n'): return 'image/png'
        if content.startswith((b'GIF87a', b'GIF89a')): return 'image/gif'
        if len(content) >= 12 and content[:4] == b'RIFF' and content[8:12] == b'WEBP': return 'image/webp'
        return ''

    def _decode_image_text(self, text):
        chars = [c for c in str(text or '') if c in self.IMAGE_ALPHABET]
        output = bytearray()
        for pos in range(0, len(chars), 4):
            block = chars[pos:pos + 4]
            if len(block) < 2: break
            values = [self.IMAGE_ALPHABET.find(c) for c in block]
            a, b = values[0], values[1]
            output.append(((a << 2) | (b >> 4)) & 255)
            if len(values) > 2:
                c = values[2]
                output.append((((b & 15) << 4) | (c >> 2)) & 255)
                if len(values) > 3:
                    output.append((((c & 3) << 6) | values[3]) & 255)
        raw = bytes(output)
        if b'base64,' not in raw: return raw
        payload = raw.split(b'base64,', 1)[1].strip()
        try: return base64.b64decode(payload + b'=' * (-len(payload) % 4))
        except Exception: return b''
    def _proxy_image(self, raw_url):
        if not raw_url:
            return [404, 'text/plain', b'Empty URL']
        try:
            resp = self.session.get(raw_url, headers={
                'User-Agent': self.UA, 'Referer': self.host + '/home'
            }, timeout=15, verify=False)
            if resp.status_code != 200:
                return [resp.status_code, 'text/plain', b'Image request failed']
            content, mime = resp.content, self._image_mime(resp.content)
            if not mime:
                content = self._decode_image_text(resp.text)
                mime = self._image_mime(content)
            if not mime:
                return [422, 'text/plain', b'Invalid image payload']
            return [200, mime, content]
        except Exception:
            return [500, 'text/plain', b'Image proxy failed']

    def proxy(self, params):
        return self.localProxy(params)
    def _image_urls(self, item):
        result, seen = [], set()
        for att in item.get('attachments') or []:
            if not isinstance(att, dict) or att.get('category') != 'images':
                continue
            url = self._fix_url(att.get('remoteUrl') or att.get('url'))
            if not url or url in seen:
                continue
            seen.add(url)
            result.append(url)
        return result

    def _first_image(self, item):
        for att in item.get('attachments') or []:
            if not isinstance(att, dict): continue
            if att.get('category') == 'images' and att.get('remoteUrl'):
                return self._image_proxy(att['remoteUrl'])
            if att.get('coverUrl'): return self._image_proxy(att['coverUrl'])
        for key in ('cover', 'coverUrl', 'pic', 'thumb'):
            if item.get(key): return self._image_proxy(item[key])
        return ''

    def _items(self, items):
        result, seen = [], set()
        for item in items if isinstance(items, list) else []:
            if not isinstance(item, dict): continue
            topic_id = str(item.get('topicId') or item.get('id') or '')
            if not topic_id or topic_id in seen: continue
            seen.add(topic_id)
            node = item.get('node') if isinstance(item.get('node'), dict) else {}
            video = item.get('hasVideo') or any(isinstance(a, dict) and a.get('category') == 'video'
                                                for a in item.get('attachments') or [])
            pictures = item.get('hasPic') or any(isinstance(a, dict) and a.get('category') == 'images'
                                                 for a in item.get('attachments') or [])
            media = '图文视频' if video and pictures else ('视频' if video else ('图片' if pictures else ''))
            remark = str(node.get('name') or '')
            if media:
                remark = (media + ' · ' + remark).strip(' ·')
            result.append({'vod_id': topic_id, 'vod_name': str(item.get('title') or '海角帖子'),
                           'vod_pic': self._first_image(item), 'vod_remarks': remark})
        return result

    def _page_result(self, data, page):
        if isinstance(data, list): items, info = data, {}
        elif isinstance(data, dict):
            items = data.get('results') or data.get('topics') or data.get('list') or []
            info = data.get('page') if isinstance(data.get('page'), dict) else {}
        else: items, info = [], {}
        limit, total = int(info.get('limit') or 20), int(info.get('total') or len(items))
        pagecount = max(1, (total + limit - 1) // limit) if total else page
        return {'list': self._items(items), 'page': page, 'pagecount': pagecount,
                'limit': limit, 'total': total}

    def homeContent(self, filter=False): return {'class': self.classes, 'filters': self.filters}
    def getHomeContent(self, filter=False): return self.homeContent(filter)

    def homeVideoContent(self):
        obj = self._json('GET', '/api/topic/hot/topics', params={'page': 1})
        return {'list': self._page_result(self._data(obj), 1)['list']}

    def categoryContent(self, tid, pg, filter=False, extend=None):
        page = int(pg) if str(pg).isdigit() else 1
        if str(tid).startswith('search:'):
            obj = self._json('GET', '/api/topic/searchV2', params={
                'key': str(tid)[7:], 'node_id': 0, 'page': page})
        elif str(tid) == 'hot':
            obj = self._json('GET', '/api/topic/hot/topics', params={'page': page})
        else:
            obj = self._json('GET', '/api/topic/node/topics', params={'nodeId': str(tid), 'page': page})
        return self._page_result(self._data(obj), page)

    def _plain_text(self, html):
        text = re.sub(r'<(?:img|video)\b[^>]*>', '', str(html or ''), flags=re.I)
        text = re.sub(r'<br\s*/?>|</p\s*>', '\n', text, flags=re.I)
        text = re.sub(r'<[^>]+>', '', text)
        return re.sub(r'\n{3,}', '\n\n', unescape(text)).strip()

    def _detail(self, topic_id):
        key = str(topic_id)
        cached = self._detail_cache.get(key)
        if isinstance(cached, tuple) and time.time() - cached[0] < 120:
            return cached[1]
        obj = self._json('GET', '/api/topic/' + quote(key),
                         referer=self.host + '/post/details?pid=' + key)
        data = self._data(obj)
        if isinstance(data, dict):
            self._detail_cache[key] = (time.time(), data)
            if len(self._detail_cache) > 12:
                oldest = min(self._detail_cache, key=lambda x: self._detail_cache[x][0])
                self._detail_cache.pop(oldest, None)
            return data
        return {}

    def detailContent(self, ids):
        if not ids: return {'list': []}
        topic_id, data = str(ids[0]), self._detail(ids[0])
        if not data: return {'list': []}
        videos = [a for a in data.get('attachments') or [] if isinstance(a, dict)
                  and a.get('category') == 'video' and a.get('id')]
        play_from, play_urls = [], []
        images = self._image_urls(data)
        has_preview = False
        for video in videos:
            aid = str(video['id'])
            preview = str(video.get('remoteUrl') or '').strip()
            if not preview:
                preview = self._preview_url(topic_id, video)
            if preview:
                # 详情字段为空时，按网页播放器真实 POST 接口恢复匿名试看。
                has_preview = True
                play_from.append('匿名预览')
                play_urls.append('预览$' + '|'.join((topic_id, aid, 'preview', preview)))
            if self.user_token and self.user_id:
                lines = self._data(self._json('GET', '/api/topic/att/' + aid))
                if isinstance(lines, list):
                    for index, line in enumerate(lines):
                        if not isinstance(line, dict):
                            continue
                        code = 'normal1' if index == 0 else ('normal2' if index == 1 else 'vip')
                        name = str(line.get('name') or '线路%d' % (index + 1))
                        if name in play_from:
                            name += str(len(play_from) + 1)
                        play_from.append(name)
                        play_urls.append('正片$' + '|'.join((topic_id, aid, code)))
            elif not preview:
                # 收费视频未购买时会保留 video 附件 ID，但隐藏 remoteUrl。
                # 保留受限线路用于表达真实媒体类型，点击时由 playerContent 明确提示授权。
                play_from.append('视频需授权')
                play_urls.append('正片$' + '|'.join((topic_id, aid, 'normal1')))

        if images:
            play_from.append('图片')
            play_urls.append('浏览%d张$images|%s' % (len(images), topic_id))

        node = data.get('node') if isinstance(data.get('node'), dict) else {}
        user = data.get('user') if isinstance(data.get('user'), dict) else {}
        tags = [str(x.get('tagName')) for x in data.get('tags') or [] if isinstance(x, dict) and x.get('tagName')]
        remark = ' / '.join(tags) or str(node.get('name') or '')
        if videos and not self.user_token:
            access = '匿名可预览 · 正片需账号授权' if has_preview else '视频需购买或账号授权'
            remark = (access + ' · ' + remark).strip(' ·')
        vod = {'vod_id': topic_id, 'vod_name': str(data.get('title') or '海角帖子'),
               'vod_pic': self._first_image(data), 'type_name': str(node.get('name') or '海角社区'),
               'vod_remarks': remark, 'vod_actor': str(user.get('nickname') or ''), 'vod_director': '',
               'vod_content': self._plain_text(data.get('content') or data.get('liteContent')),
               'vod_play_from': '$$$'.join(play_from), 'vod_play_url': '$$$'.join(play_urls)}
        return {'list': [vod]}

    def searchContent(self, key, quick=False, pg='1'):
        page = int(pg) if str(pg).isdigit() else 1
        obj = self._json('GET', '/api/topic/searchV2', params={
            'key': str(key), 'node_id': 0, 'page': page})
        return {'list': self._page_result(self._data(obj), page)['list']}

    def playerContent(self, flag, play_id, vipFlags=None):
        value = str(play_id or '').strip()
        if value.startswith('images|'):
            topic_id = value.split('|', 1)[1].strip()
            images = self._image_urls(self._detail(topic_id)) if topic_id else []
            if not images:
                return {'parse': 0, 'jx': 0, 'url': '', 'msg': '该帖子没有可浏览图片'}
            pictures = [self._image_proxy(url) for url in images]
            pictures = [url for url in pictures if url]
            return {'parse': 0, 'jx': 0, 'playUrl': '',
                    'url': 'pics://' + '&&'.join(pictures), 'header': {}}
        parts = value.split('|', 3)
        if value.startswith(('http://', 'https://')):
            # 壳端可能把预览直链当普通地址传入；站内视频 CDN 一律不裸出，
            # 否则 EXO 直连 CDN 会拿到不可解析内容（3001/3002）。
            if '/hjstore/' not in value:
                return {'parse': 0, 'jx': 0, 'url': value, 'header': {'User-Agent': self.UA}}
            preview = value
        elif len(parts) == 4 and parts[2] == 'preview':
            preview = self._fix_url(parts[3])
        else:
            preview = ''
        if preview:
            if not preview:
                return {'parse': 0, 'jx': 0, 'url': '', 'msg': '匿名预览地址为空'}
            # 先构造 ts5 候选并探测 ts5 本身；握手失败时回退原始 ts10 地址。
            candidate = re.sub(r'://ts(?:\d+)?\.', '://ts5.', preview, count=1, flags=re.I)
            try:
                host = re.match(r'https?://[^/]+', candidate, re.I).group(0)
                probe = self.session.get(host + '/favicon.ico', headers={'User-Agent': self.UA},
                                         timeout=(4, 6), verify=False, allow_redirects=False)
                reachable = probe.status_code < 500
            except Exception:
                reachable = False
            preview = candidate if reachable else preview
            proxy = self.getProxyUrl()
            if proxy:
                preview = proxy + '&type=preview_m3u8&url=' + quote(preview, safe='')
            return {'parse': 0, 'jx': 0, 'url': preview,
                    'header': {'User-Agent': self.UA}}
        if len(parts) != 3 or not all(parts[:2]):
            return {'parse': 0, 'jx': 0, 'url': '', 'msg': '播放参数无效'}
        topic_id, attachment_id, line = parts
        if not self.user_token or not self.user_id:
            message = ('该视频未公开匿名预览，需购买或登录已获授权账号'
                       if str(flag or '') == '视频需授权'
                       else '该线路是授权正片；未登录时请选择“匿名预览”')
            return {'parse': 0, 'jx': 0, 'url': '', 'msg': message}
        payload = {'id': int(attachment_id), 'resource_id': int(topic_id),
                   'resource_type': 'topic', 'line': line}
        obj = self._json('POST', '/api/attachment', data=payload,
                         referer=self.host + '/post/details?pid=' + topic_id)
        data = self._data(obj)
        media = str(data.get('remoteUrl') or '') if isinstance(data, dict) else ''
        if not media:
            message = str(obj.get('message') or '当前账号未获该视频播放授权') if isinstance(obj, dict) else '播放接口失败'
            return {'parse': 0, 'jx': 0, 'url': '', 'msg': message}
        return {'parse': 0, 'jx': 0, 'url': self._fix_url(media),
                'header': {'User-Agent': self.UA}}

    def _proxy_url(self, raw_url):
        try:
            return self.getProxyUrl() + '&type=media&url=' + quote(str(raw_url), safe='')
        except Exception:
            return raw_url

    def localProxy(self, params):
        params = params or {}
        proxy_type = str(params.get('type') or '').strip()
        source = unquote(str(params.get('url') or '')).strip()
        if proxy_type == 'media':
            # KEY/TS 分片由壳端 EXO 经本地代理转发，绕开壳端直连 CDN 失败的问题。
            try:
                response = self.session.get(source, headers={'User-Agent': self.UA},
                                            timeout=25, verify=False)
                # CDN 对 TS 返回 text/vnd.trolltech.linguist 等错误 MIME，会触发 EXO 3001；
                # 按资源类型强制返回正确 MIME。
                lower = source.lower()
                filename = lower.rsplit('/', 1)[-1].split('?')[0]
                content = response.content
                mime = response.headers.get('Content-Type', 'application/octet-stream')
                if filename.endswith('.ts'):
                    mime = 'video/mp2t'
                elif filename.endswith('.key'):
                    # .key 是 XOR 混淆的：真实KEY = enc ^ 种子前16字节；
                    # 种子 = 同目录 .jpg（base64 文本），由清单重写时附在 &seed= 上。
                    mime = 'application/octet-stream'
                    seed = unquote(str(params.get('seed') or '')).strip()
                    if seed:
                        try:
                            sresp = self.session.get(seed, headers={'User-Agent': self.UA},
                                                     timeout=15, verify=False)
                            blob = base64.b64decode(sresp.text.strip())
                            content = bytes(a ^ b for a, b in zip(content, blob[:16]))
                        except Exception as e:
                            try: self.log('海角KEY解密失败: %s' % e)
                            except Exception: pass
                return [response.status_code, mime, content]
            except Exception as e:
                try: self.log('海角媒体转发失败: %s | %s' % (source[:150], e))
                except Exception: pass
                return [502, 'text/plain', b'Media fetch failed']
        if proxy_type != 'preview_m3u8':
            return self._proxy_image(source)
        if not source.startswith(('http://', 'https://')):
            return [400, 'text/plain', b'Invalid URL']
        try:
            response = self.session.get(source, headers={'User-Agent': self.UA},
                                        timeout=15, verify=False)
            response.raise_for_status()
            text = response.text
            if '#EXTM3U' not in text[:256]:
                return [502, 'text/plain', b'Invalid m3u8']
            base = source.rsplit('/', 1)[0] + '/'

            # 预览清单名不能直接删除 _preview；完整清单名来自首个媒体分片前缀。
            # 例如 13813945TFJI9xdG_i0.ts -> 13813945TFJI9xdG_i.m3u8。
            if re.search(r'_preview\.m3u8(?:$|[?#])', source, re.I):
                first_media = next((x.strip() for x in text.splitlines()
                                    if x.strip() and not x.lstrip().startswith('#')), '')
                media_name = first_media.split('?', 1)[0].rsplit('/', 1)[-1]
                match = re.match(r'(.+?)(\d+)(\.[^.]+)$', media_name)
                if match:
                    full_url = urljoin(base, match.group(1) + '.m3u8')
                    full_resp = self.session.get(full_url, headers={'User-Agent': self.UA},
                                                 timeout=15, verify=False)
                    if full_resp.status_code == 200 and '#EXTM3U' in full_resp.text[:256]:
                        source, text = full_url, full_resp.text
                        base = full_url.rsplit('/', 1)[0] + '/'

            # 种子文件：与最终清单同目录，清单名去掉 _preview 后换 .jpg。
            # 例如 531642_i_preview.m3u8 -> 531642_i_preview.jpg（与网页端一致）。
            manifest_name = source.rsplit('/', 1)[-1].split('?')[0]
            seed_name = re.sub(r'\.m3u8$', '.jpg', manifest_name, flags=re.I)
            seed_url = base + seed_name

            def rewrite_uri(match):
                target = urljoin(base, match.group(1))
                proxied = self._proxy_url(target)
                if '.key' in target.lower().rsplit('/', 1)[-1]:
                    proxied += '&seed=' + quote(seed_url, safe='')
                return 'URI="' + proxied + '"'

            text = re.sub(r'URI="([^"]+)"', rewrite_uri, text, flags=re.I)
            lines = []
            for line in text.splitlines():
                value = line.strip()
                if value and not value.startswith('#'):
                    lines.append(self._proxy_url(urljoin(base, value)))
                else:
                    lines.append(line)
            body = ('\n'.join(lines) + '\n').encode('utf-8')
            return [200, 'application/vnd.apple.mpegurl', body]
        except Exception as e:
            try:
                self.log('海角预览清单重写失败: %s' % e)
            except Exception:
                pass
            return [502, 'text/plain', b'Preview m3u8 rewrite failed']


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
# 模块：XiaoMaMuGouSpider（由 tvtool 合并，来源：小马xmg）
# ======================================================================

try:
    import html as _html
except Exception:
    _html = None
try:
    import gzip
except Exception:
    gzip = None
try:
    from urllib.parse import quote
except Exception:
    quote = None
try:
    import re
except Exception:
    re = None
try:
    import ssl
except Exception:
    ssl = None
try:
    from urllib.parse import unquote
except Exception:
    unquote = None
try:
    import urllib.error
except Exception:
    urllib = None


def x1_detect_image_mime(data) -> str:
    if not data:
        return "application/octet-stream"
    if data[:2] == b"\xff\xd8":
        return "image/jpeg"
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return "image/png"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "image/webp"
    if data[:4] in (b"GIF8",):
        return "image/gif"
    return "application/octet-stream"


def x1_build_default_filters() -> list:
    return [
        {"key": "sort", "name": "排序",
         "value": [{"n": "最新", "v": "latest"}, {"n": "最热", "v": "hot"}]},
    ]


x1_HOST = "https://722977.xmamgou103.buzz"


x1_BASE = "/xmmg"


x1_UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
       "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")


x1_CATS = [
    ("30", "高清精品视频1区"), ("49", "精品推荐"), ("62", "乱伦实录"),
    ("77", "国产精品"), ("63", "换脸明星"), ("54", "偷拍自拍"),
    ("55", "网曝流出"), ("57", "国产探花"), ("56", "同性恋"),
    ("51", "欧美精品"), ("50", "直播做爱"), ("61", "麻豆诱惑"),
    ("60", "制服诱惑"), ("58", "人妻熟女"), ("59", "SM调教"),
    ("92", "高清精品视频2区"), ("94", "网曝黑料"), ("95", "国产视频"),
    ("96", "国产主播"), ("97", "国产传媒"), ("98", "女同性恋"),
    ("99", "网红头条"), ("100", "明星换脸"), ("101", "抖阴视频"),
    ("102", "激情动漫"), ("103", "SM调教"), ("104", "韩国主播"),
    ("105", "VR视角"), ("106", "人妖系列"), ("114", "伦理三级"),
    ("107", "中文字幕"), ("108", "日本有码"), ("116", "AV解说"),
    ("109", "日本无码"), ("110", "欧美无码"), ("115", "制服诱惑"),
    ("111", "女优明星"), ("112", "强奸乱伦"), ("113", "萝莉少女"),("29", "高清精品视频3区"),
    ("65", "传媒出品"), ("67", "自拍短视频"), ("66", "探花约炮"),
    ("64", "主播做爱"), ("73", "黑料网爆"), ("76", "AI换脸"),
    ("75", "调教SM"), ("71", "男同性恋"), ("74", "高清做爱"),
    ("70", "女同性恋"), ("68", "欧美精品"), ("69", "动漫"),
]


class XiaoMaMuGouSpider(_BaseSpider):
    def init(self, extend=""):
        self._proxy = ""
        try:
            self._proxy = self.getProxyUrl() or ""
        except Exception:
            pass

    def getName(self):
        return "小马X母狗"

    # ---- 网络 ----
    def _get(self, url, timeout=15):
        req = urllib.request.Request(url, headers={
            "User-Agent": x1_UA,
            "Referer": x1_HOST + x1_BASE + "/",
            "Accept": "text/html,application/xhtml+xml",
            # 必须显式要 gzip：不带 Accept-Encoding 时缓存层会回乱码流
            "Accept-Encoding": "gzip",
            "Accept-Language": "zh-CN,zh;q=0.9",
        })
        ctx = ssl._create_unverified_context()
        try:
            r = urllib.request.urlopen(req, timeout=timeout, context=ctx)
            raw = r.read()
            # 本站部分页面（分类页）直接回 gzip 流，需手动解压
            if raw[:2] == b"\x1f\x8b":
                try:
                    raw = gzip.decompress(raw)
                except Exception:
                    pass
            try:
                return raw.decode("utf-8")
            except Exception:
                return raw.decode("gbk", "ignore")
        except Exception:
            return ""

    # ---- 解析 ----
    def _parse_cards(self, html):
        videos = []
        seen = set()
        # 卡片：<a class="thumbnail" href=".../detail/id/{vid}.html">
        #   <img data-original="{cover}"> ... <h5><a>{title}</a></h5>
        pat = re.compile(
            r'<a class="thumbnail" href="(/xmmg/index\.php/vod/detail/id/(\d+)\.html)"[^>]*>'
            r'\s*<img[^>]*data-original="([^"]+)"[^>]*>'
            r'.*?<h5><a[^>]*>(.*?)</a></h5>',
            re.S)
        for m in pat.finditer(html):
            vid = m.group(2)
            if vid in seen:
                continue
            seen.add(vid)
            cover = m.group(3).strip()
            title = _html.unescape(
                re.sub(r"<[^>]+>", "", m.group(4)).strip())
            if not title:
                continue
            videos.append({"vod_id": vid, "vod_name": title,
                           "vod_pic": cover, "vod_remarks": ""})
        return videos

    def _page(self, url, pg=1):
        html = self._get(url)
        videos = self._parse_cards(html)
        total_pg = pg
        for mp in re.findall(r"/page/(\d+)\.html", html):
            try:
                total_pg = max(total_pg, int(mp))
            except Exception:
                pass
        return {"list": videos, "page": pg,
                "pagecount": total_pg, "limit": len(videos) or 30,
                "total": 999999}

    # ---- 标准接口 ----
    def homeContent(self, filter):
        cats = [{"type_id": tid, "type_name": name}
                for tid, name in x1_CATS]
        filters = {tid: x1_build_default_filters() for tid, _ in x1_CATS}
        return {"class": cats, "filters": filters}

    def homeVideoContent(self):
        html = self._get(x1_HOST + x1_BASE + "/")
        videos = self._parse_cards(html)[:20]
        return {"list": videos}

    def categoryContent(self, cid, pg, filter, extend):
        pg = int(pg or 1)
        if pg <= 1:
            url = "%s%s/index.php/vod/type/id/%s.html" % (x1_HOST, x1_BASE, cid)
        else:
            url = "%s%s/index.php/vod/type/id/%s/page/%d.html" % (
                x1_HOST, x1_BASE, cid, pg)
        return self._page(url, pg)

    def detailContent(self, ids):
        vid = ids[0] if isinstance(ids, list) else ids
        html = self._get(
            "%s%s/index.php/vod/detail/id/%s.html" % (x1_HOST, x1_BASE, vid))
        if not html:
            return {"list": []}
        title = ""
        m = re.search(r"<title>([^<]+)</title>", html)
        if m:
            title = _html.unescape(m.group(1).strip())
            title = re.sub(r"剧情介绍--.*$", "", title).strip()
        desc = ""
        m2 = re.search(
            r'<meta[^>]*name="description"[^>]*content="([^"]*)"', html)
        if m2:
            desc = _html.unescape(m2.group(1).strip())
            desc = re.sub(r"_小马X母狗$", "", desc)
        cover = ""
        m4 = re.search(
            r'<meta[^>]*property="og:image"[^>]*content="([^"]+)"', html)
        if m4:
            cover = m4.group(1).strip()
        if not cover:
            m5 = re.search(r'data-original="(https?://[^"]+upload/vod[^"]+)"',
                            html)
            if m5:
                cover = m5.group(1)
        # 播放列表：/xmmg/index.php/vod/play/id/{vid}/sid/{sid}/nid/{nid}.html
        eps = []
        seen = set()
        for me in re.finditer(
                r'href="(/xmmg/index\.php/vod/play/id/(\d+)/sid/(\d+)/nid/(\d+)\.html)"',
                html):
            key = (me.group(3), me.group(4))
            if key in seen:
                continue
            seen.add(key)
            eps.append("第%s集$%s|%s|%s" % (
                me.group(4), vid, me.group(3), me.group(4)))
        if not eps:
            eps = ["正片$%s|1|1" % vid]
        vod = {"vod_id": str(vid), "vod_name": title, "vod_pic": cover,
               "vod_content": desc, "type_name": "",
               "vod_play_from": "小马X母狗",
               "vod_play_url": "#".join(eps)}
        return {"list": [vod]}

    def searchContent(self, key, quick, pg="1"):
        return self.searchContentPage(key, quick, pg)

    def searchContentPage(self, key, quick, pg="1"):
        pg = int(pg or 1)
        url = "%s%s/index.php/vod/search.html?wd=%s" % (
            x1_HOST, x1_BASE, quote(key))
        if pg > 1:
            url += "&page=%d" % pg
        return self._page(url, pg)

    def playerContent(self, flag, id, vipFlags):
        # id 形如 "352534|1|1" (vid|sid|nid)
        parts = id.split("|")
        vid = parts[0]
        sid = parts[1] if len(parts) > 1 else "1"
        nid = parts[2] if len(parts) > 2 else "1"
        html = self._get(
            "%s%s/index.php/vod/play/id/%s/sid/%s/nid/%s.html" % (
                x1_HOST, x1_BASE, vid, sid, nid))
        url = ""
        if html:
            # 优先 player_aaaa JSON "url" 字段（含 \/ 转义），再找裸 m3u8
            m = re.search(
                r'"url"\s*:\s*"((?:https?:)?\\?/\\?/[^"]+?\.m3u8[^"]*)"', html)
            if m:
                url = m.group(1).replace("\\/", "/")
            if not url:
                m2 = re.search(
                    r'(https?://[^\s"\']+\.m3u8[^\s"\']*)', html)
                if m2:
                    url = m2.group(1)
        return {"parse": 0, "url": url,
                "header": {"Referer": x1_HOST + x1_BASE + "/",
                           "User-Agent": x1_UA}}

    def isVideoFormat(self, url):
        url = (url or "").lower()
        return any(url.endswith(x) for x in
                   (".m3u8", ".mp4", ".flv", ".ts", ".mkv"))

    def manualVideoCheck(self):
        return {"parse": 0}

    def localProxy(self, params):
        try:
            action = params.get("action") or params.get("do") or ""
        except Exception:
            action = ""
        if action != "img":
            return [404, "text/plain", b"unsupported"]
        url = params.get("url") or ""
        try:
            if not url.startswith("http"):
                url = unquote(url)
        except Exception:
            pass
        try:
            req = urllib.request.Request(url, headers={
                "User-Agent": x1_UA, "Referer": x1_HOST + x1_BASE + "/",
                "Accept": "image/*", "Accept-Encoding": "gzip"})
            ctx = ssl._create_unverified_context()
            r = urllib.request.urlopen(req, timeout=15, context=ctx)
            data = r.read()
            if data[:2] == b"\x1f\x8b":
                try:
                    data = gzip.decompress(data)
                except Exception:
                    pass
            return [200, x1_detect_image_mime(data), data]
        except Exception:
            return [404, "text/plain", b"fetch failed"]


# ======================================================================
# 模块：TlSpider（由 tvtool 合并，来源：富强文明）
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
    from curl_cffi import requests as curl_requests
except Exception:
    curl_requests = _REQ_SHIM
try:
    import json
except Exception:
    json = None
try:
    from Crypto.Util.Padding import unpad
except Exception:
    unpad = _pure_unpad
try:
    import urllib.parse
except Exception:
    urllib = None


tl_HAS_CURL_CFFI = True


tl_AES_KEY = b'0123456789abcdef'


tl_AES_IV = b'abcdef0123456789'


def tl_decrypt_utf8(encrypted):
    """AES decrypt + 双层Base64 → UTF-8 (对应 decryptData_Utf8)"""
    if not encrypted:
        return ""
    try:
        first = base64.b64decode(encrypted).decode('utf-8', errors='replace')
        ct = base64.b64decode(first)
        cipher = AES.new(tl_AES_KEY, AES.MODE_CBC, tl_AES_IV)
        pt = unpad(cipher.decrypt(ct), 16)
        return pt.decode('utf-8', errors='replace')
    except Exception:
        return ""


def tl_decrypt_base64(encrypted):
    """AES decrypt + 双层Base64 → Base64 → UTF-8 (对应 decryptData_Base64)"""
    if not encrypted:
        return ""
    try:
        first = base64.b64decode(encrypted).decode('utf-8', errors='replace')
        ct = base64.b64decode(first)
        cipher = AES.new(tl_AES_KEY, AES.MODE_CBC, tl_AES_IV)
        pt = unpad(cipher.decrypt(ct), 16)
        b64_result = pt.decode('utf-8', errors='replace')
        try:
            return base64.b64decode(b64_result).decode('utf-8', errors='replace')
        except Exception:
            return b64_result
    except Exception:
        return ""


tl_MINOR_KEYWORDS = ['萝莉', '幼女', '少女', '童', 'teen', 'loli', 'schoolgirl', '未成年']


def tl_is_minor(text):
    if not text:
        return False
    t = text.lower()
    return any(kw.lower() in t for kw in tl_MINOR_KEYWORDS)


tl_CATEGORIES = [
    {"type_id": "20", "type_name": "日本有码"},
    {"type_id": "21", "type_name": "日本无码"},
    {"type_id": "22", "type_name": "国产精品"},
    {"type_id": "23", "type_name": "欧美视频"},
    {"type_id": "130", "type_name": "精品传媒"},
    {"type_id": "131", "type_name": "3D动漫"},
]


class TlSpider(_BaseSpider):
    def __init__(self):
        super().__init__()
        self.siteUrl = "https://tl2ruixing.361030.xyz"
        self.rawSite = "https://tl2ruixing.361030.xyz"
        self.HOST = self.siteUrl
        self._base_path = "/富强文明"
        self._session = None

    def init(self, extend=""):
        if extend and isinstance(extend, str):
            try:
                self.extend = json.loads(extend)
            except Exception:
                self.extend = {}
        elif isinstance(extend, dict):
            self.extend = extend
        else:
            self.extend = {}
        if self.extend.get("siteUrl"):
            self.siteUrl = self.extend["siteUrl"]
            self.HOST = self.siteUrl
        if self.extend.get("proxy"):
            self.siteUrl = self.extend["proxy"]
            self.HOST = self.siteUrl

    # ==================== HTTP ====================
    def _get_session(self):
        if self._session is None:
            if tl_HAS_CURL_CFFI:
                self._session = curl_requests.Session(impersonate="chrome131")
            else:
                import requests as req_lib
                self._session = req_lib.Session()
                self._session.headers.update({
                    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
                })
        return self._session

    def _fetch(self, url, timeout=15):
        session = self._get_session()
        try:
            resp = session.get(url, timeout=timeout, allow_redirects=True)
            if resp.status_code == 200:
                return resp.text
        except Exception:
            pass
        return ""

    def _fetch_json(self, url, timeout=15):
        text = self._fetch(url, timeout)
        if text:
            try:
                return json.loads(text)
            except Exception:
                pass
        return {}

    def _abs_url(self, url):
        if not url:
            return ""
        if url.startswith("http"):
            return url
        if url.startswith("//"):
            return "https:" + url
        if url.startswith("/"):
            return self.siteUrl + url
        return self.siteUrl + "/" + url

    # ==================== 解析API视频列表 ====================
    def _parse_api_videos(self, data_list):
        vod_list = []
        for item in data_list:
            vod_id = tl_decrypt_utf8(item.get('id', ''))
            vod_name = tl_decrypt_base64(item.get('title', ''))
            vod_pic = tl_decrypt_utf8(item.get('img', ''))
            if not vod_id or not vod_name:
                continue
            if tl_is_minor(vod_name):
                continue
            vod_list.append({
                "vod_id": vod_id,
                "vod_name": vod_name,
                "vod_pic": self._abs_url(vod_pic),
                "vod_remarks": "",
            })
        return vod_list

    # ==================== 1. homeContent ====================
    def homeContent(self, *args):
        result = {}
        classes = [{"type_id": c["type_id"], "type_name": c["type_name"]} for c in tl_CATEGORIES]
        result["class"] = classes
        filters = {}
        for c in tl_CATEGORIES:
            filters[c["type_id"]] = []
        result["filters"] = filters
        # 推荐视频用rand_api
        data = self._fetch_json(f"{self.siteUrl}{self._base_path}/rand_api.php")
        result["list"] = self._parse_api_videos(data.get('data', []))
        return result

    # ==================== 2. categoryContent ====================
    def categoryContent(self, tid, page=1, *args):
        result = {}
        page = int(page)
        data = self._fetch_json(
            f"{self.siteUrl}{self._base_path}/index_api.php?tid={tid}&page={page}&sort=0"
        )
        vod_list = self._parse_api_videos(data.get('data', []))
        pagination = data.get('pagination', {})
        total = int(pagination.get('total', 0))
        per_page = int(pagination.get('per_page', 20))
        pagecount = (total + per_page - 1) // per_page if total > 0 else 999
        result["page"] = page
        result["pagecount"] = pagecount
        result["limit"] = per_page
        result["total"] = total
        result["list"] = vod_list
        return result

    # ==================== 3. detailContent ====================
    def detailContent(self, ids, *args):
        result = {}
        vod_list = []
        if isinstance(ids, str):
            ids = [ids]
        for vod_id in ids:
            if not vod_id:
                continue
            data = self._fetch_json(f"{self.siteUrl}{self._base_path}/v_api.php?i={vod_id}")
            if not data or 'data' not in data or not data['data']:
                continue
            item = data['data'][0]
            vod_name = tl_decrypt_base64(item.get('title', ''))
            vod_pic = tl_decrypt_utf8(item.get('img', ''))
            v_url = tl_decrypt_utf8(item.get('v_url', ''))
            if tl_is_minor(vod_name):
                continue
            # v_url格式: "第1集$https://...m3u8"
            vod_play_from = "HD高清"
            vod_play_url = v_url if v_url else ""
            # 如果v_url不含$，手动加前缀
            if vod_play_url and '$' not in vod_play_url:
                vod_play_url = f"第1集${vod_play_url}"
            vod_list.append({
                "vod_id": vod_id,
                "vod_name": vod_name,
                "vod_pic": self._abs_url(vod_pic),
                "vod_play_from": vod_play_from,
                "vod_play_url": vod_play_url,
            })
        result["list"] = vod_list
        return result

    # ==================== 4. playerContent ====================
    def playerContent(self, flag, id, vipFlags=None, *args):
        result = {}
        # id是m3u8直链 (从v_url解析)
        play_url = id if id.startswith("http") else self._abs_url(id)
        result["parse"] = 0
        result["jx"] = 0
        result["url"] = play_url
        result["header"] = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
            "Referer": self.rawSite + "/",
            "Origin": self.rawSite,
        }
        return result

    # ==================== 5. searchContent ====================
    def searchContent(self, key, page=1, *args):
        result = {}
        page = int(page)
        key_enc = urllib.parse.quote(key)
        data = self._fetch_json(
            f"{self.siteUrl}{self._base_path}/s_api.php?q={key_enc}&page={page}&sort=0"
        )
        vod_list = self._parse_api_videos(data.get('data', []))
        pagination = data.get('pagination', {})
        total = int(pagination.get('total', 0))
        per_page = int(pagination.get('per_page', 20))
        pagecount = (total + per_page - 1) // per_page if total > 0 else 99
        result["page"] = page
        result["pagecount"] = pagecount
        result["limit"] = per_page
        result["total"] = total
        result["list"] = vod_list
        return result

    # ==================== 6. localProxy ====================
    def localProxy(self, param):
        try:
            if isinstance(param, str):
                params = urllib.parse.parse_qs(param)
            else:
                params = param or {}
            url = params.get("url", [""])[0] if isinstance(params, dict) else ""
            if not url:
                return [404, "text/plain", ""]
            html = self._fetch(url, timeout=10)
            if not html:
                return [404, "text/plain", "fetch failed"]
            cleaned = self._clean_m3u8(html, url)
            return [200, "application/vnd.apple.mpegurl", cleaned]
        except Exception:
            return [404, "text/plain", ""]

    def _clean_m3u8(self, content, base_url=""):
        lines = content.split("\n")
        cleaned = []
        for line in lines:
            line = line.strip()
            if not line:
                continue
            if self._is_ad_segment(line):
                continue
            if line.startswith("#EXT-X-MEDIA-SEQUENCE"):
                cleaned.append("#EXT-X-MEDIA-SEQUENCE:0")
                continue
            cleaned.append(line)
        return "\n".join(cleaned)

    def _is_ad_segment(self, line):
        if not line or line.startswith("#"):
            return False
        ad_keywords = ["ad", "gg", "adv", "preroll", "片头", "广告"]
        return any(kw in line.lower() for kw in ad_keywords)

    # ==================== 7. 其他接口 ====================
    def isVideoFormat(self, url):
        return any(url.endswith(ext) for ext in [".m3u8", ".mp4", ".mkv", ".avi", ".flv", ".ts"])

    def manualVideoCheck(self):
        return False

    def getDependence(self):
        return "富强文明 Spider loaded"

    def getName(self):
        return "富强文明"

    def destroy(self):
        self._session = None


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
# 模块：K912Spider（由 tvtool 合并，来源：91成人）
# ======================================================================

try:
    from curl_cffi import requests as curl_requests
except Exception:
    curl_requests = _REQ_SHIM
try:
    import json
except Exception:
    json = None
try:
    import re
except Exception:
    re = None
try:
    import urllib.parse
except Exception:
    urllib = None


K912_HAS_CURL_CFFI = True


K912_MINOR_KEYWORDS = ['萝莉', '幼女', '少女', '童', 'teen', 'loli', 'schoolgirl', '未成年']


def K912_is_minor(text):
    if not text:
        return False
    t = text.lower()
    return any(kw.lower() in t for kw in K912_MINOR_KEYWORDS)


K912_CATEGORIES = [
    {"type_id": "1", "type_name": "日本有码"},
    {"type_id": "2", "type_name": "国产传媒"},
    {"type_id": "5", "type_name": "日本无码"},
    {"type_id": "7", "type_name": "日本巨乳"},
    {"type_id": "9", "type_name": "制服诱惑"},
    {"type_id": "13", "type_name": "中文字幕"},
    {"type_id": "17", "type_name": "国产精品"},
    {"type_id": "30", "type_name": "欧美"},
    {"type_id": "32", "type_name": "巨乳无码"},
    {"type_id": "34", "type_name": "人妻无码"},
    {"type_id": "35", "type_name": "制服无码"},
    {"type_id": "38", "type_name": "麻豆合集"},
    {"type_id": "51", "type_name": "日本有码"},
    {"type_id": "58", "type_name": "日本口爆"},
    {"type_id": "84", "type_name": "VR"},
    {"type_id": "86", "type_name": "女优"},
    {"type_id": "87", "type_name": "三上悠亚"},
    {"type_id": "88", "type_name": "高桥圣子"},
    {"type_id": "89", "type_name": "波多野结衣"},
    {"type_id": "90", "type_name": "葵司"},
    {"type_id": "91", "type_name": "水卜櫻"},
    {"type_id": "92", "type_name": "紗倉真菜"},
    {"type_id": "93", "type_name": "桃乃木香奈"},
    {"type_id": "95", "type_name": "天使萌"},
    {"type_id": "96", "type_name": "相澤南"},
    {"type_id": "97", "type_name": "櫻空桃"},
    {"type_id": "100", "type_name": "山岸逢花"},
    {"type_id": "103", "type_name": "松本一香"},
    {"type_id": "104", "type_name": "木下日葵"},
    {"type_id": "109", "type_name": "葫芦影业"},
    {"type_id": "111", "type_name": "天美传媒"},
    {"type_id": "112", "type_name": "果冻传媒"},
    {"type_id": "113", "type_name": "蜜桃传媒"},
    {"type_id": "114", "type_name": "精东影业"},
    {"type_id": "115", "type_name": "皇家华人"},
    {"type_id": "120", "type_name": "兔子先生"},
    {"type_id": "131", "type_name": "91制片厂"},
    {"type_id": "136", "type_name": "久留木玲"},
    {"type_id": "141", "type_name": "日本番號"},
    {"type_id": "142", "type_name": "200GANA"},
    {"type_id": "143", "type_name": "300MIUM"},
    {"type_id": "146", "type_name": "259LUXU"},
    {"type_id": "149", "type_name": "300MAAN"},
    {"type_id": "163", "type_name": "国产视频"},
    {"type_id": "186", "type_name": "STARS"},
    {"type_id": "190", "type_name": "MIAA"},
    {"type_id": "191", "type_name": "SSIS"},
    {"type_id": "207", "type_name": "夢乃愛華"},
    {"type_id": "221", "type_name": "日本无码"},
    {"type_id": "223", "type_name": "乱伦无码"},
    {"type_id": "224", "type_name": "强奸无码"},
    {"type_id": "225", "type_name": "综合番号"},
    {"type_id": "226", "type_name": "猫爪影像"},
    {"type_id": "227", "type_name": "综合传媒"},
    {"type_id": "231", "type_name": "扣扣传媒"},
    {"type_id": "232", "type_name": "网曝黑料"},
    {"type_id": "233", "type_name": "主播大秀"},
    {"type_id": "234", "type_name": "自拍/偷拍"},
    {"type_id": "235", "type_name": "国产自拍"},
    {"type_id": "237", "type_name": "抖阴视频"},
    {"type_id": "238", "type_name": "AV解说"},
    {"type_id": "239", "type_name": "探花系列"},
    {"type_id": "241", "type_name": "网红头条"},
]


class K912Spider(_BaseSpider):
    def __init__(self):
        super().__init__()
        self.siteUrl = "https://yjuyg-91207-zmo5ae.miupiupiupiav131b72.top"
        self.rawSite = "https://yjuyg-91207-zmo5ae.miupiupiupiav131b72.top"
        self.HOST = self.siteUrl
        self._session = None

    def init(self, extend=""):
        if extend and isinstance(extend, str):
            try:
                self.extend = json.loads(extend)
            except Exception:
                self.extend = {}
        elif isinstance(extend, dict):
            self.extend = extend
        else:
            self.extend = {}
        if self.extend.get("siteUrl"):
            self.siteUrl = self.extend["siteUrl"]
            self.HOST = self.siteUrl
        if self.extend.get("proxy"):
            self.siteUrl = self.extend["proxy"]
            self.HOST = self.siteUrl

    # ==================== HTTP ====================
    def _get_session(self):
        if self._session is None:
            if HAS_CURL_CFFI:
                self._session = curl_requests.Session(impersonate="chrome131")
            else:
                import requests as req_lib
                self._session = req_lib.Session()
                self._session.headers.update({
                    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
                })
        return self._session

    def _fetch(self, url, timeout=15):
        session = self._get_session()
        try:
            resp = session.get(url, timeout=timeout, allow_redirects=True)
            if resp.status_code == 200:
                return resp.text
        except Exception:
            pass
        return ""

    def _abs_url(self, url):
        if not url:
            return ""
        if url.startswith("http"):
            return url
        if url.startswith("//"):
            return "https:" + url
        if url.startswith("/"):
            return self.siteUrl + url
        return self.siteUrl + "/" + url

    # ==================== 解析视频列表 ====================
    def _parse_videos(self, html):
        """从HTML中解析视频列表 (封面src属性, 标题alt属性)"""
        vod_list = []
        pattern = r'<a[^>]*href="/voddetail/(\d+)/"[^>]*>(.*?)</a>'
        for vid, content in re.findall(pattern, html, re.S):
            # 封面
            cover_m = re.search(r'src="([^"]+\.(?:jpg|png|jpeg|webp))"', content)
            if not cover_m:
                cover_m = re.search(r'data-(?:original|src|lazy)="([^"]+)"', content)
            cover = cover_m.group(1) if cover_m else ""
            # 标题 (alt属性)
            title_m = re.search(r'alt="([^"]+)"', content)
            title = title_m.group(1) if title_m else ""
            if not title or is_minor(title):
                continue
            vod_list.append({
                "vod_id": vid,
                "vod_name": title,
                "vod_pic": self._abs_url(cover),
                "vod_remarks": "",
            })
        return vod_list

    # ==================== 1. homeContent ====================
    def homeContent(self, *args):
        result = {}
        classes = [{"type_id": c["type_id"], "type_name": c["type_name"]} for c in K912_CATEGORIES]
        result["class"] = classes
        filters = {}
        for c in K912_CATEGORIES:
            filters[c["type_id"]] = []
        result["filters"] = filters
        # 首页在/light/子路径
        html = self._fetch(self.siteUrl + "/light/")
        result["list"] = self._parse_videos(html) if html else []
        return result

    # ==================== 2. categoryContent ====================
    def categoryContent(self, tid, page=1, *args):
        result = {}
        page = int(page)
        url = f"{self.siteUrl}/t/{tid}/"
        if page > 1:
            url += f"page/{page}/"
        html = self._fetch(url)
        vod_list = self._parse_videos(html)
        # 分页 (站点分页链接可能由JS加载, 默认999页)
        pages = re.findall(r'/t/' + re.escape(tid) + r'/page/(\d+)/', html)
        max_page = max(int(p) for p in pages) if pages else 999
        result["page"] = page
        result["pagecount"] = max_page
        result["limit"] = 54
        result["total"] = max_page * 54
        result["list"] = vod_list
        return result

    # ==================== 3. detailContent ====================
    def detailContent(self, ids, *args):
        result = {}
        vod_list = []
        if isinstance(ids, str):
            ids = [ids]
        for vod_id in ids:
            if not vod_id:
                continue
            # 详情页 (获取标题和封面)
            dhtml = self._fetch(f"{self.siteUrl}/voddetail/{vod_id}/")
            vod_name = ""
            vod_pic = ""
            if dhtml:
                title_m = re.search(r'<title>(.*?)</title>', dhtml, re.S)
                if title_m:
                    vod_name = title_m.group(1).split(' - ')[0].strip()
                cover_m = re.search(r'src="([^"]+\.(?:jpg|png|jpeg|webp))"', dhtml)
                if cover_m:
                    vod_pic = cover_m.group(1)
            # 播放页 (获取m3u8)
            play_url = ""
            play_from = "naixx"
            phtml = self._fetch(f"{self.siteUrl}/v/{vod_id}/")
            if phtml:
                # player_aaaa JSON (raw_decode)
                pa_m = re.search(r'player_aaaa\s*=\s*', phtml)
                if pa_m:
                    start = pa_m.end()
                    if start < len(phtml) and phtml[start] == '{':
                        try:
                            decoder = json.JSONDecoder()
                            pa, _ = decoder.raw_decode(phtml[start:])
                            play_url = pa.get('url', '')
                            play_from = pa.get('from', 'naixx')
                        except Exception:
                            pass
                # 兜底: 直接找m3u8
                if not play_url:
                    m3u8_m = re.search(r'(https?://[^\s"\'<>]+\.m3u8[^\s"\'<>]*)', phtml)
                    if m3u8_m:
                        play_url = m3u8_m.group(1)
            if not vod_name:
                vod_name = vod_id
            if is_minor(vod_name):
                continue
            if play_url and '$' not in play_url:
                play_url = f"第1集${play_url}"
            vod_list.append({
                "vod_id": vod_id,
                "vod_name": vod_name,
                "vod_pic": self._abs_url(vod_pic),
                "vod_play_from": play_from,
                "vod_play_url": play_url,
            })
        result["list"] = vod_list
        return result

    # ==================== 4. playerContent ====================
    def playerContent(self, flag, id, vipFlags=None, *args):
        result = {}
        play_url = id if id.startswith("http") else self._abs_url(id)
        result["parse"] = 0
        result["jx"] = 0
        result["url"] = play_url
        result["header"] = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
            "Referer": self.rawSite + "/",
            "Origin": self.rawSite,
        }
        return result

    # ==================== 5. searchContent ====================
    def searchContent(self, key, page=1, *args):
        result = {}
        page = int(page)
        key_enc = urllib.parse.quote(key)
        url = f"{self.siteUrl}/s/wd/{key_enc}.html"
        html = self._fetch(url)
        vod_list = self._parse_videos(html)
        result["page"] = page
        result["pagecount"] = 1
        result["limit"] = 25
        result["total"] = len(vod_list)
        result["list"] = vod_list
        return result

    # ==================== 6. localProxy ====================
    def localProxy(self, param):
        try:
            if isinstance(param, str):
                params = urllib.parse.parse_qs(param)
            else:
                params = param or {}
            url = params.get("url", [""])[0] if isinstance(params, dict) else ""
            if not url:
                return [404, "text/plain", ""]
            html = self._fetch(url, timeout=10)
            if not html:
                return [404, "text/plain", "fetch failed"]
            cleaned = self._clean_m3u8(html, url)
            return [200, "application/vnd.apple.mpegurl", cleaned]
        except Exception:
            return [404, "text/plain", ""]

    def _clean_m3u8(self, content, base_url=""):
        lines = content.split("\n")
        cleaned = []
        for line in lines:
            line = line.strip()
            if not line:
                continue
            if self._is_ad_segment(line):
                continue
            if line.startswith("#EXT-X-MEDIA-SEQUENCE"):
                cleaned.append("#EXT-X-MEDIA-SEQUENCE:0")
                continue
            cleaned.append(line)
        return "\n".join(cleaned)

    def _is_ad_segment(self, line):
        if not line or line.startswith("#"):
            return False
        ad_keywords = ["ad", "gg", "adv", "preroll", "片头", "广告"]
        return any(kw in line.lower() for kw in ad_keywords)

    # ==================== 7. 其他接口 ====================
    def isVideoFormat(self, url):
        return any(url.endswith(ext) for ext in [".m3u8", ".mp4", ".mkv", ".avi", ".flv", ".ts"])

    def manualVideoCheck(self):
        return False

    def getDependence(self):
        return "91成人 Spider loaded"

    def getName(self):
        return "91成人"

    def destroy(self):
        self._session = None


# ======================================================================
# 模块：K91Spider（由 tvtool 合并，来源：91ccr）
# ======================================================================

try:
    from curl_cffi import requests as curl_requests
except Exception:
    curl_requests = _REQ_SHIM
try:
    import json
except Exception:
    json = None
try:
    import re
except Exception:
    re = None
try:
    import urllib.parse
except Exception:
    urllib = None


K91_HAS_CURL_CFFI = True


K91_MINOR_KEYWORDS = ['萝莉', '幼女', '少女', '童', 'teen', 'loli', 'schoolgirl', '未成年']


def K91_is_minor(text):
    if not text:
        return False
    t = text.lower()
    return any(kw.lower() in t for kw in K91_MINOR_KEYWORDS)


K91_CATEGORIES = [
    {"type_id": "1", "type_name": "日本有码"},
    {"type_id": "2", "type_name": "国产传媒"},
    {"type_id": "5", "type_name": "日本无码"},
    {"type_id": "7", "type_name": "日本巨乳"},
    {"type_id": "9", "type_name": "制服诱惑"},
    {"type_id": "13", "type_name": "中文字幕"},
    {"type_id": "17", "type_name": "国产精品"},
    {"type_id": "30", "type_name": "欧美"},
    {"type_id": "32", "type_name": "巨乳无码"},
    {"type_id": "34", "type_name": "人妻无码"},
    {"type_id": "35", "type_name": "制服无码"},
    {"type_id": "38", "type_name": "麻豆合集"},
    {"type_id": "51", "type_name": "日本有码"},
    {"type_id": "58", "type_name": "日本口爆"},
    {"type_id": "84", "type_name": "VR"},
    {"type_id": "86", "type_name": "女优"},
    {"type_id": "87", "type_name": "三上悠亚"},
    {"type_id": "88", "type_name": "高桥圣子"},
    {"type_id": "89", "type_name": "波多野结衣"},
    {"type_id": "90", "type_name": "葵司"},
    {"type_id": "91", "type_name": "水卜櫻"},
    {"type_id": "92", "type_name": "紗倉真菜"},
    {"type_id": "93", "type_name": "桃乃木香奈"},
    {"type_id": "95", "type_name": "天使萌"},
    {"type_id": "96", "type_name": "相澤南"},
    {"type_id": "97", "type_name": "櫻空桃"},
    {"type_id": "100", "type_name": "山岸逢花"},
    {"type_id": "103", "type_name": "松本一香"},
    {"type_id": "104", "type_name": "木下日葵"},
    {"type_id": "109", "type_name": "葫芦影业"},
    {"type_id": "111", "type_name": "天美传媒"},
    {"type_id": "112", "type_name": "果冻传媒"},
    {"type_id": "113", "type_name": "蜜桃传媒"},
    {"type_id": "114", "type_name": "精东影业"},
    {"type_id": "115", "type_name": "皇家华人"},
    {"type_id": "120", "type_name": "兔子先生"},
    {"type_id": "131", "type_name": "91制片厂"},
    {"type_id": "136", "type_name": "久留木玲"},
    {"type_id": "141", "type_name": "日本番號"},
    {"type_id": "142", "type_name": "200GANA"},
    {"type_id": "143", "type_name": "300MIUM"},
    {"type_id": "146", "type_name": "259LUXU"},
    {"type_id": "149", "type_name": "300MAAN"},
    {"type_id": "163", "type_name": "国产视频"},
    {"type_id": "186", "type_name": "STARS"},
    {"type_id": "190", "type_name": "MIAA"},
    {"type_id": "191", "type_name": "SSIS"},
    {"type_id": "207", "type_name": "夢乃愛華"},
    {"type_id": "221", "type_name": "日本无码"},
    {"type_id": "223", "type_name": "乱伦无码"},
    {"type_id": "224", "type_name": "强奸无码"},
    {"type_id": "225", "type_name": "综合番号"},
    {"type_id": "226", "type_name": "猫爪影像"},
    {"type_id": "227", "type_name": "综合传媒"},
    {"type_id": "231", "type_name": "扣扣传媒"},
    {"type_id": "232", "type_name": "网曝黑料"},
    {"type_id": "233", "type_name": "主播大秀"},
    {"type_id": "234", "type_name": "自拍/偷拍"},
    {"type_id": "235", "type_name": "国产自拍"},
    {"type_id": "237", "type_name": "抖阴视频"},
    {"type_id": "238", "type_name": "AV解说"},
    {"type_id": "239", "type_name": "探花系列"},
    {"type_id": "241", "type_name": "网红头条"},
]


class K91Spider(_BaseSpider):
    def __init__(self):
        super().__init__()
        self.siteUrl = "https://yjuyg-91207-zmo5ae.miupiupiupiav131b72.top"
        self.rawSite = "https://yjuyg-91207-zmo5ae.miupiupiupiav131b72.top"
        self.HOST = self.siteUrl
        self._session = None

    def init(self, extend=""):
        if extend and isinstance(extend, str):
            try:
                self.extend = json.loads(extend)
            except Exception:
                self.extend = {}
        elif isinstance(extend, dict):
            self.extend = extend
        else:
            self.extend = {}
        if self.extend.get("siteUrl"):
            self.siteUrl = self.extend["siteUrl"]
            self.HOST = self.siteUrl
        if self.extend.get("proxy"):
            self.siteUrl = self.extend["proxy"]
            self.HOST = self.siteUrl

    # ==================== HTTP ====================
    def _get_session(self):
        if self._session is None:
            if HAS_CURL_CFFI:
                self._session = curl_requests.Session(impersonate="chrome131")
            else:
                import requests as req_lib
                self._session = req_lib.Session()
                self._session.headers.update({
                    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
                })
        return self._session

    def _fetch(self, url, timeout=15):
        session = self._get_session()
        try:
            resp = session.get(url, timeout=timeout, allow_redirects=True)
            if resp.status_code == 200:
                return resp.text
        except Exception:
            pass
        return ""

    def _abs_url(self, url):
        if not url:
            return ""
        if url.startswith("http"):
            return url
        if url.startswith("//"):
            return "https:" + url
        if url.startswith("/"):
            return self.siteUrl + url
        return self.siteUrl + "/" + url

    # ==================== 解析视频列表 ====================
    def _parse_videos(self, html):
        """从HTML中解析视频列表 (封面src属性, 标题alt属性)"""
        vod_list = []
        pattern = r'<a[^>]*href="/voddetail/(\d+)/"[^>]*>(.*?)</a>'
        for vid, content in re.findall(pattern, html, re.S):
            # 封面
            cover_m = re.search(r'src="([^"]+\.(?:jpg|png|jpeg|webp))"', content)
            if not cover_m:
                cover_m = re.search(r'data-(?:original|src|lazy)="([^"]+)"', content)
            cover = cover_m.group(1) if cover_m else ""
            # 标题 (alt属性)
            title_m = re.search(r'alt="([^"]+)"', content)
            title = title_m.group(1) if title_m else ""
            if not title or is_minor(title):
                continue
            vod_list.append({
                "vod_id": vid,
                "vod_name": title,
                "vod_pic": self._abs_url(cover),
                "vod_remarks": "",
            })
        return vod_list

    # ==================== 1. homeContent ====================
    def homeContent(self, *args):
        result = {}
        classes = [{"type_id": c["type_id"], "type_name": c["type_name"]} for c in K91_CATEGORIES]
        result["class"] = classes
        filters = {}
        for c in K91_CATEGORIES:
            filters[c["type_id"]] = []
        result["filters"] = filters
        # 首页在/light/子路径
        html = self._fetch(self.siteUrl + "/light/")
        result["list"] = self._parse_videos(html) if html else []
        return result

    # ==================== 2. categoryContent ====================
    def categoryContent(self, tid, page=1, *args):
        result = {}
        page = int(page)
        url = f"{self.siteUrl}/t/{tid}/"
        if page > 1:
            url += f"page/{page}/"
        html = self._fetch(url)
        vod_list = self._parse_videos(html)
        # 分页 (站点分页链接可能由JS加载, 默认999页)
        pages = re.findall(r'/t/' + re.escape(tid) + r'/page/(\d+)/', html)
        max_page = max(int(p) for p in pages) if pages else 999
        result["page"] = page
        result["pagecount"] = max_page
        result["limit"] = 54
        result["total"] = max_page * 54
        result["list"] = vod_list
        return result

    # ==================== 3. detailContent ====================
    def detailContent(self, ids, *args):
        result = {}
        vod_list = []
        if isinstance(ids, str):
            ids = [ids]
        for vod_id in ids:
            if not vod_id:
                continue
            # 详情页 (获取标题和封面)
            dhtml = self._fetch(f"{self.siteUrl}/voddetail/{vod_id}/")
            vod_name = ""
            vod_pic = ""
            if dhtml:
                title_m = re.search(r'<title>(.*?)</title>', dhtml, re.S)
                if title_m:
                    vod_name = title_m.group(1).split(' - ')[0].strip()
                cover_m = re.search(r'src="([^"]+\.(?:jpg|png|jpeg|webp))"', dhtml)
                if cover_m:
                    vod_pic = cover_m.group(1)
            # 播放页 (获取m3u8)
            play_url = ""
            play_from = "naixx"
            phtml = self._fetch(f"{self.siteUrl}/v/{vod_id}/")
            if phtml:
                # player_aaaa JSON (raw_decode)
                pa_m = re.search(r'player_aaaa\s*=\s*', phtml)
                if pa_m:
                    start = pa_m.end()
                    if start < len(phtml) and phtml[start] == '{':
                        try:
                            decoder = json.JSONDecoder()
                            pa, _ = decoder.raw_decode(phtml[start:])
                            play_url = pa.get('url', '')
                            play_from = pa.get('from', 'naixx')
                        except Exception:
                            pass
                # 兜底: 直接找m3u8
                if not play_url:
                    m3u8_m = re.search(r'(https?://[^\s"\'<>]+\.m3u8[^\s"\'<>]*)', phtml)
                    if m3u8_m:
                        play_url = m3u8_m.group(1)
            if not vod_name:
                vod_name = vod_id
            if is_minor(vod_name):
                continue
            if play_url and '$' not in play_url:
                play_url = f"第1集${play_url}"
            vod_list.append({
                "vod_id": vod_id,
                "vod_name": vod_name,
                "vod_pic": self._abs_url(vod_pic),
                "vod_play_from": play_from,
                "vod_play_url": play_url,
            })
        result["list"] = vod_list
        return result

    # ==================== 4. playerContent ====================
    def playerContent(self, flag, id, vipFlags=None, *args):
        result = {}
        play_url = id if id.startswith("http") else self._abs_url(id)
        result["parse"] = 0
        result["jx"] = 0
        result["url"] = play_url
        result["header"] = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
            "Referer": self.rawSite + "/",
            "Origin": self.rawSite,
        }
        return result

    # ==================== 5. searchContent ====================
    def searchContent(self, key, page=1, *args):
        result = {}
        page = int(page)
        key_enc = urllib.parse.quote(key)
        url = f"{self.siteUrl}/s/wd/{key_enc}.html"
        html = self._fetch(url)
        vod_list = self._parse_videos(html)
        result["page"] = page
        result["pagecount"] = 1
        result["limit"] = 25
        result["total"] = len(vod_list)
        result["list"] = vod_list
        return result

    # ==================== 6. localProxy ====================
    def localProxy(self, param):
        try:
            if isinstance(param, str):
                params = urllib.parse.parse_qs(param)
            else:
                params = param or {}
            url = params.get("url", [""])[0] if isinstance(params, dict) else ""
            if not url:
                return [404, "text/plain", ""]
            html = self._fetch(url, timeout=10)
            if not html:
                return [404, "text/plain", "fetch failed"]
            cleaned = self._clean_m3u8(html, url)
            return [200, "application/vnd.apple.mpegurl", cleaned]
        except Exception:
            return [404, "text/plain", ""]

    def _clean_m3u8(self, content, base_url=""):
        lines = content.split("\n")
        cleaned = []
        for line in lines:
            line = line.strip()
            if not line:
                continue
            if self._is_ad_segment(line):
                continue
            if line.startswith("#EXT-X-MEDIA-SEQUENCE"):
                cleaned.append("#EXT-X-MEDIA-SEQUENCE:0")
                continue
            cleaned.append(line)
        return "\n".join(cleaned)

    def _is_ad_segment(self, line):
        if not line or line.startswith("#"):
            return False
        ad_keywords = ["ad", "gg", "adv", "preroll", "片头", "广告"]
        return any(kw in line.lower() for kw in ad_keywords)

    # ==================== 7. 其他接口 ====================
    def isVideoFormat(self, url):
        return any(url.endswith(ext) for ext in [".m3u8", ".mp4", ".mkv", ".avi", ".flv", ".ts"])

    def manualVideoCheck(self):
        return False

    def getDependence(self):
        return "91成人 Spider loaded"

    def getName(self):
        return "91成人"

    def destroy(self):
        self._session = None


# ======================================================================
# 模块：K69Spider（由 tvtool 合并，来源：69吃瓜网）
# ======================================================================

try:
    from http.server import BaseHTTPRequestHandler
except Exception:
    BaseHTTPRequestHandler = None
try:
    from http.server import ThreadingHTTPServer
except Exception:
    ThreadingHTTPServer = None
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
    import socket
except Exception:
    socket = None
try:
    import ssl
except Exception:
    ssl = None
try:
    import threading
except Exception:
    threading = None
try:
    import urllib.parse
except Exception:
    urllib = None


K69_SITE = "https://d39cgxtrya69tg.cloudfront.net"


K69_UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"


K69_IMG_KEY = b"2019ysapp7527"


K69_CATEGORIES = [
    {'type_id': '/category/jinri/', 'type_name': '今日吃瓜'},
    {'type_id': '/category/ai-egao/', 'type_name': 'AI成人短剧'},
    {'type_id': '/category/tuite/', 'type_name': '推特网黄'},
    {'type_id': '/category/xiaoyuan/', 'type_name': '校园黑料'},
    {'type_id': '/category/wanghong/', 'type_name': '网红黑料'},
    {'type_id': '/category/hot/', 'type_name': '热门大瓜'},
    {'type_id': '/category/toboo/', 'type_name': '海角乱伦'},
    {'type_id': '/category/mingxingheiliao/', 'type_name': '明星黑料'},
    {'type_id': '/category/wuye/', 'type_name': '午夜AV'},
    {'type_id': '/category/tanhua/', 'type_name': '91探花'},
    {'type_id': '/category/lieqi/', 'type_name': '猎奇重口'},
    {'type_id': '/category/dongman/', 'type_name': '成人动漫'},
    {'type_id': '/category/meiri/', 'type_name': '每日大赛'},
]


K69_proxy_port = 0


K69_proxy_started = False


K69_EMPTY_GIF = (b'\x47\x49\x46\x38\x39\x61\x01\x00\x01\x00\x80\x00\x00'
             b'\xff\xff\xff\x00\x00\x00!\xf9\x04\x01\x00\x00\x00\x00,'
             b'\x00\x00\x00\x00\x01\x00\x01\x00\x00\x02\x02D\x01\x00;')


def K69_decode_img(data):
    key = K69_IMG_KEY
    klen = len(key)
    raw = bytearray(data)
    for i in range(min(100, len(raw))):
        raw[i] ^= key[i % klen]
    return bytes(raw)


def K69_start_proxy():
    global K69_proxy_port, K69_proxy_started
    if K69_proxy_started:
        return K69_proxy_port
    sk = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sk.bind(('127.0.0.1', 0))
    K69_proxy_port = sk.getsockname()[1]
    sk.close()
    server = ThreadingHTTPServer(('127.0.0.1', K69_proxy_port), K69_ProxyHandler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    K69_proxy_started = True
    return K69_proxy_port


def K69_img_proxy_url(url):
    if not url:
        return ''
    return 'http://127.0.0.1:%d/%s' % (K69_start_proxy(), urllib.parse.quote(url, safe=''))


class K69_ProxyHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        try:
            real = urllib.parse.unquote(self.path[1:])
            if not real or not real.startswith('http'):
                self.send_response(404); self.end_headers(); return
            r = urllib.request.urlopen(urllib.request.Request(
                real, headers={'User-Agent': K69_UA, 'Referer': K69_SITE + '/'}),
                timeout=20, context=ssl._create_unverified_context())
            ct = r.headers.get('Content-Type', 'image/gif')
            data = K69_decode_img(r.read())
            self.send_response(200)
            self.send_header('Content-Type', ct)
            self.send_header('Cache-Control', 'max-age=86400')
            self.send_header('Content-Length', str(len(data)))
            self.end_headers()
            self.wfile.write(data)
        except Exception:
            self.send_response(200)
            self.send_header('Content-Type', 'image/gif')
            self.end_headers()
            self.wfile.write(K69_EMPTY_GIF)

    def log_message(self, fmt, *args):
        pass


class K69Spider(_BaseSpider):
    def getName(self):
        return "69吃瓜网"

    def init(self, extend):
        if extend:
            self.host = extend.get('host', SITE)
        else:
            self.host = SITE
        self.headers = {'User-Agent': UA, 'Referer': self.host + '/'}
        self._ssl_ctx = ssl.create_default_context()
        self._ssl_ctx.check_hostname = False
        self._ssl_ctx.verify_mode = ssl.CERT_NONE
        _start_proxy()

    def _fetch(self, url, referer=None):
        hdrs = {'User-Agent': UA}
        if referer:
            hdrs['Referer'] = referer
        req = urllib.request.Request(url, headers=hdrs)
        try:
            resp = urllib.request.urlopen(req, context=self._ssl_ctx, timeout=25)
        except Exception:
            resp = urllib.request.urlopen(req, context=ssl._create_unverified_context(), timeout=25)
        return resp.read().decode('utf-8', errors='replace')

    def _fix(self, u):
        if not u:
            return ''
        if u.startswith('//'):
            return 'https:' + u
        if u.startswith('/'):
            return self.host + u
        if not u.startswith('http'):
            return self.host + '/' + u
        return u

    def _items(self, html):
        out = []
        seen = set()
        # 类型1：videoBox（分类/首页）—— h2.videoTitle 标题
        links = re.findall(r'<a href="(/archives/[^/]+/)"[^>]*class="videoCardHitArea"', html)
        cards = re.findall(
            r'videoCover[^>]*data-src="([^"]+)"[^>]*>.*?'
            r'videoTitle"[^>]*>(.*?)</h2>',
            html, re.S)
        for i, (pic, title) in enumerate(cards):
            try:
                title = re.sub(r'<[^>]+>', '', title).strip()
                if not title:
                    continue
                slug = links[i] if i < len(links) else ''
                if not slug or slug in seen:
                    continue
                seen.add(slug)
                out.append({'vod_id': 'arch_' + base64.b64encode(slug.encode()).decode(),
                            'vod_name': title, 'vod_pic': _img_proxy_url(pic), 'vod_remarks': ''})
            except Exception:
                continue
        # 类型2：searchListCard（搜索结果）—— a aria-label 是标题
        slinks = re.findall(r'<a href="(/archives/[^/]+/)"[^>]*class="searchListCard__link"'
                            r'[^>]*aria-label="([^"]*)"', html)
        simgs = re.findall(r'searchListCard__image[^>]*data-src="([^"]+)"', html)
        for i, (slug, title) in enumerate(slinks):
            try:
                title = title.strip()
                if not title or slug in seen:
                    continue
                seen.add(slug)
                pic = simgs[i] if i < len(simgs) else ''
                out.append({'vod_id': 'arch_' + base64.b64encode(slug.encode()).decode(),
                            'vod_name': title, 'vod_pic': _img_proxy_url(pic), 'vod_remarks': ''})
            except Exception:
                continue
        return out

    def homeContent(self, filter):
        h = self._fetch(self.host + "/")
        return {'class': K69_CATEGORIES, 'list': self._items(h)}

    def homeVideoContent(self):
        return {'list': []}

    def categoryContent(self, tid, pg, filter, extend):
        if tid is None or tid == '':
            tid = '/category/jinri/'
        pg = 1 if (pg is None or pg == '') else int(pg)
        if tid.startswith('/category/'):
            base = self.host + tid.rstrip('/')
        else:
            base = self.host + tid
        url = base if pg == 1 else base + '/' + str(pg)
        h = self._fetch(url)
        out = self._items(h)
        type_name = str(tid)
        for c in K69_CATEGORIES:
            if c['type_id'] == tid:
                type_name = c['type_name']
                break
        pagecount = 99 if out else 1
        if 'nextBtn' not in h:
            pagecount = pg
        return {'list': out, 'page': pg, 'pagecount': pagecount, 'limit': 20, 'total': pagecount * 20, 'type_name': type_name}

    def detailContent(self, array):
        if not array:
            return {'list': []}
        vid = str(array[0]) if isinstance(array, list) else str(array).strip()
        real_url = ''
        if vid.startswith('arch_'):
            try:
                real_url = base64.b64decode(vid[5:]).decode('utf-8')
            except Exception:
                return {'list': []}
        elif vid.startswith('/archives/') or vid.startswith('http'):
            real_url = vid
        if not real_url:
            return {'list': []}
        detail_url = real_url if real_url.startswith('http') else self._fix(real_url)
        try:
            h = self._fetch(detail_url)
        except Exception:
            return {'list': []}
        m = re.search(r'data-url="([^"]+?\.m3u8[^"]*)"', h)
        if not m:
            return {'list': []}
        rel = m.group(1).replace('&amp;', '&')
        if rel.startswith('http'):
            play_url = rel
        else:
            play_url = self.host + '/h5/m3u8/' + rel
        # 标题
        name = ''
        t = re.search(r'<h1[^>]*>(.*?)</h1>', h)
        if t:
            name = re.sub(r'<[^>]+>', '', t.group(1)).strip()
        return {'list': [{'vod_id': vid, 'vod_name': name, 'vod_pic': '', 'type_name': '',
                          'vod_year': '', 'vod_area': '', 'vod_actor': '', 'vod_director': '',
                          'vod_content': '', 'vod_play_from': 'm3u8',
                          'vod_play_url': '正片$' + play_url, 'vod_remarks': ''}]}

    def searchContent(self, key, quick, pg='1'):
        try:
            url = self.host + '/search/' + urllib.parse.quote(key)
            h = self._fetch(url)
            items = self._items(h)
            return {'list': items, 'page': int(pg), 'pagecount': 1}
        except Exception:
            return {'list': [], 'page': int(pg), 'pagecount': 0}

    def playerContent(self, flag, id, vipFlags):
        return {'parse': 0, 'playUrl': '', 'url': id, 'header': json.dumps({'User-Agent': UA, 'Referer': self.host + '/'})}

    def isVideoFormat(self, url):
        return False

    def manualVideoCheck(self):
        return False

    def localProxy(self, param):
        return {}


class Spider(_BaseSpider):
    """五源合一：影探 / 稀饭 / 小鸡看看 / FoFo / 小山。

    分类与搜索按 '<tag>|' 前缀派发；详情页拿到主源数据后，再并发去其余源按
    标题模糊匹配，把匹配到的线路追加在后面。播放时按线路 id 里编码的 tag 派发回原源。
    """

    NAME = 'Kishuto'
    ORDER = ('69', '91', '912', 'ww', 'tl', 'x1', 'ww2', 'jf', 'xn', 'ee', 'wb', 'ma', 'ab', 'gh', 'md', 'da')          # 空模板：源由 tvtool 合并写入
    LABELS = {'69': '69吃瓜网', '91': '91ccr', '912': '91成人', 'ww': '人妖影视', 'tl': '富强文明', 'x1': '小马xmg', 'ww2': '换妻网', 'jf': '海角¹', 'xn': '淫兽穴院', 'ee': '熊猫视频', 'wb': '熟妇天堂', 'ma': '看日片', 'ab': '花都影视', 'gh': '草榴社区', 'md': '麻豆影院', 'da': '麻豆社'}         # 空模板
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
            ('69', K69Spider),
            ('91', K91Spider),
            ('912', K912Spider),
            ('ww', WwSpider),
            ('tl', TlSpider),
            ('x1', XiaoMaMuGouSpider),
            ('ww2', Ww2Spider),
            ('jf', JfSpider),
            ('xn', XnSpider),
            ('ee', EeSpider),
            ('wb', WbSpider),
            ('ma', MaSpider),
            ('ab', AbSpider),
            ('gh', GhSpider),
            ('md', MdSpider),
            ('da', DaSpider),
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
        ('movie', '电影', ('电影', '外语片', '好莱坞', '片库', '影片', '剧场版', '剧场', '万', '高清精品视频1区', '精品推荐', '高清精品视频2区', '中文字幕', '无码', '高清做爱', '163资源', '高清无码', '无码中文', '不卡资源', '森林资源', '字幕', '日韩视频', '经典素人', '🔞', '日片', '最新', '🎬', '影视', '巨量资源(36.4万)', 'ckzy(7901)', 'jp98(8892)', '特色仓库', '精品资源', '黄AV(2.5万)', '淫水机(2.5万)', '白嫖(2.5万)', '香奶儿(2.5万)', '百度(5.2万)', '星夜资源(5.8万)', '豆豆(5.9万)', 'U酷(6.3万)', '优酷(6.3万)', '滴滴(6.9万)', '维密(7.0万)', 'ikun(6.8万)', '红楼(8.4万)', '360(7.8万)', 'hsckzy(7.3万)', '小鸡资源(9.1万)', '西瓜(9.1万)', '如意(9.3万)', '魔都(9.4万)', '辣椒(9.4万)', '淘片(9.7万)', '非凡(10.0万)', '大地(10.5万)', '优晖(10.7万)', '映迅(11.3万)', '优质(11.3万)', '鯊魚(11.5万)', '番號(11.5万)', '鸭鸭(12.6万)')),
        ('anime', '动漫', ('动漫', '动画', '番剧', '国漫', 'OVA', '日漫', '漫剧', 'Anime')),
        ('short', '短剧', ('短剧', '竖屏', '微短')),
        ('u1', '人妖', ('人妖', 'Shemale&Shemale', 'Shemale&Female', 'Futanaria', '同性恋')),
        ('u2', '大鸟', ('大鸟', 'Bigcock')),
        ('u3', '鲍鱼', ('鲍鱼', 'Pornstars')),
        ('u4', '射', ('射', 'Cumshot')),
        ('u5', '少女', ('少女', 'Teen', 'Ladyboy', 'Wedding', '学生妹', '学生', 'Cosplay', '美伦精品', '学子秘录', '东瀛素人', '绝色佳人', '反差母狗', '女优淫娃培训营', '女神羞羞研究所')),
        ('u6', '人种', ('亚裔', 'Asian', 'Ebony', 'Bareback', 'Skinny', 'Interracial', 'Latin', 'Blonde', 'Redhead', 'Brunette', '极品媚黑')),
        ('u7', '群交', ('群交', 'Groupsex')),
        ('u8', '异族', ('异族', 'Crossdress')),
        ('u9', '肛', ('肛', 'Anal', 'Ass')),
        ('u10', '个人', ('个人', 'Solo', 'Masturbation', 'Kissing', 'Post-Op', 'Hand Job', 'Fingering', 'onlyfans')),
        ('u11', '熟', ('熟', 'Mature', '少妇资源', '性感人妻', '人妻仙侣', '淫妻作乐')),
        ('u12', '口交', ('口交', 'Blowjob', 'Deep Throat', 'Facial', 'Gaping', '绝顶潮吹')),
        ('u13', '胸', ('胸', 'Bigtits', '乳', 'Bikini', 'Latex')),
        ('u14', '性交', ('性交', 'Hardcore', 'Bathroom')),
        ('u15', '器具', ('器具', 'Fetish', 'Lingerie', 'Toys', '制服诱惑')),
        ('u16', '户外', ('户外', 'Outdoor')),
        ('u17', '重口', ('重口', 'Exotic', 'Bondage', '兽', '换脸', '强制仙缘', '家庭伦理', '变态调教')),
        ('u18', '摄像', ('摄像', 'Webcam', 'VR', '自拍', '偷拍', '直播做爱', '国产主播', '网红头条', '抖阴视频', '韩国主播', '主播做爱', '抖音视频', '主播网红', '主播秀色', '网红主播', '仙子直播', '主播女网红', '美女主播')),
        ('u19', '乱伦', ('乱伦',)),
        ('u21', '探花', ('探花', 'SM调教', '调教SM', '风俗泡泡浴', '会所技师', '足浴撩妹', '情趣K歌房', 'PsychopornTW')),
        ('u22', '媒体', ('媒体', '麻豆诱惑', '麻豆', '传媒', 'AV解说', '百合剧情', '兔儿资源', '亚洲无码', '华语AV', '糖心Vlog', '原创资源', '兔子先生', '爱豆', '精东影业', '猫爪影像', '杏吧', '草莓', '小鹏奇啪行', '淫欲游戏王', 'KISS糖果屋', '皇家华人', '蜜桃影像', '91制片厂', 'HongKongDoll')),
        ('u23', '欧美', ('欧美',)),
        ('u24', '黑料', ('黑料', '网曝流出', '网曝黑料', '网曝', '强歼爬灰聚麀', '爬灰聚麀系列', '强干爬灰聚麀', '强*爬灰聚麀', '收费视频', '热门专区', '销魂视频', '耳目盛宴', '激情时刻', '伦理仙影')),
        ('u25', '国产', ('国产', '台湾辣妹')),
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
    CARD_PRI = {'69': 9, '91': 9, '912': 9, 'ww': 9, 'tl': 9, 'x1': 9, 'ww2': 9, 'jf': 9, 'xn': 9, 'ee': 9, 'wb': 9, 'ma': 9, 'ab': 9, 'gh': 9, 'md': 9, 'da': 9}       # 空模板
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
