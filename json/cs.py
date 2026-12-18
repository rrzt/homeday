# 【已验证 · s8 五项全通 100 分 2026-12-18 15:38】由 D 档向导生成于 2026-12-18 15:38
# 站点：https://www.dytiantang.cc
# -*- coding: utf-8 -*-
# 接口形态：通用 JSON（-）
#   列表 -
#   搜索 -
#   详情 -
#   签名 无（若接口要签名，改 SIGN_ALGO/SIGN_KEY 两行）
#   播放 直链
# 向导源 · 苹果CMS 采集接口源
# 由 tvtool 生成于 2026-12-18 15:38   站点：https://www.dytiantang.cc
#
# 改站点只需动 HOSTS / API 两个常量；换线路只改 HOSTS 列表。
# USE_REQUESTS=True 走 requests（影视仓一般都带），装不上会自动退回 urllib。

def _read_text(fp):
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


def _ssl_ctx():
    """手机壳里没有 CA 证书：默认上下文会 CERTIFICATE_VERIFY_FAILED，
    请求全变空。这里统一返回不校验的上下文，失败就退回默认值。
    """
    try:
        import ssl
        return ssl._create_unverified_context()
    except Exception:
        return None


HOSTS = [
    'https://www.dytiantang.cc',
]
API = '/api.php/provide/vod/'
UA = 'Mozilla/5.0 (Linux; Android 12; SM-G991B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Mobile Safari/537.36'
REFERER = 'https://www.dytiantang.cc/'
COOKIE = ''              # 空则不带头；WAF/登录站把采到的 cookie 粘这里
USE_REQUESTS = True
TIMEOUT = 8
NAME = '向导源'

# server：接口支持 ?t=分类&pg=页码
# local ：接口忽略 t/pg，一次吐全量，这里自己切页
MODE = 'server'
# 按分类取列表时用哪个 ac：detail（多数苹果CMS）/ list（少数站）
LIST_AC = 'detail'
PAGE = 20

CLASSES = [

]

# 生成时注入的静态筛选（没有就是空列表）。app 族站点留空即可：
# 运行时直接读 nav 里的 type_extend，不用抓页面解析筛选面板。
FILTERS = []
# 每个分类各自的筛选行（来自接口自述）。空 {} 则退回 FILTERS / nav 的 type_extend。
FILTERS_TID = {}

import json
import os
import re
import time
import urllib.parse
import urllib.request


# ---- 签名（C3/D4/P7）----
# 站点要求带 sign 才给数据。规则各站不同：拼什么字段、用什么分隔符、算 md5 还是
# hmac、放 query 还是放 header。全部提到顶部，换站只改这一段。
SIGN_MODE = ''          # '' 不签；'query' 拼到 URL；'header' 放请求头
SIGN_KEY = ''           # 签名密钥
SIGN_FIELDS = ''        # 参数字段，逗号分隔按源码顺序；path+query 表示中间不加分隔
SIGN_ALGO = 'md5'       # md5 / sha1 / sha256 / hmac_sha256 / hmac_sha1
SIGN_SEP = ''           # 字段分隔符：'' 直连；'\n' 换行；'&'
SIGN_HEADERS = ''       # header 模式：真名=逻辑名，如 X-Sign=sign,X-Timestamp=ts
SIGN_TS_UNIT = 'ms'     # 时间戳：ms 毫秒 / s 秒
SIGN_NONCE_LEN = 12     # nonce 的十六进制长度（站点会校验长度的改这里）


def _sign_ctx(url):
    """按顶部规则算出 (ts, nonce, sign)。"""
    import hashlib
    import hmac
    import time
    p = urllib.parse.urlsplit(url)
    _pth = (p.path or '/').rstrip('/') or '/'
    ts = str(int(time.time() * (1000 if SIGN_TS_UNIT == 'ms' else 1)))
    if SIGN_NONCE_LEN == 12:
        nonce = '%012x' % (int(time.time() * 1e6) & 0xffffffffffff)
    else:
        # 站点校验 nonce 长度时按配置生成（dongpian17 是 16 字节 = 32 位 hex）
        nonce = os.urandom(48).hex()[:max(6, SIGN_NONCE_LEN)]
    vals = {
        'method': 'GET', 'path': _pth, 'url': _pth, 'uri': _pth,
        'query': p.query or '', 'qs': p.query or '',
        # search 带问号：站点多半按 path+search 拼，少了 ? 签名就对不上
        'search': ('?' + p.query) if p.query else '',
        'ts': ts, 'timestamp': ts, 'time': ts,
        'nonce': nonce, 'secret': SIGN_KEY, 'key': SIGN_KEY,
    }
    sep = SIGN_SEP.replace('\\n', '\n').replace('\\t', '\t')
    parts = []
    for grp in [x.strip().lower() for x in SIGN_FIELDS.split(',') if x.strip()]:
        # path+query 这种写法表示两段直接相连，中间不加分隔符（找剧/懂片帝就是这样）
        if '+' in grp:
            parts.append(''.join(str(vals.get(g.strip(), SIGN_KEY))
                                 for g in grp.split('+')))
        else:
            parts.append(str(vals.get(grp, SIGN_KEY)))
    raw = sep.join(parts) or (SIGN_KEY + _pth + ts)
    algo = (SIGN_ALGO or 'md5').lower()
    if algo.startswith('hmac'):
        h = algo.split('_')[-1] if '_' in algo else 'sha256'
        sign = hmac.new(SIGN_KEY.encode(), raw.encode(),
                        getattr(hashlib, h, hashlib.sha256)).hexdigest()
    else:
        sign = getattr(hashlib, algo, hashlib.md5)(raw.encode()).hexdigest()
    return ts, nonce, sign


def _signed(url):
    """query 模式：把 ts/nonce/sign 拼到 URL 上；没配就原样返回。"""
    if SIGN_MODE != 'query' or not SIGN_KEY:
        return url
    ts, nonce, sign = _sign_ctx(url)
    kv = []
    for f in [x.strip().lower() for x in SIGN_FIELDS.split(',') if x.strip()]:
        if f in ('ts', 'timestamp', 'time'):
            kv.append('ts=' + ts)
        elif f == 'nonce':
            kv.append('nonce=' + nonce)
    kv.append('sign=' + sign)
    p = urllib.parse.urlsplit(url)
    sep = '&' if p.query else '?'
    return url + sep + '&'.join(kv)


def _signed_headers(url):
    """header 模式：返回要加的请求头（sign 在头里，不在 URL）。"""
    if SIGN_MODE != 'header' or not SIGN_KEY:
        return {}
    ts, nonce, sign = _sign_ctx(url)
    pool = {'ts': ts, 'timestamp': ts, 'nonce': nonce, 'sign': sign}
    out = {}
    for item in (SIGN_HEADERS or '').split(','):
        item = item.strip()
        if '=' not in item:
            continue
        real, logical = item.split('=', 1)
        out[real.strip()] = pool.get(logical.strip().lower(), sign)
    if not out:
        out['X-Sign'] = sign
    return out


# 接口族：vod = 标准 ac=list/detail；app = 换了路径的同款站（/api.php/app/nav 这类）
API_KIND = 'vod'

# 筛选参数名 → 中文名。app 族站点的 nav 会内联 type_extend（"全部|TV|剧场版"），
# 有了它筛选条完全不用抓页面解析，一个请求搞定。
FILTER_NAMES = {'class': '类型', 'area': '地区', 'year': '年份', 'lang': '语言',
                'letter': '字母', 'by': '排序', 'sort': '顺序'}


def _ext_q(ext):
    # 壳端选中的筛选项拼成 query。空 extend 返回空串，等于老行为不变。
    if not isinstance(ext, dict):
        return ''
    out = []
    for k, v in sorted(ext.items()):
        if v in (None, ''):
            continue
        k = str(k)
        if k in ('window', 'page'):     # 别的模板用的键，别带到接口上
            continue
        out.append('%s=%s' % (urllib.parse.quote(k), urllib.parse.quote(str(v))))
    return ('&' + '&'.join(out)) if out else ''


_EXT_CACHE = {}


def _ext_filters():
    # 每个分类的筛选项：静态注入的优先，否则从 app 族 nav 的 type_extend 现取。
    # 返回 {tid: [{'key','name','value':[{'n','v'}]}]}，壳端直接渲染成下拉。
    if FILTERS_TID:
        per = {}
        for c in CLASSES:
            g = FILTERS_TID.get(str(c[0])) or FILTERS or []
            if g:
                per[str(c[0])] = [dict(f) for f in g]
        if per:
            return per
    if FILTERS:
        return {str(c[0]): [dict(f) for f in FILTERS] for c in CLASSES}
    if _EXT_CACHE:
        return _EXT_CACHE
    if API_KIND != 'app':
        return {}
    j = _json(_u('class'))
    # nav 的分类键各家不同：标准 app 族给 class，yingtan 这类给 list
    items = []
    if isinstance(j, dict):
        items = j.get('class') or j.get('list') or []
        if not items and isinstance(j.get('data'), dict):
            items = j['data'].get('list') or j['data'].get('class') or []
    for it in items:
        if not isinstance(it, dict):
            continue
        tid = str(it.get('type_id') or '')
        ext = it.get('type_extend') or {}
        if isinstance(ext, str):
            try:
                ext = json.loads(ext)
            except Exception:       # noqa: BLE001
                ext = {}
        if not isinstance(ext, dict) or not tid:
            continue
        groups = []
        for key, nm in FILTER_NAMES.items():
            raw = ext.get(key)
            vals = []
            if isinstance(raw, str):
                vals = [x.strip() for x in raw.replace('|', ',').split(',') if x.strip()]
            elif isinstance(raw, list):
                vals = [str(x).strip() for x in raw if str(x).strip()]
            vals = list(dict.fromkeys(vals))
            if vals:
                groups.append({'key': key, 'name': nm,
                               'value': [{'n': '全部', 'v': ''}] +
                                        [{'n': v, 'v': v} for v in vals]})
        if groups:
            _EXT_CACHE[tid] = groups
    return _EXT_CACHE


def _u(op, **kw):
    """统一构造接口地址：同一个站换路径时只改 API_KIND 和 API，别处不用动。"""
    h = _host() + API
    if API_KIND == 'app':
        if op == 'class':
            return h + 'nav?token='
        if op == 'list':
            return (h + 'video?tid=%s&pg=%s&limit=%d'
                    % (kw.get('tid', ''), kw.get('pg', 1), PAGE)) + _ext_q(kw.get('ext'))
        if op == 'search':
            return h + 'search?wd=%s' % urllib.parse.quote(str(kw.get('key', '')))
        if op == 'detail':
            return h + 'video_detail?id=%s' % kw.get('id', '')
    if op == 'class':
        return h + '?ac=list'
    if op == 'list':
        return (h + '?ac=%s&t=%s&pg=%s'
                % (LIST_AC, kw.get('tid', ''), kw.get('pg', 1))) + _ext_q(kw.get('ext'))
    if op == 'search':
        return h + '?ac=detail&wd=%s&pg=%s' % (
            urllib.parse.quote(str(kw.get('key', ''))), kw.get('pg', 1))
    if op == 'detail':
        return h + '?ac=detail&ids=%s' % kw.get('id', '')
    return h


# ---- 设备指纹自造（P8）----
# 有些站要求 x-sign / 设备 id，且同一个 id 用久了会被限（小鸡_xj 就是自造 12 枚轮转）。
# 这里造一个池子落盘复用，每次请求轮一个，看起来像一批真实设备。
FP_MODE = ''            # '' 关闭；'field' 按字段拼 x-sign
FP_POOL_FILE = 'tvtool_dev_pool.json'
FP_POOL_SIZE = 12
FP_ID_PREFIX = 'uuid-'
FP_SIG_FIELDS = ''      # 参与签名的字段，& 连接，如 finger,id,nonce,sk,time,v
FP_SIG_KEY = ''         # sk
FP_SIG_ALGO = 'sha256'  # sha256 / sha1 / md5
FP_HEADERS = ''         # 真名=逻辑名，如 x-sign=sign,x-device-id=device
FP_FINGER = ''          # finger 固定值（多数站写死，不是设备 id）
FP_APP_ID = ''          # id 字段
FP_APP_VER = '1.0.0'    # v 字段
FP_FIXED_DEVICE = ''    # 想固定设备号就填，留空走池子轮转
FP_EXTRA_HEADERS = ''   # 固定附加头：x-device-brand=Xiaomi,x-client-type=tv

_FP_I = [0]
_FP_CACHE = []


def _fp_pool():
    if _FP_CACHE:
        return _FP_CACHE[0]
    import json as _j
    import os as _o
    import uuid as _u
    try:
        _p = _o.path.join(_o.path.dirname(_o.path.abspath(__file__)), FP_POOL_FILE)
    except Exception:
        _p = ''
    pool = []
    if _p:
        try:
            pool = _j.loads(open(_p, encoding='utf-8').read()) or []
        except Exception:
            pool = []
    pool = [x for x in pool if isinstance(x, str) and len(x) > 8]
    if len(pool) < FP_POOL_SIZE:
        while len(pool) < FP_POOL_SIZE:
            pool.append(FP_ID_PREFIX + _u.uuid4().hex)
        if _p:
            try:
                open(_p, 'w', encoding='utf-8').write(_j.dumps(pool))
            except Exception:
                pass
    _FP_CACHE.append(pool)
    return pool


def _fp_id():
    pool = _fp_pool()
    if not pool:
        return FP_ID_PREFIX + 'default'
    i = _FP_I[0] % len(pool)
    _FP_I[0] += 1
    return pool[i]


def _fp_headers(url=''):
    """按 FP_SIG_FIELDS 拼 x-sign，返回要加的请求头。"""
    if not FP_SIG_FIELDS:
        return {}
    import hashlib
    import time
    ts = str(int(time.time()))
    nonce = '%012x' % (int(time.time() * 1e6) & 0xffffffffffff)
    fid = FP_FIXED_DEVICE or _fp_id()
    vals = {'finger': FP_FINGER, 'id': FP_APP_ID, 'device': fid, 'dev': fid,
            'uuid': fid, 'nonce': nonce, 'sk': FP_SIG_KEY, 'key': FP_SIG_KEY,
            'time': ts, 'ts': ts, 'v': FP_APP_VER, 'version': FP_APP_VER}
    raw = '&'.join('%s=%s' % (f.strip(), vals.get(f.strip().lower(), ''))
                   for f in FP_SIG_FIELDS.split(',') if f.strip())
    algo = (FP_SIG_ALGO or 'sha256').lower()
    sign = getattr(hashlib, algo, hashlib.sha256)(raw.encode()).hexdigest().upper()
    pool = {'sign': sign, 'id': fid, 'nonce': nonce, 'ts': ts, 'finger': fid}
    out = {}
    for item in (FP_HEADERS or 'x-sign=sign').split(','):
        item = item.strip()
        if '=' not in item:
            continue
        real, logi = item.split('=', 1)
        out[real.strip()] = pool.get(logi.strip().lower(), sign)
    for item in (FP_EXTRA_HEADERS or '').split(','):
        item = item.strip()
        if '=' in item:
            k2, v2 = item.split('=', 1)
            out[k2.strip()] = v2.strip()
    return out


PARSE_API = ''    # 外挂解析站：http://解析站/api/index?appid=10001&videoUrl=


def _parse_wrap(u):
    # 最终地址若是网页、或站点自定义协议（lvdou+xxx 这种壳不认的），
    # 就交给第三方解析服务；PARSE_API 留空则完全保持原行为。
    if not PARSE_API or not u:
        return None
    s = str(u)
    if re.search(r'\.(m3u8|mp4|flv|mkv|mov|avi|wmv|webm|ts|m4v|m4s|mp3|m4a|aac|ogg)(\?|$)', s, re.I):
        return None
    return {'parse': 1, 'jx': 1,
            'url': PARSE_API + urllib.parse.quote(s, ''),
            'header': _play_header()}


def _play_header():
    # 播放器只该拿到 UA（原版 playerContent 返回的就是 {"User-Agent": ua}）。
    # 复用 _headers() 会把 x-ai-movie-* 站点头、Cookie、Referer 全塞给播放器，
    # 壳端 Exo/IJK 拿这些头请求 CDN，容易 403 或被限速（能起播但一直 240K/s）。
    return {'User-Agent': UA}


def _headers(url=''):
    h = {'Accept-Language': 'zh-CN,zh;q=0.9', 'Accept-Encoding': 'identity', 'User-Agent': UA, 'Accept': 'application/json, text/plain, */*'}
    if COOKIE:
        h['Cookie'] = COOKIE
    if REFERER:
        h['Referer'] = REFERER
    if url:
        try:
            h.update(_signed_headers(url))
        except Exception:
            pass
        try:
            h.update(_fp_headers(url))
        except Exception:
            pass
    return h


def _raw(url, timeout=None):
    """取文本：先试 requests，失败或未安装自动退 urllib。"""
    to = timeout or TIMEOUT
    url = _signed(url)
    if USE_REQUESTS:
        try:
            import requests
            _s = _sess()
            r = _s.get(url, headers=_headers(url), timeout=to)
            if r.status_code == 200:
                return r.text
        except Exception:
            pass
    try:
        req = urllib.request.Request(url, headers=_headers(url))
        with urllib.request.urlopen(req, timeout=to, context=_ssl_ctx()) as r:
            return _read_text(r)
    except Exception:
        return ''


def _json(url, timeout=None):
    txt = _raw(url, timeout)
    if not txt:
        return {}
    try:
        j = json.loads(txt)
        return j if isinstance(j, dict) else {}
    except Exception:
        return {}


_SESS = []
_TLS = []


def _sess():
    """每个线程各复用一个 requests.Session。

    以前是全局一个 Session。电脑上单线程自测没事，但影视仓会同时拉几个
    分类、又在详情页并发请求，Session 的连接池是共享的，多线程一起用会串号
    或直接抛异常 —— 表现就是"栏目能出来，点进影片没数据"。
    改成线程局部：连接照样复用，线程之间互不干扰。
    """
    try:
        import threading
        if not _TLS:
            _TLS.append(threading.local())
        tls = _TLS[0]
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


_CUR = []
_ALL = []


def _load_all():
    j = _json(_u('list', tid='', pg=1), timeout=30)
    return j.get('list') or []


def _host():
    """直接用 HOSTS[0]。原来这里要发一个"探活"请求（多一个来回 = 多等 1 秒），
    取不到时 _raw 会自己试下一个域名。"""
    if _CUR:
        return _CUR[0]
    _CUR.append(HOSTS[0] if HOSTS else '')
    return _CUR[0]


def _clean(s):
    return re.sub(r'<[^>]+>', '', s or '').strip()


def _is_img(s):
    s = (s or '').strip()
    if not s or len(s) > 400:
        return False
    if not re.match(r'^(https?:)?//|^/', s):
        return False
    return bool(re.search(r'\.(jpe?g|png|webp|gif|avif|bmp)(\?|$)', s, re.I))


def _vod(v, full=False):
    d = {
        'vod_id': str(v.get('vod_id') or ''),
        'vod_name': v.get('vod_name') or '',
        'vod_pic': v.get('vod_pic') or '',
        'vod_remarks': v.get('vod_remarks') or '',
        'vod_year': str(v.get('vod_year') or ''),
        'vod_area': v.get('vod_area') or '',
        'type_name': v.get('type_name') or '',
    }
    if full:
        d['vod_content'] = _clean(v.get('vod_content') or v.get('vod_blurb') or '')
        d['vod_actor'] = v.get('vod_actor') or ''
        d['vod_director'] = v.get('vod_director') or ''
        d['vod_play_from'] = v.get('vod_play_from') or ''
        d['vod_play_url'] = v.get('vod_play_url') or ''
    return d


class Spider(object):
    def __init__(self):
        self.extend = ''

    def init(self, extend=''):
        self.extend = extend or ''

    def getName(self):
        return NAME

    def homeContent(self, filter=False):
        cls = [{'type_id': str(t), 'type_name': n} for t, n in CLASSES]
        if not cls:
            j = _json(_u('class'))
            cls = [{'type_id': str(c.get('type_id')), 'type_name': c.get('type_name')}
                   for c in (j.get('class') or [])]
        out = {'class': cls}
        # 壳不一定用 filter=True 调 homeContent（有的只调 homeContent()）：
        # 只在 filter 时给的话界面里连筛选条都不出现。这里是常量拼装，零开销。
        out['filters'] = _ext_filters()
        # 首页片单：不少壳不调 homeVideoContent，只认 homeContent 里的 list，
        # 只给分类的话首页就是一片空白
        try:
            if cls:
                out['list'] = (self.categoryContent(cls[0]['type_id'], 1, False, {})
                               or {}).get('list') or []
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
        if MODE == 'local':
            if not _ALL:
                _ALL.extend(_load_all())
            total = len(_ALL)
            pc = max(1, (total + PAGE - 1) // PAGE)
            items = _ALL[(pg - 1) * PAGE:pg * PAGE]
            return {'page': pg, 'pagecount': pc, 'limit': len(items),
                    'total': total, 'list': [_vod(x) for x in items]}
        j = _json(_u('list', tid=tid, pg=pg, ext=extend))
        items = j.get('list') or []
        return {
            'page': pg,
            'pagecount': int(j.get('pagecount') or 1),
            'limit': len(items),
            'total': int(j.get('total') or 0),
            'list': [_vod(x) for x in items],
        }

    def searchContent(self, key, quick, pg='1'):
        try:
            pg = int(pg or 1)
        except Exception:
            pg = 1
        j = _json(_u('search', key=key, pg=pg))
        return {'list': [_vod(x) for x in (j.get('list') or [])]}

    def detailContent(self, ids):
        vid = ids[0] if isinstance(ids, (list, tuple)) and ids else ids
        j = _json(_u('detail', id=vid))
        items = j.get('list') or []
        if not items and isinstance(j.get('data'), dict):
            items = [j['data']]
        if not items:
            return {'list': []}
        return {'list': [_vod(items[0], full=True)]}

    def playerContent(self, flag, id, vipFlags=None):
        u = str(id or '').strip()
        # 苹果CMS 的 vod_play_url 是「第01集$地址#第02集$地址」，壳端会把
        # 「集名$地址」整段递给 playerContent；不剥离前缀就既认不出 m3u8
        # 后缀、也换不出真实地址，表现是「详情线路正常、点播放没反应」。
        if '$' in u:
            u = u.rsplit('$', 1)[-1].strip()
        if u.startswith('http') and re.search(r'\.(m3u8|mp4|flv|mkv|mov|avi|wmv|webm|ts|m4v|m4s|mp3|m4a|aac|ogg)(\?|$)', u, re.I):
            return {'parse': 0, 'url': u, 'header': _play_header()}
        _pw = _parse_wrap(u)
        if _pw:
            return _pw
        return {'parse': 1, 'url': u, 'jx': 1, 'header': _play_header()}


if __name__ == '__main__':
    s = Spider()
    s.init('')
    print('name  :', s.getName())
    print('home  :', len(s.homeContent(False).get('class') or []), '个分类')
    if CLASSES:
        c = s.categoryContent(CLASSES[0][0], 1, False, {})
        print('cat   :', len(c.get('list') or []), '条')
        if c.get('list'):
            d = s.detailContent([c['list'][0]['vod_id']])
            one = (d.get('list') or [{}])[0]
            print('detail:', one.get('vod_name'), '| 线路', one.get('vod_play_from'))
    print('search:', len(s.searchContent('爱情', False, 1).get('list') or []), '条')
