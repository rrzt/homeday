# -*- coding: utf-8 -*-
# ======================================================================
# sx4k_guest.py  v1.0
# 星影4K（sx4k CMS）× 网盘分享站（4kzn.com / pomo.mom）· 免登录取 4K / 高码率
# ----------------------------------------------------------------------
# 思路：
#   1) 片单/分类/搜索/元数据 → sx4k 的苹果CMS 接口（ac=list / ac=detail）
#   2) 该站自己的播放地址是 "片名.4K.txb$XYTY-<hash>" 票据，播不了
#      → 拿「片名+年份」去分享站搜同名文章（4kzn 优先，pomo 兜底），
#        文章里有 pan.quark.cn/s/xxx
#   3) 夸克分享用「游客直链」取流：pwd_id 换 stoken → 列目录拿 fid/token
#      → rich_text/preview 换 dl-c-*.drive.quark.cn 直链（无需 Cookie/会员）
#   4) 直链必须带 quark-cloud-drive UA + Referer，且单连接被限速
#      → 内置本地多线程分片代理（Range 206 拼接）
# ----------------------------------------------------------------------
# 线路分组（按文件名，组内按体积从大到小）：
#   夸克4K·杜比视界 / 夸克4K·高码率 / 夸克4K·SDR / 夸克·普画
#   一个夸克分享都没有时 → 回落一条「源站票据」线路，保证详情页不空、
#   tvtool 五级回归不会把整个源判死。
# ----------------------------------------------------------------------
# ext 可覆盖（都可不填）：
#   {"sx4k_api":"...", "k4_site":"https://4kzn.com",
#    "pomo_site":"https://pomo.mom", "k4_try":3,
#    "proxy":1, "threads":10, "chunk":4194304, "timeout":20}
# 只想用 4kzn：把 PROVIDERS 改成 ('4kzn',)
# ======================================================================

import os
import re
import sys
import json
import time
import base64
import urllib.parse
import urllib.request
from threading import Thread, Lock
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from concurrent.futures import ThreadPoolExecutor

VERSION = '1.0'
NAME = 'SX4K-游客版'

# ----------------------------------------------------------------------
# 参数区（全部集中在这里，改这里就够）
# ----------------------------------------------------------------------
SX4K_API = 'http://8.134.205.252:39466/pz/sx4k.php/api.php/provide/vod/'
K4_SITE = 'https://4kzn.com'

PROVIDERS = ('4kzn', 'pomo')   # 分享来源顺序；只留一个也行
K4_MAX_TRY = 3            # 每个片子最多试几篇文章
FIND_BUDGET = 9.0         # 找分享的总时间预算（秒），超了就回落票据线路
CACHE_TTL = 6 * 3600      # 片名→分享 缓存
SHARE_TTL = 5 * 3600      # 夸克直链缓存（官方约 6 小时）

PROXY_ON = True           # 内置多线程分片代理
PROXY_THREADS = 10        # 分片并发（内存峰值≈线程数×分片大小）
PROXY_CHUNK = 4 << 20     # 单片 4MB
TIMEOUT = 20

UA_PC = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
         "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
QUARK_UA = UA_PC
# 夸克按 UA 给码率：必须客户端 UA 才给 4k/原文件直链
UA_DL = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
         "(KHTML, like Gecko) quark-cloud-drive/2.5.20 Chrome/100.0.4896.160 "
         "Electron/18.3.5.4-b478491100 Safari/537.36 Channel/pckk_other_ch")

QK_TOKEN = ('https://drive-h.quark.cn/1/clouddrive/share/sharepage/token'
            '?pr=ucpro&fr=pc&uc_param_str=')
QK_DETAIL = 'https://drive-h.quark.cn/1/clouddrive/share/sharepage/detail?'
QK_RICH = 'https://drive.quark.cn/1/clouddrive/share/sharepage/rich_text/preview'
QK_VDEO = 'https://drive.quark.cn/1/clouddrive/share/sharepage/video/preview'

# 4kzn 文章里的分享链接（jar 里 K4Zhinan.dedup 用的同一条正则）
RE_SHARE = re.compile(
    r'https?://(?:pan\.quark\.cn|drive\.uc\.cn|pan\.baidu\.com)/s/[A-Za-z0-9_-]+'
    r'(?:\?pwd=[A-Za-z0-9]+)?')
RE_SX_TICKET = re.compile(r'^[A-Z]{2,6}-[0-9a-f]{16,}$', re.I)

VIDEO_EXT = ('.mp4', '.mkv', '.avi', '.mov', '.flv', '.wmv', '.ts', '.m2ts',
             '.m3u8', '.rmvb', '.webm', '.mpg', '.mpeg', '.iso')
RAR_MASK = ('.rar', '.7z')

_DEBUG = False


def log(*a):
    if _DEBUG:
        try:
            print('[sx4k]', *a)
        except Exception:
            pass


# ----------------------------------------------------------------------
# 基础 HTTP
# ----------------------------------------------------------------------
_SSL_CTX = None


def _ctx():
    global _SSL_CTX
    if _SSL_CTX is None:
        try:
            import ssl
            c = ssl.create_default_context()
            c.check_hostname = False
            c.verify_mode = ssl.CERT_NONE
            _SSL_CTX = c
        except Exception:
            _SSL_CTX = False
    return _SSL_CTX or None


def http(url, method='GET', headers=None, data=None, timeout=None, params=None):
    """只用标准库 urllib（TVBox 的 Python 必带，requests 不一定有）。
    返回 (status, headers(dict lower), bytes)。永不抛异常。"""
    h = {'User-Agent': UA_PC, 'Accept-Encoding': 'identity'}
    if headers:
        h.update({k: v for k, v in headers.items() if v})
    if params:
        url = url + ('&' if '?' in url else '?') + urllib.parse.urlencode(params)
    to = timeout or TIMEOUT
    body = None
    if data is not None:
        if isinstance(data, (dict, list)):
            body = json.dumps(data, ensure_ascii=False).encode('utf-8')
            h.setdefault('Content-Type', 'application/json')
        elif isinstance(data, str):
            body = data.encode('utf-8')
        else:
            body = data
    try:
        req = urllib.request.Request(url, data=body, headers=h,
                                     method=(method or 'GET').upper())
        r = urllib.request.urlopen(req, timeout=to, context=_ctx())
        return (r.getcode() or 200,
                dict((k.lower(), v) for k, v in r.headers.items()),
                r.read() or b'')
    except urllib.error.HTTPError as e:
        try:
            return (e.code, dict((k.lower(), v) for k, v in e.headers.items()),
                    e.read() or b'')
        except Exception:
            return (e.code, {}, b'')
    except Exception as e:
        log('http err', str(url)[:70], str(e)[:60])
        return (0, {}, b'')


def jload(b):
    try:
        return json.loads(b.decode('utf-8', 'replace'))
    except Exception:
        return None


def txt(b):
    if not b:
        return ''
    for enc in ('utf-8', 'gb18030'):
        try:
            return b.decode(enc)
        except Exception:
            continue
    return b.decode('utf-8', 'replace')


# ----------------------------------------------------------------------
# 小工具
# ----------------------------------------------------------------------
_MEM = {}
_MEM_LOCK = Lock()


def cache_get(key):
    with _MEM_LOCK:
        it = _MEM.get(key)
        if not it:
            return None
        if it[0] < time.time():
            _MEM.pop(key, None)
            return None
        return it[1]


def cache_set(key, val, ttl):
    with _MEM_LOCK:
        _MEM[key] = (time.time() + ttl, val)


def is_video(name):
    n = str(name or '').lower()
    return n.endswith(VIDEO_EXT)


def fmt_size(n):
    try:
        n = int(n or 0)
    except Exception:
        n = 0
    if n <= 0:
        return ''
    for u, s in (('TB', 1 << 40), ('GB', 1 << 30), ('MB', 1 << 20), ('KB', 1 << 10)):
        if n >= s:
            return '%.1f%s' % (n / float(s), u)
    return '%dB' % n


def clean_label(name):
    s = str(name or '')
    s = re.sub(r'\.\w{2,5}$', '', s)              # 去扩展名
    s = re.sub(r'[\$#]+', ' ', s)                  # $ 和 # 是线路分隔符，不能留在标题里
    s = re.sub(r'\s+', ' ', s).strip()
    return s or '视频'


def norm_title(s):
    s = str(s or '')
    s = re.sub(r'[\s·:：!！?？,，.。\-_/\\|()（）\[\]【】"“”\'’~]+', '', s)
    return s.lower()


# 画质分组：杜比视界 → 高码率 → SDR → 普画
G_DV, G_HB, G_SDR, G_PU = '夸克4K·杜比视界', '夸克4K·高码率', '夸克4K·SDR', '夸克·普画'
G_ORDER = (G_DV, G_HB, G_SDR, G_PU)


def group_of(name, size=0):
    n = str(name or '').lower()
    if ('杜比' in n) or ('dovi' in n) or ('dolby' in n) or re.search(r'[\.\s\-]dv[\.\s\-]', n):
        return G_DV
    if 'sdr' in n:
        return G_SDR
    if ('高码率' in n) or ('remux' in n) or ('原盘' in n) or ('2160' in n) \
            or ('uhd' in n) or ('bluray' in n) or ('blu-ray' in n) \
            or n.endswith('.iso'):
        return G_HB
    # 体积兜底：单片 > 12GB 基本就是 4K 原盘/高码
    try:
        if int(size or 0) > 12 * (1 << 30):
            return G_HB
    except Exception:
        pass
    return G_PU


def ep_key(name):
    """集号：S01E02 / 第3集 / 03.mp4；无集号返回 9999（正片排前）"""
    s = str(name or '')
    m = re.search(r'[Ss](\d{1,2})[Ee](\d{1,4})', s)
    if m:
        return (int(m.group(1)), int(m.group(2)))
    m = re.search(r'第\s*(\d{1,4})\s*[集话期]', s)
    if m:
        return (0, int(m.group(1)))
    m = re.search(r'(?:^|[^\d])(\d{1,4})\s*(?:\.(?:mp4|mkv|ts))?$', s)
    if m:
        return (0, int(m.group(1)))
    return (0, 9999)


# ----------------------------------------------------------------------
# 夸克：游客直链（全程无 Cookie）
# ----------------------------------------------------------------------
def qk_parse_share(link):
    m = re.search(r'/s/([A-Za-z0-9_-]+)', str(link or ''))
    sid = m.group(1) if m else ''
    pwd = ''
    m2 = re.search(r'[?&]pwd=([A-Za-z0-9]+)', str(link or ''))
    if m2:
        pwd = m2.group(1)
    return sid, pwd


class Quark(object):
    def __init__(self):
        self._share = {}

    # --- 分享 token ---
    def stoken(self, link):
        sid, pwd = qk_parse_share(link)
        if not sid:
            raise RuntimeError('不是夸克分享链接')
        st, msg = '', ''
        key = 'st:%s:%s' % (sid, pwd)
        hit = cache_get(key)
        if hit:
            return sid, hit
        st, msg = '', ''
        for data in ({'pwd_id': sid, 'passcode': pwd},
                     {'pwd_id': sid, 'passcode': pwd, 'support_visit_limit_private_share': 'true'}):
            code, hd, body = http(QK_TOKEN, 'POST',
                                  headers={'User-Agent': QUARK_UA,
                                           'Referer': 'https://pan.quark.cn/',
                                           'Content-Type': 'application/json'},
                                  data=data)
            d = jload(body) or {}
            st = ((d.get('data') or {}).get('stoken')) or ''
            msg = d.get('message') or ''
            if st:
                break
        if not st:
            raise RuntimeError(msg or '分享已失效或需要提取码')
        cache_set(key, st, CACHE_TTL)
        return sid, st

    # --- 列目录（自动翻页 + 递归子目录）---
    def _list(self, sid, st, pdir='0'):
        out = []
        page = 1
        while page <= 50:
            q = urllib.parse.urlencode({
                'pr': 'ucpro', 'fr': 'pc', 'uc_param_str': '', 'ver': '2',
                'pwd_id': sid, 'stoken': st, 'pdir_fid': pdir,
                'force': '0', '_page': str(page), '_size': '100',
                '_sort': 'file_type:asc,file_name:asc'})
            code, hd, body = http(QK_DETAIL + q,
                                  headers={'User-Agent': QUARK_UA,
                                           'Referer': 'https://pan.quark.cn/'})
            d = jload(body) or {}
            if d.get('status') != 200 or d.get('code') not in (0, None):
                break
            lst = ((d.get('data') or {}).get('list') or [])
            out.extend(lst)
            if len(lst) < 100:
                break
            page += 1
        return out

    def scan(self, link):
        """返回 (分享名, [文件字典])；文件里带 fid / share_fid_token / stoken"""
        sid, st = self.stoken(link)
        vids, name = [], ''
        queue, seen = ['0', ], set()
        while queue:
            pdir = queue.pop(0)
            if pdir in seen:
                continue
            seen.add(pdir)
            for it in self._list(sid, st, pdir):
                fn = it.get('file_name') or ''
                if it.get('dir'):
                    if not name:
                        name = fn
                    queue.append(it.get('fid') or '')
                    continue
                if not is_video(fn):
                    continue                     # RAR5/7z 防和谐包直接跳过
                vids.append({'fid': it.get('fid') or '',
                             'file_name': fn,
                             'size': it.get('size') or 0,
                             'pdir_fid': it.get('pdir_fid') or '',
                             'share_fid_token': it.get('share_fid_token') or '',
                             'shareId': sid, 'stoken': st,
                             'is_iso': str(it.get('format_type') or '').lower().find('iso') >= 0
                                       or fn.lower().endswith('.iso')})
        # 去重（同名同大小）
        uniq, seen2 = [], set()
        for v in vids:
            k = (v['file_name'], v['size'])
            if k in seen2:
                continue
            seen2.add(k)
            uniq.append(v)
        uniq.sort(key=lambda x: (ep_key(x['file_name']), -int(x['size'] or 0)))
        if not name and uniq:
            name = clean_label(uniq[0]['file_name'])
        return name, uniq

    def _refresh_tok(self, v):
        """share_fid_token 一次性：重新列一次目录取当前有效的"""
        try:
            for it in self._list(v['shareId'], v['stoken'], v.get('pdir_fid') or '0'):
                if it.get('fid') == v['fid']:
                    t = it.get('share_fid_token') or ''
                    if t:
                        return t
        except Exception:
            pass
        return ''

    def direct(self, v):
        """游客直链：rich_text/preview 主通道，失败回落 video/preview"""
        sid, st = v['shareId'], v['stoken']
        toks = []
        for t in (self._refresh_tok(v), v.get('share_fid_token') or ''):
            if t and t not in toks:
                toks.append(t)
        h = {'User-Agent': UA_PC,
             'Accept': 'application/json, text/plain, */*',
             'Referer': 'https://vt.quark.cn/', 'Origin': 'https://vt.quark.cn',
             'x-clouddrive-st': 'null'}
        base = {'fid': v['fid'], 'fr': 'h5', 'pr': 'ucpro',
                'pwd_id': sid, 'stoken': st}
        for t in (toks or ['']):
            p = dict(base)
            p['fid_token'] = t
            code, hd, body = http(QK_RICH + '?' + urllib.parse.urlencode(p), headers=h)
            d = jload(body) or {}
            if d.get('code') == 0:
                u = (d.get('data') or {}).get('download_url') or ''
                if u.startswith('http'):
                    return u
        # 回落：video/preview（注意：这是转码档，不是原盘）
        for site, fr in (('https://vt.quark.cn', 'h5'), ('https://pan.quark.cn', 'pc')):
            for t in (toks or ['']):
                p = dict(base)
                p['fid_token'] = t
                p['fr'] = fr
                p['resolution'] = 'low,normal,high,super,2k,4k'
                p['supports'] = 'fmp4,m3u8,dolby_vision'
                hh = dict(h)
                hh['Referer'] = site + '/'
                hh['Origin'] = site
                code, hd, body = http(QK_VDEO + '?' + urllib.parse.urlencode(p), headers=hh)
                d = jload(body) or {}
                for u in _walk_urls(d.get('data') or {}):
                    if 'quark.cn' in u:
                        return u
        return ''

    def play_headers(self):
        return {'User-Agent': UA_DL, 'Referer': 'https://pan.quark.cn/', 'Accept': '*/*'}


def _walk_urls(o):
    if isinstance(o, str):
        if o.startswith('http'):
            yield o
    elif isinstance(o, dict):
        for v in o.values():
            for x in _walk_urls(v):
                yield x
    elif isinstance(o, (list, tuple)):
        for v in o:
            for x in _walk_urls(v):
                yield x


_QK = Quark()


# ----------------------------------------------------------------------
# 本地多线程分片代理（夸克单连接限速，必须并行拉）
# ----------------------------------------------------------------------
class _Stream(object):
    __slots__ = ('url', 'headers', 'total', 'ctype', 'range_ok', 'ts')

    def __init__(self, url, headers):
        self.url = url
        self.headers = headers
        self.total = 0
        self.ctype = ''
        self.range_ok = False
        self.ts = 0


class _Proxy(object):
    def __init__(self):
        self.items = {}
        self.lock = Lock()
        self.port = 0
        self.srv = None

    def ensure(self):
        if self.srv is not None:
            return self.port
        with self.lock:
            if self.srv is not None:
                return self.port
            for _ in range(3):
                try:
                    srv = ThreadingHTTPServer(('127.0.0.1', 0), _Handler)
                    srv.daemon_threads = True
                    self.port = srv.server_address[1]
                    t = Thread(target=srv.serve_forever, kwargs={'poll_interval': 0.3})
                    t.daemon = True
                    t.start()
                    self.srv = srv
                    log('proxy on', self.port)
                    return self.port
                except Exception as e:
                    log('proxy start fail', e)
                    time.sleep(0.2)
            return 0

    def add(self, url, headers):
        sid = base64.urlsafe_b64encode(os.urandom(9)).decode().replace('=', '')
        st = _Stream(url, dict(headers or {}))
        st.ts = time.time()
        self.items[sid] = st
        if len(self.items) > 300:
            old = sorted(self.items.items(), key=lambda x: x[1].ts)[:80]
            for k, _ in old:
                self.items.pop(k, None)
        return sid

    def get(self, sid):
        return self.items.get(sid)


_PX = _Proxy()


def _open(url, headers, rng=None, timeout=25):
    h = dict(headers or {})
    if rng:
        h['Range'] = rng
    req = urllib.request.Request(url, headers=h)
    return urllib.request.urlopen(req, timeout=timeout, context=_ctx())


def _probe(st):
    """用 Range: bytes=0-1 探一次，拿总长/类型/是否支持 206"""
    if st.ts and time.time() - st.ts < 300 and st.total:
        return
    try:
        r = _open(st.url, st.headers, 'bytes=0-1')
        st.range_ok = (r.getcode() == 206)
        st.ctype = r.headers.get('Content-Type') or ''
        cr = r.headers.get('Content-Range') or ''
        m = re.search(r'/(\d+)\s*$', cr)
        if m:
            st.total = int(m.group(1))
        else:
            cl = r.headers.get('Content-Length') or '0'
            st.total = int(cl or 0) if not st.range_ok else 0
        try:
            r.close()
        except Exception:
            pass
        st.ts = time.time()
    except Exception as e:
        log('probe fail', str(e)[:60])


_POOL = None


def _pool():
    global _POOL
    if _POOL is None:
        _POOL = ThreadPoolExecutor(max_workers=max(4, PROXY_THREADS + 2))
    return _POOL


def _seg(url, headers, a, b, retry=2):
    for i in range(retry + 1):
        try:
            r = _open(url, headers, 'bytes=%d-%d' % (a, b))
            data = r.read()
            try:
                r.close()
            except Exception:
                pass
            if data:
                return data
        except Exception as e:
            if i >= retry:
                log('seg fail', a, b, str(e)[:50])
    return b''


def _pipe(st, start, end, wfile):
    """按 PROXY_CHUNK 切片，滑动窗口并行拉，按序写"""
    if end is None:
        end = st.total - 1
    total_len = end - start + 1
    if total_len <= 0:
        return
    chunk = max(1 << 20, int(PROXY_CHUNK))
    segs = [(p, min(p + chunk - 1, end)) for p in range(start, end + 1, chunk)]
    pool = _pool()
    win = max(2, int(PROXY_THREADS))
    pending = {}
    it = iter(segs)
    for _ in range(win):
        try:
            s = next(it)
        except StopIteration:
            break
        pending[s] = pool.submit(_seg, st.url, st.headers, s[0], s[1])
    written = 0
    for s in segs:
        fut = pending.pop(s, None)
        if fut is None:
            fut = pool.submit(_seg, st.url, st.headers, s[0], s[1])
        try:
            data = fut.result()
        except Exception:
            data = b''
        if not data:
            break
        try:
            wfile.write(data)
        except Exception:
            return                      # 播放器断开（seek/关闭）
        written += len(data)
        try:
            ns = next(it)
            pending[ns] = pool.submit(_seg, st.url, st.headers, ns[0], ns[1])
        except StopIteration:
            pass


class _Handler(BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'

    def log_message(self, *a):
        pass

    def do_HEAD(self):
        self._serve(False)

    def do_GET(self):
        self._serve(True)

    def _serve(self, body):
        try:
            sid = (self.path or '').split('?')[0].rstrip('/').rsplit('/', 1)[-1]
            st = _PX.get(sid)
            if st is None:
                self.send_response(404)
                self.send_header('Content-Length', '0')
                self.end_headers()
                return
            _probe(st)
            rng = self.headers.get('Range') or ''
            start, end = 0, (st.total - 1 if st.total else None)
            if rng.startswith('bytes='):
                a, b = (rng[6:].split('-', 1) + [''])[:2]
                if a.strip():
                    start = int(a)
                if b.strip():
                    end = int(b)
                elif st.total:
                    end = st.total - 1
            if st.total and end is None:
                end = st.total - 1
            if end is not None and end < start:
                end = st.total - 1 if st.total else start
            length = (end - start + 1) if (end is not None) else None
            self.send_response(206 if (rng and st.range_ok) else 200)
            self.send_header('Content-Type', st.ctype or 'application/octet-stream')
            if st.range_ok and st.total:
                self.send_header('Content-Range', 'bytes %d-%d/%d' % (start, end, st.total))
            if length is not None:
                self.send_header('Content-Length', str(length))
            self.send_header('Accept-Ranges', 'bytes')
            self.end_headers()
            if not body or length == 0:
                return
            _pipe(st, start, end, self.wfile)
        except (BrokenPipeError, ConnectionResetError):
            pass
        except Exception as e:
            log('handler err', str(e)[:80])


# ----------------------------------------------------------------------
# 4K指南：片名 → 夸克分享
# ----------------------------------------------------------------------
def k4_search(kw):
    """返回 [{title, link, date}]，wp-json 优先，失败回落 HTML 搜索"""
    kw = str(kw or '').strip()
    if not kw:
        return []
    key = 'k4s:%s' % kw
    hit = cache_get(key)
    if hit is not None:
        return hit
    out = []
    api = (K4_SITE.rstrip('/') + '/wp-json/wp/v2/book?search=' +
           urllib.parse.quote(kw) + '&per_page=8&_fields=id,date,link,title')
    code, hd, body = http(api, headers={'User-Agent': UA_PC})
    d = jload(body)
    if isinstance(d, list):
        for it in d:
            t = it.get('title')
            if isinstance(t, dict):
                t = t.get('rendered') or ''
            out.append({'title': re.sub(r'<[^>]+>', '', str(t or '')),
                        'link': it.get('link') or '',
                        'date': it.get('date') or ''})
    if not out:
        url = (K4_SITE.rstrip('/') + '/?post_type=book&s=' + urllib.parse.quote(kw))
        code, hd, body = http(url, headers={'User-Agent': UA_PC})
        h = txt(body)
        for m in re.finditer(r'<h3[^>]*class="[^"]*item-title[^"]*"[^>]*>\s*'
                             r'<a[^>]+href="([^"]+)"[^>]*>([^<]*)</a>', h):
            out.append({'title': m.group(2).strip(), 'link': m.group(1), 'date': ''})
        if not out:
            for m in re.finditer(r'href="(https?://[^"]*/book/\d+\.html)"[^>]*>([^<]{1,80})<', h):
                out.append({'title': m.group(2).strip(), 'link': m.group(1), 'date': ''})
    # 按日期倒序（新文章分享更可能还活着）
    out.sort(key=lambda x: x.get('date') or '', reverse=True)
    uniq, seen = [], set()
    for it in out:
        if it['link'] in seen:
            continue
        seen.add(it['link'])
        uniq.append(it)
    cache_set(key, uniq, CACHE_TTL)
    return uniq


def k4_links(link):
    """拉文章页，抽夸克/UC/百度分享链接（quark 优先）"""
    code, hd, body = http(link, headers={'User-Agent': UA_PC})
    h = txt(body)
    links = list(dict.fromkeys(RE_SHARE.findall(h)))
    q = [x for x in links if 'quark' in x]
    u = [x for x in links if 'uc.cn' in x]
    b = [x for x in links if 'baidu' in x]
    return q + u + b


POMO_SITE = 'https://pomo.mom'
RE_POMO_CARD = re.compile(
    r'<a\s+href="(https?://pomo\.mom/(\d+))"[^>]*class="[^"]*block h-full flex flex-col[^"]*"[^>]*>(.*?)</a>',
    re.S | re.I)


def pomo_search(kw):
    """pomo.mom 搜索：/?keyword=xx，卡片 <a href="/id"><img alt="片名">"""
    kw = str(kw or '').strip()
    if not kw:
        return []
    key = 'ps:%s' % kw
    hit = cache_get(key)
    if hit is not None:
        return hit
    url = POMO_SITE.rstrip('/') + '/?keyword=' + urllib.parse.quote(kw)
    code, hd, body = http(url, headers={'User-Agent': UA_PC,
                                        'Referer': POMO_SITE + '/',
                                        'Accept': 'text/html,application/xhtml+xml,*/*'})
    h = txt(body)
    out, seen = [], set()
    for m in RE_POMO_CARD.finditer(h):
        link, gid, seg = m.group(1), m.group(2), m.group(3)
        if gid in seen:
            continue
        am = re.search(r'alt="([^"]{1,80})"', seg)
        nm = am.group(1) if am else ''
        if not nm:
            hm = re.search(r'<h3[^>]*>(.*?)</h3>', seg, re.S)
            nm = re.sub(r'<[^>]+>', '', hm.group(1)) if hm else ''
        seen.add(gid)
        out.append({'title': nm.strip(), 'link': link, 'date': ''})
    cache_set(key, out, CACHE_TTL)
    return out


def find_share(name, year=''):
    """片名(+年份) → (分享链接, 夸克文件列表, 来源标题)。失败返回 None"""
    nm = norm_title(name)
    if not nm:
        return None
    key = 'fs:%s|%s|%s' % (nm, year or '', ''.join(PROVIDERS))
    hit = cache_get(key)
    if hit is not None:
        return hit or None
    short = re.split(r'[:：\-–—]', str(name))[0].strip()
    t0 = time.time()
    for pname in PROVIDERS:
        if time.time() - t0 > FIND_BUDGET:
            log('find_share 预算用尽', name)
            break
        sfn = {'4kzn': k4_search, 'pomo': pomo_search}.get(pname)
        if sfn is None:
            continue
        cands = sfn(name)
        if not cands and short and short != str(name):
            cands = sfn(short)          # 去副标题再搜一次
        if not cands:
            continue
        picked, loose = [], []
        for c in cands:
            cn = norm_title(c['title'])
            if not cn:
                continue
            if cn == nm or nm in cn or cn in nm:
                picked.append(c)
            elif year and str(year) in str(c['title']) and nm[:4] in cn:
                picked.append(c)
            else:
                loose.append(c)
        picked = picked or loose[:2]    # 兜底：拿前两篇试一下
        tried = 0
        for c in picked:
            if tried >= int(K4_MAX_TRY) or (time.time() - t0) > FIND_BUDGET:
                break
            tried += 1
            for link in k4_links(c['link']):
                if 'quark' not in link:
                    continue            # 本期只做夸克
                try:
                    movie, files = _QK.scan(link)
                except Exception as e:
                    log('scan fail', link[:50], str(e)[:40])
                    continue
                if not files:
                    continue
                val = (link, files, '%s·%s' % (pname, c['title']))
                cache_set(key, val, CACHE_TTL)
                return val
    cache_set(key, None, 1800)          # 失败也缓存 30 分钟，别反复打站
    return None


# ----------------------------------------------------------------------
# 星影4K（CMS）
# ----------------------------------------------------------------------
def cms(params, timeout=None):
    code, hd, body = http(SX4K_API, headers={'User-Agent': UA_PC}, params=params,
                          timeout=timeout or TIMEOUT)
    d = jload(body) or {}
    return d if isinstance(d, dict) else {}


def cms_classes():
    hit = cache_get('sx4k:classes')
    if hit is not None:
        return hit
    d = cms({'ac': 'list'})
    out = []
    for c in (d.get('class') or []):
        tid = str(c.get('type_id') or '')
        nm = str(c.get('type_name') or '')
        if tid and nm:
            out.append({'type_id': tid, 'type_name': nm})
    if not out:
        out = [{'type_id': '1', 'type_name': '4K新电影'},
               {'type_id': '2', 'type_name': '4K电视剧'}]
    cache_set('sx4k:classes', out, 3600)
    return out


def cms_list(tid='', pg='1', wd='', limit=20):
    p = {'ac': 'detail'}
    if wd:
        p['wd'] = wd
    else:
        p['t'] = str(tid or '1')
    p['pg'] = str(pg or '1')
    d = cms(p)
    lst = d.get('list') or []
    out = []
    for v in lst[:limit]:
        out.append({
            'vod_id': str(v.get('vod_id') or ''),
            'vod_name': v.get('vod_name') or '',
            'vod_pic': v.get('vod_pic') or '',
            'vod_remarks': v.get('vod_remarks') or '',
            'vod_year': str(v.get('vod_year') or ''),
        })
    return out, int(d.get('page') or pg or 1), int(d.get('pagecount') or 1), \
        int(d.get('total') or len(out))


def cms_detail(vid):
    d = cms({'ac': 'detail', 'ids': str(vid)})
    for v in (d.get('list') or []):
        if str(v.get('vod_id')) == str(vid):
            return v
    lst = d.get('list') or []
    return lst[0] if lst else {}


# ----------------------------------------------------------------------
# 组装详情：夸克分组线路 + 兜底票据线路
# ----------------------------------------------------------------------
def _pack(info):
    return base64.urlsafe_b64encode(
        json.dumps(info, ensure_ascii=False).encode('utf-8')).decode().rstrip('=')


def _unpack(s):
    try:
        s = str(s or '')
        s += '=' * (-len(s) % 4)
        return json.loads(base64.urlsafe_b64decode(s.encode()).decode('utf-8'))
    except Exception:
        return {}


def build_quark_lines(files):
    """按画质分组 → (play_from, play_url, 说明)"""
    groups = {}
    for f in files:
        g = group_of(f['file_name'], f.get('size') or 0)
        groups.setdefault(g, []).append(f)
    froms, urls, notes = [], [], []
    for g in G_ORDER:
        arr = groups.get(g) or []
        if not arr:
            continue
        arr.sort(key=lambda x: (-int(x.get('size') or 0), ep_key(x['file_name'])))
        eps = []
        for f in arr:
            sz = fmt_size(f.get('size'))
            label = clean_label(f['file_name'])
            if sz:
                label = '%s (%s)' % (label, sz)
            info = {'pan': 'quark', 'fid': f['fid'], 'shareId': f['shareId'],
                    'stoken': f['stoken'], 'tok': f.get('share_fid_token') or '',
                    'pf': f.get('pdir_fid') or '', 'name': f['file_name'],
                    'size': f.get('size') or 0}
            eps.append('%s$%s' % (label, _pack(info)))
        froms.append(g)
        urls.append('#'.join(eps))
        notes.append('%s：%d 个文件' % (g, len(arr)))
    return froms, urls, notes


def detail_obj(vid):
    v = cms_detail(vid)
    if not v:
        return {'list': [{'vod_id': str(vid), 'vod_name': '获取失败',
                          'vod_content': 'sx4k 详情接口没有返回这条'}]}
    name = v.get('vod_name') or ''
    year = str(v.get('vod_year') or '')
    ticket_from = v.get('vod_play_from') or ''
    ticket_url = v.get('vod_play_url') or ''

    parts = []
    for k in ('vod_content',):
        if v.get(k):
            parts.append(str(v.get(k)))
    meta = []
    for k, lbl in (('vod_year', '年份'), ('vod_area', '地区'),
                   ('vod_actor', '主演'), ('vod_director', '导演'),
                   ('vod_remarks', '备注')):
        if v.get(k):
            meta.append('%s：%s' % (lbl, str(v.get(k))[:80]))
    if meta:
        parts.insert(0, ' / '.join(meta))

    froms, urls, notes = [], [], []
    got = None
    try:
        got = find_share(name, year)
    except Exception as e:
        parts.append('[夸克匹配异常：%s]' % str(e)[:60])

    if got:
        link, files, title = got
        froms, urls, notes = build_quark_lines(files)
        parts.append('夸克来源：4kzn《%s》 %s' % (title, link))
        if notes:
            parts.append('线路：' + '；'.join(notes))
        parts.append('免登录游客直链，走本机多线程代理')
    else:
        parts.append('[4kzn 暂未匹配到可用的夸克分享，先给源站票据线路；'
                     '此线路通常播不了，请稍后重试或换源]')
        if ticket_from and ticket_url:
            froms = [ticket_from + '·源站']
            urls = [ticket_url]

    vod = dict(v)
    vod['vod_play_from'] = '$$$'.join(froms)
    vod['vod_play_url'] = '$$$'.join(urls)
    vod['vod_content'] = '\n'.join([x for x in parts if x])
    return {'list': [vod]}


def play_obj(flag, pid):
    raw = str(pid or '')
    if '$' not in raw:
        return {'parse': 0, 'url': '', 'error': '播放参数无法识别'}
    label, code = raw.split('$', 1)
    info = _unpack(code)
    if not info:
        if RE_SX_TICKET.match(code.strip()) or RE_SX_TICKET.match(raw.strip()):
            return {'parse': 0, 'url': '',
                    'error': '这是源站的网盘票据（%s），本站不放真链、本地播不了；'
                             '等本源匹配到夸克分享后再点这个片子' % code.strip()[:16]}
        return {'parse': 0, 'url': '', 'error': '播放参数解析失败'}
    if info.get('pan') != 'quark':
        return {'parse': 0, 'url': '', 'error': '暂只支持夸克线路'}

    ck = 'dl:%s' % info.get('fid')
    u = cache_get(ck) if info.get('size') else None
    if not u:
        v = {'fid': info.get('fid'), 'shareId': info.get('shareId'),
             'stoken': info.get('stoken'), 'share_fid_token': info.get('tok') or '',
             'pdir_fid': info.get('pf') or ''}
        try:
            u = _QK.direct(v)
        except Exception as e:
            return {'parse': 0, 'url': '', 'error': '取直链失败：%s' % str(e)[:80]}
        if not u:
            return {'parse': 0, 'url': '',
                    'error': '夸克免登直链为空（分享可能被限流/失效），稍后重试'}
        cache_set(ck, u, SHARE_TTL)

    h = _QK.play_headers()
    if PROXY_ON:
        port = _PX.ensure()
        if port:
            sid = _PX.add(u, h)
            return {'parse': 0, 'url': 'http://127.0.0.1:%d/s/%s' % (port, sid),
                    'header': h}
    return {'parse': 0, 'url': u, 'header': h}


# ----------------------------------------------------------------------
# TVBox / 影视仓 外壳
# ----------------------------------------------------------------------
try:
    sys.path.append('..')
    from base.spider import Spider as _Base
except Exception:
    class _Base(object):
        def __init__(self, *a, **k):
            pass

        def init(self, extend=''):
            return None


class Spider(_Base):
    def __init__(self):
        try:
            super(Spider, self).__init__()
        except Exception:
            pass
        self.ext = {}

    def getName(self):
        return NAME

    def init(self, extend=''):
        global SX4K_API, K4_SITE, POMO_SITE, K4_MAX_TRY, PROXY_ON, PROXY_THREADS, PROXY_CHUNK, TIMEOUT
        try:
            ext = {}
            if isinstance(extend, dict):
                ext = extend
            elif isinstance(extend, str) and extend.strip().startswith('{'):
                ext = json.loads(extend) or {}
            self.ext = ext if isinstance(ext, dict) else {}
            SX4K_API = str(self.ext.get('sx4k_api') or SX4K_API)
            K4_SITE = str(self.ext.get('k4_site') or K4_SITE)
            POMO_SITE = str(self.ext.get('pomo_site') or POMO_SITE)
            K4_MAX_TRY = int(self.ext.get('k4_try') or K4_MAX_TRY)
            PROXY_ON = bool(int(self.ext.get('proxy', 1)))
            PROXY_THREADS = int(self.ext.get('threads') or PROXY_THREADS)
            PROXY_CHUNK = int(self.ext.get('chunk') or PROXY_CHUNK)
            TIMEOUT = int(self.ext.get('timeout') or TIMEOUT)
        except Exception:
            pass
        return self

    def homeContent(self, filter=False):
        return {'class': cms_classes(), 'filters': {}}

    def homeVideoContent(self):
        lst, _, _, _ = cms_list('1', '1')
        return {'list': lst}

    def categoryContent(self, tid, pg, filter=False, extend=None):
        lst, page, pagecount, total = cms_list(tid, pg)
        return {'list': lst, 'page': page, 'pagecount': pagecount,
                'limit': len(lst), 'total': max(total, len(lst))}

    def searchContent(self, key, quick=False, pg='1'):
        lst, page, pagecount, total = cms_list('', pg, wd=key)
        return {'list': lst, 'page': page, 'pagecount': pagecount,
                'limit': len(lst), 'total': max(total, len(lst))}

    def detailContent(self, ids):
        vid = ids[0] if isinstance(ids, (list, tuple)) and ids else ids
        return detail_obj(str(vid or ''))

    def playerContent(self, flag, id, vipFlags=None):
        return play_obj(flag, id)

    def localProxy(self, params=None):
        return None

    def destroy(self):
        pass


if __name__ == '__main__':
    # 自测：python3 sx4k_guest.py  （需要能直连外网）
    _DEBUG = True
    sp = Spider()
    sp.init('{}')
    t = time.time()
    cls = sp.homeContent(True)['class']
    print('分类 %d 个：%s  (%.1fs)' % (len(cls), [c['type_name'] for c in cls][:6], time.time() - t))
    t = time.time()
    r = sp.searchContent('小丑2')
    print('搜索：%d 条 %s (%.1fs)' % (r['total'], [x['vod_name'] for x in r['list'][:3]], time.time() - t))
    if not r['list']:
        print('搜索为空，换关键词再试')
        sys.exit(0)
    vid = r['list'][0]['vod_id']
    t = time.time()
    v = sp.detailContent([vid])['list'][0]
    print('详情：%s (%.1fs)' % (v['vod_name'], time.time() - t))
    print('线路：%s' % v['vod_play_from'])
    print('说明：%s' % v['vod_content'][-120:].replace('\n', ' '))
    u = (v['vod_play_url'] or '').split('$$$')[0].split('#')[0]
    print('首条：%s' % u[:120])
    if '$' in u:
        p = sp.playerContent('', u)
        print('播放：%s' % str(p)[:200])
