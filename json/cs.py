# -*- coding: utf-8 -*-
# ============================================================================
#  cs1
#   tvtool  0.4""
#   TVBox
#
#
#    Spider           /  /  /  /
#    _build()        makers tvtool  ('tag', )
#    ORDER/LABELS    tag
#    UCATS           /////
#
#    vod_id  "tag:id" "tag|"
#    /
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
import urllib.parse
import urllib.request
from urllib.parse import parse_qs, quote, unquote, urlencode, urljoin

try:
    import requests
except Exception:
    requests = None

try:
    from Crypto.Cipher import AES
except Exception:
    AES = None

try:
    from base.spider import Spider as _BaseSpider
except Exception:
    class _BaseSpider(object):
        """TVBox \u4e4b\u5916\uff08\u672c\u673a\u6d4b\u8bd5\uff09\u7528\u7684\u6700\u5c0f\u57fa\u7c7b\u3002"""

        def __init__(self, *a, **k):
            pass

        def init(self, extend=''):
            return None

        def destroy(self):
            pass

        def getName(self):
            return 'cs1'

        def isVideoFormat(self, url):
            return True

        def manualVideoCheck(self):
            return False


def _split(v):
    return [x for x in str(v or '').split('$$$') if x]


def _add_badge(it, label):
    """\u5361\u7247\u53f3\u4e0a\u89d2\u7684\u6765\u6e90\u89d2\u6807\uff0c\u548c Kishuto \u4e00\u4e2a\u98ce\u683c\u3002"""
    if not label:
        return it
    rem = str(it.get('vod_remarks') or '')
    if label not in rem:
        it['vod_remarks'] = (rem + ' \u00b7 ' + label) if rem else label
    return it


# ======================================================================
# X1Spider tvtool
# ======================================================================

from Crypto.Cipher import AES
from Crypto.Cipher import PKCS1_v1_5
from Crypto.PublicKey import RSA
try:
    import requests as _requests
except Exception:
    _requests = None
import base64
import json
from Crypto.Util.Padding import pad
import random
import re
import ssl
import string
import urllib.parse
import uuid


CTX = ssl.create_default_context()


HN = string.ascii_letters + string.digits


KN = b'ed5fdsgucxumegqa'          # KEY_NATIVE (jar )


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
        # ,  ext
        self.host = 'http://juziappcc.hzhcbkj.cn'
        self.dkey = ''          #  RSA (this.d), init  zone
        self.publicKey = 'MIGfMA0GCSqGSIb3DQEBAQUAA4GNADCBiQKBgQCr8SzZhjYy+rsya1K09t8d2K50pWFoBkgUqMpKOiW+3IEVKd4eTdvg9RSOjQ82kypL6R9BnsmrS1V8s4PVDwjQbUtYhTPPC9Hz16qY7rpD6m0d2vr09/UpWQ5uOy9PR0QTrsioveZ+DIe9jc3C+zBCu/kZSY/R8stwJoiitki3gwIDAQAB'
        self.dataKey = 'ZU1DSFFWNENKMDYXVUQRN0ZJDUC4PQ=='
        self.dataIv = 'OC1A06E197EF10CF3F6058CA7A803B5E'
        self.pkg = 'com.asjdhjhd.mgd.p3'
        self.appName = '\u6a58\u6c41'
        self.version = '3.0.7.0'
        self.decrypt = '1'
        self.site = 'https://1848463092.cdn.123clouddisk.com/1848463092/cct/az.txt'
        self._cache = {}
        # ---- (.py) ----
        # : requests.Session ,  urllib ;
        self.s = self.session = self.sess = _requests.Session() if _requests else None
        if self.s is not None:
            self.s.verify = False
        self._pcache = {}      # : //
        self._siteKey = ''
        self._vflags = {}

    # ----------  ----------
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
        """\u7edf\u4e00\u4f20\u8f93\u5165\u53e3: requests \u4f18\u5148, \u7f3a\u5931\u5219 urllib \u515c\u5e95(\u4e09\u7ea7\u4f20\u8f93\u515c\u5e95)\u3002"""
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

    # ----------  ----------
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
        """\u4ece\u914d\u7f6e\u5206\u53d1\u6587\u4ef6\u53d6\u5f53\u524d API \u57df\u540d\u3002

        \u7ad9\u70b9\u4f1a\u4e0d\u5b9a\u671f\u6362\u57df\u540d\uff08juziapp \u2192 juziappcc\uff09\uff0c\u5206\u53d1\u6587\u4ef6\u662f\u552f\u4e00\u7a33\u5b9a\u5165\u53e3\uff1b
        \u8bfb\u4e0d\u5230\u5c31\u9000\u56de\u5185\u7f6e\u5019\u9009\uff0c\u4fdd\u8bc1\u79bb\u7ebf\u4e5f\u80fd\u8d77\u3002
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


    # ----------  ----------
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
        """\u53d1\u5206\u9875\u8bf7\u6c42\u5e76\u89e3\u6790\u771f\u5b9e\u603b\u6570\uff08\u54cd\u5e94 field 16 \u5c31\u662f total\uff0c\u5b9e\u6d4b 43642/24360\uff09\u3002"""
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
            # "" 9999
            pages = pg + 1 if items else pg
        return items, total, pages

    def _video_flag(self, path, source):
        if VIDEO_RE.match(path or ''):
            return path
        return base64.b64encode(
            json.dumps({'vodPlayFrom': source, 'playUrl': path}).encode()).decode()

    def _pic(self, src):
        """\u56fe\u7247\u5730\u5740\u5f52\u4e00(\u79fb\u690d\u81ea\u866b\u866b\u7535\u5f71\u7f51.py)\u3002

        \u2605\u5e42\u7b49: \u91cd\u590d\u89e3\u6790\u4e0d\u5f97\u53e0\u52a0\u540e\u7f00; \u5df2\u5e26 proxy \u524d\u7f00\u7684\u65e7\u7248\u9057\u7559\u5148\u5265\u79bb
          (\u5fc5\u987b\u5728\u5f52\u4e00\u524d\u5265, \u5426\u5219 proxy?url= \u4f1a\u88ab\u5f53\u76f8\u5bf9\u8def\u5f84\u62fc\u5230\u57df\u540d\u540e)\u3002
        \u2605\u56fe\u7247 UA \u5899\u6b63\u89e3: TVBox \u751f\u6001\u56fe\u7247\u8bf7\u6c42\u5934\u8d70 URL \u540e\u7f00\u7ea6\u5b9a, \u58f3\u4fa7\u62c6\u5206\u540e\u81ea\u52a8\u8f6c\u6210
          \u8bf7\u6c42\u5934 <URL>@Referer=<ref>@User-Agent=<ua>; \u672c\u7ad9\u56fe\u5e8a\u65e0\u9632\u76d7\u94fe, \u9ed8\u8ba4\u4e0d\u6302\u540e\u7f00\u3002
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

    # ---------------- TVBox  ----------------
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

        #   /
        # " host" host
        #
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
        #  host
        self.host = dist or self.host or 'http://juziappcc.hzhcbkj.cn'
        self.dkey = self.publicKey
        return self.host

    def getName(self):
        return '\u6a58\u6c41\u89c6\u9891'

    def isVideoFormat(self, url):
        return bool(VIDEO_RE.match(url or ''))

    def manualVideoCheck(self):
        return False

    # ---------- (.py, ) ----------
    def getDependence(self):
        return []

    def destroy(self):
        try:
            if self.s is not None:
                self.s.close()
        except Exception:
            pass

    def progressVideo(self, speed=0, time=0, end=0):
        # ; / False
        return False

    def setVideoFlags(self, siteKey='', flags=None):
        # (/);
        try:
            self._siteKey = siteKey or self._siteKey
            self._vflags = flags if isinstance(flags, dict) else dict()
        except Exception:
            pass
        return None

    def action(self, action):
        return {}

    def homeVideoContent(self):
        # "";
        try:
            return {'list': self.homeContent(0).get('list', [])}
        except Exception:
            return {'list': []}

    def localProxy(self, param):
        """\u672c\u5730\u4ee3\u7406\u515c\u5e95(m3u8 \u5206\u7247/KEY\u3001\u56fe\u7247\u4ee3\u53d6)\u3002

        \u2605\u8fd4\u56de\u5fc5\u987b\u662f dict \u5951\u7ea6 {'code','content','headers'}(71\u6a21\u677f/FongMi \u5b9e\u8bc1);
          list \u683c\u5f0f [status,ctype,body,None] \u58f3\u4e0d\u8ba4, \u662f\u8d44\u6e90\u7a7a\u767d\u7684\u7ecf\u5178\u539f\u56e0\u3002
        \u2605\u53c2\u6570\u517c\u5bb9 dict(url/u/key \u952e) \u4e0e\u88f8\u4e32; \u7edf\u4e00\u5265\u79bb proxy?url=/proxy:// \u524d\u7f00\u5e76 unquote\u3002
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
        #  tag/list(:  typeId/typeName +  sections.vodList)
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

        # 1) :  typeId/typeName ( getCategory ,  tag/list )
        classes = []
        for obj in arr:
            tid = obj.get('typeId')
            nm = obj.get('typeName')
            if tid and nm and str(nm) != '\u516c\u544a':
                classes.append({'type_name': str(nm), 'type_id': str(tid)})

        # 2) :  tag/list ,
        if not classes:
            for tid, nm in [('21', '\u5267\u96c6'), ('20', '\u7535\u5f71'), ('22', '\u7efc\u827a'), ('23', '\u52a8\u6f2b'),
                            ('24', '\u77ed\u5267'), ('26', '\u6f2b\u5267'), ('25', '\u76f4\u64ad')]:
                classes.append({'type_name': nm, 'type_id': tid})

        # 3) :  sections.vodList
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

        # 4) : ,  proto ,
        if not wall:
            try:
                tid = classes[0]['type_id']
                raw = self._proto_post('/api/proto/v5/drama/category',
                                      {'typeId1': tid, 'page': '1', 'pagesize': '21',
                                       'vodOrderBy': '\u6700\u65b0'})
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
                  'vodOrderBy': '\u6700\u65b0'}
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
            source_cn = fld(vm, 10) or '\u6a58\u5b50'
            flag = self._video_flag(path, source)
            groups.setdefault(source_cn, []).append('%s$%s' % (title, flag))
        # 2026-11-29  5
        #   4K-2(byteimg) 5/5(picovr) 5/5   MP4
        #   VIP4K(api.wki8.com) 2/5  502/VIP(ts1.wki8.com) 2/5  403
        #   NN/NS  403/OO  403/4K (html/png)QQ/QY/BL
        def _prio(n):
            n = str(n)
            if '\u81ea\u5efa4K-2' in n or '\u81ea\u5efa4K-4' in n:  # byteimg  mp4 5/5
                return 0
            if '\u81ea\u5efa\u84dd\u5149' in n:                    # picovr  mp4 5/5
                return 1
            if 'VIP4K' in n:                       # wki8 m3u82/5  502
                return 2
            if 'VIP\u84dd\u5149' in n:                     # wki8 m3u82/5  403
                return 3
            if 'B\u84dd\u5149' in n:                       # fengbao14  m3u8
                return 4
            return 9                               # NN/OO//NS//4K/QQ/QY/BL403
        froms = sorted(groups.keys(), key=_prio)
        urls = ['#'.join(groups[s]) for s in froms]
        if not froms:
            print('[\u6a58\u6c41] \u8be6\u60c5\u65e0\u7ebf\u8def id=%s name=%s' % (vid, name))
        return {'list': [{
            'vod_id': vid, 'vod_name': name or str(vid), 'vod_pic': self._pic(pic),
            'vod_actor': actor, 'vod_area': area, 'vod_year': year,
            'vod_remarks': remark, 'vod_content': (intro or '')[:500],
            'vod_play_from': '$$$'.join(froms),
            'vod_play_url': '$$$'.join(urls),
        }]}

    def _probe_dead(self, url):
        """2026-11-29 \u7cbe\u7b80\uff1a\u53ea\u5224\u300c\u94c1\u5b9a\u4e0d\u662f\u89c6\u9891\u300d\u7684\u5047\u6d3b\uff0c\u4e0d\u518d\u9010\u5206\u7247\u4e8c\u6b21\u63a2\u6d4b\u3002

        \u6559\u8bad\uff1a\u65e7\u7248\u5bf9 m3u8 \u524d 2 \u4e2a\u5206\u7247\u518d\u53d1\u8bf7\u6c42\uff0c\u4e0a\u6e38\u5076\u53d1 502/403 \u5c31\u628a\u6574\u6761\u7ebf\u8def\u5224\u6b7b\u8fd4\u7a7a\uff0c
        \u4e14\u6bcf\u6761\u7ebf\u8def\u591a 2~3 \u6b21\u7f51\u7edc\u5f80\u8fd4\u3001\u4e25\u91cd\u62d6\u6162\u8d77\u64ad\u3002\u73b0\u53ea\u5224\u4e3b\u8d44\u6e90\u672c\u8eab\uff1a
          - html \u843d\u5730\u9875\uff08QQ/\u7231\u5947\u827a/B\u7ad9/\u4ed8\u8d39\u5899\uff09\u3001png/jpg \u5047\u56fe\u3001\u4e3b 404/402 -> \u6b7b
          - \u5176\u4f59\uff08\u542b 403/502/\u8d85\u65f6/m3u8/mp4\uff09\u4e00\u5f8b\u653e\u884c\uff0c\u4ea4\u7ed9\u58f3\u5b50\u5207\u7ebf\u8def\uff0c\u7edd\u4e0d\u8bef\u6740\u3002
        \u7ed3\u679c\u7f13\u5b58\uff0c\u5224\u6b7b\u7684\u4e0d\u518d\u91cd\u590d\u63a2\u3002"""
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
            # 403/502/
            if status in (402, 404) or 'image/' in low or 'text/html' in low or 'payment required' in text:
                verdict = True
        except Exception:
            verdict = False   #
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
        # //
        #  TTL token/15  403
        hit = self._pcache.get(fid)
        if hit and time.time() - hit[1] < 600:
            if self._probe_dead(hit[0]):   #
                return {'parse': 0, 'url': '', 'header': {'User-Agent': 'okhttp/3.12.1'}}
            return {'parse': 0, 'url': hit[0], 'header': {'User-Agent': 'okhttp/3.12.1'}}
        url, header = '', {}
        # 2026-11-29videoUsableUrl ""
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
            print('[\u6a58\u6c41] videoUsableUrl \u7a7a\u7ed3\u679c(\u5df2\u91cd\u8bd5) flag=%s' % obj.get('vodPlayFrom',''))
        # 2026-12-05 videoUsableUrl ,  shvip-/JD-/xfy-
        # ( http),  URL
        #  ->
        if url and not str(url).lower().startswith('http'):
            print('[\u6a58\u6c41] \u975e\u76f4\u94fe\u6807\u8bc6(%s) \u5224\u7a7a\u5207\u7ebf\u8def: %s' % (obj.get('vodPlayFrom',''), str(url)[:40]))
            url = ''
        if url:
            if len(self._pcache) > 300:
                self._pcache.pop(next(iter(self._pcache)), None)
            self._pcache[fid] = (url, time.time())
        if not header:
            header = {'User-Agent': 'okhttp/3.12.1'}
        # 2026-11-23png/html/403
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
# YiSpider tvtool yingtan
# ======================================================================

from Crypto.Cipher import AES
import base64
import json
import re
import requests
import socket
import time
from Crypto.Util.Padding import unpad
import urllib.parse


CMS_KEY = 'z0afJ8wfCMEuLwDMJCFHwFQmaxCzC5zM'


DEC_PREFIX = 'https://baidu.con/'


FILTER_NAMES = {
    'class': '\u7c7b\u578b', 'area': '\u5730\u533a', 'lang': '\u8bed\u8a00', 'year': '\u5e74\u4efd',
    'letter': '\u5b57\u6bcd', 'by': '\u6392\u5e8f', 'sort': '\u987a\u5e8f',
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
            raise Exception('\u5f71\u63a24K\uff1aCMS \u8bf7\u6c42\u5931\u8d25')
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
            name = text(source.get('name')) or text(source.get('code')) or '\u7ebf\u8def%d' % (index + 1)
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
        raise Exception('\u5f71\u63a24K\uff1a\u63a5\u53e3\u672a\u8fd4\u56de\u6709\u6548 JSON')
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
                    'value': [{'n': '\u5168\u90e8', 'v': ''}] + [{'n': v, 'v': v} for v in values],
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
        #  base64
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
        return '\U0001f3ac \u5f71\u63a24K'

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
    NAME = 'cs1'

    # ---- tvtool / ----
    ORDER = ['yi', 'x1']
    LABELS = {'yi': 'yingtan', 'x1': '\u6a58\u6c41\u89c6\u9891'}
    CARD_PRI = {'yi': 9, 'x1': 9}
    HOME_CHAIN = []

    # (key, )
    UCATS = (
        ('movie', '\u7535\u5f71'),
        ('tv', '\u7535\u89c6\u5267'),
        ('variety', '\u7efc\u827a'),
        ('anime', '\u52a8\u6f2b'),
        ('short', '\u77ed\u5267'),
        ('doc', '\u7eaa\u5f55'),
    )

    SEARCH_LIMIT = 60
    CAT_LIMIT = 40

    # /TVBox
    HOME_BUDGET = 8
    SEARCH_BUDGET = 8
    HOME_CLASS_MAX = 12   #
    HOME_PER_SRC = 3      #
    HOME_CARD_MAX = 20    #

    _SRC_LOCK = threading.RLock()

    def __init__(self):
        self._cache = {}
        self._maker_map = None

    # ---------------- TVBox  ----------------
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

    # ----------------  ----------------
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
        #  init  init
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
        """\u628a\u901a\u7528\u5206\u7c7b\uff08movie/tv/...\uff09\u7ffb\u8bd1\u6210\u67d0\u4e2a\u6e90\u81ea\u5df1\u7684 type_id\u3002"""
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

    # ----------------  ----------------
    def _fanout(self, tags, fn, budget):
        """\u5e76\u884c\u8dd1\u6bcf\u4e2a\u6e90\uff0c\u8d85\u8fc7\u9884\u7b97\u8fd8\u6ca1\u56de\u6765\u7684\u8fd9\u6b21\u5148\u4e0d\u7528\uff08\u7ebf\u7a0b\u81ea\u5df1\u4f1a\u7ed3\u675f\uff09\u3002"""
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

    # ----------------  ----------------
    def homeContent(self, filter=True):
        #
        try:
            return self._home(filter)
        except Exception:
            return {'class': [{'type_id': 'U|' + k, 'type_name': n}
                              for k, n in self.UCATS],
                    'filters': {}, 'list': []}

    def homeVideoContent(self):
        #
        try:
            return {'list': (self.homeContent(True) or {}).get('list') or []}
        except Exception:
            return {'list': []}

    def _home(self, filter=True):
        # /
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
            # /TVBox
            #  =
            # Kishuto  HOME_CLASS_MAX=12
            take = 0
            for c in cats:
                if len(classes) >= self.HOME_CLASS_MAX or take >= self.HOME_PER_SRC:
                    break
                classes.append({'type_id': '%s:%s' % (tag, c.get('type_id')),
                                'type_name': '%s\u00b7%s' % (self._label(tag),
                                                        c.get('type_name') or '')})
                take += 1
            if home.get('filters'):
                filters['U|' + self.UCATS[0][0]] = home.get('filters')
        self._home_cats = cache
        #  list
        cards = []
        try:
            if classes:
                page = self.categoryContent(classes[0]['type_id'], '1', True, None) or {}
                cards = [x for x in (page.get('list') or [])
                         if isinstance(x, dict)][:self.HOME_CARD_MAX]
        except Exception:
            cards = []
        return {'class': classes, 'filters': filters, 'list': cards}

    # ----------------  ----------------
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
                #  N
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

    # ----------------  ----------------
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

    # ----------------  ----------------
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
                #  tag
                froms = _split(r.get('vod_play_from'))
                if not froms and isinstance(r.get('lines'), list):
                    froms = [x.get('name') for x in r['lines'] if isinstance(x, dict)]
                if froms:
                    r['vod_play_from'] = '$$$'.join(
                        '%s|%s' % (tag, x) for x in froms)
                out.append(r)
        return {'list': out}

    # ----------------  ----------------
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
