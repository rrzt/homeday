# -*- coding: utf-8 -*-
# csp_Mango v2.1 —— 芒果TV（mgtv.com）网页接口源3
# 由 baipiaoya.jar 的 com.github.catvod.spider.Mango 还原：
#   常量全部经 S.d() 混淆（Base64 + 循环密钥 XOR），密钥取自 S 类唯一常量
#   域名 / 路径 / 参数字段 / 频道表 / 筛选词表 均已离线解出
#
# v2.1 相对 v1 的改动（定位依据见交付说明）：
#   1. 网络层只用壳注入的 requests(verify=False)，彻底不走 urllib 的 HTTPS
#      —— v1 的闪退是 urllib 的 TLS 握手在壳里崩在 native 层，try 抓不住
#   2. requests 请求失败直接返回空串，不再降级到 urllib
#      —— 降级会把同一条不稳定路径放回来；只有壳完全没有 requests 时才用 urllib
#   3. 六个接口方法各自 try 兜底，内部异常一律返回合法空结构
#   4. init 的 extend、categoryContent 的 pg 做类型收敛（v1 里对 dict 调 .strip()、
#      对空串调 int() 都会抛异常且无保护）
#   6. 播放改走 jar 同款解析接口（ParseHelper.resolve 的同源地址），
#      直接返回 m3u8 直链；芒果 CDN 拒绝「带 Referer」和「完整 Chrome UA」，
#      所以直链 header 只给短 UA 'Mozilla/5.0'
#   5. 详情只拉 2 页（实测 2 页已覆盖全部集数），单请求超时降到 8s，防 ANR
VERSION = 'v2.4'

import base64
import hashlib
import json
import random
import re
import time

try:
    import requests as _RQ
except Exception:
    _RQ = None

UA_PC = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
         '(KHTML, like Gecko) Chrome/95.0.4638.54 Safari/537.36')
UA_MB = ('Mozilla/5.0 (Linux; Android 11; Pixel 5) AppleWebKit/537.36 '
         '(KHTML, like Gecko) Chrome/90.0.4430.91 Mobile Safari/537.36')

_SAFE = frozenset('abcdefghijklmnopqrstuvwxyz'
                  'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_.~')


def _pct(s):
    out = []
    for b in str(s).encode('utf-8'):
        c = chr(b)
        out.append(c if c in _SAFE else '%%%02X' % b)
    return ''.join(out)


def _qs(pairs):
    return '&'.join(_pct(k) + '=' + _pct(v) for k, v in pairs)


class Spider(object):
    NAME = '芒果'
    VERSION = VERSION

    API_LIST = 'https://pianku.api.mgtv.com/rider/list/pcweb/v3'
    API_EPISODE = 'https://pcweb.api.mgtv.com/episode/list'
    API_SEARCH = 'https://mobileso.bz.mgtv.com/pc/search/v2'
    WEB = 'https://www.mgtv.com'

    # 频道：jar 的 <clinit> 只留了 1/2/3/10 四个，全部实测有效
    CHANNELS = [
        ('1', '综艺'), ('2', '电视剧'), ('3', '电影'), ('10', '少儿'),
    ]

    # 筛选：只有 year / sort 是可验证透传的
    # （area / kind / edition 在 jar 里走数字映射表，映射表仍在未解出的密文里，
    #   实测中文直传返回 0 条，故不提供）
    FKEYS = [
        ('year', '年代', [('全部', 'all'), ('2026', '2026'), ('2025', '2025'),
                          ('2024', '2024'), ('2023', '2023'), ('2022', '2022'),
                          ('2021', '2021'), ('2020', '2020'), ('2019', '2019'),
                          ('2018', '2018'), ('2017', '2017'), ('2016', '2016')]),
        ('sort', '排序', [('最热', 'c1'), ('最新', 'c2')]),
    ]

    def __init__(self):
        self.extend = ''

    def init(self, extend=''):
        try:
            self.extend = str(extend or '').strip()
        except Exception:
            self.extend = ''
        return None

    # ------------------------------------------------------------ 网络
    @staticmethod
    def _net(url, headers=None, timeout=10):
        h = {'User-Agent': UA_PC, 'Referer': 'https://www.mgtv.com/'}
        try:
            if headers:
                h.update(headers)
        except Exception:
            pass

        # 首选：壳注入的 requests，走壳自己的 TLS 栈
        if _RQ is not None:
            try:
                r = _RQ.get(url, headers=h, timeout=timeout, verify=False)
                if int(getattr(r, 'status_code', 0) or 0) == 200:
                    return r.text or ''
            except Exception:
                pass
            return ''   # 失败即空，不降级 urllib

        # 兜底：壳完全没有 requests 时才用 urllib（此时别无选择）
        try:
            import urllib.request as _ur
            ctx = None
            try:
                import ssl as _ssl
                ctx = _ssl._create_unverified_context()
            except Exception:
                ctx = None
            req = _ur.Request(url, headers=h)
            if ctx is not None:
                f = _ur.urlopen(req, timeout=timeout, context=ctx)
            else:
                f = _ur.urlopen(req, timeout=timeout)
            raw = f.read()
            f.close()
            if isinstance(raw, bytes):
                return raw.decode('utf-8', 'ignore')
            return raw or ''
        except Exception:
            return ''

    @classmethod
    def _json_of(cls, url, headers=None, timeout=10):
        t = cls._net(url, headers, timeout)
        if not t:
            return {}
        try:
            d = json.loads(t)
            return d if isinstance(d, dict) else {}
        except Exception:
            return {}

    @staticmethod
    def _md5(s):
        try:
            return hashlib.md5(str(s).encode('utf-8')).hexdigest()
        except Exception:
            return ''

    @staticmethod
    def _clean(s):
        s = str(s or '')
        try:
            s = re.sub(r'<[^>]+>', '', s)
        except Exception:
            pass
        return s.replace('\u00a0', ' ').strip()

    @classmethod
    def _remark(cls, it):
        txt = ''
        rc = it.get('rightCorner')
        if isinstance(rc, dict):
            txt = rc.get('text') or ''
        elif isinstance(rc, str) and rc:
            try:
                txt = (json.loads(rc) or {}).get('text') or ''
            except Exception:
                txt = ''
        up = it.get('updateInfo') or ''
        out = cls._clean(txt)
        if out and up:
            out += ' '
        return (out + cls._clean(up)).strip()

    # ------------------------------------------------------------ 首页
    def homeContent(self, filter=False):
        classes = [{'type_id': str(t), 'type_name': str(n)}
                   for t, n in self.CHANNELS]
        filters = {}
        try:
            for tid, _n in self.CHANNELS:
                item = []
                for key, name, pairs in self.FKEYS:
                    item.append({'key': key, 'name': name,
                                 'value': [{'n': n, 'v': v} for n, v in pairs]})
                filters[str(tid)] = item
        except Exception:
            filters = {}
        return {'class': classes, 'filters': filters, 'list': []}

    def homeVideoContent(self):
        return {'list': []}

    # ------------------------------------------------------------ 分类
    def categoryContent(self, tid, pg, filter=False, extend=None):
        try:
            pg_i = int(str(pg).strip() or 1)
        except Exception:
            pg_i = 1
        try:
            ext = extend if isinstance(extend, dict) else {}
        except Exception:
            ext = {}
        try:
            q = [
                ('platform', 'pcweb'), ('channelId', str(tid)),
                ('pn', str(pg_i)), ('pc', '80'), ('hudong', '1'),
                ('_support', '10000000'),
                ('year', ext.get('year') or 'all'),
                ('sort', ext.get('sort') or 'c1'),   # c1 = 接口默认（最热）
                ('chargeInfo', 'a1'), ('kind', 'all'), ('area', 'all'),
                ('edition', 'all'), ('feature', 'all'), ('fitAge', 'all'),
            ]
            d = self._json_of(self.API_LIST + '?' + _qs(q),
                              {'X-Forwarded-For': '123.151.100.1'})
            data = d.get('data') or {}
            if not isinstance(data, dict):
                data = {}
            hits = data.get('hitDocs') or data.get('contents') or []
            if not isinstance(hits, list):
                hits = []
            out = []
            for it in hits:
                if not isinstance(it, dict):
                    continue
                cid = str(it.get('clipId') or '')
                pid = str(it.get('playPartId') or it.get('partId') or '')
                if not cid:
                    continue
                out.append({
                    'vod_id': cid + '_' + pid,
                    'vod_name': self._clean(it.get('title')),
                    'vod_pic': str(it.get('img') or it.get('imgUrlH') or ''),
                    'vod_remarks': self._remark(it),
                    'vod_content': self._clean(it.get('story')),
                })
            try:
                total = int(data.get('totalHits') or 0)
            except Exception:
                total = 0
            has_more = data.get('hasMore')
            if isinstance(has_more, str):
                has_more = has_more.lower() in ('1', 'true', 'yes')
            pagecount = pg_i + 1 if has_more else pg_i
            if pagecount < pg_i:
                pagecount = pg_i
            return {'list': out, 'page': pg_i, 'pagecount': pagecount,
                    'limit': 80, 'total': total if total > 0 else len(out)}
        except Exception:
            return {'list': [], 'page': pg_i, 'pagecount': pg_i,
                    'limit': 80, 'total': 0}

    # ------------------------------------------------------------ 详情
    def _ep_label(self, e):
        """集名：电影的 t4 是时长（91:34），剧集类的 t4 才是「第N集」"""
        t4 = self._clean(e.get('t4') or '')
        t3 = self._clean(e.get('t3') or '')
        t1 = self._clean(e.get('t1') or '')
        try:
            if t4 and re.match(r'^\d{1,3}:\d{2}(:\d{2})?$', t4):
                return '正片', 1                    # 时长 -> 单集电影
            mi = re.match(r'^第\s*(\d+)\s*集$', t4)
            if mi:
                return t4, int(mi.group(1))         # 剧集
        except Exception:
            pass
        if t4 and len(t4) <= 16:
            return t4, 0                            # 预告/花絮等
        if t1 and t1 not in ('0', '1') and not t1.isdigit():
            return t1, 0
        return (t3 or '正片')[:16], 0

    def detailContent(self, ids):
        try:
            arr = ids if isinstance(ids, list) else [ids]
            key = str(arr[0]) if arr else ''
            if '_' in key:
                cid, pid = key.split('_', 1)
            else:
                cid, pid = key, ''
            if not pid:
                pid = cid

            # episode/list 的 size 不可靠（实测 size=50 回 75 条且跨页重复），
            # 拉前 2 页按「第N集」集号去重即可覆盖全部集数
            eps = []
            total = 0
            seen = {}
            seen_pid = {}
            for p in (1, 2):
                q = [('page', str(p)), ('size', '50'), ('video_id', pid),
                     ('_support', '10000000')]
                d = self._json_of(self.API_EPISODE + '?' + _qs(q),
                                  {'User-Agent': UA_MB}, timeout=8)
                data = d.get('data') or {}
                if not isinstance(data, dict):
                    data = {}
                try:
                    total = max(total, int(data.get('total') or 0))
                except Exception:
                    pass
                rows = data.get('list') or []
                if not isinstance(rows, list) or not rows:
                    break
                for e in rows:
                    if not isinstance(e, dict):
                        continue
                    u = str(e.get('url') or '')
                    try:
                        mm = re.search(r'/b/(\d+)/(\d+)\.html', u)
                    except Exception:
                        mm = None
                    if not mm:
                        continue
                    lab, idx = self._ep_label(e)
                    pid_key = mm.group(2)
                    if pid_key in seen_pid:
                        continue
                    if idx and idx in seen:
                        continue
                    seen_pid[pid_key] = 1
                    if idx:
                        seen[idx] = 1
                    eps.append({'idx': idx, 'lab': lab,
                                'cid': mm.group(1), 'pid': mm.group(2)})
                if total and len(seen) >= total:
                    break
            if any(e['idx'] for e in eps):
                eps.sort(key=lambda x: (x['idx'] == 0, x['idx']))

            # 播放页取标题/图/简介（必须移动 UA 才有 __INITIAL_STATE__）
            page = ''
            if cid:
                page = self._net('%s/b/%s/%s.html' % (self.WEB, cid, pid),
                                 {'User-Agent': UA_MB}, timeout=8)
            title = ''
            pic = ''
            content = ''
            if page:
                try:
                    m = re.search(
                        r'window\.__INITIAL_STATE__\s*=\s*(\{.*?\})</script>',
                        page, re.S)
                    if m:
                        st = json.loads(m.group(1))
                        info = (st.get('playPage') or {}).get('videoinfo') or {}
                        if isinstance(info, dict):
                            title = self._clean(info.get('clipName') or
                                                info.get('title'))
                            pic = str(info.get('colImage') or
                                      info.get('vImage') or '')
                            parts = []
                            for i in range(8):
                                v = info.get(str(i))
                                if v:
                                    parts.append(self._clean(v))
                            content = '\n'.join(parts)
                except Exception:
                    pass
            if not title:
                title = eps[0]['lab'] if eps else ''
                try:
                    title = re.sub(r'\s*第\s*\d+\s*[集期]\s*$', '',
                                   title).strip()
                except Exception:
                    pass

            play = []
            for e in eps:
                play.append('%s$%s_%s' % (e['lab'], e['cid'], e['pid']))
            if not play:
                play.append('正片$%s_%s' % (cid, pid))
            vod = {
                'vod_id': key,
                'vod_name': title or key,
                'vod_pic': pic,
                'vod_remarks': '',
                'vod_content': content or title,
                'vod_play_from': self.NAME,
                'vod_play_url': '#'.join(play),
            }
            # 解析自检：把这条片子能不能拿到直链，直接写在内容简介末尾，
            # 方便在壳里一眼看到是哪一步断了（确认无误后可删掉这段）
            try:
                probe = self._resolve('%s/b/%s/%s.html' % (self.WEB, cid, pid))
                if probe:
                    mark = '直链 OK（%d 字符）' % len(probe)
                else:
                    mark = '直链失败（%s）' % (getattr(self, '_last_resolve', '?') or '?')
                vod['vod_content'] = (vod.get('vod_content') or '') + \
                    '\n\n[解析自检] ' + mark
            except Exception as e:
                vod['vod_content'] = (vod.get('vod_content') or '') + \
                    '\n\n[解析自检] 异常 ' + type(e).__name__

            return {'list': [vod]}
        except Exception:
            return {'list': []}

    # ------------------------------------------------------------ 搜索
    def _sign(self, q, pn, did, ts, nonce):
        # 常量顺序：did, timestamp, signVersion, signNonce, q, pn, pc, corr
        # 盐取自 jar：cf03b95969454cb6bcb388762459354d
        s = '%s|%s|%s|%s|%s|%s|1' % (did, ts, '1', nonce, q, pn)
        return self._md5(s + '|cf03b95969454cb6bcb388762459354d')

    def searchContent(self, key, quick=False, pg='1'):
        try:
            try:
                pg_i = int(str(pg).strip() or 1)
            except Exception:
                pg_i = 1
            q = self._clean(key)
            did = self._md5('%s%d' % (q, time.time()))[:32]
            ts = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
            nonce = self._md5('%f%d' % (random.random(),
                                        random.randint(1, 10 ** 8)))[:16]
            prm = [
                ('did', did), ('timestamp', ts), ('signVersion', '1'),
                ('signNonce', nonce), ('q', q), ('pn', str(pg_i)),
                ('pc', '10'), ('corr', '1'), ('_support', '10000000'),
                ('signature', self._sign(q, str(pg_i), did, ts, nonce)),
            ]
            d = self._json_of(self.API_SEARCH + '?' + _qs(prm))
            data = d.get('data') or {}
            if not isinstance(data, dict):
                data = {}
            hits = data.get('contents') or data.get('hitDocs') or []
            if not isinstance(hits, list):
                hits = []
            out = []
            for it in hits:
                if not isinstance(it, dict):
                    continue
                cid = ''
                pid = ''
                srcs = it.get('sourceList') or []
                if isinstance(srcs, list):
                    for s in srcs:
                        if not isinstance(s, dict):
                            continue
                        try:
                            mm = re.search(r'/b/(\d+)/(\d+)\.html',
                                           str(s.get('url') or ''))
                        except Exception:
                            mm = None
                        if mm:
                            cid, pid = mm.group(1), mm.group(2)
                            break
                if not cid:
                    cid = str(it.get('clipId') or '')
                    pid = str(it.get('playPartId') or '')
                if not cid:
                    continue
                out.append({
                    'vod_id': cid + '_' + pid,
                    'vod_name': self._clean(it.get('title') or
                                            it.get('hitTitle')),
                    'vod_pic': str(it.get('pic') or it.get('imgo') or ''),
                    'vod_remarks': self._clean(it.get('desc') or
                                               it.get('text')),
                })
            return {'list': out, 'page': pg_i,
                    'pagecount': pg_i + (1 if len(out) >= 10 else 0),
                    'limit': 10, 'total': len(out)}
        except Exception:
            return {'list': [], 'page': 1, 'pagecount': 1,
                    'limit': 10, 'total': 0}

    # ------------------------------------------------------------ 播放
    # 与 jar 的 ParseHelper.resolve() 完全同源：同一个第三方解析接口 + 同一个 key。
    # 芒果直链必须「不带 Referer」，带 Referer 会被 CDN 判 400。
    PARSE_API = 'https://niubi.69mini.com/api?key=a8aedfa1837e55e413d615246ee1af91&url='
    KEY = 'a8aedfa1837e55e413d615246ee1af91'

    def _page_of(self, did):
        did = str(did or '')
        if '://' in did:
            return did
        if '_' in did:
            cid, pid = did.split('_', 1)
            return '%s/b/%s/%s.html' % (self.WEB, cid, pid or '1')
        if did:
            return '%s/b/%s/1.html' % (self.WEB, did)
        return self.WEB

    def _resolve(self, page):
        """调 jar 同款解析接口。四种调用形态依次尝试，兼容各壳的 requests 封装：
           1) params + verify=False   2) params
           3) 手拼 URL + verify=False  4) 手拼 URL
        之所以要覆盖这么多种，是因为有的壳会对已编码的 URL 再做一次编码。
        """
        import json as _j
        base = 'https://niubi.69mini.com/api'
        hdr = {'User-Agent': 'Mozilla/5.0'}
        hand = base + '?key=' + self.KEY + '&url=' + _pct(page)
        tries = (
            (base, {'params': {'key': self.KEY, 'url': page}, 'verify': False}),
            (base, {'params': {'key': self.KEY, 'url': page}}),
            (hand, {'verify': False}),
            (hand, {}),
        )
        for _RQ2 in (self._rq(), None):
            if _RQ2 is None:
                break
            for url, kw in tries:
                try:
                    r = _RQ2.get(url, headers=hdr, timeout=12, **kw)
                    st = int(getattr(r, 'status_code', 0) or 0)
                    if st and st != 200:
                        continue
                    t = getattr(r, 'text', None)
                    if not t:
                        try:
                            t = r.content.decode('utf-8', 'ignore')
                        except Exception:
                            t = ''
                    if not t:
                        continue
                    d = _j.loads(t)
                    if str(d.get('code')) == '200':
                        u = str(d.get('url') or '')
                        if u.startswith('http'):
                            # 接口给的是 http 明文；Android 9+ 默认禁明文，
                            # 芒果 CDN 实测 https 同样可播，统一升到 https
                            if u.startswith('http://'):
                                u = 'https://' + u[7:]
                            self._last_resolve = 'ok'
                            return u
                except Exception as e:
                    self._last_resolve = '%s: %s' % (type(e).__name__, str(e)[:60])
                    continue
        if not getattr(self, '_last_resolve', ''):
            self._last_resolve = 'no-rq'
        return ''

    @staticmethod
    def _rq():
        return _RQ

    def playerContent(self, flag, did, vipFlags=None):
        try:
            page = self._page_of(did)
            direct = self._resolve(page)
            if direct:
                # parse=0 走直链（已升 https）。
                # 芒果 CDN 实测：带 Referer -> 400；完整 Chrome UA -> 400；
                # 短 UA 或不带 UA -> 200。所以这里只给短 UA。
                return {'parse': 0, 'url': direct, 'jx': 0,
                        'header': {'User-Agent': 'Mozilla/5.0'}}
            # 解析接口不可用时退化为「交客户端嗅探」，不再要求外部解析
            return {'parse': 1, 'url': page, 'jx': 0,
                    'header': {'User-Agent': UA_MB}}
        except Exception:
            return {'parse': 1, 'url': '', 'jx': 0, 'header': ''}
