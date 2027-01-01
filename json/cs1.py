# -*- coding: utf-8 -*-
"""FourkmpXSJ  ——  tvtool 解析 JAR 还原器生成（0.25.18）

来源：666.jar  Lcom/github/catvod/spider/FourkmpXSJ;
站点类型：HTML 正则爬虫（服务端渲染列表，正则抠字段；无 JSON 接口）
站点主域：https://4k-av.com

栏目 2 个：电视剧、电影
列表：第 1 页 /{id}/，翻页 {id}/page-{p}.html
切块：<div class="NTMitem
搜索：/s?u={q}
播放：详情页直取 m3u8 → parse=0

这份产物里没有任何站点专用的代码：切块分隔符、字段正则、分页模板、搜索模板全部是 SPEC 里的数据（由 dex 给主域 + 实网推导得出）。换一个同形态的站只改 SPEC，
不用改代码；改错了也只影响数据，不会把方法写坏。
"""

import hashlib
import json
import random
import re
import time

try:
    import requests as _RQ
except Exception:
    _RQ = None

SPEC = {'kind': 'html',
 'codec': 'html',
 'hosts': ['https://4k-av.com'],
 'headers': {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
                           '(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',
             'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8',
             'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
             'Sec-Ch-Ua': '"Google Chrome";v="131", "Chromium";v="131", "Not-A.Brand";v="24"',
             'Sec-Ch-Ua-Mobile': '?0',
             'Sec-Ch-Ua-Platform': '"Windows"',
             'Sec-Fetch-Dest': 'document',
             'Sec-Fetch-Mode': 'navigate',
             'Sec-Fetch-Site': 'same-origin',
             'Sec-Fetch-User': '?1',
             'Upgrade-Insecure-Requests': '1',
             'Connection': 'keep-alive',
             'Referer': 'https://4k-av.com/'},
 'channels': {'items': [['tv', '电视剧'], ['movie', '电影']]},
 'list': {'p1': '/{id}/', 'paged': '{id}/page-{p}.html', 'from': 'infer'},
 'search': {'path': '/s?u={q}', 'from': 'form'},
 'item': {'id': 'href="([^"]+)"',
          'name': '<h2[^>]*>(.*?)</h2>',
          'pic': '<img[^>]*\\bsrc="([^"]+)"',
          'remarks': '<label[^>]*>([^<]{2,24})</label>',
          'year': '<label[^>]*title="[^"]*年[^"]*"[^>]*>((?:19|20)\\d{2})</label>',
          'split': '<div class="NTMitem'},
 'detail': {'name': ['<h1[^>]*>(.*?)</h1>',
                     '<[^>]*class="[^"]*(?:MainTitle|title)[^"]*"[^>]*title="([^"]{2,60})"',
                     '<title>([^<]{2,80})</title>'],
            'pic': ['id="[^"]*poster[^"]*".{0,400}?<img[^>]*\\bsrc="([^"]+)"',
                    '<img[^>]*\\bsrc="([^"]+)"'],
            'content': ['name="description"[^>]*content="([^"]{10,400})"',
                        'class="[^"]*(?:cnline|desc|intro|summary)[^"]*"[^>]*>(.{10,600}?)</(?:p|div)>'],
            'year': ['(?:年份|年\\s*代|year)\\s*[：:]\\s*</?[^>]{0,20}>?\\s*([^<\\n]{1,30})'],
            'area': [],
            'type': [],
            'eps': '<a\\b[^>]{0,500}>[\\s\\S]{0,1500}?</a>',
            'eps_block': '<(ul|ol|div)[^>]*\\bid="[^"]*(?:rtlist|playlist|episode|eps|series|jilist)[^"]*"[^>]*>([\\s\\S]*?)</\\1>',
            'eps_label': '第(\\d+)集',
            'play': ['<source[^>]*\\bsrc="([^"]+)"',
                     '(https?://[^\\s"\\\']+\\.(?:m3u8|mp4|flv)[^\\s"\\\']*)'],
            'eps_item': '<li\\b[^>]*>([\\s\\S]*?)</li>',
            'eps_href': 'href="([^"]{1,300})"',
            'eps_title': 'title="([^"]{0,80})"'},
 'paging': {'maxpat': '(?:page|p|pg)[-_/=]?(\\d{1,4})', 'fallback': 17, 'trust_first': True},
 'play': {'mode': 'direct'},
 'todo': [],
 'source': {'name': 'FourkmpXSJ',
            'jar': '666.jar',
            'version': '0.25.18',
            'class': 'Lcom/github/catvod/spider/FourkmpXSJ;'},
 'schema': 'tvtool.rev.spec/1',
 'iface': {'web': ''}}

NAME = 'FourkmpXSJ'
VERSION = '0.25.18'



# ---------------------------------------------------------------- HTML 工具
HOST = ((SPEC.get('hosts') or [''])[0] or '').rstrip('/')

_SAFE = frozenset(b'0123456789abcdefghijklmnopqrstuvwxyz'
                  b'ABCDEFGHIJKLMNOPQRSTUVWXYZ-_.~')
_ENT = (('&nbsp;', ' '), ('&amp;', '&'), ('&quot;', '"'), ('&#39;', "'"),
        ('&lt;', '<'), ('&gt;', '>'), ('&#183;', '\u00b7'), ('&mdash;', '\u2014'),
        ('&hellip;', '\u2026'))
_RXC = {}


def _rx(pat):
    """编译缓存。正则写错不能让整个方法炸掉，返回 None 由调用方兜。"""
    if pat in _RXC:
        return _RXC[pat]
    try:
        c = re.compile(pat, re.S)
    except Exception:
        c = None
    _RXC[pat] = c
    return c


def _q(s):
    """URL 编码。手写而不用 urllib.parse，避免顶层 import 风险。
    必须按 ASCII 字节判白名单：str.isalnum() 对中文也返 True，
    用它把握索词原样塞进 URL，站点直接 403（Fourkmp 实测）。"""
    return ''.join(chr(b) if b in _SAFE else '%%%02X' % b
                   for b in str(s or '').encode('utf-8'))


def _txt(s):
    """去标签 + 还原实体 + 收空白。"""
    s = re.sub(r'<[^>]+>', '', str(s or ''))
    for a, b in _ENT:
        s = s.replace(a, b)
    return re.sub(r'\s+', ' ', s).strip()


def _abs(u):
    """相对链接补全。// 开头按 https，/ 开头挂主域，其余当相对路径。"""
    u = str(u or '').strip().replace('&amp;', '&')
    if not u or u.startswith('data:') or u.startswith('javascript:'):
        return ''
    if u.startswith('http'):
        return u
    if u.startswith('//'):
        return 'https:' + u
    if not u.startswith('/'):
        u = '/' + u.lstrip('./')
    return HOST + u


def _blk(html):
    """按 SPEC 里的分隔符切条目块。切到下一个块为止，不截到第一个 </div>——
    截 div 会把块内嵌套层里的 img 一起截掉，封面恒空（Fourkmp 实测）。"""
    pre = str((SPEC.get('item') or {}).get('split') or '')
    if not pre or not html:
        return []
    try:
        return re.split(re.escape(pre), html)[1:]
    except Exception:
        return []


def _f1(html, pat):
    """取第一个捕获组并清洗。pat 可以是单条，也可以是一串候选。"""
    if not pat:
        return ''
    cands = pat if isinstance(pat, (list, tuple)) else [pat]
    for p in cands:
        c = _rx(p)
        if c is None:
            continue
        m = c.search(html or '')
        if not m:
            continue
        v = _txt(m.group(1) if m.groups() else m.group(0))
        if v:
            return v
    return ''


def _rows(html):
    """块 → 条目 dict 列表。字段全按 SPEC['item'] 的正则取，缺项留空。"""
    it = SPEC.get('item') or {}
    out = []
    for seg in _blk(html):
        vid = _f1(seg, it.get('id'))
        if not vid:
            continue
        nm = _f1(seg, it.get('name'))
        if not nm:
            continue
        out.append({
            'vod_id': vid,
            'vod_name': nm,
            'vod_pic': _abs(_f1(seg, it.get('pic'))),
            'vod_remarks': _f1(seg, it.get('remarks')),
            'vod_year': _f1(seg, it.get('year')),
            'vod_content': '',
        })
    return out


def _maxpage(html):
    """本页页码链接里的最大页码。p1 报的数才是真页数，中途页会缩水。"""
    pg = SPEC.get('paging') or {}
    pat = pg.get('maxpat') or r'(?:page|p|pg)[-_/=]?(\d{1,4})'
    c = _rx(pat)
    if c is None:
        return 0
    best = 0
    for m in re.finditer(r'href="([^"]{1,200})"', html or ''):
        u = m.group(1)
        g = c.search(u)
        if not g:
            continue
        # 前面紧挨字母的不算分页页码（'...ep01' 里的 'p01' 会被误认成第 1 页）
        if g.start() > 0 and u[g.start() - 1].isalnum():
            continue
        try:
            n = int(g.group(1))
        except Exception:
            continue
        if 1 <= n <= 5000 and n > best:
            best = n
    return best
def _qs(s):
    """按 spec 的拼法把 dict 拼成 query（值做 urlencode，避免壳二次编码）。"""
    import urllib.parse as _up
    return _up.urlencode(s)


class Spider(object):
    NAME = NAME
    VERSION = VERSION

    def __init__(self):
        self.extend = ''
        self._pc = {}

    def init(self, extend=''):
        try:
            self.extend = str(extend or '').strip()
        except Exception:
            self.extend = ''
        return None

    # ---------------------------------------------------------------- 网络
    @staticmethod
    def _req(url, params=None, headers=None, timeout=15, referer=''):
        """取页面。头整份来自 SPEC（站点 WAF 按头像拦），不跟随 302。"""
        if not url:
            return ''
        if params:
            url = url + ('&' if '?' in url else '?') + _qs(params)
        h = {}
        for k, v in (SPEC.get('headers') or {}).items():
            if v:
                h[str(k)] = str(v)
        try:
            for k, v in (headers or {}).items():
                if v:
                    h[str(k)] = str(v)
        except Exception:
            pass
        if referer:
            h['Referer'] = str(referer)
        if _RQ is not None:
            try:
                r = _RQ.get(url, headers=h, timeout=timeout, verify=False,
                            allow_redirects=False)
                st = int(getattr(r, 'status_code', 0) or 0)
                if st == 200:
                    return getattr(r, 'text', '') or ''
            except Exception:
                pass
        try:
            import ssl
            import urllib.request
            ctx = ssl.create_default_context()
            ctx.check_hostname = False
            ctx.verify_mode = ssl.CERT_NONE

            class _NR(urllib.request.HTTPRedirectHandler):
                def redirect_request(self, rq, fp, code, msg, hd, newurl):
                    return None
            op = urllib.request.build_opener(
                _NR, urllib.request.HTTPSHandler(context=ctx))
            rq = urllib.request.Request(url, headers=h)
            rs = op.open(rq, timeout=timeout)
            if int(getattr(rs, 'status', 200) or 0) != 200:
                return ''
            raw = rs.read()
            for enc in ('utf-8', 'gb18030'):
                try:
                    return raw.decode(enc)
                except Exception:
                    continue
            return raw.decode('utf-8', 'ignore')
        except Exception:
            return ''

    @staticmethod
    def _j(text):
        try:
            return json.loads(text)
        except Exception:
            return {}

    @staticmethod
    def _pick(obj, path):
        cur = obj
        for seg in (path or '').split('.'):
            if not seg:
                continue
            if isinstance(cur, dict):
                cur = cur.get(seg)
            elif isinstance(cur, list) and seg.isdigit():
                i = int(seg)
                cur = cur[i] if i < len(cur) else None
            else:
                return None
        return cur

    @staticmethod
    def _clean(s):
        try:
            return re.sub(r'<[^>]+>', '', str(s or '')).replace('\u3000', ' ').strip()
        except Exception:
            return str(s or '')

    def homeContent(self, filter=False):
        try:
            ch = (SPEC.get('channels') or {}).get('items') or []
            classes = [{'type_id': str(t), 'type_name': str(n)} for t, n in ch]
            if not classes:
                classes = [{'type_id': 'all', 'type_name': '全部'}]
            filters = {}
            fd = SPEC.get('filters') or {}
            bt = fd.get('by_tid') or {}
            for tid, _n in (ch or [['all', '全部']]):
                # jar 里每个频道的筛选组不同（电视剧没有「地区」，电影才有点播和院线），
                # 所以按 type_id 各给一套；没定义的频道就是空列表，壳里不显示筛选条。
                keys = bt.get(str(tid)) or ([] if bt else (fd.get('keys') or []))
                item = []
                for key, name, vals in keys:
                    if not vals:
                        continue
                    item.append({'key': key, 'name': name,
                                 'value': [{'n': v[0], 'v': v[1]} for v in vals]})
                filters[str(tid)] = item
            return {'class': classes, 'filters': filters, 'list': []}
        except Exception:
            return {'class': [{'type_id': 'all', 'type_name': '全部'}],
                    'filters': {}, 'list': []}

    def homeVideoContent(self):
        return {'list': []}

    # ---------------------------------------------------------------- 分类
    def categoryContent(self, tid, pg, filter=False, extend=None):
        try:
            t = str(tid or '')
            ch = (SPEC.get('channels') or {}).get('items') or []
            if t in ('', 'all') and ch:
                t = str(ch[0][0])
            try:
                p = int(str(pg).strip() or 1)
            except Exception:
                p = 1
            if p < 1:
                p = 1
            L = SPEC.get('list') or {}
            if p <= 1:
                path = str(L.get('p1') or '/{id}/')
            else:
                path = str(L.get('paged') or '')
                if not path:
                    path = str(L.get('p1') or '/{id}/')
                path = path.replace('{p}', str(p))
            path = path.replace('{id}', t)
            html = self._req(_abs(path), referer=HOST + '/')
            lst = _rows(html)
            # 页数：第 1 页的页码条报的数最准，中途页会缩水，所以记住「本频道」
            # 见过的最大页码。必须按 tid 分开记 —— 各频道页数不同（4k-av 电影 34
            # 页、剧集 17 页），记成全局一个值会让剧集末端翻到空页。
            mp = _maxpage(html)
            fb = int((SPEC.get('paging') or {}).get('fallback') or 0)
            cur = max(mp, self._pc.get(t) or 0, p if lst else 0)
            if not cur and fb:
                cur = fb
            self._pc[t] = cur
            total_pg = p if not lst else cur
            return {'list': lst, 'page': p, 'pagecount': total_pg,
                    'limit': len(lst) or 24,
                    'total': total_pg * (len(lst) or 24)}
        except Exception:
            return {'list': [], 'page': 1, 'pagecount': 1, 'limit': 24, 'total': 0}

    def detailContent(self, ids=None):
        try:
            arr = ids if isinstance(ids, list) else [ids]
            key = str(arr[0] if arr else '')
            if not key:
                return {'list': []}
            url = key if key.startswith('http') else _abs(key)
            html = self._req(url, referer=HOST + '/')
            d = SPEC.get('detail') or {}
            name = _f1(html, d.get('name')) or ''
            if not name:
                name = _f1(html, r'<title[^>]*>([^<]{2,80})</title>')
            # 剧集页的 h1 是「片名 第N集」，把集号尾巴去掉才是片名。
            # 只去尾部，不动片名里本来就有的「第一季」这类词。
            name = re.sub(r'\s*(?:第\s*\d+\s*[集期话]|EP?\s*\d+)\s*$', '', name or '',
                          flags=re.I).strip() or name
            pic = _abs(_f1(html, d.get('pic')))
            content = _f1(html, d.get('content'))
            year = _f1(html, d.get('year'))
            area = _f1(html, d.get('area'))
            vtype = _f1(html, d.get('type'))

            # 选集：优先在选集容器里按「单个条目」切（当前集常是 <img> 没有 <a>，
            # 全页扫 <a> 会漏掉第 1 集，还会把导航链接当剧集）
            block = ''
            bex = d.get('eps_block')
            if bex:
                c0 = _rx(bex)
                m = c0.search(html) if c0 is not None else None
                if m:
                    block = m.group(m.lastindex or 1) or ''
            items = []
            iex = d.get('eps_item')
            if d.get('eps_block'):
                # SPEC 声明了选集容器，本页却没有 → 这一页没有剧集列表（电影页）。
                # 绝不能退回全页扫 <a>：那会把握索、标签、多语言切换全当剧集，
                # 4k-av 电影页实测能扫出 89 条假剧集。
                if block and iex:
                    c = _rx(iex)
                    if c is not None:
                        items = [m.group(1) for m in c.finditer(block)]
            else:
                c = _rx(d.get('eps') or r'<a\b[^>]{0,500}>[\s\S]{0,1500}?</a>')
                if c is not None:
                    items = [m.group(0) for m in c.finditer(html)]
            lab_pat = d.get('eps_label') or ''
            lc = _rx(lab_pat) if lab_pat else None
            hx = _rx(d.get('eps_href') or r'href="([^"]+)"')
            tx = _rx(d.get('eps_title') or r'title="([^"]{0,80})"')
            eps = []
            seen = {}
            for i, seg in enumerate(items, 1):
                href = ''
                if hx is not None:
                    m = hx.search(seg)
                    if m:
                        href = m.group(1)
                ttl = ''
                if tx is not None:
                    m = tx.search(seg)
                    if m:
                        ttl = _txt(m.group(1))
                idx = 0
                if lc is not None and ttl:
                    m = lc.search(ttl)
                    if m:
                        try:
                            idx = int(m.group(1))
                        except Exception:
                            idx = 0
                if not idx:
                    idx = i
                u = _abs(href) if href else url
                if not u or u in seen:
                    continue
                seen[u] = 1
                lab = ('第%d集' % idx) if idx else ('第%d集' % i)
                eps.append((idx, lab, u))
            if len(eps) > 1:
                eps.sort(key=lambda x: x[0])
            if eps:
                play = ['%s$%s' % (lab, u) for _i, lab, u in eps]
            else:
                play = ['正片$%s' % url]
            # 备注：多集给「更新至N集」，单片给画质；列表字段抓不到时从正文兜一次
            rem = ''
            if len(eps) > 1:
                rem = '更新至%d集' % eps[-1][0]
            else:
                rem = _f1(html, (SPEC.get('item') or {}).get('remarks'))
                if not rem:
                    rem = _f1(html, '(?:分辨率|清晰度|画质)[^:：]{0,6}[:：]\\s*([^<\\n]{2,30})')
            vod = {
                'vod_id': key,
                'vod_name': name or _txt(key),
                'vod_pic': pic,
                'vod_remarks': rem,
                'vod_content': (content or name or '') +
                               '\n\n[' + NAME + ' ' + VERSION + ']',
                'type_name': vtype,
                'vod_area': area,
                'vod_year': year,
                'vod_play_from': NAME,
                'vod_play_url': '#'.join(play),
            }
            return {'list': [vod]}
        except Exception:
            return {'list': []}

    # ---------------------------------------------------------------- 搜索
    def searchContent(self, key, quick=False, pg='1'):
        try:
            si = SPEC.get('search') or {}
            path = str(si.get('path') or '')
            if not path:
                return {'list': [], 'page': 1, 'pagecount': 1, 'limit': 24, 'total': 0}
            try:
                p = int(str(pg).strip() or 1)
            except Exception:
                p = 1
            u = path.replace('{q}', _q(_txt(key)))
            if p > 1:
                sep = '&' if '?' in u else '?'
                u = u + sep + 'page=' + str(p)
            html = self._req(_abs(u), referer=HOST + '/')
            lst = _rows(html)
            return {'list': lst, 'page': p,
                    'pagecount': (p + 1) if lst else p,
                    'limit': len(lst) or 24, 'total': len(lst)}
        except Exception:
            return {'list': [], 'page': 1, 'pagecount': 1, 'limit': 24, 'total': 0}

    # ---------------------------------------------------------------- 播放
    def _rq(self):
        return _RQ

    def playerContent(self, flag, did, vipFlags=None):
        """剧集值本身就是「该集的页面 URL」，进页面抓 <source>/m3u8 直链。
        抓不到才退回 parse=1 交壳 —— 抓到了却交壳，等于让用户在壳里多选一次解析。"""
        page = str(did or '')
        try:
            if page and not page.startswith('http'):
                page = _abs(page)
        except Exception:
            pass
        try:
            html = self._req(page, referer=HOST + '/') if page else ''
            pl = (SPEC.get('detail') or {}).get('play') or []
            u = _f1(html, pl) if pl else ''
            if u:
                u = u.replace('&amp;', '&')
                if u.startswith('//'):
                    u = 'https:' + u
                elif not u.startswith('http'):
                    u = _abs(u)
                if u:
                    return {'parse': 0, 'url': u, 'jx': 0,
                            'header': {'User-Agent': (SPEC.get('headers') or {}).get('User-Agent')
                                       or 'Mozilla/5.0',
                                       'Referer': HOST + '/'}}
        except Exception:
            pass
        return {'parse': 1, 'url': page, 'jx': 0,
                'header': {'User-Agent': (SPEC.get('headers') or {}).get('User-Agent')
                           or 'Mozilla/5.0'}}
