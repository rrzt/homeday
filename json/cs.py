# 【未验证】由 D 档向导生成于 2026-12-15 15:53
# 站点：https://zhaoju4.com
# [自动] 已把抓包采到的 cookie(366 字符)写进 COOKIE；失效就重跑抓包脚本或重粘 cURL
# [自动] 签名实测命中：拼法 {m}\n{p}{q}\n{ts}\n{n} → SIGN_FIELDS=method,path+search,ts,nonce、SIGN_SEP='\n'、SIGN_ALGO=hmac-sha256、SIGN_MODE=header；已填升级 SIGN_* 7/5 项
# -*- coding: utf-8 -*-
# 接口形态：REST 分页目录（browse/catalog）（rest_catalog）
#   列表 /v1/browse/catalog?kind={tid}&sort=heat_desc&playable=true&page={pg}&offset=0&limit=30
#   搜索 /v1/browse/catalog?q={key}
#   详情 /v1/catalog/{id}
#   签名 hmac-sha256 / header / 密钥 8f18c8e4…
#   播放 直链
# 向导源 · 通用 JSON 接口源
# 由 tvtool 生成于 2026-12-15 15:53   站点：https://zhaoju4.com
#
# 接口路径里的 {tid} {pg} {key} {id} 是占位，运行时替换。
# 改站点：改 HOSTS / API，必要时改下面四个 PATH。
#
# 怎么挂进影视仓 / TVBox：
#   1) 本文件扔进播放器的 py 目录（一般是 .../TVBox/py/ 或 影视仓/py/）
#   2) 配置 json 的 sites 里加一行，type=3、api=py://文件名（不带 .py）
#   3) 例子：{"key":"zhaoju4","name":"向导源","type":3,
#            "api":"py://zhaoju4","searchable":1,"quickSearch":1,"filterable":1}
#   4) 改了文件名，api 里也要跟着改；想多个站并存，文件名别重复

HOSTS = [
    'https://zhaoju4.com',
    'https://m5.ddjzis.cn',
]
API = ''
PATH_LIST = '/v1/browse/catalog?kind={tid}&sort=heat_desc&playable=true&page={pg}&offset=0&limit=30'
PATH_DETAIL = '/v1/catalog/{id}'
PATH_SEARCH = '/v1/browse/catalog?q={key}'

# ---- 两段式播放（token 换票）----
# 有些站不直接给 m3u8：先 GET PLAY_RESOLVE 拿线路表，再 POST PLAY_LINE_API
# 把 ticket 换成真实地址。留空就沿用"直链直放，其余交给播放器嗅探"。
PLAY_RESOLVE = ''        # 形如 /v1/playback/resolve/{token}
PLAY_RESOLVE_Q = ''    # 第一段的 query，形如 ?view=compact
PLAY_LINE_API = ''      # 形如 /v1/playback/resolve-line
PLAY_LINE_Q = ''
PLAY_LINES_KEY = 'line_options'   # 线路表在响应里的键
PLAY_LINE_KEY = 'line'            # 第二段结果里真实地址所在的键
PLAY_TICKET = 'resolve://'        # 线路 url 的 ticket 前缀
PLAY_LINE_SEP = ''  # 详情里 token<分隔>线路id，留空表示不分

UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36'
REFERER = 'https://zhaoju4.com/'
COOKIE = 'ai_movie_home_address_visited_v1=1; ai_movie_session=ums2_default.eyJ2IjoxLCJzdWIiOiJ1c2VyXzk2MDBkNjMyLWIwOGQtNGNjMC1iMWI4LWEwMmY4ZmJlZGRjMSIsInBpZCI6InpoYW9qdS1haSIsInNpZCI6InNpdGVfYTNmZTRlN2MtN2MwMy00MDQ1LWEzZWUtZWUwZTBkNDkxZWZhIiwiaWF0IjoxNzk3MzIxMjI1LCJleHAiOjE4Mjg4NTcyMjUsImp0aSI6Ilp1cHZ3T3dSWDZibVp2dHNxMDV0aG1qRiJ9.eVYW3o-zO6G05glQ7JL136FnNuD5ky9EON6cEEnXK4Y'              # 空则不带头；WAF/登录站把采到的 cookie 粘这里
USE_REQUESTS = True
TIMEOUT = 8
NAME = '向导源'

# 固定请求头：真站常校验 x-client-name / x-client-version 这类，缺一个就 401。
# 抓包样本里除签名/时间戳/cookie 以外的头，向导会自动挑进来。
EXTRA_HEADERS = {'x-ai-movie-build-version': 'zhaoju-ai-v2026.12.13.1-five-site-5d02107abf08-web', 'x-ai-movie-protocol-version': '2026-07-05.library-v2.playback-v1', 'x-ai-movie-client-version': '1.0.0', 'x-ai-movie-site-host': '{host}', 'x-ai-movie-client-name': 'movie-search-frontend'}

# ---- 签名（C3/D4/P7）----
# 站点要求带 sign 才给数据。规则各站不同：拼什么字段、用什么分隔符、算 md5 还是
# hmac、放 query 还是放 header。全部提到顶部，换站只改这一段。
SIGN_MODE = 'header'          # '' 不签；'query' 拼到 URL；'header' 放请求头
SIGN_KEY = '8f18c8e472a9fefbab7108f5c447f69b48a4b5d34f662ed83163167fc10fb3b8'           # 签名密钥
SIGN_FIELDS = 'method,path+search,ts,nonce'        # 参数字段，逗号分隔按源码顺序；path+query 表示中间不加分隔
SIGN_ALGO = 'hmac-sha256'       # md5 / sha1 / sha256 / hmac_sha256 / hmac_sha1
SIGN_SEP = '\n'           # 字段分隔符：'' 直连；'\n' 换行；'&'
SIGN_HEADERS = 'x-ai-movie-signature=sign,x-ai-movie-timestamp=ts,x-ai-movie-nonce=nonce'       # header 模式：真名=逻辑名，如 X-Sign=sign,X-Timestamp=ts
SIGN_TS_UNIT = 'ms'     # 时间戳：ms 毫秒 / s 秒
SIGN_NONCE_LEN = 32     # nonce 的十六进制长度（站点会校验长度的改这里）

# 从接口响应里取列表 / 分类的键路径，按站点实际返回改
KEY_LIST = 'data.list'
KEY_CLASS = 'data.class'
KEY_PAGE = 'data.pagecount'

# 详情里内嵌剧集不全时补页的路径（形如 /v1/catalog/{id}/episodes），留空不补
PATH_EPISODES = '/v1/catalog/{id}/episodes'
EPISODES_LIMIT = 48
# 每页条数：搜索/翻页兜底用
PAGE_LIMIT = 12
# 分类筛选（榜单/地区/年份这类），壳端渲染成下拉；空则不出筛选
FILTERS = []
FILTER_DEFAULT = ''
# 会话缺失时自动开的游客会话（官方线路要这个）
GUEST_PATHS = ('/v1/users/anonymous', '/api/users/anonymous', '/v1/anonymous',
               '/users/anonymous', '/anonymous')

FIELD = {
    "id": "id"
}

CLASSES = [
    ('all', '全部'),
    ('movie', '电影'),
    ('series', '剧集'),
    ('short_drama', '短剧'),
    ('anime', '动漫'),
    ('variety', '综艺'),
]

import json
import os
import re
import time
import uuid
import urllib.parse
import urllib.request


def _sign_ctx(url, method='GET'):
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
        'method': method.upper(), 'path': _pth, 'url': _pth, 'uri': _pth,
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


def _signed(url, method='GET'):
    """query 模式：把 ts/nonce/sign 拼到 URL 上；没配就原样返回。"""
    if SIGN_MODE != 'query' or not SIGN_KEY:
        return url
    ts, nonce, sign = _sign_ctx(url, method)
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


def _signed_headers(url, method='GET'):
    """header 模式：返回要加的请求头（sign 在头里，不在 URL）。"""
    if SIGN_MODE != 'header' or not SIGN_KEY:
        return {}
    ts, nonce, sign = _sign_ctx(url, method)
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



def _cur_dom():
    """当前域名，给 {host} 占位用。不触发探活 —— 探活本身要发请求、
    请求要带请求头，这里再调 _host() 就是死循环。"""
    try:
        if _CUR and _CUR[0]:
            return _CUR[0].split('://')[-1].rstrip('/')
    except Exception:
        pass
    return (HOSTS[0] if HOSTS else '').split('://')[-1].rstrip('/')


def _headers():
    h = {'User-Agent': UA, 'Accept': 'application/json, text/plain, */*'}
    if COOKIE:
        h['Cookie'] = COOKIE
    if REFERER:
        h['Referer'] = REFERER
    if EXTRA_HEADERS:
        h.update(EXTRA_HEADERS)
        # site-host 这类头写的是"我是哪个域名"：生成时留 {host}，运行时按
        # 当前域名填。写死成抓包那天的域名，换域名/多域名就全被服务端
        # 当成另一个站，详情直接回前端页面
        for _k, _v in list(h.items()):
            if isinstance(_v, str) and '{host}' in _v:
                h[_k] = _v.replace('{host}', _cur_dom())
    return h


def _raw(url, timeout=None):
    to = timeout or TIMEOUT
    url = _signed(url)                    # query 模式：签名拼到 URL 上
    _hd = _headers()
    _hd.update(_signed_headers(url))      # header 模式：签名放请求头
    if USE_REQUESTS:
        try:
            import requests
            r = requests.get(url, headers=_hd, timeout=to)
            if r.status_code == 200:
                return r.text
        except Exception:
            pass
    try:
        req = urllib.request.Request(url, headers=_hd)
        with urllib.request.urlopen(req, timeout=to) as r:
            return r.read().decode('utf-8', 'ignore')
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


def _dig(obj, path):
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



def _looks_vod(d):
    """一条记录像不像"影片"：有名字字段 + 有 id 字段。"""
    if not isinstance(d, dict):
        return False
    ks = set(k.lower() for k in d.keys())
    has_name = bool(ks & set(['name', 'title', 'vod_name', 'subject', '显示名']))
    has_id = bool(ks & set(['id', 'vid', 'vod_id', 'key', 'slug', 'uuid']))
    return has_name and has_id


def _find_list(obj, depth=0):
    """不认死 KEY_LIST：递归找出响应里第一个"影片数组"。

    站点各接口结构不一样（首页是 sections[0].cards、分类是 cards、详情是单个对象），
    写死一个键路径换个接口就空。这里是自动兜底，KEY_LIST 配对了仍然优先用它。
    """
    if depth > 5 or obj is None:
        return []
    if isinstance(obj, list):
        if obj and _looks_vod(obj[0]):
            return obj
        for x in obj[:3]:
            r = _find_list(x, depth + 1)
            if r:
                return r
        return []
    if isinstance(obj, dict):
        for v in obj.values():
            r = _find_list(v, depth + 1)
            if r:
                return r
    return []


def _items(j):
    """列表接口的条目：先按配置的 KEY_LIST 取，取不到就自适应找。"""
    try:
        got = _dig(j, KEY_LIST)
    except Exception:
        got = None
    if isinstance(got, list) and got:
        return got
    return _find_list(j)


def _is_official(ln):
    """官方线路判定：label 含"官方"，或 provider_id 是 official-*/bytevod-*。"""
    label = str(ln.get('label') or '')
    prov = str(ln.get('provider_id') or '').lower()
    return ('官方' in label or prov.startswith('official')
            or prov.startswith('bytevod'))


def _line_name(ln):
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


def _multi_lines(eps):
    """整季按"线路"克隆成多列，让影视仓能切线路。

    真站详情只给一串 token，线路在 GET PLAY_RESOLVE 的 line_options 里。
    取前几条（官方/4K 优先），每列写成 第N集$token@@线路id，播放时按 id 选线。
    线路少或没配 PLAY_LINE_SEP 就返回 None，沿用单列。
    """
    if not (PLAY_RESOLVE and PLAY_LINE_SEP) or not eps:
        return None
    t0 = _ep_url(eps[0])
    if not t0:
        return None
    try:
        j = _json(_url(PLAY_RESOLVE, token=t0) + PLAY_RESOLVE_Q)
    except Exception:
        return None
    lines = _dig(j, PLAY_LINES_KEY)
    if not isinstance(lines, list):
        return None
    pre = PLAY_TICKET or 'resolve://'
    pick = [x for x in lines
            if isinstance(x, dict) and x.get('id')
            and str(x.get('url') or '').startswith(pre)]
    if len(pick) < 2:
        return None
    # 官方线路优先：够两条就只留官方的（普通资源站线路码率低、常 503）
    _off = [x for x in pick if _is_official(x)]
    if len(_off) >= 2:
        pick = _off

    def _sc(ln):
        _s = 2
        if _is_official(ln):
            _s -= 2
        if '4K' in str(ln.get('label') or '').upper():
            _s -= 1
        return _s

    pick.sort(key=_sc)
    froms, urls = [], []
    _used = {}
    for ln in pick[:3]:
        lid = str(ln.get('id'))
        nm = _line_name(ln)
        if nm in _used:                 # 同名线路加序号，壳端才分得清
            _used[nm] += 1
            nm = '%s%d' % (nm, _used[nm])
        else:
            _used[nm] = 1
        parts = []
        for i, e in enumerate(eps):
            u = _ep_url(e)
            if u:
                parts.append('%s$%s%s%s' % (_ep_name(e, i), u, PLAY_LINE_SEP, lid))
        if parts:
            froms.append(nm or '线路%d' % (len(froms) + 1))
            urls.append('#'.join(parts))
    if not froms:
        return None
    return '$$$'.join(froms), '$$$'.join(urls)


def _vod_score(d):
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


def _one(j):
    """详情接口：本身是影片对象，或藏在 card/data/... 里的那一条。"""
    if _looks_vod(j):
        return j
    best, bs = {}, -1

    def walk(o, depth=0):
        nonlocal best, bs
        if depth > 5 or o is None:
            return
        if isinstance(o, dict):
            if _looks_vod(o):
                sc = _vod_score(o)
                if sc > bs:
                    best, bs = o, sc
            for v in o.values():
                walk(v, depth + 1)
        elif isinstance(o, list):
            for x in o[:6]:
                walk(x, depth + 1)

    walk(j)
    return best


def _pick(v, key, dft=''):
    if not key:
        return dft
    got = _dig(v, key)
    return dft if got is None else got


def _post_json(url, obj):
    """POST JSON（签名按 POST 算）。两段式播放的第二段要用。"""
    _body = json.dumps(obj).encode('utf-8')
    url2 = _signed(url, 'POST')
    hd = _headers()
    hd['Content-Type'] = 'application/json'
    hd.update(_signed_headers(url, 'POST'))
    if USE_REQUESTS:
        try:
            import requests
            r = requests.post(url2, headers=hd, data=_body, timeout=TIMEOUT)
            if 200 <= r.status_code < 300:
                return json.loads(r.text)
        except Exception:
            pass
    try:
        req = urllib.request.Request(url2, data=_body, headers=hd, method='POST')
        with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
            return json.loads(r.read().decode('utf-8', 'ignore'))
    except Exception:
        return {}


_GUEST_TRIED = [False]


def _guest():
    """站点要游客会话时，POST 一次匿名会话，把 cookie 存回 COOKIE。

    官方线路按游客配额计费，有会话就能免登录拿到 m3u8；换票返回
    playback_user_session_required 时靠它自动恢复，不用人去粘 cookie。
    """
    global COOKIE
    if _GUEST_TRIED[0]:
        return False
    _GUEST_TRIED[0] = True
    for p in GUEST_PATHS:
        try:
            body = json.dumps({'anonymous_id': 'web_%s' % uuid.uuid4()}).encode('utf-8')
            hd = _headers()
            hd['Content-Type'] = 'application/json'
            hd.update(_signed_headers(_host() + API + p, 'POST'))
            req = urllib.request.Request(_host() + API + p, data=body,
                                        headers=hd, method='POST')
            with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
                ck = ''
                for k, v in r.headers.items():
                    if k.lower() == 'set-cookie':
                        ck = v.split(';')[0]
                        break
                if ck:
                    COOKIE = (COOKIE + '; ' + ck) if COOKIE else ck
                    return True
                if 200 <= r.status < 300:
                    return True
        except Exception:
            continue
    return False


def _pagecount(j, pg, n):
    """翻页上限：响应给 pagecount 就用它，其次看 pagination.has_more，
    最后按"这页塞满了就还有下一页"兜底。

    以前只认 KEY_PAGE，REST 站根本没有这个字段 → pagecount 恒 1，
    影视仓只能翻一页，后面几万条内容全看不到。
    """
    v = _dig(j, KEY_PAGE)
    try:
        if v:
            return int(v)
    except Exception:
        pass
    pm = j.get('pagination') if isinstance(j, dict) else None
    if isinstance(pm, dict) and ('has_more' in pm):
        return pg + 1 if pm.get('has_more') else pg
    if isinstance(j, dict):
        for k in ('total', 'count', 'total_count'):
            if isinstance(j.get(k), int) and j.get(k) > 0:
                return (j[k] + max(1, n) - 1) // max(1, n)
    return pg + 1 if n >= PAGE_LIMIT else pg


def _fill_episodes(v, vid):
    """详情内嵌剧集不全时补页：/catalog/{id}/episodes?limit=48&offset=N 一直拉到没有。

    长剧（几十上百集）详情只内嵌前 N 集，不补齐后面几集的 token 全是空的。
    """
    if not PATH_EPISODES or not vid:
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
    for _ in range(20):
        u = _url(PATH_EPISODES, id=vid)
        u += ('&' if '?' in u else '?') + 'limit=%d&offset=%d' % (EPISODES_LIMIT, off)
        try:
            j = _json(u)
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


_CUR = []


def _host():
    if _CUR:
        return _CUR[0]
    for h in HOSTS:
        if _json(h + API + PATH_LIST.replace('{tid}', '1').replace('{pg}', '1'),
                 timeout=6):
            _CUR.append(h)
            return h
    _CUR.append(HOSTS[0] if HOSTS else '')
    return _CUR[0]


def _clean(s):
    return re.sub(r'<[^>]+>', '', str(s or '')).strip()


def _vod(v, full=False):
    d = {
        'vod_id': str(_pick(v, FIELD.get('id'), '')),
        'vod_name': _pick(v, FIELD.get('name'), ''),
        'vod_pic': _pick(v, FIELD.get('pic'), ''),
        'vod_remarks': _pick(v, FIELD.get('remarks'), ''),
        'vod_year': str(_pick(v, FIELD.get('year'), '')),
        'vod_area': _pick(v, FIELD.get('area'), ''),
    }
    if full:
        d['vod_content'] = _clean(_pick(v, FIELD.get('content'), ''))
        d['vod_actor'] = _pick(v, FIELD.get('actor'), '')
        pf = _pick(v, FIELD.get('play_from'), '')
        pu = _pick(v, FIELD.get('play_url'), '')
        if not pu:
            try:
                v = _fill_episodes(v, str(_pick(v, FIELD.get('id'), '')))
            except Exception:
                pass
            _ml = _multi_lines(v.get('episodes') or v.get('playlist') or [])
            if _ml:
                pf, pu = _ml
            else:
                _pf2, _pu2 = _play_of(v)
                pf = pf or _pf2
                pu = pu or _pu2
        d['vod_play_from'] = pf
        d['vod_play_url'] = pu
    return d


def _ep_url(ep):
    for k in ('url', 'token', 'link', 'play_url', 'src', 'file', 'video_url'):
        v = ep.get(k)
        if v:
            return str(v)
    return ''


def _ep_name(ep, i=0):
    for k in ('name', 'title', 'display_name', 'episode_name'):
        if ep.get(k):
            return str(ep[k])
    n = ep.get('number')
    return ('第%s集' % n) if n not in (None, '') else ('第%d集' % (i + 1))


def _seg_of(eps):
    parts = []
    for i, e in enumerate(eps):
        u = _ep_url(e)
        if u:
            parts.append('%s$%s' % (_ep_name(e, i), u))
    return '#'.join(parts)


def _play_of(v):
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
            seg = _seg_of([e for e in eps if isinstance(e, dict)])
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
            seg = _seg_of([e for e in eps if isinstance(e, dict)])
            if seg:
                froms, urls = ['线路'], [seg]
    return '$$$'.join(froms), '$$$'.join(urls)



def _url(path, **kw):
    p = path
    for k, v in kw.items():
        p = p.replace('{%s}' % k, urllib.parse.quote(str(v)))
    return _host() + API + p


def _search_url(key, pg):
    """搜索结果的分页：路径里没写 {pg} 就自己补 page/limit。

    以前搜索只带 q，结果只有第一页，等于搜不到老片。
    """
    u = _url(PATH_SEARCH, key=key, pg=pg)
    if '{pg}' not in PATH_SEARCH:
        u += ('&' if '?' in u else '?') + 'page=%d&limit=%d' % (pg, PAGE_LIMIT)
    return u


def _play_two_step(raw, flag=''):
    """两段式换票：token → 线路表 → ticket → 真实地址。

    dongpian 的形状：GET /v1/playback/resolve/{token}?view=compact
    拿到 33 条 line_options（url 是 resolve://<ticket>），
    再 POST /v1/playback/resolve-line?view=compact {"ticket": ...}
    换出 mp4/m3u8。选线顺序：详情指定的 id → selected → 官方 → 其余。
    """
    token, line_id = str(raw or ''), ''
    if PLAY_LINE_SEP and PLAY_LINE_SEP in token:
        token, line_id = token.split(PLAY_LINE_SEP, 1)
    try:
        j = _json(_url(PLAY_RESOLVE, token=token) + PLAY_RESOLVE_Q)
    except Exception:
        return ''
    lines = _dig(j, PLAY_LINES_KEY)
    if not isinstance(lines, list) or not lines:
        lines = _find_list(j)
    if not lines:
        return ''
    order = []
    if line_id:
        for ln in lines:
            if isinstance(ln, dict) and str(ln.get('id') or '') == str(line_id):
                order.append(ln)
    order += [x for x in lines if isinstance(x, dict) and x.get('selected')]
    order += [x for x in lines if isinstance(x, dict)]
    direct, tickets = [], []
    for ln in order:
        url = str(ln.get('url') or '')
        need = bool(ln.get('resolve_required'))
        if url.startswith('http') and not need:
            direct.append(url)
            continue
        if not PLAY_LINE_API:
            if url.startswith('http'):
                direct.append(url)
            continue
        tk = ''
        if PLAY_TICKET and url.startswith(PLAY_TICKET):
            tk = url[len(PLAY_TICKET):]
        elif url.startswith('resolve://'):
            tk = url.split('://', 1)[1]
        if tk and tk not in tickets:
            tickets.append(tk)
    if direct:
        return direct[0]
    tickets = tickets[:10]

    def _one(tk):
        for _att in (0, 1):
            try:
                d2 = _post_json(_host() + API + PLAY_LINE_API + PLAY_LINE_Q,
                                {'ticket': tk})
            except Exception:
                return ''
            if _att == 0 and str(d2.get('code') or '') == 'playback_user_session_required':
                # 官方线路要先有会话：开一次游客会话，带上 cookie 再换一次
                if _guest():
                    continue
            u2 = str((_dig(d2, PLAY_LINE_KEY) or {}).get('url') or '')
            return u2 if u2.startswith('http') else ''
        return ''

    if not tickets:
        return ''
    if len(tickets) == 1:
        return _one(tickets[0])
    # 并发送票：33 条线路里官方线可能 503，逐条等要 20 秒以上，先到的先用
    try:
        from concurrent.futures import ThreadPoolExecutor, as_completed
        ex = ThreadPoolExecutor(max_workers=4)
        try:
            futs = [ex.submit(_one, tk) for tk in tickets]
            for f in as_completed(futs, timeout=TIMEOUT + 2):
                try:
                    u = f.result()
                except Exception:
                    u = ''
                if u:
                    try:
                        ex.shutdown(wait=False, cancel_futures=True)
                    except TypeError:
                        ex.shutdown(wait=False)
                    return u
        finally:
            try:
                ex.shutdown(wait=False, cancel_futures=True)
            except TypeError:
                ex.shutdown(wait=False)
    except Exception:
        pass
    for tk in tickets:          # 并发没拿到（老 Python / 全失败）：退回顺序
        u = _one(tk)
        if u:
            return u
    return ''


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
            j = _json(_url(PATH_LIST, tid=1, pg=1))
            raw = _dig(j, KEY_CLASS) or []
            cls = [{'type_id': str(_pick(c, 'type_id', '')),
                    'type_name': _pick(c, 'type_name', '')} for c in raw]
        out = {'class': cls}
        if filter:
            out['filters'] = {}
            if FILTERS:                     # 榜单/地区这类，壳端渲染成下拉
                for c in cls:
                    out['filters'][c['type_id']] = [dict(f) for f in FILTERS]
        # 首页推荐：真拉一页，打开就有内容。取不到就空着，不影响分类
        try:
            _tid = cls[0]['type_id'] if cls else ''
            _l = [_vod(x) for x in _items(
                _json(_url(PATH_LIST, tid=_tid, pg=1, window=FILTER_DEFAULT)))]
            if _l:
                out['list'] = _l
        except Exception:
            pass
        return out

    def categoryContent(self, tid, pg, filter, extend):
        try:
            pg = int(pg or 1)
        except Exception:
            pg = 1
        _win = ''
        if isinstance(extend, dict):
            _win = str(extend.get('window') or '')
        j = _json(_url(PATH_LIST, tid=tid, pg=pg,
                       window=_win or FILTER_DEFAULT))
        items = _items(j)
        return {
            'page': pg,
            'pagecount': _pagecount(j, pg, len(items)),
            'limit': len(items),
            'total': len(items),
            'list': [_vod(x) for x in items],
        }

    def searchContent(self, key, quick, pg='1'):
        try:
            pg = int(pg or 1)
        except Exception:
            pg = 1
        j = _json(_search_url(key, pg))
        items = _items(j)
        if not items and pg == 1 and '{pg}' not in PATH_SEARCH:
            # 有的站带了 page/limit 就 0 条：退回"只带关键字"再问一次
            items = _items(_json(_url(PATH_SEARCH, key=key, pg=1)))
        return {'list': [_vod(x) for x in items], 'page': pg}

    def detailContent(self, ids):
        vid = ids[0] if isinstance(ids, (list, tuple)) and ids else ids
        j = _json(_url(PATH_DETAIL, id=vid))
        one = _one(j)
        if not one:
            return {'list': []}
        return {'list': [_vod(one, full=True)]}

    def playerContent(self, flag, id, vipFlags=None):
        u = str(id or '')
        if u.startswith('http') and re.search(r'\.(m3u8|mp4|flv)(\?|$)', u, re.I):
            return {'parse': 0, 'url': u, 'header': _headers()}
        if PLAY_RESOLVE:
            got = _play_two_step(u, flag)
            if got:
                return {'parse': 0, 'url': got, 'header': _headers()}
        return {'parse': 1, 'url': u, 'jx': 1, 'header': _headers()}


if __name__ == '__main__':
    s = Spider()
    s.init('')
    print('name  :', s.getName())
    print('home  :', len(s.homeContent(False).get('class') or []), '个分类')
    print('cat   :', len(s.categoryContent(1, 1, False, {}).get('list') or []), '条')
    print('search:', len(s.searchContent('爱', False, 1).get('list') or []), '条')
