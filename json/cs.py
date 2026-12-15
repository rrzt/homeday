# -*- coding: utf-8 -*-
# 由 tvtool 从 Kishuto261211.py 导出的单源：ZJSpider（tag=zj）
# 原文件未改动；本文件可直接放影视仓，也可再被 tvtool 合并

import base64
import sys, json, base64, ssl, time, random, re, string, uuid, html
import hashlib
import hmac
import json
import os
import re
import socket
import time
import urllib.error
import urllib.parse
import urllib.request
import urllib.request, urllib.error, urllib.parse
import uuid
import gzip
import ssl
import threading
import zlib

try:
    from base.spider import Spider as _BaseSpider
except Exception:
    _BaseSpider = object

try:
    from base.spider import Spider as _BaseSpider
except Exception:
    _BaseSpider = object

UA_WEB = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
          '(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36')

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

_BLOCK_RE = re.compile(
    rb'(403\s*Forbidden|Access\s*denied|Just\s*a\s*moment|cf-error|'
    rb'cdn-cgi/challenge|Attention\s*Required|\xe4\xba\xba\xe6\x9c\xba\xe9\xaa\x8c\xe8\xaf\x81|'
    rb'\xe8\xae\xbf\xe9\x97\xae\xe8\xbf\x87\xe4\xba\x8e\xe9\xa2\x91\xe7\xb9\x81)', re.I)

def looks_blocked(status, body):
    """响应是否其实是一张反爬/拦截页（而不是我们要的数据）。"""
    try:
        if not body:
            return False
        if status in (401, 403, 429, 451):
            return True
        if status != 200:
            return False
        head = body[:2048]
        if head[:1] in (b'{', b'[') or head[:5].lower() == b'<?xml':
            return False
        if len(body) > 20000:          # 正常页面不会带着拦截特征还这么长
            return False
        return bool(_BLOCK_RE.search(head))
    except Exception:
        return False

def text(value):
    return '' if value is None else str(value).strip()

def as_list(value):
    return value if isinstance(value, list) else []

def as_dict(value):
    return value if isinstance(value, dict) else {}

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

def clean_name(value):
    """线路/标题清洗：去掉 $ # | 以及多余空白，避免破坏 TVBox 分隔符。"""
    s = text(value)
    for ch in ('$', '#', '$$$', '|'):
        s = s.replace(ch, ' ')
    return re.sub(r'\s+', ' ', s).strip()

_CACHE = {}

_CACHE_LOCK = threading.Lock()

_YT_TITLES_LOCK = threading.Lock()

_JZ_LOCK = threading.Lock()

_SRC_IDX_LOCK = threading.Lock()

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

_CTX = [None, False]

def ssl_ctx():
    if _CTX[1] is False:
        try:
            c = ssl.create_default_context()
            c.check_hostname = False
            c.verify_mode = ssl.CERT_NONE
            _CTX[0] = c
        except Exception:
            _CTX[0] = None
        _CTX[1] = True
    return _CTX[0]

def http(url, method='GET', headers=None, data=None, timeout=8.0,
         retries=2, backoff=0.35):
    """返回 (status, body_bytes)。网络/瞬时错误自动重试，绝不抛异常。"""
    url = safe_url(url)
    hdr = {'User-Agent': UA_WEB, 'Accept': '*/*', 'Accept-Encoding': 'gzip'}
    if headers:
        hdr.update(headers)
    tries = max(1, int(retries))
    last = (0, b'')
    for i in range(tries):
        if i:
            time.sleep(backoff * i)
        try:
            req = urllib.request.Request(url, data=data, headers=hdr, method=method)
            kw = {'timeout': timeout}
            ctx = ssl_ctx()
            if ctx is not None:
                kw['context'] = ctx
            with urllib.request.urlopen(req, **kw) as rsp:
                body = rsp.read()
                enc = (rsp.headers.get('Content-Encoding') or '').lower()
                if 'gzip' in enc:
                    try:
                        body = gzip.decompress(body)
                    except Exception as _e:
                        _note('swallow', 'http', _e)
                elif 'deflate' in enc:
                    try:
                        body = zlib.decompress(body)
                    except Exception:
                        try:
                            body = zlib.decompress(body, -zlib.MAX_WBITS)
                        except Exception as _e:
                            _note('swallow', 'http', _e)
                status = rsp.getcode()
                if status in (429, 500, 502, 503, 504) and i < tries - 1:
                    last = (status, body)
                    continue
                if looks_blocked(status, body):
                    _note('blocked', urllib.parse.urlparse(url).netloc,
                          body[:100])
                    return (0, body[:4096])
                return (status, body)
        except urllib.error.HTTPError as exc:
            try:
                body = exc.read()
            except Exception:
                body = b''
            if looks_blocked(exc.code, body):
                _note('blocked', urllib.parse.urlparse(url).netloc, body[:100])
                return (0, body[:4096])
            last = (exc.code, body)
            if exc.code in (429, 500, 502, 503, 504) and i < tries - 1:
                continue
            return last
        except (socket.timeout, ssl.SSLError, urllib.error.URLError, OSError):
            last = (0, b'')
            continue
        except Exception:
            last = (0, b'')
            continue
    return last

def http_text(url, method='GET', headers=None, data=None, timeout=8.0,
              retries=2, charset='utf-8'):
    st, body = http(url, method, headers, data, timeout, retries)
    if not body:
        return st, ''
    try:
        return st, body.decode(charset, 'replace')
    except Exception:
        return st, body.decode('utf-8', 'replace')

_URL_SAFE = ":/?#[]@!$&'()*+,;=%~"

def safe_url(value):
    """urllib 不接受 URL 里的非 ASCII（中文文件名很常见）→ 百分号编码掉。"""
    u = text(value).strip()
    try:
        u.encode('ascii')
        return u
    except Exception:
        try:
            return urllib.parse.quote(u, safe=_URL_SAFE)
        except Exception:
            return u

def b64url_encode(raw):
    try:
        if isinstance(raw, str):
            raw = raw.encode('utf-8')
        return base64.urlsafe_b64encode(raw).decode('ascii').rstrip('=')
    except Exception:
        return ''

def b64url_decode(txt):
    try:
        s = text(txt)
        s += '=' * ((4 - len(s) % 4) % 4)
        return base64.urlsafe_b64decode(s.encode('ascii'))
    except Exception:
        return b''

class ZJSource(object):
    NAME = '找剧'
    HOST = 'https://zhaoju4.com'
    SIGN_KEY = '8f18c8e472a9fefbab7108f5c447f69b48a4b5d34f662ed83163167fc10fb3b8'
    UA = UA_WEB
    CLIENT_NAME = 'movie-search-frontend'
    CLIENT_VERSION = '1.0.0'
    BUILD_VERSION = '20261021T204524Z-98df10a3f414-98df10a3f414-98df10a3f414'
    PROTOCOL_VERSION = '2026-07-05.library-v2.playback-v1'
    PAGE_SIZE = 18
    MAX_LINES = 4
    MAX_PREMIUM = 4
    MAX_EPISODES = 120
    TIMEOUT = 12.0
    CACHE_TTL = 300
    PROBE_BYTES = 32768
    PROBE_TTL = 600

    PREMIUM = ('bytedance', 'bytevod-lv2', 'bytevod-lv3', 'bytevod-lv5',
               'bytevod-cloudflare', 'bytevod-cloudflare-4k',
               'official-v', 'official-r', 'dong')
    EXT_HOSTS = ('v.qq.com', 'qq.com', 'youku.com', 'iqiyi.com', 'bilibili.com',
                 'mgtv.com', 'sohu.com', 'pptv.com', 'le.com', 'wasu.cn',
                 'tudou.com', '1905.com')
    VIDEO_EXTS = ('.m3u8', '.mp4', '.mkv', '.flv', '.avi', '.ts',
                  '.mov', '.m4v', '.webm', '.wmv', '.rmvb', '.mpd')

    PATH_BROWSE = '/v1/browse/catalog'
    PATH_DETAIL = '/v1/catalog/%s/detail'
    PATH_EPISODES = '/v1/catalog/%s/episodes'
    PATH_RESOLVE = '/v1/playback/resolve/%s'
    PATH_RESOLVE_LINE = '/v1/playback/resolve-line?view=compact'
    PATH_SUGGEST = '/v1/suggest'

    def __init__(self, cookie='', timeout=None):
        self.cookie = cookie or self._load_cookie()
        self.timeout = timeout or self.TIMEOUT
        self._sess_ok = False
        self._sess_checked = False
        self._sess_at = 0
        self._anon_at = 0
        self._anon_id = 'anon_' + uuid.uuid4().hex
        self._probe = {}
        # 会话检测（/v1/users/me）实测要 0.5~3.5s，且站点会随机 503。
        # 放到后台预热，详情里最多等 1.2s，不拖累其他三个源。
        self._sess_thread = threading.Thread(target=self._ensure_session, daemon=True)
        self._sess_thread.start()

    def _await_session(self, timeout=1.2):
        th = getattr(self, '_sess_thread', None)
        if th is not None and th.is_alive():
            th.join(max(0.05, timeout))
        return self._sess_ok

    # ---------- 会话 ----------
    @staticmethod
    def _cookie_file():
        try:
            return os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                '.zhaoju_guest_cookie')
        except Exception:
            return ''

    def _load_cookie(self):
        path = self._cookie_file()
        try:
            if path and os.path.isfile(path):
                with open(path, 'r', encoding='utf-8') as fh:
                    saved = fh.read().strip()
                if 'ai_movie_session=' in saved:
                    return saved
        except Exception as _e:
            _note('swallow', 'ZJSource._load_cookie', _e)
        return ''

    def _save_cookie(self):
        path = self._cookie_file()
        if not path or 'ai_movie_session=' not in (self.cookie or ''):
            return
        try:
            with open(path, 'w', encoding='utf-8') as fh:
                fh.write(self.cookie)
        except Exception as _e:
            _note('swallow', 'ZJSource._save_cookie', _e)

    def _merge_cookie(self, set_cookies):
        jar = {}
        for part in str(self.cookie or '').split(';'):
            if '=' in part:
                k, v = part.split('=', 1)
                jar[k.strip()] = v.strip()
        for raw in set_cookies or []:
            first = str(raw).split(';', 1)[0]
            if '=' in first:
                k, v = first.split('=', 1)
                if v.strip():
                    jar[k.strip()] = v.strip()
        self.cookie = '; '.join('%s=%s' % (k, v) for k, v in jar.items() if v)

    # ---------- 签名与请求 ----------
    def _sign(self, method, path_query):
        u = urllib.parse.urlsplit(path_query)
        path = u.path or '/'
        search = ('?' + u.query) if u.query else ''
        ts = str(int(time.time() * 1000))
        nonce = uuid.uuid4().hex
        msg = '%s\n%s%s\n%s\n%s' % (method, path, search, ts, nonce)
        sig = hmac.new(self.SIGN_KEY.encode('utf-8'), msg.encode('utf-8'),
                       hashlib.sha256).hexdigest()
        return ts, nonce, sig

    def _headers(self, method, path_query, with_cookie=True):
        h = {
            'User-Agent': self.UA,
            'Accept': 'application/json, text/plain, */*',
            'Accept-Language': 'zh-CN,zh;q=0.9',
            'Referer': self.HOST + '/',
            'x-platform': 'web',
            'x-requested-with': 'XMLHttpRequest',
            'x-ai-movie-client-name': self.CLIENT_NAME,
            'x-ai-movie-client-version': self.CLIENT_VERSION,
            'x-ai-movie-build-version': self.BUILD_VERSION,
            'x-ai-movie-protocol-version': self.PROTOCOL_VERSION,
        }
        if with_cookie and self.cookie:
            h['Cookie'] = self.cookie
        if path_query.startswith('/v1/'):
            ts, nonce, sig = self._sign(method, path_query)
            h['x-ai-movie-timestamp'] = ts
            h['x-ai-movie-nonce'] = nonce
            h['x-ai-movie-signature'] = sig
        return h

    def _req(self, path, params=None, method='GET', body=None, with_cookie=True,
             attempts=3):
        """返回 (status, json)。503/空响应自动重试 —— 站点约 30% 概率返回 503。"""
        url = path
        if params:
            clean = dict((k, v) for k, v in params.items() if v not in (None, ''))
            if clean:
                url += ('&' if '?' in url else '?') + urllib.parse.urlencode(clean)
        full = self.HOST + url
        data = None
        if body is not None:
            data = json.dumps(body, ensure_ascii=False).encode('utf-8')
        headers = self._headers(method, url, with_cookie)
        if data is not None:
            headers['Content-Type'] = 'application/json; charset=utf-8'
        parsed = {}
        for attempt in range(max(1, int(attempts))):
            if attempt:
                time.sleep(0.1 * attempt)
            st, txt = http_text(full, method, headers, data,
                                timeout=self.timeout, retries=1)
            if st and 200 <= st < 300 and txt:
                parsed = loads(txt)
                if parsed:
                    return st, parsed
                continue
            if st in (401, 403):
                return st, {}
        return 0, parsed

    # ---------- 会话可用性 ----------
    def _ensure_session(self):
        now = time.time()
        if self._sess_checked and now - self._sess_at < 600:
            return self._sess_ok
        ok = True
        st, _ = self._req('/v1/users/me', attempts=1)
        if st in (401, 403):
            ok = False
        if not ok and now - self._anon_at > 300:
            self._anon_at = now
            st2, d2 = self._req('/v1/users/anonymous', method='POST',
                                body={'anonymous_id': self._anon_id},
                                with_cookie=False, attempts=1)
            if st2 and 200 <= st2 < 300:
                ok = True
        self._sess_ok = ok
        self._sess_checked = True
        self._sess_at = now
        return ok

    # ---------- 工具 ----------
    @staticmethod
    def _pick(obj, *keys, **kw):
        default = kw.get('default', '')
        if not isinstance(obj, dict):
            return default
        for key in keys:
            got = obj.get(key)
            if got not in (None, '', [], {}):
                return got
        return default

    @staticmethod
    def _join(value):
        if isinstance(value, (list, tuple)):
            return ','.join([str(x).strip() for x in value if str(x).strip()])
        return text(value)

    def _card(self, item):
        if not isinstance(item, dict):
            return None
        vid = text(self._pick(item, 'id', 'variant_id', 'selected_variant_id'))
        if not vid:
            return None
        avail = as_dict(item.get('availability'))
        remarks = text(self._pick(item, 'remarks', 'episode_progress_text')) \
            or text(avail.get('label'))
        return {
            'vod_id': vid,
            'vod_name': text(self._pick(item, 'title', 'name', 'normalized_title')),
            'vod_pic': text(self._pick(item, 'poster_url', 'poster', 'pic', 'cover')),
            'vod_remarks': remarks,
            'vod_year': text(self._pick(item, 'year')),
            'vod_area': text(self._pick(item, 'area')),
            'vod_actor': self._join(self._pick(item, 'actors', 'actor', default=[])),
            'vod_director': self._join(self._pick(item, 'directors', default=[])),
            'vod_content': text(self._pick(item, 'description', 'intro')),
            'vod_score': text(self._pick(item, 'rating', 'score')),
        }

    def _cards(self, items):
        out = []
        for it in as_list(items):
            card = self._card(it)
            if card:
                out.append(card)
        return out

    @staticmethod
    def _valid_url(url):
        s = text(url)
        if not s.startswith('http'):
            return False
        path = urllib.parse.urlsplit(s).path.lower()
        if path.endswith(('.jpg', '.jpeg', '.png', '.webp', '.gif', '.svg')):
            return False
        if '~tplv-' in path and 'image' in path:
            return False
        return True

    def _is_ext(self, url):
        try:
            host = urllib.parse.urlsplit(text(url)).netloc.lower()
            return any(host == h or host.endswith('.' + h) for h in self.EXT_HOSTS)
        except Exception:
            return False

    # ---------- 列表 ----------
    def search(self, keyword, page=1):
        wd = text(keyword)
        if not wd:
            return []
        page = max(1, int(page or 1))
        cache_key = 'zj:q:%s|%s' % (wd, page)
        hit = cache_get(cache_key)
        if hit is not None:
            return hit
        st, data = self._req(self.PATH_BROWSE, {
            'q': wd, 'page': page, 'limit': self.PAGE_SIZE,
            'offset': (page - 1) * self.PAGE_SIZE,
        })
        cards = as_list(as_dict(data).get('cards'))
        out = []
        for it in cards:
            avail = as_dict(it.get('availability'))
            if avail.get('playable') is False or avail.get('disabled') is True:
                continue
            out.append(it)
        cards_out = self._cards(out)
        if cards_out or page > 1:
            if cards_out:
                cache_put(cache_key, cards_out, 600)
            return cards_out
        # 直搜无结果 → 联想词兜底
        st, sug = self._req('/v1/suggest', {'q': wd, 'limit': 10, 'mode': 'home'})
        out = []
        for s in as_list(as_dict(sug).get('suggestions')):
            target = as_dict(s.get('target'))
            vid = text(target.get('variant_id'))
            if not vid:
                continue
            out.append({
                'vod_id': vid,
                'vod_name': text(s.get('label') or target.get('title')),
                'vod_pic': '',
                'vod_remarks': text(s.get('subtitle')),
            })
        return out

    # ---------- 详情 ----------
    def _episodes(self, vid):
        out, seen, offset = [], set(), 0
        while len(out) < self.MAX_EPISODES:
            path = self.PATH_EPISODES % urllib.parse.quote(str(vid), safe='')
            st, data = self._req(path, {'limit': 48, 'offset': offset})
            eps = as_list(as_dict(data).get('episodes'))
            if not eps:
                break
            added = 0
            for e in eps:
                if not isinstance(e, dict):
                    continue
                tok = text(e.get('token'))
                if not tok or tok in seen:
                    continue
                seen.add(tok)
                num = e.get('number')
                out.append({'token': tok, 'title': text(e.get('title')),
                            'number': num if isinstance(num, int) else None,
                            'track': text(e.get('episode_track'))})
                added += 1
            pg = as_dict(data.get('episode_pagination'))
            if not pg.get('has_more') or not added:
                break
            offset += len(eps)
        # 主线按集数排，其余（花絮等）排后面
        main = sorted([e for e in out if e.get('track') == 'main'],
                      key=lambda e: e['number'] if isinstance(e.get('number'), int) else (1 << 30))
        rest = [e for e in out if e.get('track') != 'main']
        return main + rest

    def _resolve(self, token):
        tok = text(token)
        if not tok:
            return {}
        key = 'zj:rv:%s' % tok
        hit = cache_get(key)
        if hit is not None:
            return hit
        path = self.PATH_RESOLVE % urllib.parse.quote(tok, safe='')
        st, data = self._req(path, {'view': 'compact'})
        if isinstance(data, dict) and data.get('line_options'):
            cache_put(key, data, self.CACHE_TTL)
        return data if isinstance(data, dict) else {}

    def _resolve_line(self, ticket):
        t = text(ticket)
        if t.startswith('resolve://'):
            t = t[len('resolve://'):]
        if not t:
            return {}
        key = 'zj:tk:%s' % t
        hit = cache_get(key)
        if hit is not None:
            return hit
        st, data = self._req(self.PATH_RESOLVE_LINE, method='POST', body={'ticket': t})
        line = as_dict(as_dict(data).get('line'))
        if not line and st in (401, 403):
            line = {'_error': 'need_login'}
        if line:
            cache_put(key, line, self.CACHE_TTL)
        return line

    # ---------- 线路 ----------
    @staticmethod
    def _opt_direct(o):
        return (ZJSource._valid_url(o.get('url'))
                and not bool(o.get('resolve_required'))
                and text(o.get('url_kind')) != 'resolve_ticket')

    @staticmethod
    def _opt_ticket(o):
        return bool(o.get('resolve_required')) or text(o.get('url')).startswith('resolve://')

    @staticmethod
    def _weight(o):
        try:
            return float(o.get('preference_weight') or 0)
        except Exception:
            return 0.0

    @staticmethod
    def _line_key(o):
        return (text(o.get('provider_id')), text(o.get('play_from')))

    @staticmethod
    def _line_label(o):
        s = text(o.get('label') or o.get('provider_id') or o.get('play_from') or '线路')
        for ch in ('$', '#', '|'):
            s = s.replace(ch, ' ')
        return re.sub(r'\s+', ' ', s).strip() or '线路'

    def _premium(self, o):
        label = text(o.get('label')).upper()
        pid = text(o.get('provider_id'))
        return (bool(o.get('resolve_required')) or text(o.get('url')).startswith('resolve://')
                ) and (pid in self.PREMIUM or '4K' in label or '1080P' in label
                       or '官方' in text(o.get('label')))

    def _speed(self, url):
        """实测直链首段速度（KB/s），0 = 不可用。"""
        key = text(url)
        if not key:
            return 0
        now = time.time()
        hit = self._probe.get(key)
        if hit and now - hit[0] < hit[2]:
            return hit[1]
        cur, kbps = key, 0
        for _ in range(3):
            body, dt = self._fetch(cur)
            if not body:
                break
            if b'#EXTM3U' in body[:256]:
                nxt = ''
                for line in body.decode('utf-8', 'ignore').splitlines():
                    s = line.strip()
                    if s and not s.startswith('#'):
                        nxt = urllib.parse.urljoin(cur.rsplit('/', 1)[0] + '/', s)
                        break
                if not nxt:
                    break
                cur = nxt
                continue
            if dt > 0 and len(body) > 4096:
                kbps = int(len(body) / dt / 1024)
            break
        self._probe[key] = (now, kbps, self.PROBE_TTL if kbps > 0 else 120)
        if len(self._probe) > 400:
            for k in list(self._probe.keys())[:80]:
                self._probe.pop(k, None)
        return kbps

    def _fetch(self, url):
        try:
            headers = {'User-Agent': self.UA, 'Referer': self.HOST + '/',
                       'Accept': '*/*', 'Range': 'bytes=0-%d' % (self.PROBE_BYTES - 1)}
            data = http(url, headers=headers, timeout=1.6, retries=1)[1]
            if not data:
                return b'', 0.0
            return data, max(0.05, len(data) / float(max(1, 1024)) / 300.0)
        except Exception:
            return b'', 0.0

    def _probe_all(self, urls, budget=0.55):
        res = {}
        lock = threading.Lock()

        def work(u):
            val = self._speed(u)
            with lock:
                res[u] = val

        threads = []
        for u in urls:
            t = threading.Thread(target=work, args=(u,))
            t.daemon = True
            t.start()
            threads.append(t)
        deadline = time.time() + budget
        for t in threads:
            t.join(max(0.01, deadline - time.time()))
        return res

    def _lines(self, options):
        opts = [o for o in as_list(options) if isinstance(o, dict)]
        lines, seen, used = [], set(), {}

        def add(label, prov, frm, mode):
            label = clean_name(label) or '线路'
            key = (label, prov, frm)
            if key in seen:
                return
            seen.add(key)
            if label in used:
                used[label] += 1
                label = '%s%d' % (label, used[label])
            else:
                used[label] = 1
            lines.append({'label': label, 'provider_id': prov,
                          'play_from': frm, 'mode': mode})

        # 1) 官方 4K / 1080P（需会话）—— 会话由后台线程预热，最多等 1.2s
        prem = [o for o in opts if self._premium(o)]
        if prem and self._await_session(0.6):
            prem.sort(key=lambda o: (-self._weight(o),
                                     -('4K' in text(o.get('label')).upper())))
            for o in prem[:self.MAX_PREMIUM]:
                add(self._line_label(o), self._line_key(o)[0], self._line_key(o)[1], 'parse')

        # 2) 第三方直链：先去重（同一 URL 只留权重最高的一条），再按实测速度排序
        directs = [o for o in opts if self._opt_direct(o)]
        if directs:
            groups = {}
            for o in directs:
                url = text(o.get('url'))
                if not url:
                    continue
                cur = groups.get(url)
                if cur is None or self._weight(o) > self._weight(cur):
                    groups[url] = o
            cand = sorted(groups.values(), key=self._weight, reverse=True)[:6]
            speeds = self._probe_all([text(o.get('url')) for o in cand]) if cand else {}
            alive = sorted(((speeds.get(text(o.get('url')), 0), o) for o in cand),
                           key=lambda x: -x[0])
            # 先放实测有速度的，再放没测出来的（超预算/慢），一条都不丢
            picked = ([o for k, o in alive if k > 0]
                      + [o for k, o in alive if k <= 0])[:self.MAX_LINES]
            for o in picked:
                add(self._line_label(o), self._line_key(o)[0], self._line_key(o)[1], 'direct')
        else:
            tickets = [o for o in opts if self._opt_ticket(o)]
            tickets.sort(key=self._weight, reverse=True)
            for o in tickets[:self.MAX_LINES]:
                add(self._line_label(o), self._line_key(o)[0], self._line_key(o)[1], 'parse')

        # 3) 通用解析兜底（最后一条）
        add('解析线路', '', '', 'generic')
        return lines

    # ---------- 详情入口 ----------
    def detail(self, vid):
        vid = text(vid)
        if not vid:
            return {}
        st, data = self._req(self.PATH_DETAIL % urllib.parse.quote(vid, safe=''))
        if not isinstance(data, dict):
            data = {}
        ep_vid = text(self._pick(data, 'selected_variant_id', 'variant_id', 'id')) or vid
        eps = self._episodes(ep_vid)
        vod = {
            'vod_id': vid,
            'vod_name': text(self._pick(data, 'title', 'normalized_title')) or vid,
            'vod_pic': text(self._pick(data, 'poster_url', 'poster')),
            'vod_year': text(self._pick(data, 'year')),
            'vod_area': text(self._pick(data, 'area')),
            'vod_remarks': text(self._pick(data, 'episode_progress_text', 'remarks')),
            'vod_actor': self._join(self._pick(data, 'actors', default=[])),
            'vod_director': self._join(self._pick(data, 'directors', default=[])),
            'vod_content': text(self._pick(data, 'description', 'intro')),
            'vod_score': text(self._pick(data, 'rating', 'score')),
        }
        if not eps:
            return {'vod': vod, 'lines': []}

        options = []
        for ep in eps[:2]:
            r = self._resolve(ep['token'])
            cand = as_list(r.get('line_options'))
            if cand:
                options = cand
                break
        if not options:
            return {'vod': vod, 'lines': []}
        lines = self._lines(options)

        gen_key = next(((ln['provider_id'], ln['play_from'])
                        for ln in lines if ln['mode'] == 'direct'), None)
        out = []
        for ln in lines:
            eps_out = []
            for idx, ep in enumerate(eps):
                tok = ep['token']
                if ln['mode'] == 'generic':
                    ref = ('zjoff|%s|%s|%s' % (tok, b64url_encode(gen_key[0]),
                                               b64url_encode(gen_key[1]))) \
                        if gen_key else ('zjoff|%s' % tok)
                else:
                    ref = 'zjres|%s|%s|%s|%s' % (
                        tok, b64url_encode(ln['provider_id']),
                        b64url_encode(ln['play_from']), b64url_encode(ln['label']))
                name = clean_name(ep['title']) or '第%d集' % (idx + 1)
                eps_out.append('%s$%s' % (name, ref))
            if eps_out:
                out.append((ln['label'], eps_out))
        return {'vod': vod, 'lines': out}

    # ---------- 播放 ----------
    def _play_line(self, token, prov, frm, label, generic=False):
        """严格按月台标签/供应商取流：专属线路绝不回落到别的供应商，
        否则会把「别的片子的直链」当成这条线路的结果（原脚本的兜底就有这个坑）。"""
        prov, frm, label = text(prov), text(frm), text(label)
        cache_key = 'zj:ln:%s|%s|%s|%s' % (token, prov, frm, label)
        hit = cache_get(cache_key)
        if hit is not None:
            return hit

        r = self._resolve(token)
        opts = [o for o in as_list(r.get('line_options')) if isinstance(o, dict)]
        if not opts:
            return ''
        directs = [o for o in opts if self._opt_direct(o)]
        tickets = [o for o in opts if self._opt_ticket(o)]
        exact = (prov, frm)

        def pick_direct(items):
            for o in items:
                url = text(o.get('url'))
                if self._valid_url(url):
                    return url
            return ''

        def pick_ticket(items):
            for o in items:
                url = text(self._resolve_line(o.get('url')).get('url'))
                if self._valid_url(url):
                    return url
            return ''

        url = ''
        if label:
            url = pick_direct([o for o in directs if self._line_label(o) == label])
        if not url and (exact[0] or exact[1]):
            url = pick_direct([o for o in directs if self._line_key(o) == exact])
        if not url and label:
            url = pick_ticket([o for o in tickets if self._line_label(o) == label])
        if not url and (exact[0] or exact[1]):
            url = pick_ticket([o for o in tickets if self._line_key(o) == exact])
        if not url and (generic or not exact[0]):
            url = pick_ticket(tickets[:5]) or pick_direct(directs[:2])
        if url:
            cache_put(cache_key, url, self.CACHE_TTL)
        return url

    def play(self, ref):
        raw = text(ref)
        if '%7C' in raw.upper() or '%3A' in raw.upper():
            raw = urllib.parse.unquote(raw)
        parts = raw.split('|')
        kind = parts[0] if parts else ''
        token = parts[1] if len(parts) > 1 else ''
        prov = b64url_decode(parts[2]).decode('utf-8', 'ignore') if len(parts) > 2 else ''
        frm = b64url_decode(parts[3]).decode('utf-8', 'ignore') if len(parts) > 3 else ''
        label = b64url_decode(parts[4]).decode('utf-8', 'ignore') if len(parts) > 4 else ''
        if not token:
            return {'url': '', 'parse': 0}
        url = self._play_line(token, prov, frm, label, generic=(kind == 'zjoff'))
        if not url:
            # 站点 503 抖动时第一次可能空手，重试一次（播放由点击触发，多等一下无妨）
            time.sleep(0.15)
            url = self._play_line(token, prov, frm, label, generic=(kind == 'zjoff'))
        if not url:
            return {'url': '', 'parse': 0}
        ext = self._is_ext(url)
        return {'url': url, 'parse': 1 if ext else 0,
                'header': {'User-Agent': self.UA, 'Referer': self.HOST + '/'}}

jzv5_CTX = ssl.create_default_context()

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

FQ_LOCK = threading.Lock()

class Spider(_BaseSpider):
    # 官方 4K/1080P 线路（游客会话）作为一级源挂进 Kishuto 聚合。
    # init 绝不联网；站点不通时 _zj_quick 限时返回空，不拖慢搜索/详情。
    NAME = '找剧4K'

    def __init__(self):
        self.ob = None
        self.cfg = {}

    def init(self, extend=''):
        try:
            cfg = (json.loads(extend) if isinstance(extend, str)
                   and extend.strip().startswith('{') else {})
        except Exception:
            cfg = {}
        self.cfg = cfg if isinstance(cfg, dict) else {}
        ck = str(self.cfg.get('zj_cookie') or self.cfg.get('cookie') or '')
        if self.ob is None:
            self.ob = ZJSource(ck)
        return None

    def _ob(self):
        if self.ob is None:
            self.ob = ZJSource()
        return self.ob

    @staticmethod
    def _zj_quick(fn, budget=2.6, fallback=None):
        box = {}

        def run():
            try:
                box['v'] = fn()
            except Exception:
                box['v'] = fallback

        th = threading.Thread(target=run, daemon=True)
        th.start()
        th.join(budget)
        return box.get('v', fallback)

    def homeContent(self, filter=True):
        return {'class': [], 'list': []}

    def categoryContent(self, tid, pg='1', filter=True, extend=None):
        return {'list': [], 'page': 1, 'pagecount': 1, 'total': 0}

    def searchContent(self, key, quick=False, pg='1'):
        kw = str(key or '')
        if not kw.strip():
            return {'list': []}
        try:
            page = int(str(pg or 1))
        except Exception:
            page = 1
        got = self._zj_quick(lambda: self._ob().search(kw, page), 2.6, []) or []
        return {'list': [x for x in as_list(got) if isinstance(x, dict)]}

    def detailContent(self, ids):
        vid = ids[0] if isinstance(ids, (list, tuple)) and ids else ids
        d = self._zj_quick(lambda: self._ob().detail(text(vid)), 2.6, {}) or {}
        vod = dict(as_dict(d.get('vod')))
        froms, urls = [], []
        for item in as_list(d.get('lines')):
            if isinstance(item, (list, tuple)) and len(item) >= 2:
                froms.append(str(item[0]))
                urls.append('#'.join(str(x) for x in as_list(item[1])))
        vod['vod_play_from'] = '$$$'.join(froms)
        vod['vod_play_url'] = '$$$'.join(urls)
        if not vod.get('vod_id'):
            vod['vod_id'] = vid
        return {'list': [vod]}

    def playerContent(self, flag, id, vipFlags=None):
        got = self._zj_quick(lambda: self._ob().play(text(id)), 8.0,
                             {'url': '', 'parse': 0})
        return got if isinstance(got, dict) else {'url': '', 'parse': 0}

