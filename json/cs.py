# 【已验证 · s8 五项全通 100 分 2026-12-16 08:53】由 D 档向导生成于 2026-12-16 08:53
# 站点：https://www.fofo33.com
# [自动] 签名实测命中：；已填升级 SIGN_* 0/5 项
# -*- coding: utf-8 -*-
# 接口形态：通用 JSON（-）
#   列表 /{tid}/0-0-0-0?page={pg}
#   搜索 /search?q={key}&page={pg}
#   详情 /{id}
#   签名 - / header / 密钥 …
#   播放 直链
# 向导源 · HTML 解析源
# 由 tvtool 生成于 2026-12-16 08:53   站点：https://www.fofo33.com
#
# 这类站没有公开 JSON 接口，靠正则从 HTML 里抠。
# 站点改版后最先坏的就是下面的 RE_ITEM，其余不用动。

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
    'https://www.fofo33.com',
]
UA = 'Mozilla/5.0 (Linux; Android 12; SM-G991B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Mobile Safari/537.36'
REFERER = 'https://www.fofo33.com/'
COOKIE = ''              # 空则不带头；WAF/登录站把采到的 cookie 粘这里
USE_REQUESTS = True
TIMEOUT = 10
NAME = '向导源'

# {tid} 分类 id，{pg} 页码，{id} 详情 id，{key} 关键词
PATH_LIST = '/{tid}/0-0-0-0?page={pg}'
PATH_DETAIL = '/{id}'
PATH_SEARCH = '/search?q={key}&page={pg}'

import json
import re
import time
import urllib.parse
import urllib.request

# 列表从哪来：regex 抄 HTML 结构；ldjson 读 schema.org JSON-LD（现代 Next.js 站）
ITEM_SRC = 'regex'
PGBASE = 1          # 第 1 页对应的 {pg} 值（这类站首页是 0，翻页才 1/2/3）
PLAY_KIND = 'source_post'  # direct=id 就是播放地址；source_post=POST SRC_PATH 用 id 换票
SRC_PATH = '/source/'

# 列表条目正则：第 1 组详情链接，第 2 组标题，第 3 组封面(可无)
RE_ITEM = re.compile('<a[^>]+href="(/(?:dianying|dianshiju|zongyi|dongman)/\\d{3,12})"[^>]*>\\s*<img[^>]+(?:data-original|data-src|src)="([^"]+)"[^>]*?(?:alt|title)="([^"]*)"', re.S)

CLASSES = [
    ('dianying', '电影'),
    ('dianshiju', '电视剧'),
    ('zongyi', '综艺'),
    ('dongman', '动漫'),
]


PARSE_API = ''    # 外挂解析站：http://解析站/api/index?appid=10001&videoUrl=


def _parse_wrap(u):
    # 最终地址若是网页、或站点自定义协议（lvdou+xxx 这种壳不认的），
    # 就交给第三方解析服务；PARSE_API 留空则完全保持原行为。
    if not PARSE_API or not u:
        return None
    s = str(u)
    if re.search(r'\.(m3u8|mp4|flv)(\?|$)', s, re.I):
        return None
    return {'parse': 1, 'jx': 1,
            'url': PARSE_API + urllib.parse.quote(s, ''),
            'header': _headers()}


def _headers(ref=None):
    h = {'Accept-Language': 'zh-CN,zh;q=0.9', 'Accept-Encoding': 'identity', 'User-Agent': UA, 'Accept': 'text/html,application/xhtml+xml'}
    h['Referer'] = ref or REFERER
    return h


def _post(url, data, timeout=None, _retry=2):
    """表单 POST：这类站的播放地址不是写在页面里，而是拿 sid 换回来的。

    站点连接很不稳（同样的 sid 这次 reset、下次就正常），一次失败就放弃的话
    十次里有三四次播不出来，所以失败要再要一次。换回来的直链缓存两分钟，
    来回拖进度条、重进剧集就不用重复换票。
    """
    key = 'POST %s %s' % (url, urllib.parse.urlencode(data))
    c = _cget(key)
    if c:
        return c
    to = timeout or TIMEOUT
    body = urllib.parse.urlencode(data).encode()
    for _i in range(_retry + 1):
        h = _headers()
        h['Content-Type'] = 'application/x-www-form-urlencoded; charset=UTF-8'
        h['X-Requested-With'] = 'XMLHttpRequest'
        h['x-platform'] = 'web'
        try:
            sess = _session()
            if sess is not None:
                r = sess.post(url, data=data, headers=h, timeout=to)
                t = r.text if r.status_code < 400 else ''
            else:
                req = urllib.request.Request(url, data=body, headers=h)
                with urllib.request.urlopen(req, timeout=to, context=_ssl_ctx()) as r:
                    t = _read_text(r)
            if (t or '').strip():
                return _cset(key, t, _TTL_PLAY)
        except Exception:
            pass
        if _i < _retry:
            time.sleep(0.3)
    return ''


# 结果缓存：(key) -> (过期时间戳, 值)。首页/筛选这类"翻来翻去都一样"的东西
# 缓存起来，壳里切换栏目、返回上一级就不用每次都重新抓 150KB。
_CACHE = {}
_TTL_HOME = 1800        # 首页片单 30 分钟
_TTL_FILT = 6 * 3600    # 筛选面板 6 小时（几乎不变）
_TTL_LIST = 120         # 列表页 2 分钟
_TTL_DETAIL = 300       # 详情页 5 分钟
_TTL_PLAY = 120         # 换票直链 2 分钟


def _cget(key):
    hit = _CACHE.get(key)
    if hit and hit[0] > time.time():
        return hit[1]
    return None


def _cset(key, val, ttl):
    if ttl and val:
        _CACHE[key] = (time.time() + ttl, val)
    return val


def _session():
    """全局复用一个 requests.Session：https 每次新建连接要重做 TCP+TLS 握手，
    一页 150KB 的站上，这一步能占掉三分之一的时间。"""
    global _SESS
    try:
        if _SESS is not None:
            return _SESS
    except Exception:
        pass
    _SESS = None
    if USE_REQUESTS:
        try:
            import requests
            _SESS = requests.Session()
            _SESS.verify = False
        except Exception:
            _SESS = None
    return _SESS


_SESS = None


def _raw(url, timeout=None, _retry=1, ttl=0):
    """取页面。带 TTL 缓存 + 一次重试（这类站的连接常被掐，TLS EOF / 直接 reset）。"""
    if ttl:
        c = _cget(url)
        if c is not None:
            return c
    got = ''
    for _i in range(_retry + 1):
        got = _raw_once(url, timeout)
        if got:
            break
        if _i < _retry:
            time.sleep(0.25)
    if not got and len(HOSTS) > 1:
        # 备用域名：主域不通就换一个再试，换成了记下来，后面都走它
        for _h in HOSTS:
            if _h and _h != _host():
                alt = _swap_host(url, _h)
                if alt and alt != url:
                    got = _raw_once(alt, timeout)
                    if got:
                        _CUR[:] = [_h]
                        url = alt
                        break
    if got and ttl:
        _cset(url, got, ttl)
    return got


def _swap_host(url, host):
    try:
        p = urllib.parse.urlparse(url)
        return '%s://%s%s' % (p.scheme or 'https', host.split('://')[-1],
                              p.path + (('?' + p.query) if p.query else ''))
    except Exception:
        return ''


def _raw_once(url, timeout=None):
    to = timeout or TIMEOUT
    sess = _session()
    if sess is not None:
        try:
            r = sess.get(url, headers=_headers(), timeout=to)
            if r.status_code == 200:
                if not r.encoding or r.encoding.lower() in ('iso-8859-1', 'ascii'):
                    r.encoding = r.apparent_encoding or 'utf-8'
                return r.text
        except Exception:
            pass
    try:
        req = urllib.request.Request(url, headers=_headers())
        with urllib.request.urlopen(req, timeout=to, context=_ssl_ctx()) as r:
            return _read_text(r)
    except Exception:
        return ''


_CUR = []


def _host():
    """不再为了"探活"先发一个请求：那一下在壳里就是白等 1 秒。
    直接用 HOSTS[0]，真取不到时 _raw 会换下一个域名。"""
    if _CUR:
        return _CUR[0]
    _CUR.append(HOSTS[0] if HOSTS else '')
    return _CUR[0]


def _url(path, **kw):
    p = path
    for k, v in kw.items():
        p = p.replace('{%s}' % k, str(v))
    return _host() + p


def _abs(u):
    if not u:
        return ''
    if u.startswith('http'):
        return u
    if u.startswith('//'):
        return 'https:' + u
    return _host() + ('/' + u.lstrip('/'))


def _clean(s):
    return re.sub(r'<[^>]+>', '', s or '').strip()


def _is_img(s):
    """判断某一组是封面地址还是片名：卡片里 <img src alt> 的先后顺序各站不同。"""
    s = (s or '').strip()
    if not s or len(s) > 400:
        return False
    if not re.match(r'^(https?:)?//|^/', s):
        return False
    return bool(re.search(r'\.(jpe?g|png|webp|gif|avif|bmp)(\?|$)', s, re.I))


def _sid_eps(html):
    """内联的 urlList = decryptDict({...})：键名和字符串被逐字符 -1 混淆
    （source→tpvsdf、sid→tje、title→ujumf）。抠出 sid 和集名，
    播放时用 sid POST SRC_PATH 换真地址，不用去啃那段混淆代码。"""
    if 'decryptDict' not in (html or ''):
        return []

    def _dec(t):
        return ''.join(chr(ord(c) - 1) for c in t)

    out, seen = [], set()
    # 不先截 decryptDict({...}) 那一块：里面每个条目自带 '}'，非贪婪截断会把
    # 选集表砍成一条。直接在全文里按 tje/ujumf 配对抽。
    for mm in re.finditer(r"'tje':\s*'([^']{2,40})'[^}]{0,400}?'ujumf':\s*'([^']{2,80})'",
                          html, re.S):
        sid = _dec(mm.group(1))
        nm = _dec(mm.group(2))
        # 集名解出来还是 \u7b2c01\u96c6 这种转义，再解一层
        nm = re.sub(r'\\u([0-9a-fA-F]{4})',
                    lambda x: chr(int(x.group(1), 16)), nm).strip('"\' ')
        if not sid or not re.match(r'^[0-9A-Za-z_\-]+$', sid) or sid in seen:
            continue
        seen.add(sid)
        out.append((nm or sid, sid))
    return out


_FILT = {}          # 每个分类的筛选项缓存
_SLOTS = {}         # 筛选键 -> 四段式地址里的槽位号


def _num_slots(txt):
    return txt.split('-')


def _parse_filters(html, tid):
    """从苹果CMS式筛选面板（<dl><dt>分类:</dt><dd><a href="/tid/1-0-0-0">剧情</a>）
    抠出可选项，并按"哪一段数字在变"反推它在四段地址里的槽位。

    返回 [{'key':'f0','name':'分类','value':[{'n':'全部','v':'0'}, ...]}, ...]
    """
    if not html:
        return []
    k = html.find('lists-content filter')
    seg2 = html[k:k + 40000] if k >= 0 else html
    parts = re.split(r'<dt>', seg2)[1:6]
    out = []
    have = set()        # 本页已产出的 key。判重只能看这一页：拿全局 _SLOTS 判，
                        # 第二个分类解析时 f0~f3 都在里面，排序那一组会被误判成
                        # "已经有了"而整组丢掉（实测 4 个分类只剩 3 组）
    for p in parts:
        label = re.sub(r'<[^>]+>', '', p.split('</dt>')[0]).strip().rstrip('：:')
        body = p.split('</dt>', 1)[1] if '</dt>' in p else ''
        opts = re.findall(r'<a[^>]+href="/[a-z]+/(\d+-\d+-\d+-\d+)"[^>]*>(.*?)</a>',
                          body, re.S)
        if len(opts) < 2:
            continue
        nums = [_num_slots(o[0]) for o in opts]
        slot = -1
        for c in range(4):
            if len(set(n[c] for n in nums)) > 1:
                slot = c
                break
        if slot < 0:
            continue
        vals, seen = [], set()
        for o, n in zip(opts, nums):
            nm = re.sub(r'<[^>]+>', '', o[1]).strip()
            v = n[slot]
            if not nm or v in seen:
                continue
            seen.add(v)
            vals.append({'n': nm, 'v': v})
        if not vals:
            continue
        key = 'f%d' % slot
        if key in have:
            continue
        have.add(key)
        out.append({'key': key, 'name': label or ('条件%d' % (len(out) + 1)),
                    'value': vals})
        _SLOTS[key] = slot
    # 还有一种写法：排序按钮直接写在 <dt> 里（<dt><a href="/tid/0-0-0-1">按人气排序</a></dt>），
    # 上面的 dd 解析抓不到，单独补一组
    try:
        extra = re.findall(r'<dt>\s*<a[^>]+href="/[a-z]+/(\d+-\d+-\d+-\d+)"[^>]*>(.*?)</a>\s*</dt>',
                           seg2, re.S)
        if len(extra) >= 2:
            nums2 = [_num_slots(e[0]) for e in extra]
            for c in range(4):
                if len(set(n[c] for n in nums2)) < 2 or ('f%d' % c) in have:
                    continue
                vals2, seen2 = [], set()
                for e, n in zip(extra, nums2):
                    nm = re.sub(r'<[^>]+>', '', e[1]).strip()
                    if not nm or n[c] in seen2:
                        continue
                    seen2.add(n[c])
                    vals2.append({'n': nm, 'v': n[c]})
                if len(vals2) >= 2:
                    out.append({'key': 'f%d' % c, 'name': '排序', 'value': vals2})
                    _SLOTS['f%d' % c] = c
                break
    except Exception:
        pass
    return out


_FILT_TS = {}       # 空结果的时间戳：解析失败不许锁 6 小时


def _filters_of(tid, html='', to=None):
    """拿某个分类的筛选项，带缓存；取不到就给空（不拖累首页）

    解析成功按进程缓存（面板几乎不变）；失败/为空只冷却 60 秒再重试。
    原来失败也按 6 小时有效期记，第一把网络抖一下就这个分类永久没筛选条。
    """
    got = _FILT.get(tid)
    if got:
        return got
    if tid in _FILT and (time.time() - _FILT_TS.get(tid, 0)) < 60:
        return got or []
    _FILT_TS[tid] = time.time()
    try:
        if not html:
            html = _raw(_url(PATH_LIST, tid=tid, pg=PGBASE, pg0=PGBASE),
                        timeout=to, ttl=_TTL_FILT)
        _FILT[tid] = _parse_filters(html, tid)
    except Exception:
        _FILT[tid] = []
    return _FILT[tid]


def _all_filters(first='', html0=''):
    """四个分类的筛选面板一起取。串行要 10 秒以上（每页 150KB），
    壳的首页有超时，所以并发拉，第一个分类复用首页已经取到的那份。"""
    out, ths = {}, []
    try:
        import threading
        lock = threading.Lock()

        def _job(t):
            try:
                g = _filters_of(t, html0 if t == first else '', 6)
            except Exception:
                g = []
            if g:
                with lock:
                    out[t] = g

        for _t, _n in CLASSES:
            th = threading.Thread(target=_job, args=(str(_t),))
            th.daemon = True
            th.start()
            ths.append(th)
        for th in ths:
            th.join(7)
    except Exception:
        pass
    return out


def _apply_slots(path, extend):
    """把 extend 里选中的条件填回四段式地址（/tid/分类-地区-年代-排序?page=N）

    key 本身就是槽位号（_parse_filters 按"第几段数字在变"生成 f0/f1/f2/f3），
    所以 _SLOTS 还没填上时，直接按 fN -> 第 N 段兜底。这一条是筛选生效的关键：
    壳可能先调 categoryContent（"最近观看"/直达分类页）而还没取过筛选面板，
    那时 _SLOTS 是空的，extend 被整条丢掉，表现就是"筛选点了没反应"。
    """
    if not extend:
        return path
    m = re.search(r'(\d+)-(\d+)-(\d+)-(\d+)', path)
    if not m:
        return path
    slots = list(m.groups())
    for k, v in extend.items():
        c = _SLOTS.get(k)
        if c is None:
            _k = str(k)
            if _k[:1] in ('f', 'F') and _k[1:].isdigit():
                c = int(_k[1:])
        if c is None or not (0 <= c < 4) or str(v) in ('', 'None'):
            continue
        slots[c] = str(v)
    return path[:m.start()] + '-'.join(slots) + path[m.end():]


def _loose_items(html):
    """宽松兜底：只要卡片里有个形如 /dianying/12345 的链接就当一条。
    严格正则要求 <a> 和 <img> 紧挨着，壳里拿到的 DOM 只要多一层 span/div
    就一条都匹配不上 —— 表现为栏目里"没找到数据"。"""
    out, seen = [], set()
    for m in re.finditer(r'<a\b[^>]*?href="(/(?:dianying|dianshiju|zongyi|dongman)'
                         r'/\d{3,12})"[^>]*>(.{0,800}?)</a>', html or '', re.S):
        vid = m.group(1).strip().lstrip('/').split('?')[0]
        inner = m.group(2)
        if not vid or vid in seen:
            continue
        pic = ''
        mi = re.search(r'<img\b[^>]*?(?:data-original|data-src|src)="([^"]+)"', inner)
        if mi:
            pic = mi.group(1)
        title = ''
        mt = re.search(r'(?:alt|title)="([^"]{1,80})"', inner)
        if mt:
            title = mt.group(1)
        if not title:
            title = _clean(inner)[:40]
        title = _clean(title)
        if not title:
            continue
        seen.add(vid)
        out.append({'vod_id': vid, 'vod_name': title,
                    'vod_pic': _abs(pic) if pic else '', 'vod_remarks': ''})
    return out


def _items(html, base_page):
    out = _items_strict(html, base_page)
    if out:
        return out
    out = _loose_items(html)
    if out:
        return out
    try:
        return _ld_items(html)
    except Exception:
        return []


def _shift1(t):
    return ''.join(chr(ord(c) - 1) for c in t)


def _dec_val(v):
    """站点 decryptDict 的等价实现：键和字符串逐字符 -1，
    解出来形如 JSON 字符串/数组时再解一层（"\\u7b2c01\\u96c6" → 第01集）。"""
    if isinstance(v, list):
        return [_dec_val(x) for x in v]
    if isinstance(v, dict):
        return {_shift1(k): _dec_val(x) for k, x in v.items()}
    if isinstance(v, str):
        t = _shift1(v)
        if t[:1] in ('"', '[', '{'):
            try:
                return json.loads(t)
            except Exception:
                return t
        return t
    return v


def _brace_block(html, start):
    """从 start（指向 '{'）配平括号取整块。非贪婪正则会被每条选集自带的 '}'
    截断，只剩一条。"""
    d, q, k = 0, '', start
    while k < len(html):
        c = html[k]
        if q:
            if c == '\\':
                k += 2
                continue
            if c == q:
                q = ''
        elif c in ('"', "'"):
            q = c
        elif c == '{':
            d += 1
        elif c == '}':
            d -= 1
            if d == 0:
                return html[start:k + 1]
        k += 1
    return ''


def _url_lines(html):
    """解 var urlList = decryptDict({...}) 成多条线路：
    [('优质', [('第01集', '41709598'), ...]), ...]。
    旧版只抠 sid 全塞进一条"网页线路"，站点给的 4~5 条资源商就没了。"""
    if not html or 'decryptDict' not in html:
        return []
    m = re.search(r'var\s+urlList\s*=\s*decryptDict\(\s*(\{)', html)
    if not m:
        return []
    blk = _brace_block(html, m.start(1))
    if not blk:
        return []
    try:
        import ast
        data = ast.literal_eval(blk)
    except Exception:
        return []
    try:
        out = _dec_val(data)
    except Exception:
        return []
    names, lists = out.get('source') or [], out.get('url_list') or []
    if not names or not isinstance(lists, list):
        return []
    res = []
    for nm, eps in zip(names, lists):
        if not isinstance(eps, list):
            continue
        got = []
        for ep in eps:
            if not isinstance(ep, dict):
                continue
            sid = str(ep.get('sid') or '').strip()
            t = str(ep.get('title') or ep.get('name') or '').strip() or '播放'
            if sid and re.match(r'^[0-9A-Za-z_\-]+$', sid):
                got.append((t, sid))
        if got:
            res.append((re.sub(r'\(\d+\)\s*$', '', str(nm)).strip()
                        or '线路%d' % (len(res) + 1), got))
    return res


def _ld_items(html):
    """schema.org JSON-LD：列表塞在 <script type="application/ld+json"> 里，
    结构是标准的，比抄 class 名稳。"""
    out, seen = [], set()
    pat = re.compile(r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>',
                     re.S | re.I)
    for m in pat.finditer(html or ''):
        try:
            obj = json.loads(m.group(1).strip())
        except Exception:
            continue
        stack = [obj]
        while stack:
            cur = stack.pop()
            if isinstance(cur, dict):
                if 'itemListElement' in cur:
                    for el in (cur.get('itemListElement') or []):
                        it = el.get('item') if isinstance(el, dict) else None
                        if not isinstance(it, dict):
                            continue
                        nm = str(it.get('name') or '').strip()
                        u = str(it.get('url') or it.get('@id') or '').split('#')[0]
                        img = it.get('image')
                        if isinstance(img, dict):
                            img = img.get('url') or ''
                        elif isinstance(img, list) and img:
                            img = img[0] if isinstance(img[0], str) \
                                else (img[0].get('url') or '')
                        vid = re.sub(r'[^0-9]', '', u.rstrip('/').split('/')[-1]) or u
                        if nm and u and vid and vid not in seen:
                            seen.add(vid)
                            out.append({'vod_id': vid, 'vod_name': nm,
                                        'vod_pic': str(img or ''), 'vod_remarks': ''})
                for v in cur.values():
                    if isinstance(v, (dict, list)):
                        stack.append(v)
            elif isinstance(cur, list):
                stack.extend(cur)
    return out


def _items_strict(html, base_page):
    if ITEM_SRC == 'ldjson':
        return _ld_items(html)
    out, seen = [], set()
    for m in RE_ITEM.finditer(html or ''):
        groups = [g for g in m.groups() if g is not None]
        href = groups[0] if groups else ''
        g2 = groups[1] if len(groups) > 1 else ''
        g3 = groups[2] if len(groups) > 2 else ''
        # 卡片里 <img src alt> 的先后顺序各站不同，谁是图片谁是标题要判一下，
        # 否则封面被当成片名、片名被当成封面
        if _is_img(g2) and not _is_img(g3):
            title, pic = g3, g2
        else:
            title, pic = g2, g3
        title = _clean(title)
        if not title and pic:
            title = ''
        if not href or not title:
            continue
        # 详情 id 必须带分类：站点的 id 只在所属分类下存在，少一段就回空白页
        # （fofo33 的 /dianshiju/35383 是 0 字节，/dianying/35383 才有内容）
        slug = href.strip().lstrip('/').split('?')[0].split('#')[0]
        vid = re.sub(r'[^0-9A-Za-z_/\-]', '', slug) or slug
        if not vid or vid in seen:
            continue
        seen.add(vid)
        mn = re.search(r'class="note"[^>]*>\s*<span>([^<]{1,24})</span>', m.group(0))
        out.append({
            'vod_id': vid,
            'vod_name': title,
            'vod_pic': _abs(pic) if pic.startswith(('http', '//', '/')) else pic,
            'vod_remarks': _clean(mn.group(1)) if mn else '',
        })
    return out


class Spider(object):
    def __init__(self):
        self.extend = ''

    def init(self, extend=''):
        self.extend = extend or ''

    def getName(self):
        return NAME

    def homeContent(self, filter=False):
        cls = [{'type_id': str(t), 'type_name': n} for t, n in CLASSES]
        out = {'class': cls}
        _tid = str(CLASSES[0][0]) if CLASSES else ''
        html0 = ''
        try:
            html0 = _raw(_url(PATH_LIST, tid=_tid, pg=PGBASE, pg0=PGBASE),
                         ttl=_TTL_HOME)
        except Exception:
            html0 = ''
        # 首页片单：不少壳不调 homeVideoContent，只看 homeContent 里的 list，
        # 只给分类的话首页就是一片空白（"接口加载不出来"的常见误判）
        try:
            _items0 = _items(html0, PGBASE)
            if _items0:
                out['list'] = _items0[:30]
        except Exception:
            pass
        # 筛选面板：**无条件**给。原先写成「只在 filter 为真、或缓存还空着时才给」，
        # 看着像"无条件"，实际第一把被 homeVideoContent（内部调 homeContent(False)）
        # 吃掉——那次返回带 filters 但壳只读 list，filters 被丢掉；等到壳真正调
        # homeContent 时 _FILT 已有值，条件不成立，**这一把永远不带了**。
        # 界面表现就是"分类进去了，但一条筛选都没有"。
        # 命中缓存后只是把内存里那份 dict 再拼一遍，0.00s，没有额外代价。
        try:
            out['filters'] = _all_filters(_tid, html0)
        except Exception:
            out['filters'] = {}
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
        path = _apply_slots(PATH_LIST, extend)
        html = _raw(_url(path, tid=tid, pg=pg, pg0=pg - 1 + PGBASE),
                    ttl=_TTL_LIST)
        items = _items(html, pg)
        # 页数按页面自己的 ?page= 链接量出来，量不到再按满页外推。
        # 写死 999 的话影视仓会一直往下翻，翻到空页还在翻
        pc = pg
        nums = [int(x) for x in re.findall(r'[?&]page=(\d+)', html or '')]
        if nums:
            pc = max(nums)
        if len(items) >= 20:
            pc = max(pc, pg + 1)
        return {'page': pg, 'pagecount': max(pc, pg), 'limit': len(items),
                'total': len(items), 'list': items}

    def searchContent(self, key, quick, pg='1'):
        try:
            _pgi = int(str(pg or '1').strip() or 1)
        except Exception:
            _pgi = 1
        pg = str(_pgi)
        html = _raw(_url(PATH_SEARCH, key=urllib.parse.quote(str(key)), pg=pg),
                    ttl=_TTL_LIST)
        items = _items(html, 1)
        # 站点搜不到时会回一屏推荐片单，不过滤就等于"搜什么都有一堆结果"
        kw = str(key or '').strip().lower()
        if kw:
            hit = [x for x in items if kw in (x.get('vod_name') or '').lower()]
            if hit:
                items = hit
        pc = _pgi
        nums = [int(x) for x in re.findall(r'[?&]page=(\d+)', html or '')]
        if nums:
            pc = max(nums)
        if len(items) >= 20:
            pc = max(pc, _pgi + 1)
        return {'page': _pgi, 'pagecount': max(pc, _pgi),
                'limit': len(items), 'total': len(items), 'list': items}

    def detailContent(self, ids):
        vid = ids[0] if isinstance(ids, (list, tuple)) and ids else ids
        html = _raw(_url(PATH_DETAIL, id=vid), ttl=_TTL_DETAIL)
        # 空的才再要一次；拿到了但结构不对（比如回了首页）不再重复请求，
        # 白白多等一个来回
        if not html:
            html = _raw(_url(PATH_DETAIL, id=vid), ttl=_TTL_DETAIL)
        if not html:
            return {'list': []}
        name = ''
        # 先 og:title：详情页第一个 <h1> 常常是站名 logo，抄它片名就成了"某某影院"
        m = re.search(r'<meta[^>]+(?:property|name)="og:title"[^>]+content="([^"]+)"', html)
        if m:
            # 这类标题常带 "标题_分类_站名_免费在线播放_" 的尾巴，只留片名
            name = re.split(r'[_|]', _clean(m.group(1)))[0].strip()
        if not name:
            for _m in re.finditer(r'<h1[^>]*>(.*?)</h1>', html, re.S):
                blk = _m.group(1)
                if '<img' in blk.lower() or 'logo' in blk.lower():
                    continue        # 站名 logo，不是片名
                name = _clean(blk)
                if name:
                    break
        if not name:
            m = re.search(r'<title[^>]*>([^<]{2,80})</title>', html)
            if m:
                name = _clean(m.group(1)).split('_')[0].split('-')[0].strip()
        pic = ''
        m = re.search(r'<meta[^>]+(?:property|name)="og:image"[^>]+content="([^"]+)"', html)
        if m:
            pic = _abs(m.group(1))
        if not pic:
            m = re.search(r'<img[^>]+(?:data-original|src)="([^"]+)"', html)
            if m:
                pic = _abs(m.group(1))
        desc = ''
        m = re.search(r'(?:简介|剧情)[^<]*</[^>]+>\s*<[^>]+>(.*?)</', html, re.S)
        if m:
            desc = _clean(m.group(1))[:600]
        # 选集：<a href="/vodplay/xxx-1-1.html">第01集</a>
        eps = []
        # 选集链接的文本可能在子标签里（<a><span>第1集</span></a>），不能用 [^<]
        for m in re.finditer(r'<a[^>]+href="([^"]*(?:play|vodplay)[^"]*)"[^>]*>(.{1,120}?)</a>',
                             html, re.S):
            href, nm = m.group(1), _clean(m.group(2))[:20]
            if href and nm and not any(e[1] == _abs(href) for e in eps):
                eps.append((nm, _abs(href)))
        pfrom, purl = '', ''
        if PLAY_KIND == 'source_post':
            # 播放地址不在页面里，只在 urlList 里给 sid，而且是**多条线路**
            _lines = _url_lines(html)
            if _lines:
                _froms, _urls = [], []
                for _ln, _leps in _lines[:6]:
                    _froms.append(_ln)
                    _urls.append('#'.join('%s$%s@%s' % (t, sid, str(vid))
                                          for t, sid in _leps))
                _froms.append('网页解析')
                _urls.append('立即播放$web@%s' % str(vid))
                pfrom, purl = '$$$'.join(_froms), '$$$'.join(_urls)
            else:
                _eps2 = _sid_eps(html)
                if _eps2:
                    eps = _eps2
        if not pfrom:
            pfrom = '网页线路' if eps else ''
            purl = '#'.join('%s$%s' % (n, u) for n, u in eps)
        vod = {
            'vod_id': str(vid),
            'vod_name': name,
            'vod_pic': pic,
            'vod_content': desc,
            'vod_play_from': pfrom,
            'vod_play_url': purl,
        }
        return {'list': [vod]}

    def playerContent(self, flag, id, vipFlags=None):
        u = str(id or '')
        # 集 id 形如 <sid>@<分类>/<数字>：sid 换票，path 拼详情页
        sid, path = (u.split('@', 1) + [''])[:2] if '@' in u else (u, '')
        det = _url(PATH_DETAIL, id=path) if path else _host() + '/'
        if sid == 'web':
            _pw = _parse_wrap(det)
            if _pw:
                return _pw
            return {'parse': 1, 'jx': 1, 'url': det, 'header': _headers(det)}
        if PLAY_KIND == 'source_post' and sid and not sid.startswith('http'):
            t = _post(_url(SRC_PATH), {'id': sid}).strip().strip('"')
            if t.startswith('http'):
                h = _headers(det)
                h['x-platform'] = 'web'
                h['X-Requested-With'] = 'XMLHttpRequest'
                return {'parse': 0, 'url': t, 'header': h}
        if sid.startswith('http') and re.search(r'\.(m3u8|mp4|flv)(\?|$)', sid, re.I):
            return {'parse': 0, 'url': sid, 'header': _headers()}
        # 换票失败别回空：交壳解析详情页，比转圈强
        _pw = _parse_wrap(det)
        if _pw:
            return _pw
        return {'parse': 1, 'jx': 1, 'url': det, 'header': _headers(det)}


if __name__ == '__main__':
    s = Spider()
    s.init('')
    print('name  :', s.getName())
    print('home  :', len(s.homeContent(False).get('class') or []), '个分类')
    if CLASSES:
        print('cat   :', len(s.categoryContent(CLASSES[0][0], 1, False, {}).get('list') or []), '条')
    print('search:', len(s.searchContent('爱情', False, 1).get('list') or []), '条')
