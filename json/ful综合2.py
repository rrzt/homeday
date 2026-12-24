# -*- coding: utf-8 -*-

# >>> tvtool 说明 BEGIN
# ====================================================================
# 本文件由 tvtool 合并生成。下面是「合了哪些源」和「常用开关」，
# 改数值就能调行为，不用改逻辑。整段会在下次合并时被替换。
# ====================================================================
#
# 【合并了哪些源】
#   去向       tag        类名                     来源文件
#   外层       nt         NtSpider               NTR绿帽奴.py
#   外层       x1         X1Spider               [瑟]618.py
#   外层       hu         XPian40WanSpider       x片40万.py
#   外层       tl         TlSpider               富强文明.py
#   外层       x12        XiaoMaMuGouSpider      小马xmg.py
#   外层       a          ASpider                日b名妓.py
#   外层       th         ThSpider               桃花坞.py
#   外层       xn         XnSpider               淫窝市.py
#   外层       wa         WaSpider               琉璃神社.py
#   外层       po         PoSpider               艾里冠希.py
#   外层       ab         AbSpider               花都影视.py
#   外层       js         JsSpider               趣谷_修复版.py
#   外层       x13        X13Spider              轻松一日.py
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
# 模块：X13Spider（由 tvtool 合并，来源：轻松一日）
# ======================================================================

try:
    import json
except Exception:
    json = None
try:
    import posixpath
except Exception:
    posixpath = None
try:
    import re
except Exception:
    re = None
try:
    import requests
except Exception:
    requests = _REQ_SHIM


x13_HAS_REQUESTS = True


class X13Spider:
    """轻松一日 - TVBox爬虫"""
    
    def __init__(self):
        self.host = "https://qswebdrive.xyz"
        self.site_name = "轻松一日"
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Linux; Android 14; 23113RKC6G) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36",
            "Referer": self.host + "/"
        }
        self.classes = [
            {"type_id": "43", "type_name": "国产视频"},
            {"type_id": "35", "type_name": "字幕剧情"},
            {"type_id": "39", "type_name": "欧美视频"},
            {"type_id": "33", "type_name": "日本无码"},
            {"type_id": "37", "type_name": "黑人视频"},
            {"type_id": "53", "type_name": "传媒拍摄"},
            {"type_id": "29", "type_name": "人妖大战"},
            {"type_id": "47", "type_name": "萝莉少女"},
            {"type_id": "23", "type_name": "女同性爱"},
            {"type_id": "31", "type_name": "捆绑调教"},
            {"type_id": "55", "type_name": "三级伦理"},
            {"type_id": "25", "type_name": "重口猎奇"},
            {"type_id": "59", "type_name": "卡通视频"},
        ]
        self.filters = {
            "43": [], "35": [], "39": [], "33": [], "37": [],
            "53": [], "29": [], "47": [], "23": [], "31": [],
            "55": [], "25": [], "59": [],
        }

    def getName(self):
        return self.site_name

    def getDependence(self):
        return []

    def init(self, extend=""):
        pass

    def fetch(self, url, headers=None, timeout=20):
        if x13_HAS_REQUESTS:
            h = headers or self.headers
            resp = requests.get(url, headers=h, timeout=timeout)
            return resp
        import urllib.request
        req = urllib.request.Request(url, headers=headers or self.headers)
        return urllib.request.urlopen(req, timeout=timeout)

    def post(self, url, data=None, headers=None, timeout=20):
        if x13_HAS_REQUESTS:
            h = headers or self.headers
            resp = requests.post(url, data=data, headers=h, timeout=timeout)
            return resp
        import urllib.request
        import urllib.parse
        h = headers or self.headers
        encoded_data = urllib.parse.urlencode(data).encode('utf-8')
        req = urllib.request.Request(url, data=encoded_data, headers=h)
        return urllib.request.urlopen(req, timeout=timeout)

    def log(self, info):
        print(json.dumps(info, ensure_ascii=False))

    def getProxyUrl(self):
        return "http://127.0.0.1:9978/proxy"

    def _m3u8_proxy_url(self, url):
        return self.getProxyUrl() + "?do=py&url=" + urllib.parse.quote(str(url or ""), safe="")

    def homeContent(self, filter=False):
        return {"class": self.classes, "filters": self.filters if filter else {}}

    def getHomeContent(self, filter=False):
        return self.homeContent(filter)

    def homeVideoContent(self):
        try:
            url = self.host + "/"
            resp = self.fetch(url, headers=self.headers)
            html = resp.text if x13_HAS_REQUESTS else resp.read().decode('utf-8')
            
            pattern = r'<article[^>]*class="[^"]*persona-card[^"]*"[^>]*>.*?<a[^>]*href="([^"]+)"[^>]*>.*?<img[^>]*src="([^"]+)"[^>]*>.*?<span[^>]*class="[^"]*label[^"]*ol[^"]*"[^>]*>([^<]+)</span>'
            matches = re.findall(pattern, html, re.DOTALL)
            
            video_list = []
            for match in matches[:24]:
                href, pic, name = match
                if not href.startswith("http"):
                    href = self.host + href
                if not pic.startswith("http"):
                    pic = self.host + pic
                video_list.append({
                    "vod_id": href,
                    "vod_name": name.strip(),
                    "vod_pic": pic,
                    "vod_remarks": "首页推荐"
                })
            return {"list": video_list}
        except Exception as e:
            self.log({"action": "homeVideoContent_error", "error": str(e)})
            return {"list": []}

    def categoryContent(self, tid, pg, filter=False, extend=""):
        try:
            page = pg or 1
            url = f"{self.host}/index.php/vod/type/id/{tid}/page/{page}.html"
            resp = self.fetch(url, headers=self.headers)
            html = resp.text if x13_HAS_REQUESTS else resp.read().decode('utf-8')
            
            pattern = r'<article[^>]*class="[^"]*persona-card[^"]*"[^>]*>.*?<a[^>]*href="([^"]+)"[^>]*>.*?<img[^>]*src="([^"]+)"[^>]*>.*?<span[^>]*class="[^"]*label[^"]*ol[^"]*"[^>]*>([^<]+)</span>'
            matches = re.findall(pattern, html, re.DOTALL)
            
            video_list = []
            for match in matches:
                href, pic, name = match
                if not href.startswith("http"):
                    href = self.host + href
                if not pic.startswith("http"):
                    pic = self.host + pic
                video_list.append({
                    "vod_id": href,
                    "vod_name": name.strip(),
                    "vod_pic": pic,
                    "vod_remarks": ""
                })
            
            page_pattern = r'<a[^>]*href="[^"]*/page/(\d+)\.html"[^>]*>.*?</a>'
            page_matches = re.findall(page_pattern, html)
            pagecount = 10
            if page_matches:
                pagecount = max([int(p) for p in page_matches]) + 1
            
            return {
                "list": video_list,
                "page": int(page),
                "pagecount": pagecount,
                "limit": 24,
                "total": pagecount * 24
            }
        except Exception as e:
            self.log({"action": "categoryContent_error", "error": str(e)})
            return {"list": [], "page": 1, "pagecount": 1, "limit": 24, "total": 0}

    def detailContent(self, ids):
        try:
            vod_id = ids[0] if ids else ""
            if not vod_id:
                return {"list": []}
            
            if vod_id.startswith("http"):
                url = vod_id
            else:
                url = f"{self.host}/index.php/vod/play/id/{vod_id}/sid/1/nid/1.html"
            
            resp = self.fetch(url, headers=self.headers)
            html = resp.text if x13_HAS_REQUESTS else resp.read().decode('utf-8')
            
            # 提取标题 - 简单直接的方式
            title = "未知标题"
            
            # 查找"正在播放"的位置
            idx = html.find("正在播放")
            if idx != -1:
                # 提取"正在播放"后面的内容
                sub = html[idx:idx + 600]
                # 查找p标签
                p_start = sub.find("<p")
                if p_start != -1:
                    p_end = sub.find("</p>", p_start)
                    if p_end != -1:
                        content_start = sub.find(">", p_start) + 1
                        if content_start < p_end:
                            title = sub[content_start:p_end].strip()
                            # 去除可能的HTML标签
                            title = re.sub(r'<[^>]+>', '', title).strip()
            
            # 如果没找到，用class匹配
            if title == "未知标题":
                m = re.search(r'<p[^>]*class="[^"]*text-fv-neutral-500[^"]*"[^>]*>([^<]+)</p>', html)
                if m:
                    title = m.group(1).strip()
            
            # 如果还没找到，用通用p标签匹配
            if title == "未知标题":
                ps = re.findall(r'<p[^>]*>([^<]+)</p>', html)
                for p in ps:
                    p = p.strip()
                    if p and len(p) > 5 and p not in ["", "共0个结果", "视频分类"]:
                        if not p.startswith("共") and not p.startswith("分类"):
                            title = p
                            break
            
            title = re.sub(r'\s+', ' ', title).strip()
            
            # 提取封面图
            pic = ""
            m = re.search(r'<img[^>]*src="([^"]+)"[^>]*class="[^"]*w-full[^"]*object-cover[^"]*"[^>]*>', html)
            if not m:
                m = re.search(r'<article[^>]*class="[^"]*persona-card[^"]*"[^>]*>.*?<img[^>]*src="([^"]+)"[^>]*>', html, re.DOTALL)
            if not m:
                m = re.search(r'<img[^>]*src="([^"]+)"[^>]*>', html)
            if m:
                pic = m.group(1)
                if pic.startswith("/"):
                    pic = self.host + pic
            
            # 提取播放地址
            play_url = ""
            m = re.search(r'<iframe[^>]*src="([^"]+)"[^>]*>', html)
            if m:
                play_url = m.group(1)
            
            # 构建结果
            vod = {
                "vod_id": url,
                "vod_name": title,
                "vod_pic": pic,
                "vod_remarks": "",
                "vod_content": title,
                "vod_play_from": "播放",
                "vod_play_url": f"播放${url}" if play_url else ""
            }
            return {"list": [vod]}
        except Exception as e:
            self.log({"action": "detailContent_error", "error": str(e)})
            return {"list": []}

    def searchContent(self, key, quick=False, pg="1"):
        try:
            page = int(pg) if pg else 1
            url = self.host + "/index.php/vod/search.html"
            data = {"wd": key, "page": page}
            resp = self.post(url, data=data, headers=self.headers)
            html = resp.text if x13_HAS_REQUESTS else resp.read().decode('utf-8')
            
            pattern = r'<article[^>]*class="[^"]*persona-card[^"]*"[^>]*>.*?<a[^>]*href="([^"]+)"[^>]*>.*?<img[^>]*src="([^"]+)"[^>]*>.*?<span[^>]*class="[^"]*label[^"]*ol[^"]*"[^>]*>([^<]+)</span>'
            matches = re.findall(pattern, html, re.DOTALL)
            
            video_list = []
            for match in matches:
                href, pic, name = match
                if not href.startswith("http"):
                    href = self.host + href
                if not pic.startswith("http"):
                    pic = self.host + pic
                video_list.append({
                    "vod_id": href,
                    "vod_name": name.strip(),
                    "vod_pic": pic,
                    "vod_remarks": f"搜索: {key}"
                })
            
            return {"list": video_list, "page": page}
        except Exception as e:
            self.log({"action": "searchContent_error", "error": str(e)})
            return {"list": [], "page": 1}

    def playerContent(self, flag, id, vipFlags):
        try:
            if id.startswith("http") and (".m3u8" in id or ".mp4" in id):
                if "aojiexi.com" in id:
                    try:
                        resp = self.fetch(id, headers=self.headers, timeout=15)
                        html = resp.text if x13_HAS_REQUESTS else resp.read().decode('utf-8')
                        real_matches = re.findall(r'https?://[^\s"\']+\.m3u8[^\s"\']*', html, re.IGNORECASE)
                        if real_matches:
                            for m in real_matches:
                                if "aojiexi.com" not in m:
                                    return {"parse": 0, "url": self._m3u8_proxy_url(m), "header": self.headers}
                        js_matches = re.findall(r'["\'](https?://[^\s"\']+\.m3u8[^\s"\']*)["\']', html, re.IGNORECASE)
                        if js_matches:
                            for m in js_matches:
                                if "aojiexi.com" not in m:
                                    return {"parse": 0, "url": self._m3u8_proxy_url(m), "header": self.headers}
                    except Exception as e:
                        self.log({"action": "playerContent_aojiexi_fetch_error", "error": str(e)})
                return {"parse": 0, "url": self._m3u8_proxy_url(id), "header": self.headers}
            
            full_url = id
            if not id.startswith("http"):
                if id.startswith("/"):
                    full_url = self.host + id
                else:
                    full_url = self.host + "/" + id
            
            real_m3u8 = None
            
            try:
                resp = self.fetch(full_url, headers=self.headers, timeout=15)
                html = resp.text if x13_HAS_REQUESTS else resp.read().decode('utf-8')
                
                video_pattern = r'https?://[^\s"\']+\.(?:m3u8|mp4)[^\s"\']*'
                matches = re.findall(video_pattern, html, re.IGNORECASE)
                for m in matches:
                    if ".m3u8" in m and "aojiexi.com" not in m:
                        real_m3u8 = m
                        break
                    if not real_m3u8 and ".mp4" in m and "aojiexi.com" not in m:
                        real_m3u8 = m
                
                if not real_m3u8:
                    iframe_pattern = r'<iframe[^>]*src="([^"]+)"[^>]*>'
                    iframe_matches = re.findall(iframe_pattern, html, re.IGNORECASE)
                    for iframe_src in iframe_matches:
                        url_param_match = re.search(r'[?&]url=([^&\'"]+)', iframe_src)
                        if url_param_match:
                            inner_url = urllib.parse.unquote(url_param_match.group(1))
                            if ".m3u8" in inner_url or ".mp4" in inner_url:
                                real_m3u8 = inner_url
                                break
                            if "aojiexi.com" in iframe_src or "parse" in iframe_src:
                                try:
                                    mid_resp = self.fetch(iframe_src, headers=self.headers, timeout=15)
                                    mid_html = mid_resp.text if x13_HAS_REQUESTS else mid_resp.read().decode('utf-8')
                                    mid_matches = re.findall(r'https?://[^\s"\']+\.m3u8[^\s"\']*', mid_html, re.IGNORECASE)
                                    for mm in mid_matches:
                                        if "aojiexi.com" not in mm:
                                            real_m3u8 = mm
                                            break
                                    if not real_m3u8:
                                        js_matches = re.findall(r'["\'](https?://[^\s"\']+\.m3u8[^\s"\']*)["\']', mid_html, re.IGNORECASE)
                                        for jm in js_matches:
                                            if "aojiexi.com" not in jm:
                                                real_m3u8 = jm
                                                break
                                except Exception:
                                    pass
                        
                        if not real_m3u8 and (".m3u8" in iframe_src or ".mp4" in iframe_src):
                            real_m3u8 = iframe_src
                            break
                
                if not real_m3u8:
                    js_pattern = r'(?:url|src|video|play(?:er)?_?url)\s*[:=]\s*["\']([^"\']+\.(?:m3u8|mp4)[^"\']*)["\']'
                    js_matches = re.findall(js_pattern, html, re.IGNORECASE)
                    for jm in js_matches:
                        if "aojiexi.com" not in jm:
                            real_m3u8 = jm
                            break
                
            except Exception as e:
                self.log({"action": "playerContent_fetch_error", "error": str(e)})
            
            if real_m3u8:
                return {"parse": 0, "url": self._m3u8_proxy_url(real_m3u8), "header": self.headers}
            
            return {"parse": 1, "url": full_url, "header": self.headers}
        except Exception as e:
            self.log({"action": "playerContent_error", "error": str(e)})
            return {"parse": 1, "url": id, "header": self.headers}

    def _clean_m3u8(self, text, source_url):
        lines = [line.strip() for line in str(text or "").replace("\r", "").split("\n") if line.strip()]
        if not lines:
            return "#EXTM3U\n"

        if any(line.startswith("#EXT-X-STREAM-INF") for line in lines):
            out = []
            for line in lines:
                if line.startswith("#"):
                    out.append(line)
                else:
                    child = urllib.parse.urljoin(source_url, line)
                    out.append(self._m3u8_proxy_url(child) if ".m3u8" in child.lower() else child)
            return "\n".join(out) + "\n"

        parsed = urllib.parse.urlparse(source_url)
        source_dir = posixpath.dirname(parsed.path)
        if not source_dir.endswith("/"):
            source_dir += "/"

        main_dir = source_dir
        for line in lines:
            if line.startswith("#EXT-X-KEY") and "URI=" in line:
                uri_match = re.search(r'URI="([^"]+)"', line)
                if uri_match:
                    key_path = uri_match.group(1)
                    if not key_path.startswith("http"):
                        key_dir = posixpath.dirname(key_path)
                        if key_dir and key_dir != "/":
                            main_dir = key_dir + "/"
                            break

        segments = []
        pending = []

        for line in lines:
            if line.startswith("#EXTINF"):
                pending = [line]
                continue
            if pending and line.startswith("#"):
                pending.append(line)
                continue
            if pending:
                media_url = urllib.parse.urljoin(source_url, line)
                media_parsed = urllib.parse.urlparse(media_url)
                is_ad = not media_parsed.path.startswith(main_dir)
                if not is_ad:
                    segments.extend(pending)
                    segments.append(media_url)
                pending = []
                continue
            if not line.startswith("#"):
                segments.append(urllib.parse.urljoin(source_url, line))
            else:
                segments.append(line)

        out = []
        for line in segments:
            line = self._rewrite_m3u8_tag(line, source_url)
            if line in ("#EXT-X-KEY:METHOD=NONE", "#EXT-X-DISCONTINUITY"):
                if not out or out[-1] in ("#EXT-X-DISCONTINUITY", "#EXT-X-KEY:METHOD=NONE"):
                    continue
            out.append(line)

        while len(out) > 1 and out[-1] in ("#EXT-X-DISCONTINUITY", "#EXT-X-KEY:METHOD=NONE"):
            out.pop()

        return "\n".join(out) + "\n"

    def _rewrite_m3u8_tag(self, line, source_url):
        if line.startswith("#EXT-X-KEY") or line.startswith("#EXT-X-MAP"):
            def repl(match):
                uri = match.group(1)
                if uri.startswith(("http://", "https://")):
                    return 'URI="' + uri + '"'
                return 'URI="' + urllib.parse.urljoin(source_url, uri) + '"'
            return re.sub(r'URI="([^"]+)"', repl, line)

        if line and not line.startswith("#"):
            if line.startswith(("http://", "https://")):
                return line
            return urllib.parse.urljoin(source_url, line)

        return line

    def localProxy(self, params):
        try:
            if isinstance(params, dict):
                target = params.get("url", "") or params.get("source", "")
            else:
                target = str(params or "")

            if target.startswith("url="):
                target = target[4:]
            target = urllib.parse.unquote(str(target or ""))

            if not target or not re.match(r"^https?://", target, re.I):
                return [400, "text/plain", b"invalid url", {}]

            try:
                resp = self.fetch(target, headers=self.headers, timeout=20)
                if resp is None:
                    return [502, "text/plain", b"fetch returned None", {}]
                content = resp.content if x13_HAS_REQUESTS else resp.read()
            except Exception as e:
                self.log({"action": "localProxy_fetch_error", "error": str(e)})
                return [502, "text/plain", ("fetch failed: " + str(e)).encode(), {}]

            if not content:
                return [502, "text/plain", b"empty content", {}]

            text = content.decode('utf-8', errors='ignore')
            
            if "#EXTM3U" not in text:
                return [200, "application/vnd.apple.mpegurl", content, {"Cache-Control": "no-store"}]

            cleaned = self._clean_m3u8(text, target)
            return [200, "application/vnd.apple.mpegurl", cleaned.encode('utf-8'), {"Cache-Control": "no-store"}]

        except Exception as e:
            error_msg = ("localProxy error: " + str(e)).encode('utf-8', errors='ignore')
            return [500, "text/plain", error_msg, {}]


# ======================================================================
# 模块：JsSpider（由 tvtool 合并，来源：趣谷_修复版）
# ======================================================================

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
    import sys
except Exception:
    sys = None
try:
    import time
except Exception:
    time = None
try:
    import urllib.request
except Exception:
    urllib = None


js_UA = 'QingmanLslandApp/1.0'


js_KEY = 'qvn1u7polu8uaolplopoiuVH9oqDxih7'


js_HOSTS = ['https://js.trgfd.cn', 'https://ss.dcggffw.top']


js_CTX = ssl.create_default_context()


js_REQ_CACHE = {}


js_TYPES = ['剧集', '电影', '综艺', '动漫', '纪录片']


js_RANKS = ['热播榜', '热搜榜', '飙升榜', '新片榜']


js_RANK_TID = {'榜:%s' % r: r for r in js_RANKS}


js_FALLBACK_FILTER = {
    '剧集': {'sort': ['最热', '最新', '评分'],
             'cls': ['全部'],
             'region': ['全部', '大陆', '香港', '台湾', '日本', '韩国', '美国', '泰国', '其他'],
             'year': ['全部', '2026', '2025', '2024', '2023', '2022', '2021', '2020',
                      '2019', '2018', '2017', '2016', '2015-2011', '2010-2000', '更早']},
    '电影': {'sort': ['最热', '最新', '评分'],
             'cls': ['全部'],
             'region': ['全部', '大陆', '香港', '台湾', '美国', '日本', '韩国', '印度', '泰国', '英国', '法国', '其他'],
             'year': ['全部', '2026', '2025', '2024', '2023', '2022', '2021', '2020',
                      '2019', '2018', '2017', '2016', '2015-2011', '2010-2000', '90年代', '80年代', '更早']},
    '综艺': {'sort': ['最热', '最新', '评分'], 'cls': ['全部', '真人秀', '音乐', '脱口秀'],
             'region': ['全部', '大陆', '香港', '台湾', '日本', '韩国', '美国', '其他'],
             'year': ['全部', '2026', '2025', '2024', '2023', '2022', '2021', '2020',
                      '2019', '2018', '2017', '2016', '2015', '2014', '2013', '2012', '2011', '更早']},
    '动漫': {'sort': ['最热', '最新', '评分'], 'cls': ['全部'],
             'region': ['全部', '大陆', '日本', '美国', '其他'],
             'year': ['全部', '2026', '2025', '2024', '2023', '2022', '2021', '2020',
                      '2019', '2018', '2017', '2016', '2015', '2014', '2013', '2012', '2011', '更早']},
    '纪录片': {'sort': ['最热', '最新', '评分'], 'cls': ['全部'],
               'region': ['全部', '大陆', '日本', '其他'],
               'year': ['全部', '2026', '2025', '2024', '2023', '2022', '2021', '2020',
                        '2019', '2018', '2017', '2016', '2015-2011', '2010-2000', '更早']},
}


js_PAGE_SIZE = 21


js_DECOY_MARK = '66.m3u8'


def js_log(*args):
    try:
        sys.stderr.write('[趣谷] ' + ' '.join(str(a) for a in args) + '\n')
    except Exception:
        pass


js_SBOX = [
    0x63,0x7c,0x77,0x7b,0xf2,0x6b,0x6f,0xc5,0x30,0x01,0x67,0x2b,0xfe,0xd7,0xab,0x76,
    0xca,0x82,0xc9,0x7d,0xfa,0x59,0x47,0xf0,0xad,0xd4,0xa2,0xaf,0x9c,0xa4,0x72,0xc0,
    0xb7,0xfd,0x93,0x26,0x36,0x3f,0xf7,0xcc,0x34,0xa5,0xe5,0xf1,0x71,0xd8,0x31,0x15,
    0x04,0xc7,0x23,0xc3,0x18,0x96,0x05,0x9a,0x07,0x12,0x80,0xe2,0xeb,0x27,0xb2,0x75,
    0x09,0x83,0x2c,0x1a,0x1b,0x6e,0x5a,0xa0,0x52,0x3b,0xd6,0xb3,0x29,0xe3,0x2f,0x84,
    0x53,0xd1,0x00,0xed,0x20,0xfc,0xb1,0x5b,0x6a,0xcb,0xbe,0x39,0x4a,0x4c,0x58,0xcf,
    0xd0,0xef,0xaa,0xfb,0x43,0x4d,0x33,0x85,0x45,0xf9,0x02,0x7f,0x50,0x3c,0x9f,0xa8,
    0x51,0xa3,0x40,0x8f,0x92,0x9d,0x38,0xf5,0xbc,0xb6,0xda,0x21,0x10,0xff,0xf3,0xd2,
    0xcd,0x0c,0x13,0xec,0x5f,0x97,0x44,0x17,0xc4,0xa7,0x7e,0x3d,0x64,0x5d,0x19,0x73,
    0x60,0x81,0x4f,0xdc,0x22,0x2a,0x90,0x88,0x46,0xee,0xb8,0x14,0xde,0x5e,0x0b,0xdb,
    0xe0,0x32,0x3a,0x0a,0x49,0x06,0x24,0x5c,0xc2,0xd3,0xac,0x62,0x91,0x95,0xe4,0x79,
    0xe7,0xc8,0x37,0x6d,0x8d,0xd5,0x4e,0xa9,0x6c,0x56,0xf4,0xea,0x65,0x7a,0xae,0x08,
    0xba,0x78,0x25,0x2e,0x1c,0xa6,0xb4,0xc6,0xe8,0xdd,0x74,0x1f,0x4b,0xbd,0x8b,0x8a,
    0x70,0x3e,0xb5,0x66,0x48,0x03,0xf6,0x0e,0x61,0x35,0x57,0xb9,0x86,0xc1,0x1d,0x9e,
    0xe1,0xf8,0x98,0x11,0x69,0xd9,0x8e,0x94,0x9b,0x1e,0x87,0xe9,0xce,0x55,0x28,0xdf,
    0x8c,0xa1,0x89,0x0d,0xbf,0xe6,0x42,0x68,0x41,0x99,0x2d,0x0f,0xb0,0x54,0xbb,0x16]


js_RCON = [0x01000000, 0x02000000, 0x04000000, 0x08000000, 0x10000000, 0x20000000, 0x40000000]


def js_xtime(a):
    a <<= 1
    if a & 0x100:
        a ^= 0x11b
    return a & 0xff


def js_aes256_expand(key):
    words = [int.from_bytes(key[i * 4:i * 4 + 4], 'big') for i in range(8)]
    for i in range(8, 60):
        t = words[i - 1]
        if i % 8 == 0:
            t = ((t << 8) | (t >> 24)) & 0xffffffff  # RotWord (先拼接后截断)
            t = (js_SBOX[(t >> 24) & 0xff] << 24) | (js_SBOX[(t >> 16) & 0xff] << 16) \
                | (js_SBOX[(t >> 8) & 0xff] << 8) | js_SBOX[t & 0xff]
            t ^= js_RCON[i // 8 - 1]
        elif i % 8 == 4:
            t = (js_SBOX[(t >> 24) & 0xff] << 24) | (js_SBOX[(t >> 16) & 0xff] << 16) \
                | (js_SBOX[(t >> 8) & 0xff] << 8) | js_SBOX[t & 0xff]
        words.append(words[i - 8] ^ t)
    return words


def js_aes256_encrypt_block(words, block):
    s = [block[i] for i in range(16)]
    for i in range(16):
        s[i] ^= (words[i // 4] >> (24 - (i % 4) * 8)) & 0xff
    for rnd in range(13):
        s = [js_SBOX[b] for b in s]
        t = s[:]
        for r in range(1, 4):
            for c in range(4):
                s[r + 4 * c] = t[r + 4 * ((c + r) % 4)]
        for c in range(4):
            a = s[4 * c:4 * c + 4]
            x = a[0] ^ a[1] ^ a[2] ^ a[3]
            s[4 * c + 0] = a[0] ^ x ^ js_xtime(a[0] ^ a[1])
            s[4 * c + 1] = a[1] ^ x ^ js_xtime(a[1] ^ a[2])
            s[4 * c + 2] = a[2] ^ x ^ js_xtime(a[2] ^ a[3])
            s[4 * c + 3] = a[3] ^ x ^ js_xtime(a[3] ^ a[0])
        for i in range(16):
            s[i] ^= (words[4 * (rnd + 1) + i // 4] >> (24 - (i % 4) * 8)) & 0xff
    s = [js_SBOX[b] for b in s]
    t = s[:]
    for r in range(1, 4):
        for c in range(4):
            s[r + 4 * c] = t[r + 4 * ((c + r) % 4)]
    for i in range(16):
        s[i] ^= (words[56 + i // 4] >> (24 - (i % 4) * 8)) & 0xff
    return bytes(s)


def js_gf_mult(x, y):
    r = 0xe1000000000000000000000000000000
    z, v = 0, y
    for i in range(128):
        if (x >> (127 - i)) & 1:
            z ^= v
        if v & 1:
            v = (v >> 1) ^ r
        else:
            v >>= 1
    return z


def js_gcm_decrypt(key, b64):
    """Base64 → [12B IV][密文+16B tag] → 明文 str; 失败返回 None"""
    try:
        raw = base64.b64decode(b64.strip())
    except Exception:
        return None
    if len(raw) < 28:
        return None
    iv, ct, tag = raw[:12], raw[12:-16], raw[-16:]
    words = js_aes256_expand(key)
    j0 = iv + b'\x00\x00\x00\x01'
    cb = int.from_bytes(j0, 'big')
    out = bytearray()
    for i in range(0, len(ct), 16):
        cb = (cb & ~0xffffffff) | ((cb + 1) & 0xffffffff)
        ks = js_aes256_encrypt_block(words, cb.to_bytes(16, 'big'))
        blk = ct[i:i + 16]
        out.extend(bytes(a ^ b for a, b in zip(blk, ks)))
    # tag 校验 (失败仅告警, 不阻塞出数据)
    try:
        h = int.from_bytes(js_aes256_encrypt_block(words, b'\x00' * 16), 'big')
        y = 0
        for i in range(0, len(ct), 16):
            blk = ct[i:i + 16]
            if len(blk) < 16:
                blk = blk + b'\x00' * (16 - len(blk))
            y = js_gf_mult(y ^ int.from_bytes(blk, 'big'), h)
        lb = (0).to_bytes(8, 'big') + len(ct).to_bytes(8, 'big')
        y = js_gf_mult(y ^ int.from_bytes(lb, 'big'), h)
        e = int.from_bytes(js_aes256_encrypt_block(words, j0), 'big')
        if ((y ^ e).to_bytes(16, 'big')) != tag:
            js_log('GCM tag 不匹配(仍输出明文)')
    except Exception as e:
        js_log('tag计算异常', repr(e)[:60])
    return out.decode('utf-8', 'ignore')


def js_http(url, headers=None, data=None, method='GET', timeout=10, tries=2):
    h = {'User-Agent': js_UA, 'Accept': '*/*', 'Accept-Encoding': 'gzip'}
    if headers:
        h.update(headers)
    for attempt in range(tries):
        try:
            req = urllib.request.Request(url, data=data, headers=h, method=method)
            resp = urllib.request.urlopen(req, timeout=timeout, context=js_CTX)
            raw = resp.read()
            if raw[:2] == b'\x1f\x8b':
                raw = gzip.decompress(raw)
            return raw.decode('utf-8', 'ignore')
        except Exception as e:
            js_log('%s失败(%d/%d)' % (method, attempt + 1, tries), url[:90], repr(e)[:70])
            time.sleep(0.3)
    return ''


def js_cache_get(key):
    v = js_REQ_CACHE.get(key)
    if v and v[0] > time.time():
        return v[1]
    if v:
        js_REQ_CACHE.pop(key, None)
    return None


def js_cache_set(key, val, ttl=300):
    if len(js_REQ_CACHE) > 256:
        js_REQ_CACHE.clear()
    js_REQ_CACHE[key] = (time.time() + ttl, val)


def js_get(url, ttl=300, headers=None):
    ck = 'G|' + url
    hit = js_cache_get(ck)
    if hit is not None:
        return hit
    html = js_http(url, headers=headers)
    js_cache_set(ck, html, ttl if html else 60)
    return html


def js_host():
    hit = js_cache_get('HOST')
    if hit:
        return hit
    for hh in js_HOSTS:
        html = js_http(hh + '/cache/filterOptions/filter.json', timeout=6, tries=1)
        if html:
            js_cache_set('HOST', hh, 3600)
            return hh
    js_cache_set('HOST', js_HOSTS[0], 600)
    return js_HOSTS[0]


js_DEV_FILE = None


def js_dev_file():
    global js_DEV_FILE
    if js_DEV_FILE is None:
        try:
            js_DEV_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '.qugu_dev.json')
        except Exception:
            js_DEV_FILE = '.qugu_dev.json'
    return js_DEV_FILE


def js_isnew(force=False):
    """POST /vc/api/device/isnew → {b, newDeviceCode}; 429 等限流返回 None"""
    ck = 'DEV'
    if not force:
        hit = js_cache_get(ck)
        if hit:
            return hit
        try:  # 本地持久化: 设备令牌跨进程复用, 免冷启动重注册
            with open(js_dev_file(), 'r') as f:
                info = json.load(f)
            if info.get('b') and info.get('dev'):
                js_cache_set(ck, info, 86400)
                return info
        except Exception:
            pass
    dev = ''.join(random.choices('0123456789abcdef', k=16))
    # 请求契约 = SplashActivity 原样 (jx_all/sources/SplashActivity.java:100-260)
    body = json.dumps({
        'packageName': 'com.quguvideo.app', 'baoming': 'com.quguvideo.app',
        'version': '2.8.0', 'channel': 'baidutuiguang',
        'uid': 0, 'userName': '', 'modelName': 'Xiaomi M2012K11AC',
        'isOld000': 0, 'deviceCode': dev, 'newDeviceCode': ''}).encode('utf-8')
    resp = js_http(js_host() + '/vc/api/device/isnew', data=body, method='POST', tries=1,
                 headers={'Content-Type': 'application/json'})
    if not resp:
        return None
    try:
        j = json.loads(resp)
    except Exception:
        pt = js_gcm_decrypt(js_KEY.encode(), resp)
        try:
            j = json.loads(pt) if pt else None
        except Exception:
            j = None
    if not isinstance(j, dict):
        js_log('isnew 响应异常:', resp[:80])
        return None
    if j.get('code') not in (0, 200, None):
        js_log('isnew code=', j.get('code'), str(j.get('message'))[:60])
        if j.get('code') == 429:
            js_cache_set('DEV429', 1, 300)
        return None
    d = j.get('data') or {}
    b = str(d.get('b') or j.get('b') or '')
    ndc = str(d.get('newDeviceCode') or j.get('newDeviceCode') or dev)
    if not b:
        js_log('isnew 无 b:', str(j)[:120])
        return None
    info = {'dev': dev, 'b': b, 'ndc': ndc}
    js_cache_set(ck, info, 86400)
    try:  # 持久化设备令牌, 免冷启动重注册
        with open(js_dev_file(), 'w') as f:
            json.dump(info, f)
    except Exception:
        pass
    return info


def js_device():
    info = js_isnew()
    if info:
        return info
    # 无 b 兜底: 空设备打一次(服务端可能直接拒, 但保持请求形态合法)
    return {'dev': 'b9a1f2c3d4e5f6a7', 'b': '', 'ndc': 'b9a1f2c3d4e5f6a7'}


def js_vod_from(it):
    vid = str(it.get('videoId') or '')
    name = it.get('videoName') or ''
    pic = it.get('fengmiantu') or ''
    total = it.get('total') or 0
    serial = it.get('serial') or 0
    nep = it.get('newchapter') or ''
    isend = it.get('isend')
    remarks = it.get('remarks') or ''
    if not remarks:
        # 新版搜索结果用 serialDesc, 列表/详情用 newchapter/isend
        sd = it.get('serialDesc') or ''
        if sd:
            remarks = sd
        elif nep:
            remarks = nep
        elif isend == 1:
            remarks = '已完结'
        elif serial:
            remarks = '更新至%s' % serial
        elif total:
            remarks = '全%s集' % total
    score = it.get('score')
    if score:
        remarks = (remarks + ' ' if remarks else '') + \
                  ('%.1f' % score if isinstance(score, float) else str(score))
    return {
        "vod_id": vid, "vod_name": name, "vod_pic": pic,
        "vod_remarks": remarks,
        "vod_year": str(it.get('year') or ''),
        "vod_area": it.get('region') or '',
        "vod_actor": it.get('actor') or it.get('yanyuan') or '',
        "vod_content": it.get('blurb') or it.get('shortBlurb') or '',
        "vod_tag": it.get('class') or it.get('typeName') or '',
        "_total": total, "_serial": serial,
    }


def js_parse_list(html):
    try:
        arr = json.loads(html)
    except Exception:
        return []
    if isinstance(arr, dict):
        arr = (arr.get('data') or {}).get('videos') or []
    vods, seen = [], set()
    for it in arr if isinstance(arr, list) else []:
        v = js_vod_from(it)
        if not v['vod_id'] or v['vod_id'] in seen:
            continue
        seen.add(v['vod_id'])
        vods.append(v)
    return vods


def js_list_url(rank, typ, pg):
    """榜单接口: /cache/xinrank/{榜单}/{类型}/{页}.json"""
    return '%s/cache/xinrank/%s/%s/%d.json' % (
        js_host(), urllib.parse.quote(rank), urllib.parse.quote(typ), int(pg))


def js_cat_url(typ, cls, area, year, sort, pg):
    """全量目录接口: /cache/zhaopian/{类型}/{子类}/{地区}/{年份}/{排序}/{页}.json"""
    return '%s/cache/zhaopian/%s/%s/%s/%s/%s/%d.json' % (
        js_host(),
        urllib.parse.quote(str(typ)), urllib.parse.quote(str(cls)),
        urllib.parse.quote(str(area)), urllib.parse.quote(str(year)),
        urllib.parse.quote(str(sort)), int(pg))


def js_home_url():
    return '%s/cache/channel/%s.json' % (js_host(), urllib.parse.quote('首页'))


class JsSpider(_BaseSpider):

    def getName(self):
        return "趣谷"

    def init(self, extend=""):
        self.site = js_host()
        self._total = {}
        self._flt_cache = None

    def destroy(self):
        pass

    # ---- 从服务端 filter.json 构建筛选维度 (失败回落内置兜底) ----
    def _build_filters(self):
        if self._flt_cache is not None:
            return self._flt_cache
        out = {}
        raw = js_get(js_host() + '/cache/filterOptions/filter.json', ttl=3600)
        j = None
        try:
            j = json.loads(raw) if raw else None
        except Exception:
            j = None
        if isinstance(j, list):
            for c in j:
                name = c.get('name')
                if not name:
                    continue
                # 少儿虽在 filter.json 但列表接口 404, 跳过以免空分类
                if name not in js_TYPES:
                    continue
                cls = [x.get('name') for x in (c.get('children') or []) if x.get('name')]
                out[name] = {
                    'sort': c.get('sort') or ['最热', '最新', '评分'],
                    'cls': cls or ['全部'],
                    'region': ['全部'] + [r for r in (c.get('region') or []) if r != '全部'] if c.get('region') else ['全部'],
                    'year': ['全部'] + [y for y in (c.get('year') or []) if y != '全部'] if c.get('year') else ['全部'],
                }
        for t in js_TYPES:
            if t not in out:
                out[t] = js_FALLBACK_FILTER.get(t, {'sort': ['最热', '最新', '评分'],
                                                 'cls': ['全部'], 'region': ['全部'], 'year': ['全部']})
        self._flt_cache = out
        return out

    def homeContent(self, filter):
        classes = []
        for t in js_TYPES:
            classes.append({"type_id": t, "type_name": t})
        # 「榜单」子分类: 每个榜单一个分类 (走 /cache/xinrank/)
        for r in js_RANKS:
            classes.append({"type_id": '榜:' + r, "type_name": '榜单·' + r})

        result = {"class": classes}
        if not filter:
            return result

        flt = self._build_filters()
        filters = {}
        for t in js_TYPES:
            f = flt.get(t, {})
            dims = [
                {"key": "sort", "name": "排序",
                 "value": [{"n": s, "v": s} for s in f.get('sort', ['最热', '最新', '评分'])]},
                {"key": "cls", "name": "类型",
                 "value": [{"n": s, "v": s} for s in f.get('cls', ['全部'])]},
                {"key": "area", "name": "地区",
                 "value": [{"n": s, "v": s} for s in f.get('region', ['全部'])]},
                {"key": "year", "name": "年份",
                 "value": [{"n": s, "v": s} for s in f.get('year', ['全部'])]},
            ]
            filters[t] = dims
        # 榜单分类不可再筛 (接口是固定的榜), 给一个空筛提示
        for t in js_RANK_TID:
            filters[t] = [{"key": "rank", "name": "榜单",
                           "value": [{"n": r, "v": r} for r in js_RANKS]}]
        result["filters"] = filters
        return result

    def homeVideoContent(self):
        """首页推荐: 用 /cache/channel/首页.json 的全部板块, 覆盖所有分类推荐"""
        vods, seen = [], set()
        raw = js_get(js_home_url(), ttl=600)
        try:
            secs = json.loads(raw) if raw else []
        except Exception:
            secs = []
        for s in secs if isinstance(secs, list) else []:
            for it in (s.get('data') or []):
                v = js_vod_from(it)
                if not v['vod_id'] or v['vod_id'] in seen:
                    continue
                seen.add(v['vod_id'])
                vods.append(v)
        if not vods:
            # 兜底: 榜单接口拼首页
            for r in js_RANKS:
                vods.extend(js_parse_list(js_get(js_list_url(r, '全部', 1), ttl=600)))
        return {"list": vods}

    def categoryContent(self, tid, pg, filter, extend):
        try:
            pg = int(pg)
        except Exception:
            pg = 1
        if pg < 1:
            pg = 1

        # ---- 榜单分类 (榜:热播榜 等) ----
        if tid in js_RANK_TID:
            rank = js_RANK_TID[tid]
            if isinstance(extend, dict) and extend.get('rank') in js_RANKS:
                rank = extend['rank']
            vods = js_parse_list(js_get(js_list_url(rank, '全部', pg)))
            for v in vods:
                self._total[v['vod_id']] = (v.get('_total'), v.get('_serial'))
            # 榜单固定 10 条/页, 实测最多 10 页
            return {"list": vods, "page": pg,
                    "pagecount": pg + 1 if (len(vods) >= 10 and pg < 10) else pg,
                    "limit": 10, "total": pg * 10 if len(vods) >= 10 else (pg - 1) * 10 + len(vods)}

        # ---- 全量目录分类 (剧集/电影/综艺/动漫/纪录片) ----
        typ = tid if tid in js_TYPES else (js_TYPES[0] if tid not in js_RANK_TID else '电影')
        ex = extend if isinstance(extend, dict) else {}
        sort = ex.get('sort') or '最新'
        cls = ex.get('cls') or '全部'
        area = ex.get('area') or '全部'
        year = ex.get('year') or '全部'
        # extend 有时以字符串 "分类-子类" 形式传入
        if not isinstance(extend, dict) and extend:
            parts = str(extend).split('-')
            if len(parts) >= 1:
                typ = parts[0] if parts[0] in js_TYPES else typ
            if len(parts) >= 2:
                cls = parts[1]

        vods = js_parse_list(js_get(js_cat_url(typ, cls, area, year, sort, pg)))
        for v in vods:
            self._total[v['vod_id']] = (v.get('_total'), v.get('_serial'))
        # 每页 21 条; 满页则下一页面很可能还有 (实测最大 50 页)
        has_next = len(vods) >= js_PAGE_SIZE
        pagecount = pg + 1 if (has_next and pg < 50) else pg
        return {"list": vods, "page": pg, "pagecount": pagecount,
                "limit": js_PAGE_SIZE,
                "total": ((pg - 1) * js_PAGE_SIZE + len(vods)) if not has_next else (pagecount * js_PAGE_SIZE)}

    def searchContent(self, key, quick, pg="1"):
        try:
            pg = int(pg)
        except Exception:
            pg = 1
        if not key:
            return {"list": [], "page": pg}
        url = '%s/vc/api/search/%s/%d.json?version=2.8.0' % (
            js_host(), urllib.parse.quote(key), pg)
        vods = js_parse_list(js_get(url, ttl=180))
        for v in vods:
            self._total[v['vod_id']] = (v.get('_total'), v.get('_serial'))
        return {"list": vods, "page": pg}

    def detailContent(self, array):
        vid = str(array[0] if isinstance(array, list) else array)
        m = re.search(r'\d+', vid)
        if not m:
            return {"list": []}
        vid = m.group(0)
        url = '%s/cache/videos/%d/%s.json?baoming=com.quguvideo.app&version=2.8.0&channel=baidutuiguang' % (
            js_host(), int(vid) // 100, vid)
        raw = js_get(url, ttl=600)
        j = None
        if raw:
            try:
                j = json.loads(raw)
            except Exception:
                pt = js_gcm_decrypt(js_KEY.encode(), raw)
                if pt:
                    try:
                        j = json.loads(pt)
                    except Exception:
                        j = None
        eps = []
        vod = {"vod_id": vid, "vod_name": "", "vod_pic": "", "vod_content": "",
               "vod_year": "", "vod_area": "", "vod_actor": "", "vod_remarks": ""}
        if isinstance(j, dict):
            pl = j.get('playUrlList') or []
            for i, e in enumerate(pl):
                nm = str(e.get('name') or (i + 1))
                eps.append(('第%s集' % nm.zfill(2), '%s-%s' % (vid, e.get('ji'))))
            vod.update({
                "vod_name": j.get('videoName') or '',
                "vod_pic": j.get('fengmiantu') or '',
                "vod_year": str(j.get('year') or ''),
                "vod_area": j.get('region') or '',
                "vod_actor": j.get('actor') or '',
                "vod_content": j.get('blurb') or j.get('shortBlurb') or '',
                "vod_remarks": j.get('remarks') or j.get('newchapter') or '',
            })
        if not eps:
            eps = [('第01集', '%s-1' % vid)]
        vod["vod_play_from"] = '趣谷'
        vod["vod_play_url"] = '#'.join('$'.join(x) for x in eps)
        return {"list": [vod]}

    def _playurl(self, sid, ji, info, ji_index=0):
        q = urllib.parse.urlencode({
            'sid': sid, 'ji': ji, 'jiIndex': ji_index, 't': '0', 'y': '0',
            'isjiid': '1', 'androidId': info['dev'], 'modelName': 'Xiaomi M2012K11AC',
            'newDeviceCode': info['ndc'], 'b': info['b'],
            'version': '2.8.0', 'baoming': 'com.quguvideo.app',
            'channel': 'baidutuiguang'})
        vuk = hashlib.md5((sid + js_KEY).encode()).hexdigest()
        raw = js_http(js_host() + '/vc/api/video/playurl?' + q,
                    headers={'vuk': vuk}, tries=1)
        if not raw:
            return None
        try:
            j = json.loads(raw)
        except Exception:
            pt = js_gcm_decrypt(js_KEY.encode(), raw)
            try:
                j = json.loads(pt) if pt else None
            except Exception:
                j = None
        return j if isinstance(j, dict) else None

    def playerContent(self, flag, id, vipFlags):
        pid = str(id or '')
        m = re.fullmatch(r'(\d+)-(\d+)', pid)
        header = {"User-Agent": js_UA}
        if not m:
            return {"parse": 0, "playUrl": "", "url": "", "header": header}
        sid, ji = m.group(1), m.group(2)
        info = js_device()
        pj = self._playurl(sid, ji, info)
        code = (pj or {}).get('code')
        if code in (10401, 10303) or pj is None:
            # 设备记录失效/缺失 → 重注册一次再试
            info = js_isnew(force=True) or info
            pj = self._playurl(sid, ji, info)
            code = (pj or {}).get('code')
        url = ((pj or {}).get('data') or {}).get('url') or ''
        if url and js_DECOY_MARK in url:
            js_log('命中反爬诱饵(66.m3u8), code=', code)
        return {"parse": 0, "playUrl": "", "url": url, "header": header}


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
# 模块：PoSpider（由 tvtool 合并，来源：艾里冠希）
# ======================================================================

try:
    from spider import Spider
except Exception:
    Spider = None
try:
    import re
except Exception:
    re = None


class PoSpider(_BaseSpider):

    def __init__(self):
        super().__init__()
        self.name = "自訂影音選單"
        
        # 寫入文字清單
        self.raw_data = """
艾里,#genre#
小哥哥艾里大人版配對性愛影片外流,https://K18porn.cc/video/K31434.html
台灣小哥哥艾里外流第三視角無碼無刪減,https://K18porn.cc/video/K30950.html
小哥哥艾里外流約炮配對最愛倪,https://K18porn.cc/video/K29704.html
小哥哥艾里外流DJ Sakura Fans17外流,https://K18porn.cc/video/K29361.html
小哥哥艾里外流 Singapore DJ刺青妹,https://K18porn.cc/video/K29205.html
小哥哥艾理外流 K36D大奶蘇離性愛影片流出 K10分鐘完整版,https://K18porn.cc/video/K29193.html
小哥哥艾里外流 ktv後入大奶波尼,https://K18porn.cc/video/K29125.html
小哥哥艾理外流 新加坡DJ-SAKURA 蘇櫻花 VS 克里斯,https://K18porn.cc/video/K29034.html
小哥哥艾里外流 後入大腿刺青妹,https://K18porn.cc/video/K28972.html
小哥哥艾理外流 我弟很猛,https://K18porn.cc/video/K28943.html
台灣綜藝av影片 小哥哥艾里外流 大人版配對 以若,https://K18porn.cc/video/K28877.html
小哥哥艾里外流 大人版配對 K3p姐妹花,https://K18porn.cc/video/K28876.html
台灣綜藝av影片外流 小哥哥艾里大戰36D大奶女網紅,https://K18porn.cc/video/K28815.html
台灣本土自拍 小哥哥艾理 雙馬尾正妹大戰78萬粉大屌男DJ,https://K18porn.cc/video/K28772.html
台灣本土自拍 小哥哥艾理外流 ktv大戰36D大奶蘇離性愛影片外流,https://K18porn.cc/video/K28750.html
台灣小哥哥艾理外流 街頭採訪3p大戰情侶,https://K18porn.cc/video/K28738.html
台灣本土自拍 小哥哥艾里外流 台灣明日花綺羅 大人版配對,https://K18porn.cc/video/K28645.html
台灣本土自拍 小哥哥艾理外流 仙女她媽,https://K18porn.cc/video/K28643.html
台灣本土自拍 小哥哥艾理外流 最新片 騷B大戰人頭馬,https://K18porn.cc/video/K28637.html
台灣綜藝av 本土a片 小哥哥艾里外流 梨花渿下集,https://K18porn.cc/video/K28612.html
台灣綜藝av 本土a片 小哥哥艾里外流 梨花渿上集,https://K18porn.cc/video/K28611.html
台灣本土自拍 小哥哥艾里 側拍版Part1,https://K18porn.cc/video/28603/K28603.html
台灣綜藝av 小哥哥艾里外流 一男大戰兩女多人運動 最後爽口爆,https://K18porn.cc/video/K28589.html
台灣綜藝av 小哥哥艾里 蘇離Part1 性愛影片外流,https://K18porn.cc/video/K28586.html
台灣綜藝av 小哥哥艾里 蘇離Part2 性愛影片外流,https://K18porn.cc/video/K28585.html
台灣綜藝av 小哥哥艾里 蘇離Part4 性愛影片外流,https://K18porn.cc/video/K28581.html
台灣綜藝av 小哥哥艾里 蘇離Part3 性愛影片外流,https://K18porn.cc/video/K28580.html
台灣綜藝av 小哥哥艾理 神秘嘉賓 影片外流,https://K18porn.cc/video/K28579.html
台灣綜藝av 小哥哥艾里 姊妹雙飛 真槍實彈 不看可惜,https://K18porn.cc/video/K28448.html
台灣綜藝av 小哥哥艾里最新流出 Part2,https://K18porn.cc/video/K28435.html
台灣綜藝av 小哥哥艾里最新流出 Part1,https://K18porn.cc/video/K28434.html
台灣av 小哥哥艾里02,https://K18porn.cc/video/K28426.html
台灣av 小哥哥艾里01,https://K18porn.cc/video/K28418.html

星國冠希,#genre#
星國冠希外流影片合輯,https://K18porn.cc/video/K8653.html
25~K27星國冠希玩遍女網紅58部性愛片流出「男粉看完全崩潰,https://K18porn.cc/video/K6094.html
Part11 新加坡陳冠希《Joal Ong》爽吃女網紅58部愛愛影片流出,https://K18porn.cc/video/K3256.html
Part10 新加坡陳冠希《Joal Ong》爽吃女網紅58部愛愛影片流出,https://K18porn.cc/video/K3255.html
Part9 新加坡陳冠希《Joal Ong》爽吃女網紅58部愛愛影片流出,https://K18porn.cc/video/K3254.html
Part8 新加坡陳冠希《Joal Ong》爽吃女網紅58部愛愛影片流出,https://K18porn.cc/video/K3253.html
Part7 新加坡陳冠希《Joal Ong》爽吃女網紅58部愛愛影片流出,https://K18porn.cc/video/K3252.html
Part6 新加坡陳冠希《Joal Ong》爽吃女網紅58部愛愛影片流出,https://K18porn.cc/video/K3251.html
Part5 新加坡陳冠希《Joal Ong》爽吃女網紅58部愛愛影片流出,https://K18porn.cc/video/K3250.html
Part4 新加坡陳冠希《Joal Ong》爽吃女網紅58部愛愛影片流出,https://K18porn.cc/video/K3249.html
Part3 新加坡陳冠希《Joal Ong》爽吃女網紅58部愛愛影片流出,https://K18porn.cc/video/K3248.html
Part2 新加坡陳冠希《Joal Ong》爽吃女網紅58部愛愛影片流出,https://K18porn.cc/video/K3246.html
Part1 新加坡陳冠希《Joal Ong》爽吃女網紅58部愛愛影片流出,https://K18porn.cc/video/K3245.html
Part12 星國冠希玩遍女網紅58部性愛片流出,https://K18porn.cc/video/K3095.html
Part11 星國冠希玩遍女網紅58部性愛片流出,https://K18porn.cc/video/K3094.html
Part10 星國冠希玩遍女網紅58部性愛片流出,https://K18porn.cc/video/K3093.html
Part9 星國冠希玩遍女網紅58部性愛片流出,https://K18porn.cc/video/K3092.html
Part8 星國冠希玩遍女網紅58部性愛片流出,https://K18porn.cc/video/K3091.html
Part7 星國冠希玩遍女網紅58部性愛片流出,https://K18porn.cc/video/K3090.html
星國冠希玩遍女網紅第二彈-美妝達人BELLYWELLYJELLY(5),https://K18porn.cc/video/K3036.html
JOAL ONG 星國冠希玩遍女網紅第二彈-知名網紅 Xuen Yen,https://K18porn.cc/video/K3030.html
新加坡版陈冠希性爱短片流出 K1号女主 BUNNYJANJAN 2,https://K18porn.cc/video/K2976.html
Part10星國冠希玩遍女網紅58部性愛片流出,https://K18porn.cc/video/K2972.html
Part9星國冠希玩遍女網紅58部性愛片流出,https://K18porn.cc/video/K2971.html
Part8星國冠希玩遍女網紅58部性愛片流出,https://K18porn.cc/video/K2970.html
Part7星國冠希玩遍女網紅58部性愛片流出,https://K18porn.cc/video/K2969.html
Part6星國冠希玩遍女網紅58部性愛片流出,https://K18porn.cc/video/K2968.html
新加坡版陈冠希性爱短片流出 K1号女主 BUNNYJANJAN 3,https://K18porn.cc/video/K2939.html
星國冠希玩遍女網紅第二彈-美妝達人BELLYWELLYJELLY(4),https://K18porn.cc/video/K2938.html
星國冠希玩遍女網紅第二彈-美妝達人BELLYWELLYJELLY(3),https://K18porn.cc/video/K2937.html
星國冠希玩遍女網紅第二彈-美妝達人BELLYWELLYJELLY(2),https://K18porn.cc/video/K2936.html
星國冠希玩遍女網紅第二彈-美妝達人BELLYWELLYJELLY(1),https://K18porn.cc/video/K2935.html
"""
        self.channels = []
        self.categories = []
        self._parse_raw_data()

    def getName(self):
        return self.name

    def init(self, extend=""):
        pass

    def _parse_raw_data(self):
        current_category = "預設分類"
        self.categories = []
        self.channels = []
        idx = 1

        for line in self.raw_data.strip().split("\n"):
            line = line.strip()
            if not line:
                continue

            if "#genre#" in line:
                current_category = line.split(",")[0].strip()
                if current_category not in [c["type_id"] for c in self.categories]:
                    self.categories.append({
                        "type_name": current_category,
                        "type_id": current_category
                    })
            else:
                parts = line.split(",")
                if len(parts) >= 2:
                    title = parts[0].strip()
                    page_url = parts[1].strip()
                    match = re.search(r'/video/(\d+)', page_url)
                    if match:
                        video_id = match.group(1)
                        m3u8_url = f"https://cdn.18porn.cc/videos/{video_id}/{video_id}.m3u8"
                        self.channels.append({
                            "id": str(idx),
                            "name": title,
                            "url": m3u8_url,
                            "category": current_category
                        })
                        idx += 1

    def get_channels(self):
        return self.channels

    def homeContent(self, filter):
        return {
            "class": self.categories,
            "list": [],
            "filters": {}
        }

    def homeVideoContent(self):
        channels = self.get_channels()
        videos = []
        for item in channels:
            videos.append({
                "vod_id": item["id"],
                "vod_name": item["name"],
                "vod_pic": "",
                "vod_remarks": item["category"]
            })
        return {"list": videos}

    def categoryContent(self, tid, page, filter, ext):
        channels = self.get_channels()
        videos = []

        for item in channels:
            if tid and item["category"] != tid:
                continue
            videos.append({
                "vod_id": item["id"],
                "vod_name": item["name"],
                "vod_pic": "",
                "vod_remarks": item["category"]
            })

        pg = int(page) if page else 1
        return {
            "list": videos,
            "page": pg,
            "pagecount": 1,
            "limit": len(videos),
            "total": len(videos)
        }

    def detailContent(self, array):
        if not array:
            return {"list": []}

        vod_id = str(array[0])
        channels = self.get_channels()
        target = None

        for item in channels:
            if item["id"] == vod_id:
                target = item
                break

        if not target:
            return {"list": []}

        return {
            "list": [
                {
                    "vod_id": target["id"],
                    "vod_name": target["name"],
                    "vod_pic": "",
                    "vod_remarks": target["category"],
                    "vod_content": target["name"],
                    "vod_play_from": "播放鏈接",
                    "vod_play_url": f"在線播放${target['url']}"
                }
            ]
        }

    def searchContent(self, key, quick, page="1"):
        if not key:
            return {"list": []}

        key = str(key).lower()
        channels = self.get_channels()
        videos = []

        for item in channels:
            if key in item["name"].lower():
                videos.append({
                    "vod_id": item["id"],
                    "vod_name": item["name"],
                    "vod_pic": "",
                    "vod_remarks": item["category"]
                })

        return {"list": videos}

    def searchContentPage(self, keywords, quick, page):
        return self.searchContent(keywords, quick, page)

    def playerContent(self, flag, pid, vipFlags):
        # 設定播放請求 Header
        return {
            "parse": 0,
            "playUrl": "",
            "url": pid,
            "header": {
                "Referer": "https://18porn.cc/",
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            }
        }

    def liveContent(self, url):
        channels = self.get_channels()
        lines = ["#EXTM3U"]
        for item in channels:
            lines.append(f'#EXTINF:-1 group-title="{item["category"]}",{item["name"]}')
            lines.append(item["url"])
        return "\n".join(lines)

    def localProxy(self, params):
        return {}

    def destroy(self):
        return "Destroy"


# ======================================================================
# 模块：WaSpider（由 tvtool 合并，来源：琉璃神社）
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


wa_HAS_CURL_CFFI = True


wa_MINOR_KEYWORDS = ['萝莉', '幼女', '少女', '童', 'teen', 'loli', 'schoolgirl', '未成年']


def wa_is_minor(text):
    if not text:
        return False
    t = text.lower()
    return any(kw.lower() in t for kw in wa_MINOR_KEYWORDS)


wa_CATEGORIES = [
    {"type_id": "119", "type_name": "不卡资源"},
    {"type_id": "120", "type_name": "国产视频"},
    {"type_id": "121", "type_name": "中文字幕"},
    {"type_id": "122", "type_name": "国产传媒"},
    {"type_id": "123", "type_name": "日本有码"},
    {"type_id": "124", "type_name": "日本无码"},
    {"type_id": "125", "type_name": "欧美无码"},
    {"type_id": "126", "type_name": "强干乱伦"},
    {"type_id": "127", "type_name": "制服诱惑"},
    {"type_id": "128", "type_name": "国产主播"},
    {"type_id": "129", "type_name": "激情动漫"},
    {"type_id": "130", "type_name": "明星换脸"},
    {"type_id": "131", "type_name": "抖阴视频"},
    {"type_id": "244", "type_name": "51资源"},
    {"type_id": "254", "type_name": "国产自拍"},
    {"type_id": "255", "type_name": "熟女人妻"},
    {"type_id": "257", "type_name": "百合剧情"},
    {"type_id": "258", "type_name": "美乳巨乳"},
    {"type_id": "259", "type_name": "强歼乱伦"},
    {"type_id": "260", "type_name": "抖音视频"},
    {"type_id": "261", "type_name": "韩国主播"},
    {"type_id": "262", "type_name": "网红头条"},
    {"type_id": "263", "type_name": "网曝黑料"},
    {"type_id": "264", "type_name": "欧美无码"},
    {"type_id": "266", "type_name": "AV解说"},
    {"type_id": "286", "type_name": "兔儿资源"},
    {"type_id": "304", "type_name": "精品推荐"},
    {"type_id": "305", "type_name": "主播秀色"},
    {"type_id": "306", "type_name": "日本有码"},
    {"type_id": "307", "type_name": "日本无码"},
    {"type_id": "308", "type_name": "中文字幕"},
    {"type_id": "310", "type_name": "性感人妻"},
    {"type_id": "311", "type_name": "强歼乱伦"},
    {"type_id": "312", "type_name": "欧美情色"},
    {"type_id": "313", "type_name": "三级伦理"},
    {"type_id": "314", "type_name": "卡通动漫"},
    {"type_id": "315", "type_name": "丝袜OL"},
    {"type_id": "329", "type_name": "库库资源"},
    {"type_id": "330", "type_name": "日本有码"},
    {"type_id": "331", "type_name": "无码中文"},
    {"type_id": "332", "type_name": "有码中文"},
    {"type_id": "333", "type_name": "日本无码"},
    {"type_id": "334", "type_name": "国产视频"},
    {"type_id": "335", "type_name": "欧美高清"},
    {"type_id": "336", "type_name": "动漫剧情"},
    {"type_id": "358", "type_name": "琉璃资源"},
    {"type_id": "359", "type_name": "欧美精品"},
    {"type_id": "360", "type_name": "偷拍自拍"},
    {"type_id": "361", "type_name": "国产精品"},
    {"type_id": "362", "type_name": "乱伦系列"},
    {"type_id": "363", "type_name": "主播网红"},
    {"type_id": "364", "type_name": "黑料网曝"},
    {"type_id": "365", "type_name": "高清无码"},
    {"type_id": "366", "type_name": "中文字幕"},
    {"type_id": "367", "type_name": "学生妹"},
    {"type_id": "368", "type_name": "动漫精选"},
    {"type_id": "369", "type_name": "高清有码"},
    {"type_id": "370", "type_name": "森林资源"},
    {"type_id": "371", "type_name": "精品推荐"},
    {"type_id": "372", "type_name": "国产情色"},
    {"type_id": "373", "type_name": "亚洲无码"},
    {"type_id": "374", "type_name": "亚洲有码"},
    {"type_id": "375", "type_name": "中文字幕"},
    {"type_id": "376", "type_name": "强*乱伦"},
    {"type_id": "377", "type_name": "欧美精品"},
    {"type_id": "379", "type_name": "日本精品"},
    {"type_id": "380", "type_name": "Cosplay"},
    {"type_id": "381", "type_name": "野外露出"},
    {"type_id": "382", "type_name": "网红流出"},
    {"type_id": "386", "type_name": "黄瓜资源"},
    {"type_id": "387", "type_name": "国产自拍"},
    {"type_id": "388", "type_name": "日本无码"},
    {"type_id": "389", "type_name": "主播系列"},
    {"type_id": "390", "type_name": "欧美精品"},
    {"type_id": "391", "type_name": "AI短剧"},
]


class WaSpider(_BaseSpider):
    def __init__(self):
        super().__init__()
        self.siteUrl = "https://wap.llss14.cc/llss"
        self.rawSite = "https://wap.llss14.cc/llss"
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
            if wa_HAS_CURL_CFFI:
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
            return "https://wap.llss14.cc" + url
        return self.siteUrl + "/" + url

    # ==================== 解析视频列表 ====================
    def _parse_videos(self, html):
        """从HTML中解析视频列表 (llss模板, 封面data-original, 标题alt)"""
        vod_list = []
        pattern = r'<a[^>]*href="/llss/index\.php/vod/detail/id/(\d+)\.html"[^>]*>(.*?)</a>'
        for vid, content in re.findall(pattern, html, re.S):
            # 封面
            cover_m = re.search(r'data-original="([^"]+)"', content)
            if not cover_m:
                cover_m = re.search(r'data-src="([^"]+)"', content)
            cover = cover_m.group(1) if cover_m else ""
            # 标题 (alt属性)
            title_m = re.search(r'alt="([^"]+)"', content)
            title = title_m.group(1) if title_m else ""
            if not title:
                # 兜底: vod-name div
                name_m = re.search(r'class="vod-name"[^>]*>(.*?)</div>', content, re.S)
                if name_m:
                    title = re.sub(r'<[^>]+>', '', name_m.group(1)).strip()
            if not title or wa_is_minor(title):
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
        classes = [{"type_id": c["type_id"], "type_name": c["type_name"]} for c in wa_CATEGORIES]
        result["class"] = classes
        filters = {}
        for c in wa_CATEGORIES:
            filters[c["type_id"]] = []
        result["filters"] = filters
        html = self._fetch(self.siteUrl + "/")
        result["list"] = self._parse_videos(html) if html else []
        return result

    # ==================== 2. categoryContent ====================
    def categoryContent(self, tid, page=1, *args):
        result = {}
        page = int(page)
        url = f"{self.siteUrl}/index.php/vod/type/id/{tid}.html"
        if page > 1:
            url += f"?page={page}"
        html = self._fetch(url)
        vod_list = self._parse_videos(html)
        # 分页 (站点分页链接可能由JS加载, 默认999页)
        pages = re.findall(r'/llss/index\.php/vod/type/id/' + re.escape(tid) + r'\.html\?page=(\d+)', html)
        max_page = max(int(p) for p in pages) if pages else 999
        result["page"] = page
        result["pagecount"] = max_page
        result["limit"] = 12
        result["total"] = max_page * 12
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
            # 详情页
            dhtml = self._fetch(f"{self.siteUrl}/index.php/vod/detail/id/{vod_id}.html")
            if not dhtml:
                continue
            # 标题
            title_m = re.search(r'<title>(.*?)</title>', dhtml, re.S)
            vod_name = ""
            if title_m:
                vod_name = title_m.group(1).split('在线观看')[0].strip()
                vod_name = vod_name.strip('《》')
            if not vod_name:
                name_m = re.search(r'class="vod-name"[^>]*>(.*?)</div>', dhtml, re.S)
                if name_m:
                    vod_name = re.sub(r'<[^>]+>', '', name_m.group(1)).strip()
            if wa_is_minor(vod_name):
                continue
            # 封面
            cover_m = re.search(r'data-original="([^"]+)"', dhtml)
            if not cover_m:
                cover_m = re.search(r'data-src="([^"]+)"', dhtml)
            vod_pic = cover_m.group(1) if cover_m else ""
            # 播放页
            play_url = ""
            play_from = "ytm3u8"
            phtml = self._fetch(f"{self.siteUrl}/index.php/vod/play/id/{vod_id}/sid/1/nid/1.html")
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
                            play_from = pa.get('from', 'ytm3u8')
                        except Exception:
                            pass
                # 兜底: 直接找m3u8
                if not play_url:
                    m3u8_m = re.search(r'(https?://[^\s"\'<>]+\.m3u8[^\s"\'<>]*)', phtml)
                    if m3u8_m:
                        play_url = m3u8_m.group(1)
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
        url = f"{self.siteUrl}/index.php/vod/search/wd/{key_enc}.html"
        html = self._fetch(url)
        vod_list = self._parse_videos(html)
        result["page"] = page
        result["pagecount"] = 1
        result["limit"] = 12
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
        return "琉璃神社 Spider loaded"

    def getName(self):
        return "琉璃神社"

    def destroy(self):
        self._session = None


# ======================================================================
# 模块：XnSpider（由 tvtool 合并，来源：淫窝市）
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


xn_HAS_CURL_CFFI = True


xn_MINOR_KEYWORDS = ['萝莉', '幼女', '少女', '童', 'teen', 'loli', 'schoolgirl', '未成年']


def xn_is_minor(text):
    if not text:
        return False
    t = text.lower()
    return any(kw.lower() in t for kw in xn_MINOR_KEYWORDS)


xn_CATEGORIES = [
    {"type_id": "122", "type_name": "乐播平台"},
    {"type_id": "123", "type_name": "亚洲情色"},
    {"type_id": "124", "type_name": "重口色情"},
    {"type_id": "126", "type_name": "丝袜长腿"},
    {"type_id": "127", "type_name": "卡通动画"},
    {"type_id": "128", "type_name": "女同性恋"},
    {"type_id": "129", "type_name": "制服诱惑"},
    {"type_id": "130", "type_name": "中文字幕"},
    {"type_id": "131", "type_name": "巨乳美乳"},
    {"type_id": "132", "type_name": "强奸乱伦"},
    {"type_id": "133", "type_name": "熟女人妻"},
    {"type_id": "134", "type_name": "欧美性爱"},
    {"type_id": "135", "type_name": "无码专区"},
    {"type_id": "136", "type_name": "国产自拍"},
    {"type_id": "137", "type_name": "国产主播"},
    {"type_id": "138", "type_name": "人兽性交"},
    {"type_id": "272", "type_name": "桃花资源"},
    {"type_id": "285", "type_name": "奥斯卡资源"},
    {"type_id": "376", "type_name": "色猫资源"},
    {"type_id": "404", "type_name": "老色逼资源"},
    {"type_id": "451", "type_name": "杏吧"},
]


class XnSpider(_BaseSpider):
    def __init__(self):
        super().__init__()
        self.siteUrl = "https://xn---0921-cfavg-pd0t.yinwoshi.sbs"
        self.rawSite = "https://xn---0921-cfavg-pd0t.yinwoshi.sbs"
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
            if xn_HAS_CURL_CFFI:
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
        """从HTML中解析视频列表 (avnvtuan模板, 封面data-original, 标题span.vodname)"""
        vod_list = []
        # 匹配 <li>...</li> 中含vod-play的卡片
        li_pattern = r'<li[^>]*>(.*?)</li>'
        for li_content in re.findall(li_pattern, html, re.S):
            # 播放链接
            play_m = re.search(r'/vod-play/id-(\d+)\.html', li_content)
            if not play_m:
                continue
            vid = play_m.group(1)
            # 封面 (data-original懒加载)
            cover_m = re.search(r'data-original="([^"]+\.(?:jpg|png|jpeg|webp))"', li_content)
            if not cover_m:
                cover_m = re.search(r'<img[^>]*src="([^"]+\.(?:jpg|png|jpeg|webp))"', li_content)
            cover = cover_m.group(1) if cover_m else ""
            # 标题 (span.vodname)
            title_m = re.search(r'class="vodname"[^>]*>(.*?)</span>', li_content, re.S)
            title = ""
            if title_m:
                title = re.sub(r'<[^>]+>', '', title_m.group(1)).strip()
            if not title:
                # 兜底: alt属性
                alt_m = re.search(r'alt="([^"]+)"', li_content)
                title = alt_m.group(1) if alt_m else ""
            if not title or xn_is_minor(title):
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
        classes = [{"type_id": c["type_id"], "type_name": c["type_name"]} for c in xn_CATEGORIES]
        result["class"] = classes
        filters = {}
        for c in xn_CATEGORIES:
            filters[c["type_id"]] = []
        result["filters"] = filters
        # 首页为导航页, 抓取首个分类页兜底
        html = self._fetch(self.siteUrl + "/vod-type/id-122-by-time-pg-1.html")
        result["list"] = self._parse_videos(html) if html else []
        return result

    # ==================== 2. categoryContent ====================
    def categoryContent(self, tid, page=1, *args):
        result = {}
        page = int(page)
        url = f"{self.siteUrl}/vod-type/id-{tid}-by-time-pg-{page}.html"
        html = self._fetch(url)
        vod_list = self._parse_videos(html)
        # 分页
        pages = re.findall(r'/vod-type/id/' + re.escape(tid) + r'-by-time-pg-(\d+)\.html', html)
        max_page = max(int(p) for p in pages) if pages else 999
        result["page"] = page
        result["pagecount"] = max_page
        result["limit"] = 20
        result["total"] = max_page * 20
        result["list"] = vod_list
        return result

    # ==================== 3. detailContent (播放页兼详情) ====================
    def detailContent(self, ids, *args):
        result = {}
        vod_list = []
        if isinstance(ids, str):
            ids = [ids]
        for vod_id in ids:
            if not vod_id:
                continue
            # 播放页兼详情页
            html = self._fetch(f"{self.siteUrl}/vod-play/id-{vod_id}.html")
            if not html:
                continue
            # 标题
            title_m = re.search(r'<title>(.*?)</title>', html, re.S)
            vod_name = ""
            if title_m:
                vod_name = title_m.group(1).split(' - ')[0].strip()
                vod_name = vod_name.split(',')[0].strip()
            if not vod_name:
                h1_m = re.search(r'<h[1-6][^>]*>(.*?)</h[1-6]>', html, re.S)
                if h1_m:
                    vod_name = re.sub(r'<[^>]+>', '', h1_m.group(1)).strip()
            if xn_is_minor(vod_name):
                continue
            # 封面
            cover_m = re.search(r'data-original="([^"]+\.(?:jpg|png|jpeg|webp))"', html)
            if not cover_m:
                cover_m = re.search(r'<img[^>]*src="([^"]+\.(?:jpg|png|jpeg|webp))"', html)
            vod_pic = cover_m.group(1) if cover_m else ""
            # m3u8: 从iframe的ckplayer player.php?url=参数中提取
            play_url = ""
            iframe_m = re.search(r'<iframe[^>]*src="([^"]+)"', html)
            if iframe_m:
                iframe_src = iframe_m.group(1)
                # 从URL参数中提取url
                parsed = urllib.parse.urlparse(iframe_src)
                params = urllib.parse.parse_qs(parsed.query)
                if 'url' in params:
                    play_url = params['url'][0]
            # 兜底: 直接找m3u8
            if not play_url:
                m3u8_m = re.search(r'(https?://[^\s"\'<>]+\.m3u8[^\s"\'<>]*)', html)
                if m3u8_m:
                    play_url = m3u8_m.group(1)
            # 兜底: player.php?url= 在其他位置
            if not play_url:
                pp_m = re.search(r'player\.php\?url=([^"\'&\s]+)', html)
                if pp_m:
                    play_url = urllib.parse.unquote(pp_m.group(1))
            if play_url and '$' not in play_url:
                play_url = f"第1集${play_url}"
            vod_list.append({
                "vod_id": vod_id,
                "vod_name": vod_name,
                "vod_pic": self._abs_url(vod_pic),
                "vod_play_from": "ckplayer",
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
        # 尝试多种搜索格式
        html = ""
        for url in [
            f"{self.siteUrl}/vod-search/wd-{key_enc}-by-time-pg-{page}.html",
            f"{self.siteUrl}/vod-search/wd-{key_enc}.html",
            f"{self.siteUrl}/?wd={key_enc}",
        ]:
            html = self._fetch(url)
            if html and '/vod-play/' in html:
                break
        vod_list = self._parse_videos(html) if html else []
        result["page"] = page
        result["pagecount"] = 1
        result["limit"] = 20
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
        return "淫窝市 Spider loaded"

    def getName(self):
        return "淫窝市"

    def destroy(self):
        self._session = None


# ======================================================================
# 模块：ThSpider（由 tvtool 合并，来源：桃花坞）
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


th_HAS_CURL_CFFI = True


th_MINOR_KEYWORDS = ['萝莉', '幼女', '少女', '童', 'teen', 'loli', 'schoolgirl', '未成年']


def th_is_minor(text):
    if not text:
        return False
    t = text.lower()
    return any(kw.lower() in t for kw in th_MINOR_KEYWORDS)


th_CATEGORIES = [
    {"type_id": "1", "type_name": "国产精品"},
    {"type_id": "2", "type_name": "华语AV"},
    {"type_id": "3", "type_name": "黑料吃瓜"},
    {"type_id": "4", "type_name": "欧美"},
    {"type_id": "5", "type_name": "禁漫"},
    {"type_id": "6", "type_name": "学生"},
    {"type_id": "7", "type_name": "乱伦"},
    {"type_id": "8", "type_name": "探花"},
    {"type_id": "9", "type_name": "日本无码"},
    {"type_id": "10", "type_name": "日本有码"},
    {"type_id": "11", "type_name": "主播网红"},
    {"type_id": "12", "type_name": "日本素人"},
]


class ThSpider(_BaseSpider):
    def __init__(self):
        super().__init__()
        self.siteUrl = "https://thw1034.lol"
        self.rawSite = "https://thw1034.lol"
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
            if th_HAS_CURL_CFFI:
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
        """从HTML中解析视频列表 (卡片直接链播放页)"""
        vod_list = []
        # 匹配 <a href="/index.php/vod/play/id/{id}/sid/{sid}/nid/{nid}.html"> ... <img data-src="COVER" alt="TITLE">
        pattern = r'<a[^>]*href="/index\.php/vod/play/id/(\d+)/sid/(\d+)/nid/(\d+)\.html"[^>]*>(.*?)</a>'
        for vid, sid, nid, content in re.findall(pattern, html, re.S):
            # 封面
            cover_m = re.search(r'data-(?:original|src|lazy)="([^"]+)"', content)
            if not cover_m:
                cover_m = re.search(r'src="([^"]+)"', content)
            cover = cover_m.group(1) if cover_m else ""
            if cover and ('placeholder' in cover or 'logo' in cover):
                cover = ""
            # 标题
            title_m = re.search(r'alt="([^"]+)"', content)
            title = title_m.group(1) if title_m else ""
            if not title:
                # 从cite/title标签提取
                cite_m = re.search(r'<cite[^>]*>(.*?)</cite>', content, re.S)
                if cite_m:
                    title = re.sub(r'<[^>]+>', '', cite_m.group(1)).strip()
            if not title or th_is_minor(title):
                continue
            vod_list.append({
                "vod_id": vid,
                "vod_name": title,
                "vod_pic": self._abs_url(cover),
                "vod_remarks": "",
            })
        return vod_list

    # ==================== 解析player_aaaa ====================
    def _parse_player_aaaa(self, html):
        """从播放页HTML中解析player_aaaa JSON (用raw_decode处理大JSON)"""
        m = re.search(r'player_aaaa\s*=\s*', html)
        if not m:
            return None
        start = m.end()
        # 从{开始用raw_decode精确解析
        if start < len(html) and html[start] == '{':
            try:
                decoder = json.JSONDecoder()
                obj, end = decoder.raw_decode(html[start:])
                return obj
            except Exception:
                pass
        # 回退: 正则匹配
        m2 = re.search(r'player_aaaa\s*=\s*({.*?})\s*;', html, re.S)
        if m2:
            try:
                return json.loads(m2.group(1))
            except Exception:
                return None
        return None

    # ==================== 1. homeContent ====================
    def homeContent(self, *args):
        result = {}
        classes = [{"type_id": c["type_id"], "type_name": c["type_name"]} for c in th_CATEGORIES]
        result["class"] = classes
        filters = {}
        for c in th_CATEGORIES:
            filters[c["type_id"]] = []
        result["filters"] = filters
        html = self._fetch(self.siteUrl + "/")
        result["list"] = self._parse_videos(html) if html else []
        return result

    # ==================== 2. categoryContent ====================
    def categoryContent(self, tid, page=1, *args):
        result = {}
        page = int(page)
        url = f"{self.siteUrl}/index.php/vod/type/id/{tid}.html"
        if page > 1:
            url = f"{self.siteUrl}/index.php/vod/type/id/{tid}-page-{page}.html"
        html = self._fetch(url)
        vod_list = self._parse_videos(html)
        # 分页
        pages = re.findall(r'/index\.php/vod/type/id/' + re.escape(tid) + r'[/-]page[/-](\d+)', html)
        max_page = max(int(p) for p in pages) if pages else 1
        result["page"] = page
        result["pagecount"] = max_page
        result["limit"] = 16
        result["total"] = max_page * 16
        result["list"] = vod_list
        return result

    # ==================== 3. detailContent (播放页兼详情) ====================
    def detailContent(self, ids, *args):
        result = {}
        vod_list = []
        if isinstance(ids, str):
            ids = [ids]
        for vod_id in ids:
            if not vod_id:
                continue
            # 播放页兼详情页
            html = self._fetch(f"{self.siteUrl}/index.php/vod/play/id/{vod_id}/sid/1/nid/1.html")
            if not html:
                continue
            pa = self._parse_player_aaaa(html)
            if not pa:
                continue
            vod_data = pa.get('vod_data', {})
            vod_name = vod_data.get('vod_name', '')
            if not vod_name:
                title_m = re.search(r'<title>(.*?)</title>', html, re.S)
                vod_name = title_m.group(1).strip() if title_m else ""
            if th_is_minor(vod_name):
                continue
            # 播放地址
            play_url = pa.get('url', '')
            play_from = pa.get('from', 'HD高清')
            if play_url and '$' not in play_url:
                play_url = f"第1集${play_url}"
            # 封面 (从页面中找)
            cover_m = re.search(r'data-(?:original|src|lazy)="([^"]+)"', html)
            vod_pic = cover_m.group(1) if cover_m else ""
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
        url = f"{self.siteUrl}/index.php/vod/search.html?wd={key_enc}"
        if page > 1:
            url += f"&page={page}"
        html = self._fetch(url)
        vod_list = self._parse_videos(html)
        result["page"] = page
        result["pagecount"] = 1
        result["limit"] = 20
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
        return "桃花坞 Spider loaded"

    def getName(self):
        return "桃花坞"

    def destroy(self):
        self._session = None


# ======================================================================
# 模块：ASpider（由 tvtool 合并，来源：日b名妓）
# ======================================================================

try:
    from spider import Spider
except Exception:
    Spider = None
try:
    from Crypto.Cipher import AES as _CryptoAES
except Exception:
    _CryptoAES = _PureAES
try:
    import requests as _rq
except Exception:
    _rq = _REQ_SHIM
try:
    from Crypto.Util.Padding import unpad as _unpad
except Exception:
    _unpad = _pure_unpad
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
    import ssl
except Exception:
    ssl = None
try:
    import threading
except Exception:
    threading = None
try:
    import time
except Exception:
    time = None
try:
    import urllib.request
except Exception:
    urllib = None


a_HAS_CRYPTO = True


a_DOMAINS = [
    "https://b.ribmj.site",
    "https://ribmj.site",
    "https://www.ribmj.site",
    "https://a.ribmj.site",
]


a_UA = ("Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36")


a_TIMEOUT = 8          # 单次请求超时（原来 20s，卡一次就白等）


a_RACE_TIMEOUT = 5     # 选域竞速超时


a_RACE_N = 3           # 每次取页面并发探测几个域（站点延迟波动 1.6~5s，竞速取最快）


a_HOME_EXTRA_TIDS = ("20",)        # 首页补充的分类（视频一区，热度最高）


a_AES_KEY = b'1234567898882222'


a_AES_IV = b'1234567898882222'


a_TYPE_LIST = [
    {"type_id": "20", "type_name": "视频一区"},
    {"type_id": "21", "type_name": "日韩无码"},
    {"type_id": "22", "type_name": "国产精品"},
    {"type_id": "23", "type_name": "日韩精品"},
    {"type_id": "24", "type_name": "欧美精品"},
    {"type_id": "25", "type_name": "动漫精品"},
    {"type_id": "26", "type_name": "自拍偷拍"},
    {"type_id": "27", "type_name": "伦理影片"},
    {"type_id": "28", "type_name": "中文字幕"},
    {"type_id": "29", "type_name": "视频二区"},
    {"type_id": "30", "type_name": "人妻系列"},
    {"type_id": "31", "type_name": "制服诱惑"},
    {"type_id": "32", "type_name": "强奸乱伦"},
    {"type_id": "33", "type_name": "AV明星"},
    {"type_id": "34", "type_name": "SM重味"},
    {"type_id": "35", "type_name": "巨乳系列"},
    {"type_id": "36", "type_name": "颜射系列"},
    {"type_id": "37", "type_name": "口交视频"},
    {"type_id": "38", "type_name": "视频三区"},
    {"type_id": "39", "type_name": "自慰系列"},
    {"type_id": "40", "type_name": "教师学生"},
    {"type_id": "41", "type_name": "大秀视频"},
    {"type_id": "42", "type_name": "明星换脸"},
    {"type_id": "43", "type_name": "AV解说"},
    {"type_id": "44", "type_name": "黑料网曝"},
    {"type_id": "45", "type_name": "精品探花"},
    {"type_id": "46", "type_name": "精品网红"},
    {"type_id": "47", "type_name": "视频四区"},
    {"type_id": "48", "type_name": "反差母狗"},
    {"type_id": "49", "type_name": "颜值正义"},
    {"type_id": "50", "type_name": "熟女少妇"},
    {"type_id": "51", "type_name": "人兽乱交"},
    {"type_id": "52", "type_name": "国产传媒"},
    {"type_id": "53", "type_name": "野战车震"},
    {"type_id": "54", "type_name": "SM调教"},
    {"type_id": "55", "type_name": "家庭乱伦"},
]


a_SBOX = [
    0x63, 0x7c, 0x77, 0x7b, 0xf2, 0x6b, 0x6f, 0xc5, 0x30, 0x01, 0x67, 0x2b, 0xfe, 0xd7, 0xab, 0x76,
    0xca, 0x82, 0xc9, 0x7d, 0xfa, 0x59, 0x47, 0xf0, 0xad, 0xd4, 0xa2, 0xaf, 0x9c, 0xa4, 0x72, 0xc0,
    0xb7, 0xfd, 0x93, 0x26, 0x36, 0x3f, 0xf7, 0xcc, 0x34, 0xa5, 0xe5, 0xf1, 0x71, 0xd8, 0x31, 0x15,
    0x04, 0xc7, 0x23, 0xc3, 0x18, 0x96, 0x05, 0x9a, 0x07, 0x12, 0x80, 0xe2, 0xeb, 0x27, 0xb2, 0x75,
    0x09, 0x83, 0x2c, 0x1a, 0x1b, 0x6e, 0x5a, 0xa0, 0x52, 0x3b, 0xd6, 0xb3, 0x29, 0xe3, 0x2f, 0x84,
    0x53, 0xd1, 0x00, 0xed, 0x20, 0xfc, 0xb1, 0x5b, 0x6a, 0xcb, 0xbe, 0x39, 0x4a, 0x4c, 0x58, 0xcf,
    0xd0, 0xef, 0xaa, 0xfb, 0x43, 0x4d, 0x33, 0x85, 0x45, 0xf9, 0x02, 0x7f, 0x50, 0x3c, 0x9f, 0xa8,
    0x51, 0xa3, 0x40, 0x8f, 0x92, 0x9d, 0x38, 0xf5, 0xbc, 0xb6, 0xda, 0x21, 0x10, 0xff, 0xf3, 0xd2,
    0xcd, 0x0c, 0x13, 0xec, 0x5f, 0x97, 0x44, 0x17, 0xc4, 0xa7, 0x7e, 0x3d, 0x64, 0x5d, 0x19, 0x73,
    0x60, 0x81, 0x4f, 0xdc, 0x22, 0x2a, 0x90, 0x88, 0x46, 0xee, 0xb8, 0x14, 0xde, 0x5e, 0x0b, 0xdb,
    0xe0, 0x32, 0x3a, 0x0a, 0x49, 0x06, 0x24, 0x5c, 0xc2, 0xd3, 0xac, 0x62, 0x91, 0x95, 0xe4, 0x79,
    0xe7, 0xc8, 0x37, 0x6d, 0x8d, 0xd5, 0x4e, 0xa9, 0x6c, 0x56, 0xf4, 0xea, 0x65, 0x7a, 0xae, 0x08,
    0xba, 0x78, 0x25, 0x2e, 0x1c, 0xa6, 0xb4, 0xc6, 0xe8, 0xdd, 0x74, 0x1f, 0x4b, 0xbd, 0x8b, 0x8a,
    0x70, 0x3e, 0xb5, 0x66, 0x48, 0x03, 0xf6, 0x0e, 0x61, 0x35, 0x57, 0xb9, 0x86, 0xc1, 0x1d, 0x9e,
    0xe1, 0xf8, 0x98, 0x11, 0x69, 0xd9, 0x8e, 0x94, 0x9b, 0x1e, 0x87, 0xe9, 0xce, 0x55, 0x28, 0xdf,
    0x8c, 0xa1, 0x89, 0x0d, 0xbf, 0xe6, 0x42, 0x68, 0x41, 0x99, 0x2d, 0x0f, 0xb0, 0x54, 0xbb, 0x16,
]


a_INV_SBOX = [0] * 256


a_RCON = [0x01, 0x02, 0x04, 0x08, 0x10, 0x20, 0x40, 0x80, 0x1b, 0x36]


def a_xtime(a):
    a <<= 1
    if a & 0x100:
        a = (a ^ 0x1b) & 0xff
    return a


def a_gmul(a, b):
    r = 0
    for _ in range(8):
        if b & 1:
            r ^= a
        a = a_xtime(a)
        b >>= 1
    return r


def a_aes128_dec_block(block, rk):
    """解密单个 16 字节块，rk 为 11 轮 16 字节轮密钥列表"""
    s = [block[i] ^ rk[10][i] for i in range(16)]
    for rnd in range(9, 0, -1):
        # InvShiftRows + InvSubBytes
        t = [0] * 16
        t[0] = a_INV_SBOX[s[0]];   t[1] = a_INV_SBOX[s[13]]
        t[2] = a_INV_SBOX[s[10]];  t[3] = a_INV_SBOX[s[7]]
        t[4] = a_INV_SBOX[s[4]];   t[5] = a_INV_SBOX[s[1]]
        t[6] = a_INV_SBOX[s[14]];  t[7] = a_INV_SBOX[s[11]]
        t[8] = a_INV_SBOX[s[8]];   t[9] = a_INV_SBOX[s[5]]
        t[10] = a_INV_SBOX[s[2]];  t[11] = a_INV_SBOX[s[15]]
        t[12] = a_INV_SBOX[s[12]]; t[13] = a_INV_SBOX[s[9]]
        t[14] = a_INV_SBOX[s[6]];  t[15] = a_INV_SBOX[s[3]]
        k = rk[rnd]
        ns = [0] * 16
        for c in range(4):
            # 顺序不能反：先 AddRoundKey 再 InvMixColumns（两者不可交换）
            a0 = t[c * 4] ^ k[c * 4];         a1 = t[c * 4 + 1] ^ k[c * 4 + 1]
            a2 = t[c * 4 + 2] ^ k[c * 4 + 2]; a3 = t[c * 4 + 3] ^ k[c * 4 + 3]
            ns[c * 4] = a_gmul(a0, 14) ^ a_gmul(a1, 11) ^ a_gmul(a2, 13) ^ a_gmul(a3, 9)
            ns[c * 4 + 1] = a_gmul(a1, 14) ^ a_gmul(a2, 11) ^ a_gmul(a3, 13) ^ a_gmul(a0, 9)
            ns[c * 4 + 2] = a_gmul(a2, 14) ^ a_gmul(a3, 11) ^ a_gmul(a0, 13) ^ a_gmul(a1, 9)
            ns[c * 4 + 3] = a_gmul(a3, 14) ^ a_gmul(a0, 11) ^ a_gmul(a1, 13) ^ a_gmul(a2, 9)
        s = ns
    # 最后一轮：InvShiftRows → InvSubBytes → AddRoundKey(rk[0])，无 InvMixColumns
    o = [0] * 16
    o[0] = s[0];   o[1] = s[13]; o[2] = s[10]; o[3] = s[7]
    o[4] = s[4];   o[5] = s[1];  o[6] = s[14]; o[7] = s[11]
    o[8] = s[8];   o[9] = s[5];  o[10] = s[2]; o[11] = s[15]
    o[12] = s[12]; o[13] = s[9]; o[14] = s[6]; o[15] = s[3]
    return bytes(a_INV_SBOX[o[i]] ^ rk[0][i] for i in range(16))


def a_key_expansion(key):
    rk = [[key[i] for i in range(16)]]
    for rnd in range(1, 11):
        prev = rk[-1]
        w = [prev[13], prev[14], prev[15], prev[12]]
        for i in range(4):
            w[i] = a_SBOX[w[i]]
        w[0] ^= a_RCON[rnd - 1]
        nk = [0] * 16
        for i in range(4):
            nk[i] = prev[i] ^ w[i]
        for i in range(4, 16):
            nk[i] = prev[i] ^ nk[i - 4]
        rk.append(nk)
    return rk


a_RK_CACHE = {}


def a_py_aes_cbc_decrypt(data, key, iv):
    rk = a_RK_CACHE.get(key)
    if rk is None:
        rk = a_key_expansion(key)
        a_RK_CACHE[key] = rk
    out = bytearray()
    prev = iv
    for off in range(0, len(data), 16):
        blk = data[off:off + 16]
        d = a_aes128_dec_block(blk, rk)
        out.extend(bytes(d[i] ^ prev[i] for i in range(16)))
        prev = blk
    pad = out[-1]
    if 1 <= pad <= 16:
        out = out[:-pad]
    return bytes(out)


class ASpider(_BaseSpider):

    def __init__(self):
        try:
            super(ASpider, self).__init__()
        except Exception:
            pass
        self.name = "日b名妓"
        self.host = a_DOMAINS[0]
        self.headers = {
            "User-Agent": a_UA,
            "Referer": self.host + "/",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "zh-CN,zh;q=0.9",
        }
        self._session = None
        self._cache = {}          # url -> 明文 HTML（只缓存成功）
        self._play_cache = {}     # 播放页 url -> 直链 m3u8（预取填充）
        self._picked = False      # 是否已完成选域
        self._winner = ""         # 竞速胜出的域名
        self._lock = threading.Lock()

    def getName(self):
        return self.name

    def init(self, extend=""):
        ext = str(extend or "").strip()
        if ext.startswith("http"):
            self.host = ext.rstrip("/")
            self._picked = True
        if _rq:
            try:
                self._session = _rq.Session()
            except Exception:
                self._session = None
        return

    # ================================================================
    # HTTP：requests 优先，urllib 兜底
    # ================================================================
    def _http_get(self, url, timeout=a_TIMEOUT):
        if _rq and self._session:
            try:
                r = self._session.get(url, headers=self.headers,
                                      timeout=timeout, verify=False)
                if r.status_code == 200:
                    try:
                        return r.text
                    except Exception:
                        return r.content.decode("utf-8", "ignore")
            except Exception:
                pass
        try:
            ctx = ssl.create_default_context()
            ctx.check_hostname = False
            ctx.verify_mode = ssl.CERT_NONE
            req = urllib.request.Request(url, headers=self.headers)
            fp = urllib.request.urlopen(req, timeout=timeout, context=ctx)
            return fp.read().decode("utf-8", "ignore")
        except Exception:
            return ""

    # ================================================================
    # 选域竞速：并发探测，谁先回用谁
    # ================================================================
    def _pick_host(self):
        """真竞速：并发探测所有域，第一个成功返回的胜出（耗时≈最快那个域）"""
        if self._picked:
            return
        ev = threading.Event()

        def _probe(d):
            try:
                ctx = ssl.create_default_context()
                ctx.check_hostname = False
                ctx.verify_mode = ssl.CERT_NONE
                req = urllib.request.Request(d + "/", headers=self.headers)
                body = urllib.request.urlopen(req, timeout=a_RACE_TIMEOUT,
                                              context=ctx).read()
                if len(body) > 2000:
                    plain = self._to_plain(body.decode("utf-8", "ignore"))
                    if len(plain) > 500:
                        with self._lock:
                            if not self._winner:       # 第一个回来的胜出
                                self._winner = d
                                self.host = d
                                self.headers["Referer"] = d + "/"
                                self._cache[d + "/"] = plain
                        ev.set()
            except Exception:
                pass

        for d in a_DOMAINS:
            try:
                t = threading.Thread(target=_probe, args=(d,))
                t.daemon = True
                t.start()
            except Exception:
                pass
        ev.wait(a_RACE_TIMEOUT)      # 不等慢的，先到先用
        self._picked = True

    # ================================================================
    # AES 解密
    # ================================================================
    def _decrypt(self, blob):
        try:
            raw = base64.b64decode(blob)
        except Exception:
            return ""
        if a_HAS_CRYPTO:
            try:
                d = _CryptoAES.new(a_AES_KEY, _CryptoAES.MODE_CBC, a_AES_IV).decrypt(raw)
                return _unpad(d, 16).decode("utf-8", "ignore")
            except Exception:
                pass
        try:
            return a_py_aes_cbc_decrypt(raw, a_AES_KEY, a_AES_IV).decode("utf-8", "ignore")
        except Exception:
            return ""

    def _to_plain(self, html):
        """原始 HTML -> 解密后的明文"""
        if not html:
            return ""
        m = re.search(r'<div id="app"[^<>]*>(.*?)</div>', html, re.S)
        if not m:
            return html
        return self._decrypt(m.group(1).strip())

    # ================================================================
    # 取页面：sticky 域优先，失败切域；失败不入缓存
    # ================================================================
    def _fetch(self, url, timeout=a_TIMEOUT, race=True):
        self._pick_host()
        # 缓存按"路径"存（与域名无关），换域后仍命中
        path = url
        for d in a_DOMAINS:
            if path.startswith(d):
                path = path[len(d):]
                break
        with self._lock:
            c = self._cache.get(path)
        if c:
            return c
        # 竞速：并发打 RACE_N 个域，第一个解出内容的胜出
        # （站点延迟波动 1.6~5s，串行换域会把等待叠加，竞速只付最快的那次）
        box = {}
        ev = threading.Event()

        def _go(d):
            try:
                html = self._http_get(d + path, timeout)
                plain = self._to_plain(html)
                if plain and len(plain) > 500:
                    with self._lock:
                        if "p" not in box:
                            box["p"] = plain
                            box["d"] = d
                    ev.set()
            except Exception:
                pass

        order = [self.host] + [d for d in a_DOMAINS if d != self.host]
        ths = []
        for d in order[:max(1, a_RACE_N)]:
            try:
                t = threading.Thread(target=_go, args=(d,))
                t.daemon = True
                t.start()
                ths.append(t)
            except Exception:
                pass
        if not race:                      # 多页并发时不再叠加竞速，避免打爆站点
            ev.wait(0)
            for t in ths:
                try:
                    t.join(timeout + 1)
                except Exception:
                    pass
        else:
            ev.wait(timeout)
        if "p" in box:
            with self._lock:
                if len(self._cache) > 150:
                    self._cache.clear()
                self._cache[path] = box["p"]
            if box.get("d"):
                self.host = box["d"]
            return box["p"]
        # 竞速全败：串行兜底（含剩下没试过的域）
        for d in order:
            try:
                html = self._http_get(d + path, timeout)
                plain = self._to_plain(html)
                if plain and len(plain) > 500:
                    with self._lock:
                        self._cache[path] = plain
                    self.host = d
                    return plain
            except Exception:
                continue
        return ""

    def _fetch_many(self, urls, deadline=None):
        """并发抓多个页面，返回 {url: 明文}

        deadline: 总等待上限（秒）。到了就返回已就绪的，
        没赶上的线程仍在后台跑并把结果写进缓存，下次进入即命中。
        """
        out = {}
        lock = threading.Lock()

        def _w(u):
            p = self._fetch(u)
            if p:
                with lock:
                    out[u] = p
        ths = []
        for u in urls:
            t = threading.Thread(target=_w, args=(u,))
            t.daemon = True
            t.start()
            ths.append(t)
        end = time.time() + deadline if deadline else None
        for t in ths:
            try:
                t.join((end - time.time()) if end else (a_TIMEOUT + 2))
            except Exception:
                pass
        return out

    # ================================================================
    # 解析工具
    # ================================================================
    def _fix_pic(self, pic):
        if not pic:
            return ""
        pic = str(pic).strip()
        if pic.startswith("//"):
            return "https:" + pic
        if pic.startswith("/"):
            return self.host + pic
        if not pic.startswith("http"):
            return self.host + "/" + pic
        return pic

    def _parse_vod_list(self, html):
        items = []
        if not html:
            return items
        for li in re.findall(r'<li[^<>]*>(.*?)</li>', html, re.S):
            if 'thumbnail' not in li:
                continue
            vid_m = re.search(r'href="[^"]*vod/detail/id/(\d+)\.html"', li)
            if not vid_m:
                continue                       # 广告卡片（href="#"）直接跳过
            pic_m = re.search(r'<img src="([^"]+)"', li)
            name_m = re.search(r'alt="([^"]+)"', li)
            if not name_m:
                continue
            grade_m = re.search(r'<span[^<>]*class="video-grade"[^<>]*>(.*?)</span>', li, re.S)
            info_m = re.search(r'<p[^<>]*>(.*?)</p>', li, re.S)
            remarks = ""
            if grade_m:
                remarks = re.sub(r'<[^<>]+>', '', grade_m.group(1)).strip()
            elif info_m:
                remarks = re.sub(r'<[^<>]+>', '', info_m.group(1)).strip()
            items.append({
                "vod_id": vid_m.group(1),
                "vod_name": name_m.group(1).strip(),
                "vod_pic": self._fix_pic(pic_m.group(1) if pic_m else ""),
                "vod_remarks": remarks,
            })
        return items

    def _get_pagecount(self, html):
        if not html:
            return 1
        m = re.search(r'共\s*(\d+)\s*页', html)
        if m:
            return int(m.group(1))
        m = re.search(r'href="[^"]*page/(\d+)\.html[^"]*"[^<>]*>\s*尾页', html, re.S)
        if m:
            return int(m.group(1))
        # 兜底：取分页链接里最大的页码
        nums = [int(x) for x in re.findall(r'[?&]page=(\d+)', html)]
        if nums:
            return max(nums)
        return 1

    # ================================================================
    # 首页：分类零请求秒回
    # ================================================================
    def homeContent(self, filter=False):
        return {"class": a_TYPE_LIST, "filters": {}}

    def homeVideoContent(self):
        self._pick_host()
        urls = [self.host + "/"] + \
               ["%s/index.php/vod/type/id/%s.html" % (self.host, t)
                for t in a_HOME_EXTRA_TIDS]
        got = self._fetch_many(urls, deadline=3.0)   # 不被慢页面拖住
        items, seen = [], set()
        for u in urls:
            for it in self._parse_vod_list(got.get(u, "")):
                if it["vod_id"] in seen:
                    continue
                seen.add(it["vod_id"])
                items.append(it)
        return {"list": items[:40]}

    # ================================================================
    # 分类
    # ================================================================
    def categoryContent(self, tid, pg, filter, extend):
        pg = int(pg or 1)
        if pg <= 1:
            url = "%s/index.php/vod/type/id/%s.html" % (self.host, tid)
        else:
            url = "%s/index.php/vod/type/id/%s/page/%s.html" % (self.host, tid, pg)
        html = self._fetch(url)
        items = self._parse_vod_list(html)
        total = self._get_pagecount(html)
        return {"list": items, "page": pg, "pagecount": total,
                "limit": len(items) or 12, "total": total * 12}

    # ================================================================
    # 详情（顺带后台预取播放地址）
    # ================================================================
    def detailContent(self, ids):
        vid = str(ids[0] if isinstance(ids, list) and ids else ids or "")
        if not vid:
            return {"list": []}
        url = "%s/index.php/vod/detail/id/%s.html" % (self.host, vid)
        html = self._fetch(url)
        if not html:
            return {"list": []}

        title_m = re.search(r'<title>(.*?)</title>', html, re.S)
        title = re.sub(r'<[^<>]+>', '', title_m.group(1) if title_m else "").strip()
        title = re.sub(r'(剧情介绍|免费短剧|最新全集).*', '', title).strip()

        poster_m = re.search(
            r'<div class="detail-poster">.*?<img[^<>]*src="([^"]+)"', html, re.S)
        pic = self._fix_pic(poster_m.group(1)) if poster_m else ""

        desc_m = re.search(r'<meta name="description" content="([^"]*)"', html)
        content = (desc_m.group(1) if desc_m else title or "").strip()
        content = re.sub(r'[_\-—]\s*免费短剧.*$', '', content).strip()

        line_names = []
        tab_m = re.search(r'<ul[^<>]*id="detail-tab"[^<>]*>(.*?)</ul>', html, re.S)
        if tab_m:
            for li in re.findall(r'<li[^<>]*>(.*?)</li>', tab_m.group(1), re.S):
                nm = re.sub(r'<[^<>]+>', '', li).strip()
                if nm:
                    line_names.append(nm)

        lines_map = {}
        for m in re.finditer(
                r'href="(/index\.php/vod/play/id/%s/sid/(\d+)/nid/(\d+)\.html)"'
                r'[^<>]*(?:title="([^"]*)")?[^<>]*>(.*?)</a>' % re.escape(vid),
                html, re.S):
            pl_url, sid, nid, t_attr, text = m.groups()
            ep = (t_attr or re.sub(r'<[^<>]+>', '', text).strip() or ("第%s集" % nid)).strip()
            if not ep or "分享" in ep:
                continue
            sid = int(sid)
            lines_map.setdefault(sid, []).append(
                "%s$%s%s" % (ep, self.host, pl_url))

        from_parts, url_parts = [], []
        for sid in sorted(lines_map.keys()):
            nm = line_names[sid - 1] if (sid - 1) < len(line_names) and line_names[sid - 1] \
                else ("线路%s" % sid)
            from_parts.append(nm)
            url_parts.append("#".join(lines_map[sid]))

        vod = {
            "vod_id": vid,
            "vod_name": title or "未知片名",
            "vod_pic": pic,
            "vod_content": content,
            "vod_play_from": "$$$".join(from_parts) if from_parts else "默认线",
            "vod_play_url": "$$$".join(url_parts) if url_parts else "",
            "type_name": "",
        }
        # 后台预取播放地址：用户点开时已就绪
        try:
            play_urls = []
            for part in url_parts:
                for ep in part.split("#"):
                    if "$" in ep:
                        play_urls.append(ep.split("$")[-1])
            for pu in play_urls:
                if pu.startswith("http") and pu not in self._play_cache:
                    t = threading.Thread(target=self._resolve_play, args=(pu,))
                    t.daemon = True
                    t.start()
        except Exception:
            pass
        return {"list": [vod]}

    # ================================================================
    # 播放地址解析（播放页 -> 直链，并展开 master m3u8）
    # ================================================================
    def _resolve_play(self, page_url):
        if not page_url:
            return ""
        with self._lock:
            if page_url in self._play_cache:
                return self._play_cache[page_url]
        html = self._fetch(page_url)
        if not html:
            return ""
        real = ""
        start = html.find('player_aaaa=')
        if start != -1:
            brace = html.find('{', start)
            if brace != -1:
                try:
                    player, _ = json.JSONDecoder().raw_decode(html, brace)
                    real = str(player.get("url") or "")
                except Exception:
                    pass
        if not real:
            m = re.search(r'"url"\s*:\s*"([^"]+\.m3u8[^"]*)"', html)
            if m:
                real = m.group(1)
        if real and real.startswith("//"):
            real = "https:" + real
        # 展开 master → media，省掉播放器一次往返
        real = self._expand_m3u8(real)
        if real:
            with self._lock:
                if len(self._play_cache) > 300:
                    self._play_cache.clear()
                self._play_cache[page_url] = real
        return real

    def _expand_m3u8(self, url):
        """master m3u8（只有一行 STREAM-INF）→ 真实分片表地址"""
        if not url or ".m3u8" not in url:
            return url
        try:
            txt = self._http_get(url, a_TIMEOUT)
            if not txt or "#EXT-X-STREAM-INF" not in txt:
                return url
            lines = [l.strip() for l in txt.splitlines()
                     if l.strip() and not l.strip().startswith("#")]
            if not lines:
                return url
            sub = lines[0]
            if sub.startswith("http"):
                return sub
            return urllib.parse.urljoin(url, sub)
        except Exception:
            return url

    def playerContent(self, flag, id, vipFlags):
        url = str(id or "")
        if not url:
            return {"parse": 0, "url": "", "header": self.headers}
        if not url.startswith("http"):
            url = self.host + url
        # 命中预取缓存 → 零等待
        with self._lock:
            cached = self._play_cache.get(url)
        if cached:
            return {"parse": 0, "url": cached, "header": self.headers}
        real = self._resolve_play(url)
        return {"parse": 0, "url": real or url, "header": self.headers}

    # ================================================================
    # 搜索
    # ================================================================
    def searchContent(self, keyword, quick=False, pg=1):
        pg = int(pg or 1)
        kw = urllib.parse.quote(str(keyword or ""), encoding="utf-8")
        # 实测：page 是 1 基（page=1 等同无参），原版写 pg-1 导致翻页错位
        url = "%s/index.php/vod/search.html?wd=%s" % (self.host, kw)
        if pg > 1:
            url += "&page=%d" % pg
        html = self._fetch(url)
        items = self._parse_vod_list(html)
        total = self._get_pagecount(html)
        return {"list": items, "page": pg, "pagecount": total,
                "limit": len(items) or 16, "total": total * 16}

    # ================================================================
    # 其它框架接口
    # ================================================================
    def isVideoFormat(self, url):
        u = str(url or "").lower()
        return any(k in u for k in (".m3u8", ".mp4", ".flv", ".mkv", ".ts"))

    def localProxy(self, param):
        """透传代理：CDN 需要 Referer 时代拉"""
        try:
            url = param.get("url") or ""
            if isinstance(url, list):
                url = url[0] if url else ""
            if url:
                ctx = ssl.create_default_context()
                ctx.check_hostname = False
                ctx.verify_mode = ssl.CERT_NONE
                req = urllib.request.Request(url, headers=self.headers)
                fp = urllib.request.urlopen(req, timeout=a_TIMEOUT, context=ctx)
                body = fp.read()
                ctype = fp.headers.get("Content-Type") or \
                    ("application/vnd.apple.mpegurl" if ".m3u8" in url else "video/MP2T")
                return [200, ctype, body, None]
        except Exception:
            pass
        return [200, "video/MP2T", b"", None]

    def manualVideoCheck(self):
        return False

    def destroy(self):
        return ""

    def close(self):
        return ""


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


def x12_detect_image_mime(data) -> str:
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


def x12_build_default_filters() -> list:
    return [
        {"key": "sort", "name": "排序",
         "value": [{"n": "最新", "v": "latest"}, {"n": "最热", "v": "hot"}]},
    ]


x12_HOST = "https://722977.xmamgou103.buzz"


x12_BASE = "/xmmg"


x12_UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
       "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")


x12_CATS = [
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
            "User-Agent": x12_UA,
            "Referer": x12_HOST + x12_BASE + "/",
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
                for tid, name in x12_CATS]
        filters = {tid: x12_build_default_filters() for tid, _ in x12_CATS}
        return {"class": cats, "filters": filters}

    def homeVideoContent(self):
        html = self._get(x12_HOST + x12_BASE + "/")
        videos = self._parse_cards(html)[:20]
        return {"list": videos}

    def categoryContent(self, cid, pg, filter, extend):
        pg = int(pg or 1)
        if pg <= 1:
            url = "%s%s/index.php/vod/type/id/%s.html" % (x12_HOST, x12_BASE, cid)
        else:
            url = "%s%s/index.php/vod/type/id/%s/page/%d.html" % (
                x12_HOST, x12_BASE, cid, pg)
        return self._page(url, pg)

    def detailContent(self, ids):
        vid = ids[0] if isinstance(ids, list) else ids
        html = self._get(
            "%s%s/index.php/vod/detail/id/%s.html" % (x12_HOST, x12_BASE, vid))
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
            x12_HOST, x12_BASE, quote(key))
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
                x12_HOST, x12_BASE, vid, sid, nid))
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
                "header": {"Referer": x12_HOST + x12_BASE + "/",
                           "User-Agent": x12_UA}}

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
                "User-Agent": x12_UA, "Referer": x12_HOST + x12_BASE + "/",
                "Accept": "image/*", "Accept-Encoding": "gzip"})
            ctx = ssl._create_unverified_context()
            r = urllib.request.urlopen(req, timeout=15, context=ctx)
            data = r.read()
            if data[:2] == b"\x1f\x8b":
                try:
                    data = gzip.decompress(data)
                except Exception:
                    pass
            return [200, x12_detect_image_mime(data), data]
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
# 模块：XPian40WanSpider（由 tvtool 合并，来源：x片40万）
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


def hu_detect_image_mime(data) -> str:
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


def hu_build_default_filters() -> list:
    return [
        {"key": "sort", "name": "排序",
         "value": [{"n": "最新", "v": "latest"}, {"n": "最热", "v": "hot"}]},
    ]


hu_HOST = "https://huoysr.xp40w6601.top"


hu_BASE = "/40wxp"


hu_UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
       "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")


hu_CATS = [
    ("30", "高清精品视频1区"), ("49", "精品推荐"), ("62", "乱伦实录"),
    ("77", "国产精品"), ("63", "换脸明星"), ("54", "偷拍自拍"),
    ("55", "网曝流出"), ("57", "国产探花"), ("56", "同性恋"),
    ("51", "欧美精品"), ("50", "直播做爱"), ("61", "麻豆诱惑"),
    ("60", "制服诱惑"), ("58", "人妻熟女"), ("59", "SM调教"),
    ("92", "高清精品视频2区"), ("94", "网曝黑料"), ("95", "国产视频"),
    ("96", "国产主播"), ("97", "国产传媒"), ("98", "女同性恋"),
    ("99", "网红头条"), ("100", "明星换脸"), ("101", "抖阴视频"),
    ("102", "激情动漫"), ("103", "SM调教"), ("104", "韩国主播"),
    ("105", "VR视角"), ("106", "人妖系列"),("113", "萝莉少女"),  ("114", "伦理三级"),
    ("107", "中文字幕"), ("108", "日本有码"), ("116", "AV解说"),
    ("109", "日本无码"), ("110", "欧美无码"), ("115", "制服诱惑"),
    ("111", "女优明星"), ("112", "强奸乱伦"), ("29", "高清精品视频3区"),
    ("65", "传媒出品"), ("67", "自拍短视频"), ("66", "探花约炮"),
    ("64", "主播做爱"), ("73", "黑料网爆"), ("76", "AI换脸"),
    ("75", "调教SM"), ("71", "男同性恋"), ("74", "高清做爱"),
    ("70", "女同性恋"), ("68", "欧美精品"), ("69", "动漫"),
]


class XPian40WanSpider(_BaseSpider):
    def init(self, extend=""):
        self._proxy = ""
        try:
            self._proxy = self.getProxyUrl() or ""
        except Exception:
            pass

    def getName(self):
        return "X片40万"

    # ---- 网络 ----
    def _get(self, url, timeout=15):
        req = urllib.request.Request(url, headers={
            "User-Agent": hu_UA,
            "Referer": hu_HOST + hu_BASE + "/",
            "Accept": "text/html,application/xhtml+xml",
            # 必须显式要 gzip：不带 Accept-Encoding 时缓存层会回乱码流
            "Accept-Encoding": "gzip",
            "Accept-Language": "zh-CN,zh;q=0.9",
        })
        ctx = ssl._create_unverified_context()
        try:
            r = urllib.request.urlopen(req, timeout=timeout, context=ctx)
            raw = r.read()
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
            r'<a class="thumbnail" href="(/40wxp/index\.php/vod/detail/id/(\d+)\.html)"[^>]*>'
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
                for tid, name in hu_CATS]
        filters = {tid: hu_build_default_filters() for tid, _ in hu_CATS}
        return {"class": cats, "filters": filters}

    def homeVideoContent(self):
        # 首页无卡片，推荐取分类 49 精品推荐
        return self.categoryContent("49", "1", None, {})

    def categoryContent(self, cid, pg, filter, extend):
        pg = int(pg or 1)
        if pg <= 1:
            url = "%s%s/index.php/vod/type/id/%s.html" % (hu_HOST, hu_BASE, cid)
        else:
            url = "%s%s/index.php/vod/type/id/%s/page/%d.html" % (
                hu_HOST, hu_BASE, cid, pg)
        return self._page(url, pg)

    def detailContent(self, ids):
        vid = ids[0] if isinstance(ids, list) else ids
        html = self._get(
            "%s%s/index.php/vod/detail/id/%s.html" % (hu_HOST, hu_BASE, vid))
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
            desc = re.sub(r"_X片40万$", "", desc)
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
        # 播放列表：按 sid 分线路，每线路单集正片
        # <a href=".../play/id/{vid}/sid/{sid}/nid/{nid}.html" ... title="正片">
        lines = {}
        for me in re.finditer(
                r'href="(/40wxp/index\.php/vod/play/id/(\d+)/sid/(\d+)/nid/(\d+)\.html)"[^>]*title="([^"]*)"',
                html):
            sid = me.group(3)
            nid = me.group(4)
            epname = _html.unescape(me.group(5).strip()) or "正片"
            key = (sid, nid)
            if key in lines:
                continue
            lines.setdefault(sid, []).append(
                "%s$%s|%s|%s" % (epname, vid, sid, nid))
        if not lines:
            lines = {"1": ["正片$%s|1|1" % vid]}
        froms = ["线路%s" % s for s in sorted(lines, key=int)]
        urls = ["#".join(lines[s]) for s in sorted(lines, key=int)]
        vod = {"vod_id": str(vid), "vod_name": title, "vod_pic": cover,
               "vod_content": desc, "type_name": "",
               "vod_play_from": "$$$".join(froms),
               "vod_play_url": "$$$".join(urls)}
        return {"list": [vod]}

    def searchContent(self, key, quick, pg="1"):
        return self.searchContentPage(key, quick, pg)

    def searchContentPage(self, key, quick, pg="1"):
        pg = int(pg or 1)
        url = "%s%s/index.php/vod/search.html?wd=%s" % (
            hu_HOST, hu_BASE, quote(key))
        if pg > 1:
            url += "&page=%d" % pg
        return self._page(url, pg)

    def playerContent(self, flag, id, vipFlags):
        # id 形如 "342478|2|1" (vid|sid|nid)
        parts = id.split("|")
        vid = parts[0]
        sid = parts[1] if len(parts) > 1 else "1"
        nid = parts[2] if len(parts) > 2 else "1"
        html = self._get(
            "%s%s/index.php/vod/play/id/%s/sid/%s/nid/%s.html" % (
                hu_HOST, hu_BASE, vid, sid, nid))
        url = ""
        if html:
            # 优先 player_aaaa JSON "url" 字段中的 .m3u8（含 \/ 转义）
            m = re.search(
                r'"url"\s*:\s*"((?:https?:)?\\?/\\?/[^"]+?\.m3u8[^"]*)"', html)
            if m:
                url = m.group(1).replace("\\/", "/")
            if not url:
                m2 = re.search(
                    r'(https?://[^\s"\']+\.m3u8[^\s"\']*)', html)
                if m2:
                    url = m2.group(1)
            # 兜底：直接取 "url" 原值（线路1 share 地址无 .m3u8 后缀）
            if not url:
                m3 = re.search(r'"url"\s*:\s*"([^"]+)"', html)
                if m3:
                    url = m3.group(1).replace("\\/", "/")
        return {"parse": 0, "url": url,
                "header": {"Referer": hu_HOST + hu_BASE + "/",
                           "User-Agent": hu_UA}}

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
                "User-Agent": hu_UA, "Referer": hu_HOST + hu_BASE + "/",
                "Accept": "image/*", "Accept-Encoding": "gzip"})
            ctx = ssl._create_unverified_context()
            r = urllib.request.urlopen(req, timeout=15, context=ctx)
            data = r.read()
            if data[:2] == b"\x1f\x8b":
                try:
                    data = gzip.decompress(data)
                except Exception:
                    pass
            return [200, hu_detect_image_mime(data), data]
        except Exception:
            return [404, "text/plain", b"fetch failed"]


# ======================================================================
# 模块：X1Spider（由 tvtool 合并，来源：[瑟]618）
# ======================================================================

try:
    import ast
except Exception:
    ast = None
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
    import requests
except Exception:
    requests = _REQ_SHIM
try:
    import ssl
except Exception:
    ssl = None
try:
    import time
except Exception:
    time = None
try:
    import urllib.parse
except Exception:
    urllib = None


class X1Spider(_BaseSpider):
    RELEASE = 'https://618069.xyz'
    PLAY_FALLBACK = 'https://h5.xxoo475.org'
    UA = 'Mozilla/5.0 (Linux; Android 12; Pixel 6) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36'
    LIMIT = 20
    _HOST = ''
    _PLAY = ''

    def init(self, extend=''):
        self.extend = extend or ''
        self.headers = {'User-Agent': self.UA}

    def getName(self):
        return '618视频'

    def isVip(self):
        return 0

    def _xor(self, t):
        return ''.join(chr(ord(c) ^ 128) for c in t)

    def _fetch(self, url, referer=None, tries=3):
        headers = dict(self.headers)
        if referer:
            headers['Referer'] = referer
        last = None
        for _ in range(tries):
            try:
                if requests is not None:
                    r = requests.get(url, headers=headers, timeout=20, verify=False)
                    return r.content.decode('utf-8', 'ignore')
                ctx = ssl.create_default_context()
                ctx.check_hostname = False
                ctx.verify_mode = ssl.CERT_NONE
                req = urllib.request.Request(url, headers=headers)
                r = urllib.request.urlopen(req, timeout=20, context=ctx)
                raw = r.read()
                if r.headers.get('Content-Encoding') == 'gzip':
                    raw = gzip.decompress(raw)
                return raw.decode('utf-8', 'ignore')
            except Exception as e:
                last = e
                time.sleep(1.2)
        return ''

    def _fetch_json(self, url, referer=None):
        for _ in range(3):
            s = self._fetch(url, referer=referer)
            if s:
                try:
                    return json.loads(s)
                except Exception:
                    pass
            time.sleep(1.0)
        return {}

    def _entry_arr(self):
        html = self._fetch(self.RELEASE + '/')
        m = re.search(r'<script src="(https://[^"]+)"', html)
        if not m:
            return []
        js = self._fetch(m.group(1))
        m = re.search(r'const zuArr=(\[.*?\]);for\(', js, re.S)
        if not m:
            return []
        try:
            return ast.literal_eval(m.group(1))
        except Exception:
            return []

    def _probe(self, base):
        s = self._fetch(base + '/index.php/vod/type/id/13.html', referer=self.RELEASE + '/', tries=1)
        if len(s) > 5000 and 'vodbox' in s:
            return base
        return None

    def _host(self):
        if type(self)._HOST:
            return type(self)._HOST
        arr = self._entry_arr()
        host = ''
        if arr and arr[0]:
            import concurrent.futures as cf
            for c in range(len(arr[0])):
                cands = ['https://618' + arr[r][c] + '.xyz' for r in range(len(arr)) if arr[r][c]]
                with cf.ThreadPoolExecutor(min(10, len(cands))) as ex:
                    for ok in ex.map(self._probe, cands):
                        if ok:
                            host = ok
                            break
                if host:
                    break
        if not host:
            host = 'https://618041.xyz'
        type(self)._HOST = host
        return host

    def _abs(self, href):
        if href.startswith('http'):
            return href
        return self._host().rstrip('/') + href

    def _play_host(self):
        if type(self)._PLAY:
            return type(self)._PLAY
        host = self._host()
        try:
            h = self._fetch(host + '/index.php/vod/type/id/1/page/1.html', referer=self.RELEASE + '/')
            href = re.search(r'<a class="vodbox" href="([^"]+)"', h)
            if href:
                dh = self._fetch(self._abs(href.group(1)), referer=host + '/')
                m = re.search(r'(https?://[\w.:-]+)/api/v2/vod/reqplay/', dh)
                if m:
                    type(self)._PLAY = m.group(1)
                    return type(self)._PLAY
        except Exception:
            pass
        type(self)._PLAY = self.PLAY_FALLBACK
        return self.PLAY_FALLBACK

    def _parse_list(self, h, pg):
        tp = re.search(r"const totalPages='(\d+)'", h)
        pagecount = int(tp.group(1)) if tp and tp.group(1).isdigit() else 1
        try:
            cur = int(pg)
        except Exception:
            cur = 1
        videos = []
        for href, body in re.findall(r'<a class="vodbox" href="([^"]*)"[^>]*>(.*?)</a>', h, re.S):
            v = re.search(r'[?&]v=([^&#]+)', href)
            m = re.search(r'[?&]m=([^&#]+)', href)
            if not v and not m:
                continue
            vid = v.group(1) if v else m.group(1)
            p = re.search(r'<p class="km-script">(.*?)</p>', body, re.S)
            title = self._xor(p.group(1)) if p else ''
            pic = re.search(r'data-original="([^"]+)"', body)
            videos.append({
                'vod_id': vid,
                'vod_name': title,
                'vod_pic': pic.group(1) if pic else '',
                'vod_remarks': '',
            })
        return {
            'page': cur,
            'pagecount': pagecount,
            'limit': self.LIMIT,
            'total': pagecount * self.LIMIT,
            'list': videos,
        }

    def homeContent(self, filter):
        host = self._host()
        h = self._fetch(host + '/index.php/vod/type/id/1/page/1.html', referer=self.RELEASE + '/')
        h = re.sub(r'<!--.*?-->', '', h, flags=re.S)
        classes = []
        for tid, name in re.findall(r'<a href="/index\.php/vod/type/id/(\d+)\.html"[^>]*class="km-script">(.*?)</a>', h, re.S):
            classes.append({'type_id': tid, 'type_name': self._xor(name)})
        return {'class': classes, 'filters': {}}

    def homeVideoContent(self):
        host = self._host()
        h = self._fetch(host + '/index.php/vod/type/id/1/page/1.html', referer=self.RELEASE + '/')
        res = self._parse_list(h, 1)
        res['list'] = res['list'][:12]
        return res

    def categoryContent(self, tid, pg, filter=False, extend=None):
        host = self._host()
        url = host + '/index.php/vod/type/id/%s/page/%s.html' % (str(tid).strip(), str(pg).strip())
        h = self._fetch(url, referer=host + '/')
        return self._parse_list(h, pg)

    def detailContent(self, ids):
        mid = ids[0] if isinstance(ids, list) else ids
        vod = {
            'vod_id': str(mid),
            'vod_name': '在线播放',
            'vod_pic': '',
            'vod_play_from': '默认',
            'vod_play_url': '播放$' + str(mid),
        }
        return {'list': [vod]}

    def searchContent(self, key, quick=False, pg='1'):
        host = self._host()
        kw = urllib.parse.quote(str(key), safe='')
        url = host + '/index.php/vod/type/id/1/wd/%s/page/%s.html' % (kw, str(pg))
        h = self._fetch(url, referer=host + '/')
        return self._parse_list(h, pg)

    def playerContent(self, flag, id, vipFlags=False):
        mid = str(id).strip()
        if mid.startswith('http') and '.m3u8' in mid:
            return {
                'parse': 0,
                'url': mid,
                'header': {'User-Agent': self.UA, 'Referer': self._host() + '/'},
            }
        host = self._play_host()
        url = host.rstrip('/') + '/api/v2/vod/reqplay/' + mid
        j = self._fetch_json(url, referer=self._host() + '/')
        data = j.get('data') or {}
        play = ''
        if str(j.get('retcode')) == '3':
            play = (data.get('httpurl_preview') or '').replace('?300', '')
        else:
            play = data.get('httpurl') or ''
        return {
            'parse': 0,
            'url': play,
            'header': {'User-Agent': self.UA, 'Referer': host + '/'},
        }


# ======================================================================
# 模块：NtSpider（由 tvtool 合并，来源：NTR绿帽奴）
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


nt_HAS_CURL_CFFI = True


nt_MINOR_KEYWORDS = ['萝莉', '幼女', '少女', '童', 'teen', 'loli', 'schoolgirl', '未成年']


def nt_is_minor(text):
    if not text:
        return False
    t = text.lower()
    return any(kw.lower() in t for kw in nt_MINOR_KEYWORDS)


nt_CATEGORIES = [
    {"type_id": "95", "type_name": "国产视频"},
    {"type_id": "94", "type_name": "网曝黑料"},
    {"type_id": "96", "type_name": "国产主播"},
    {"type_id": "97", "type_name": "国产传媒"},
    {"type_id": "98", "type_name": "女同性恋"},
    {"type_id": "99", "type_name": "网红头条"},
    {"type_id": "100", "type_name": "明星换脸"},
    {"type_id": "101", "type_name": "抖阴视频"},
    {"type_id": "102", "type_name": "激情动漫"},
    {"type_id": "103", "type_name": "SM调教"},
    {"type_id": "104", "type_name": "韩国主播"},
    {"type_id": "105", "type_name": "VR视角"},
    {"type_id": "106", "type_name": "人妖系列"},
    {"type_id": "107", "type_name": "中文字幕"},
    {"type_id": "116", "type_name": "AV解说"},
    {"type_id": "108", "type_name": "日本有码"},
    {"type_id": "109", "type_name": "日本无码"},
    {"type_id": "110", "type_name": "欧美无码"},
    {"type_id": "111", "type_name": "女优明星"},
    {"type_id": "115", "type_name": "制服诱惑"},
    {"type_id": "112", "type_name": "强奸乱伦"},
    {"type_id": "114", "type_name": "伦理三级"},
    {"type_id": "66", "type_name": "探花约炮"},
    {"type_id": "65", "type_name": "传媒出品"},
    {"type_id": "67", "type_name": "自拍偷拍"},
    {"type_id": "73", "type_name": "网爆门"},
    {"type_id": "64", "type_name": "主播做爱"},
    {"type_id": "69", "type_name": "动漫日系"},
    {"type_id": "68", "type_name": "欧美高清"},
    {"type_id": "71", "type_name": "男同性恋"},
    {"type_id": "74", "type_name": "小素个人"},
    {"type_id": "75", "type_name": "调教"},
    {"type_id": "76", "type_name": "AI换脸"},
    {"type_id": "62", "type_name": "乱伦视频"},
    {"type_id": "54", "type_name": "偷拍自拍"},
    {"type_id": "58", "type_name": "人妻熟女"},
    {"type_id": "57", "type_name": "探花做爱"},
    {"type_id": "56", "type_name": "同性恋"},
    {"type_id": "51", "type_name": "欧美出品"},
    {"type_id": "61", "type_name": "麻豆视频"},
    {"type_id": "50", "type_name": "直播做爱"},
    {"type_id": "49", "type_name": "精品推荐"},
    {"type_id": "63", "type_name": "换脸AI"},
]


class NtSpider(_BaseSpider):
    def __init__(self):
        super().__init__()
        self.siteUrl = "https://619155.ntrlvmao112.buzz"
        self.rawSite = "https://619155.ntrlvmao112.buzz"
        self.HOST = self.siteUrl
        self._base_path = "/ntr/index.php/vod"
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
            if nt_HAS_CURL_CFFI:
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
        vod_list = []
        pattern = re.compile(
            r'<li>\s*<a[^>]*class="thumbnail"[^>]*href="/ntr/index\.php/vod/detail/id/(\d+)\.html"[^>]*>.*?'
            r'data-original="([^"]+)".*?'
            r'<h5><a[^>]*>([^<]+)</a></h5>',
            re.S
        )
        for m in pattern.finditer(html):
            vod_id = m.group(1)
            vod_pic = self._abs_url(m.group(2).strip())
            vod_name = m.group(3).strip()
            if nt_is_minor(vod_name):
                continue
            vod_list.append({
                "vod_id": vod_id,
                "vod_name": vod_name,
                "vod_pic": vod_pic,
                "vod_remarks": "",
            })
        return vod_list

    # ==================== 1. homeContent ====================
    def homeContent(self, *args):
        result = {}
        classes = [{"type_id": c["type_id"], "type_name": c["type_name"]} for c in nt_CATEGORIES]
        result["class"] = classes
        filters = {}
        for c in nt_CATEGORIES:
            filters[c["type_id"]] = []
        result["filters"] = filters
        html = self._fetch(f"{self.siteUrl}/ntr/")
        result["list"] = self._parse_videos(html)
        return result

    # ==================== 2. categoryContent ====================
    def categoryContent(self, tid, page=1, *args):
        result = {}
        page = int(page)
        if page <= 1:
            url = f"{self.siteUrl}{self._base_path}/type/id/{tid}.html"
        else:
            url = f"{self.siteUrl}{self._base_path}/type/id/{tid}/page/{page}.html"
        html = self._fetch(url)
        vod_list = self._parse_videos(html)
        result["page"] = page
        result["pagecount"] = 999
        result["limit"] = 20
        result["total"] = 999 * 20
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
            html = self._fetch(f"{self.siteUrl}{self._base_path}/detail/id/{vod_id}.html")
            if not html:
                continue
            # 标题: title标签, 去掉"剧情介绍--NTR绿帽奴"后缀
            vod_name = ""
            title_m = re.search(r'<title>(.*?)</title>', html, re.S)
            if title_m:
                vod_name = title_m.group(1).strip()
                for suffix in ['剧情介绍--NTR绿帽奴', '--NTR绿帽奴', 'NTR绿帽奴']:
                    if vod_name.endswith(suffix):
                        vod_name = vod_name[:-len(suffix)].strip()
                        break
            if nt_is_minor(vod_name):
                continue
            # 封面
            vod_pic = ""
            cover_m = re.search(r'data-original="([^"]+)"', html)
            if cover_m:
                vod_pic = self._abs_url(cover_m.group(1).strip())
            # 播放链接: 按sid分组构造多线路
            play_links = re.findall(
                r'href="(/ntr/index\.php/vod/play/id/\d+/sid/(\d+)/nid/(\d+)\.html)"[^>]*>(.*?)</a>',
                html, re.S
            )
            lines = {}
            for href, sid, nid, content in play_links:
                ep_name = re.sub(r'<[^>]+>', '', content).strip()
                if not ep_name:
                    ep_name = f"第{nid}集"
                full_url = self.siteUrl + href
                if sid not in lines:
                    lines[sid] = {"name": ep_name, "eps": []}
                lines[sid]["eps"].append(f"{ep_name}${full_url}")
            vod_play_from = ""
            vod_play_url = ""
            if lines:
                from_list = []
                url_list = []
                for sid, info in lines.items():
                    from_list.append(info["name"])
                    url_list.append("#".join(info["eps"]))
                vod_play_from = "$$$".join(from_list)
                vod_play_url = "$$$".join(url_list)
            else:
                vod_play_from = "HD高清"
                vod_play_url = f"第1集${self.siteUrl}{self._base_path}/play/id/{vod_id}/sid/1/nid/1.html"
            vod_list.append({
                "vod_id": vod_id,
                "vod_name": vod_name,
                "vod_pic": vod_pic,
                "vod_play_from": vod_play_from,
                "vod_play_url": vod_play_url,
            })
        result["list"] = vod_list
        return result

    # ==================== 4. playerContent ====================
    def playerContent(self, flag, id, vipFlags=None, *args):
        result = {}
        play_url = id if id.startswith("http") else self._abs_url(id)
        m3u8_url = ""
        if play_url:
            html = self._fetch(play_url)
            if html:
                m = re.search(r'(?:var\s+)?player_aaaa\s*=\s*', html)
                if m:
                    start = m.end()
                    depth = 0
                    end = start
                    for i in range(start, min(start + 5000, len(html))):
                        if html[i] == '{': depth += 1
                        elif html[i] == '}':
                            depth -= 1
                            if depth == 0:
                                end = i + 1
                                break
                    if end > start:
                        try:
                            data = json.loads(html[start:end])
                            raw_url = data.get("url", "")
                            if data.get("encrypt") == 1 and raw_url:
                                raw_url = urllib.parse.unquote(raw_url)
                            m3u8_url = raw_url
                        except Exception:
                            pass
                if not m3u8_url:
                    m3u8_m = re.search(r'(https?://[^\s"\'<>]+\.m3u8[^\s"\'<>]*)', html)
                    if m3u8_m:
                        m3u8_url = m3u8_m.group(1)
        result["parse"] = 0
        result["jx"] = 0
        result["url"] = m3u8_url if m3u8_url else play_url
        result["header"] = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
            "Referer": self.rawSite + "/",
            "Origin": self.rawSite,
        }
        return result

    # ==================== 5. searchContent ====================
    def searchContent(self, key, page=1, *args):
        result = {}
        key_enc = urllib.parse.quote(key)
        page = int(page)
        if page <= 1:
            url = f"{self.siteUrl}{self._base_path}/search.html?wd={key_enc}"
        else:
            url = f"{self.siteUrl}{self._base_path}/search/page/{page}/wd/{key_enc}.html"
        html = self._fetch(url)
        vod_list = self._parse_videos(html)
        result["page"] = page
        result["pagecount"] = 99
        result["limit"] = 20
        result["total"] = 99 * 20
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
        return "NTR绿帽奴 Spider loaded"

    def getName(self):
        return "NTR绿帽奴"

    def destroy(self):
        self._session = None


class Spider(_BaseSpider):
    """五源合一：影探 / 稀饭 / 小鸡看看 / FoFo / 小山。

    分类与搜索按 '<tag>|' 前缀派发；详情页拿到主源数据后，再并发去其余源按
    标题模糊匹配，把匹配到的线路追加在后面。播放时按线路 id 里编码的 tag 派发回原源。
    """

    NAME = 'Kishuto'
    ORDER = ('nt', 'x1', 'hu', 'tl', 'x12', 'a', 'th', 'xn', 'wa', 'po', 'ab', 'js', 'x13')          # 空模板：源由 tvtool 合并写入
    LABELS = {'nt': 'NTR绿帽奴', 'x1': '[瑟]618', 'hu': 'x片40万', 'tl': '富强文明', 'x12': '小马xmg', 'a': '日b名妓', 'th': '桃花坞', 'xn': '淫窝市', 'wa': '琉璃神社', 'po': '艾里冠希', 'ab': '花都影视', 'js': '趣谷_修复版', 'x13': '轻松一日'}         # 空模板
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
            ('nt', NtSpider),
            ('x1', X1Spider),
            ('hu', XPian40WanSpider),
            ('tl', TlSpider),
            ('x12', XiaoMaMuGouSpider),
            ('a', ASpider),
            ('th', ThSpider),
            ('xn', XnSpider),
            ('wa', WaSpider),
            ('po', PoSpider),
            ('ab', AbSpider),
            ('js', JsSpider),
            ('x13', X13Spider),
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
        ('u3', '少女', ('少女', '颜值', '辣妹', '青春', '萝莉', 'cute', 'babe', '可爱', 'Teen', 'Ladyboy', 'girl', 'Wedding', 'student', '学生', 'Cosplay', '角色', '美伦', '学子', '素人', '绝色', '佳人', '反差', '母狗', '女神')),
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
        ('u16', '性交', ('性交', 'Hardcore', 'Bathroom', '射', 'Cumshot', '群交', 'Groupsex', '艾里', '星國冠希')),
        ('u17', '户外', ('户外', 'Outdoor', 'public', '野战', '车震')),
        ('u18', '重口', ('重口', '重味', 'Exotic', 'Bondage', '人兽', '特殊', '换脸', '强制', '强奸', '侵犯', '变态', '动物')),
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
    CARD_PRI = {'nt': 9, 'x1': 9, 'hu': 9, 'tl': 9, 'x12': 9, 'a': 9, 'th': 9, 'xn': 9, 'wa': 9, 'po': 9, 'ab': 9, 'js': 9, 'x13': 9}       # 空模板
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
