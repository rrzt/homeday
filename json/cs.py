# 【已验证 · s8 五项全通 100 分 2026-12-15 15:17】由 D 档向导生成于 2026-12-15 15:173
# 站点：https://www.fofo33.com
# -*- coding: utf-8 -*-
# 接口形态：静态 HTML 列表页（html_ssr）
#   列表 /{tid}/0-0-0-0?page={pg}
#   搜索 /search?q={key}&page={pg}
#   详情 /{id}
#   签名 无（若接口要签名，改 SIGN_ALGO/SIGN_KEY 两行）
#   播放 直链
# 向导源 · HTML 解析源
# 由 tvtool 生成于 2026-12-15 15:17   站点：https://www.fofo33.com
#
# 这类站没有公开 JSON 接口，靠正则从 HTML 里抠。
# 站点改版后最先坏的就是下面的 RE_ITEM，其余不用动。

HOSTS = [
    'https://www.fofo33.com',
]
UA = 'Mozilla/5.0 (Linux; Android 12; SM-G991B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Mobile Safari/537.36'
REFERER = 'https://www.fofo33.com/'
COOKIE = ''              # 空则不带头；WAF/登录站把采到的 cookie 粘这里
USE_REQUESTS = True
TIMEOUT = 12
NAME = 'fofo33_v4'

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


def _headers(ref=None):
    h = {'User-Agent': UA,
         'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
         'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
         # 明说不压缩：壳里的 urllib 不会自动解 gzip，万一服务端硬压就是乱码
         'Accept-Encoding': 'identity'}
    h['Referer'] = ref or REFERER
    return h


def _post(url, data, timeout=None, _retry=2):
    """表单 POST：这类站的播放地址不是写在页面里，而是拿 sid 换回来的。

    站点连接很不稳（同样的 sid 这次 reset、下次就正常），一次失败就放弃的话
    十次里有三四次播不出来，所以失败要再要一次。
    """
    to = timeout or TIMEOUT
    body = urllib.parse.urlencode(data).encode()
    for _i in range(_retry + 1):
        h = _headers()
        h['Content-Type'] = 'application/x-www-form-urlencoded; charset=UTF-8'
        h['X-Requested-With'] = 'XMLHttpRequest'
        h['x-platform'] = 'web'
        try:
            req = urllib.request.Request(url, data=body, headers=h)
            with urllib.request.urlopen(req, timeout=to) as r:
                t = r.read().decode('utf-8', 'ignore')
            if t.strip():
                return t
        except Exception:
            pass
        if _i < _retry:
            time.sleep(0.6)
    return ''


_OPENER = []
_ATT = []
_LAST = []          # 最近一次请求的失败原因，给自诊断用


def _opener():
    """带 cookie 罐的 opener：站点常在首页下发反爬 cookie，
    不带着它去请求列表页就会拿到空页面。壳里也没有 CA，这里一并关掉校验。"""
    if _OPENER:
        return _OPENER[0]
    try:
        import http.cookiejar as _cj
        try:
            import ssl
            _ctx = ssl._create_unverified_context()
        except Exception:
            _ctx = None
        _OPENER.append(urllib.request.build_opener(
            urllib.request.HTTPCookieProcessor(_cj.CookieJar()),
            urllib.request.HTTPSHandler(context=_ctx)))
    except Exception:
        _OPENER.append(None)
    return _OPENER[0]


def _raw(url, timeout=None, _retry=1):
    """取页面。这类站的连接常被掐（TLS EOF / 直接 reset），失败重试一次
    再判"取不到"，否则偶发的第二页空白会被当成"没这页"。

    每次尝试都记进 _ATT（URL + 字节数 / 错误），界面上的"[诊断]"直接引用它，
    这样"到底卡在哪一层"不用猜。"""
    got = ''
    for _i in range(_retry + 1):
        t = _raw_once(url, timeout)
        if t:
            got = t
            break
        if _i < _retry:
            time.sleep(0.6)
    _ATT.append('%s -> %s' % (url, ('%dB' % len(got)) if got else
                              ('空(' + (_LAST[-1] if _LAST else '?') + ')')))
    return got


def _decode(b):
    """壳里的 urllib 不会自动解压缩：服务端硬压 gzip 时，拿到的是二进制，
    解码成乱码后正则一条都匹配不上 —— 表现就是"解析0条"。这里自己解。"""
    try:
        if b[:2] == b'\x1f\x8b':
            import gzip
            b = gzip.decompress(b)
        elif b[:2] == b'\x78\x9c' or b[:2] == b'\x78\x01':
            import zlib
            b = zlib.decompress(b)
    except Exception:
        pass
    try:
        return b.decode('utf-8', 'ignore')
    except Exception:
        return ''


def _raw_once(url, timeout=None):
    to = timeout or TIMEOUT
    if USE_REQUESTS:
        try:
            import requests
            r = requests.get(url, headers=_headers(), timeout=to, verify=False)
            if r.status_code == 200:
                r.encoding = r.apparent_encoding or 'utf-8'
                return r.text
        except Exception:
            pass
    try:
        # 手机壳里通常没有 CA 证书，默认上下文会 CERTIFICATE_VERIFY_FAILED，
        # 于是所有请求都返回空 —— 电脑上探针全通、影视仓里一片空白就是这个
        req = urllib.request.Request(url, headers=_headers())
        op = _opener()
        if op is not None:
            r = op.open(req, timeout=to)
            try:
                return _decode(r.read())
            finally:
                try:
                    r.close()
                except Exception:
                    pass
        import ssl
        try:
            _ctx = ssl._create_unverified_context()
        except Exception:
            _ctx = None
        with urllib.request.urlopen(req, timeout=to, context=_ctx) as r:
            return _decode(r.read())
    except Exception as e:
        _LAST.append('%s: %s' % (type(e).__name__, str(e)[:90]))
        return ''


_CUR = []


def _host():
    if _CUR:
        return _CUR[0]
    for h in HOSTS:
        if _raw(h, timeout=6):
            _CUR.append(h)
            return h
    # HTTPS 走不通时试一次明文：老 Android 的根证书链经常过期，
    # TLS 握手直接失败，换 http 有时反而能过
    for h in HOSTS:
        if h.startswith('https://'):
            h2 = 'http://' + h[len('https://'):]
            if _raw(h2, timeout=6):
                _CUR.append(h2)
                return h2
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


def _shift1(t):
    return ''.join(chr(ord(c) - 1) for c in t)


def _dec_val(v):
    """站点 decryptDict 的等价实现：键和字符串逐字符 -1，
    解出来若形如 JSON 字符串/数组（"\\u7b2c01\\u96c6" 这种）再解一层。"""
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
    """从 start（指向 '{'）开始，配平括号取出整块。不能靠非贪婪正则：
    每条选集自带 '}'，正则会把它截成一条。"""
    d = 0
    q = ''
    i = start
    while i < len(html):
        c = html[i]
        if q:
            if c == '\\':
                i += 2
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
                return html[start:i + 1]
        i += 1
    return ''


def _url_lines(html):
    """把详情页里的 var urlList = decryptDict({...}) 解成多条线路：
    [('优质(4)', [('第01集', '41709598'), ...]), ('无尽(4)', [...])]

    只认第一条线路是以前的做法（旧版只抠 sid，全站合成"网页线路"一条），
    站点其实给了 4~5 条不同资源商，解锁多条＝多几个能播的备胎。"""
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
        data = ast.literal_eval(blk)      # 站点是 JS 字面量，单引号，literal_eval 能吃
    except Exception:
        return []
    try:
        out = _dec_val(data)
    except Exception:
        return []
    names = out.get('source') or []
    lists = out.get('url_list') or []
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
            res.append((re.sub(r'\(\d+\)\s*$', '', str(nm)).strip() or '线路%d' % (len(res) + 1), got))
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


def _loose_items(html):
    """宽松兜底：只要卡片里有个形如 /dianying/12345 的链接就当一条。
    正式正则对 DOM 结构很挑（必须 a>img 相邻），壳里拿到的页面只要多一层
    span/div 就一条都匹配不上 —— 表现为"栏目里没有任何影片"。"""
    out, seen = [], set()
    for m in re.finditer(r'<a\b[^>]*?href="(/(?:dianying|dianshiju|zongyi|dongman)'
                         r'/\d{3,12})"[^>]*>(.{0,800}?)</a>', html or '', re.S):
        href, inner = m.group(1), m.group(2)
        vid = href.strip().lstrip('/').split('?')[0]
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
    if ITEM_SRC == 'ldjson':
        return _ld_items(html)
    out = _items_strict(html)
    if out:
        return out
    # 主正则一条都没匹配到：换宽松正则，再不行读 JSON-LD
    out = _loose_items(html)
    if out:
        return out
    try:
        return _ld_items(html)
    except Exception:
        return []


def _items_strict(html):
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


_TID_SET = [c for c, _ in CLASSES]


def _norm_tid(tid):
    """壳传过来的分类 id 不一定老实：可能是数字下标、空串、或带引号。
    对不上就退成第一个分类 —— 总比直接拼出 404 的 URL、页面空白好。"""
    t = str(tid or '').strip().strip('"\'')
    if t in _TID_SET:
        return t
    for i, c in enumerate(_TID_SET):
        if t == str(i + 1) or t == str(i):
            return c
    return _TID_SET[0] if _TID_SET else t


def _diag_page(html, pg, tid):
    """列表空的时候不返回空列表，而是回一条"诊断影片"，让人在电视上
    直接看见原因（网络失败 / 取到多少字节 / 服务端回的是什么）。"""
    tried = ' | '.join(_ATT[-3:]) if _ATT else '无'
    if not html:
        short = '网络失败'
        more = '取不到页面。尝试：%s' % tried
    elif len(html) < 2000:
        short = '页面异常%dB' % len(html)
        more = '只拿到 %d 字节：%s' % (len(html), _clean(html)[:100])
    else:
        short = '解析0条'
        more = ('页面 %d 字节但0条卡片。分类=%s；片段：%s'
                % (len(html), tid, _clean(html)[:100]))
    return {'page': pg, 'pagecount': 1, 'limit': 1, 'total': 1,
            'list': [{'vod_id': '__diag__',
                      'vod_name': '[诊断] ' + short,
                      'vod_pic': '',
                      'vod_remarks': more[:60]}]}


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
        if filter:
            out['filters'] = {}
        # 首页片单放进 'list'：影视仓/TVBox 有的版本不调 homeVideoContent，
        # 只认 homeContent 里的 list。以前这里只有分类，壳上首页就是一片空白，
        # 看着像"接口加载不出来"。
        try:
            _tid = CLASSES[0][0] if CLASSES else ''
            html = _raw(_url(PATH_LIST, tid=_tid, pg=PGBASE, pg0=PGBASE))
            items = _items(html, PGBASE)
            if items:
                out['list'] = items[:30]
            else:
                # 取数失败：栏目名后面挂个标记，进影视仓第一眼就能看见，
                # 不用点进去对着空白页猜
                out['class'] = [{'type_id': str(t), 'type_name': n + '·取数失败'}
                                for t, n in CLASSES]
                out['list'] = _diag_page(html, PGBASE, _tid)['list']
        except Exception as e:
            out['list'] = [{'vod_id': '__diag__',
                            'vod_name': '[诊断] 首页异常',
                            'vod_pic': '', 'vod_remarks': str(e)[:60]}]
        return out

    def homeVideoContent(self):
        # 老壳只调这个：和上面同一个来源，取不到就空着，不抛
        try:
            return {'list': self.homeContent(False).get('list') or []}
        except Exception:
            return {'list': []}

    def categoryContent(self, tid, pg, filter, extend):
        try:
            pg = int(pg or 1)
        except Exception:
            pg = 1
        if pg < 1:
            pg = 1
        tid = _norm_tid(tid)
        host = _host()
        # 同一份列表换几种写法都试一遍：手机壳里拿到的可能是跳转页/精简页，
        # 多给几条路，总比回去对着空白列表强
        cands = [_url(PATH_LIST, tid=tid, pg=pg, pg0=pg - 1 + PGBASE),
                 '%s/%s/0-0-0-0?page=%d' % (host, tid, pg),
                 '%s/%s?page=%d' % (host, tid, pg)]
        html, items = '', []
        for _u in cands:
            html = _raw(_u)
            items = _items(html, pg)
            if items:
                break
        if not items and pg == 1:
            # 第 1 页就空，基本不是"没这页"，是网络或解析出了问题：
            # 直接回一条诊断条目，别让人对着空白页面猜
            return _diag_page(html, pg, tid)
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
        html = _raw(_url(PATH_SEARCH, key=urllib.parse.quote(str(key)), pg=pg))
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
        if str(vid) == '__diag__':
            return {'list': [{
                'vod_id': '__diag__',
                'vod_name': '接口诊断',
                'vod_pic': '',
                'vod_content': ('取数尝试记录：\n%s\n\n最近一次异常：\n%s\n\n'
                                '如果这里显示"网络失败"，是手机到站点的连接没通'
                                '（DNS/TLS/被墙）；\n若显示"解析0条"，说明页面拿到了'
                                '但结构变了，需要改正则。'
                                % ('\n'.join(_ATT[-8:]) or '无记录',
                                   '\n'.join(_LAST[-2:]) or '无'))}]}
        html = _raw(_url(PATH_DETAIL, id=vid))
        # 这类站对详情页会偶发 reset、或直接回一张 404 页：认出来再取一次
        if not html or not re.search(r'decryptDict|og:title|<h1', html):
            html = _raw(_url(PATH_DETAIL, id=vid))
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
            # 播放地址不在页面里，只在 urlList 里给 sid，且是**多条线路**
            lines = _url_lines(html)
            if lines:
                froms, urls = [], []
                for lname, leps in lines[:6]:
                    froms.append(lname)
                    urls.append('#'.join('%s$%s@%s' % (t, sid, str(vid))
                                         for t, sid in leps))
                # 再挂一条"网页解析"兜底：某条线路换票失败时还能交壳去解详情页
                froms.append('网页解析')
                urls.append('立即播放$web@%s' % str(vid))
                pfrom, purl = '$$$'.join(froms), '$$$'.join(urls)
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
        # 集 id 形如 <sid>@<分类>/<数字>：sid 用来换票，path 用来拼详情页
        sid, path = (u.split('@', 1) + [''])[:2] if '@' in u else (u, '')
        det = _url(PATH_DETAIL, id=path) if path else _host() + '/'
        if sid == 'web':
            # 网页解析线路：交壳内 webview 解详情页
            return {'parse': 1, 'jx': 1, 'url': det, 'header': _headers(det)}
        if PLAY_KIND == 'source_post' and sid and not sid.startswith('http'):
            # 播放地址不在页面里：拿集 id 现换
            t = _post(_url(SRC_PATH), {'id': sid}).strip().strip('"')
            if t.startswith('http'):
                h = _headers(det)
                h['x-platform'] = 'web'
                h['X-Requested-With'] = 'XMLHttpRequest'
                return {'parse': 0, 'url': t, 'header': h}
        if sid.startswith('http') and re.search(r'\.(m3u8|mp4|flv)(\?|$)', sid, re.I):
            return {'parse': 0, 'url': sid, 'header': _headers()}
        # 换票失败别回空：交壳解析详情页，比转圈强
        return {'parse': 1, 'jx': 1, 'url': det, 'header': _headers(det)}


if __name__ == '__main__':
    s = Spider()
    s.init('')
    print('name  :', s.getName())
    print('home  :', len(s.homeContent(False).get('class') or []), '个分类')
    if CLASSES:
        print('cat   :', len(s.categoryContent(CLASSES[0][0], 1, False, {}).get('list') or []), '条')
    print('search:', len(s.searchContent('爱情', False, 1).get('list') or []), '条')
