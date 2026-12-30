# -*- coding: utf-8 -*-
# csp_Mango v2 -- Mango TV (mgtv.com) web-API spider for TVBox/\u5f71\u89c6\u4ed3
# Rebuilt from baipiaoya.jar / com.github.catvod.spider.Mango.
#
# v2 \u517c\u5bb9\u6027\u6539\u9020\uff08\u9488\u5bf9"\u52a0\u8f7d\u540e\u95ea\u9000"\uff09\uff1a
#   1. \u5168\u6587\u4ef6\u7eaf ASCII\uff0c\u4e2d\u6587\u4e00\u5f8b \\uXXXX \u8f6c\u4e49 \u2014\u2014 \u58f3\u6309 GBK/latin-1 \u8bfb\u4e5f\u4e0d\u4f1a SyntaxError
#   2. \u4e0d\u786c\u4f9d\u8d56 urllib.request\uff1a\u4f18\u5148\u7528\u58f3\u5185\u7f6e requests(verify=False)\uff0c
#      \u6ca1\u6709\u5219\u9000\u56de urllib + \u5173\u95ed\u8bc1\u4e66\u6821\u9a8c\uff0c\u4e24\u8005\u90fd\u62ff\u4e0d\u5230\u5c31\u8fd4\u56de\u7a7a\u4e32\u800c\u4e0d\u662f\u629b\u5f02\u5e38
#   3. \u516d\u4e2a\u63a5\u53e3\u65b9\u6cd5\u5404\u81ea try \u515c\u5e95\uff0c\u4efb\u4f55\u5185\u90e8\u5f02\u5e38\u90fd\u8fd4\u56de\u5408\u6cd5\u7a7a\u7ed3\u6784\uff0c\u7edd\u4e0d\u5192\u6ce1\u5230\u58f3
#   4. \u8be6\u60c5\u53ea\u62c9 2 \u9875\uff08\u5b9e\u6d4b 2 \u9875\u5373\u53ef\u8986\u76d6\u5168\u90e8\u96c6\u6570\uff09\uff0c\u5355\u8bf7\u6c42\u8d85\u65f6\u964d\u5230 10s
VERSION = 'v2'

try:
    import json as _json
except Exception:
    _json = None

try:
    import hashlib as _hashlib
except Exception:
    _hashlib = None

try:
    import re as _re
except Exception:
    _re = None

try:
    import time as _time
except Exception:
    _time = None

try:
    import random as _random
except Exception:
    _random = None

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
    NAME = '\u8292\u679c'
    VERSION = VERSION

    API_LIST = 'https://pianku.api.mgtv.com/rider/list/pcweb/v3'
    API_EPISODE = 'https://pcweb.api.mgtv.com/episode/list'
    API_SEARCH = 'https://mobileso.bz.mgtv.com/pc/search/v2'
    WEB = 'https://www.mgtv.com'

    CHANNELS = [
        ('1', '\u7efc\u827a'), ('2', '\u7535\u89c6\u5267'), ('3', '\u7535\u5f71'), ('10', '\u5c11\u513f'),
    ]

    FKEYS = [
        ('year', '\u5e74\u4ee3', [('\u5168\u90e8', 'all'), ('2026', '2026'), ('2025', '2025'),
                          ('2024', '2024'), ('2023', '2023'), ('2022', '2022'),
                          ('2021', '2021'), ('2020', '2020'), ('2019', '2019'),
                          ('2018', '2018'), ('2017', '2017'), ('2016', '2016')]),
        ('sort', '\u6392\u5e8f', [('\u6700\u70ed', 'c1'), ('\u6700\u65b0', 'c2')]),
    ]

    def __init__(self):
        self.extend = ''

    def init(self, extend=''):
        try:
            self.extend = str(extend or '').strip()
        except Exception:
            self.extend = ''
        return None

    # ------------------------------------------------------------ \u7f51\u7edc
    @staticmethod
    def _net(url, headers=None, timeout=10):
        h = {'User-Agent': UA_PC, 'Referer': 'https://www.mgtv.com/'}
        try:
            if headers:
                h.update(headers)
        except Exception:
            pass
        if _RQ is not None:
            try:
                r = _RQ.get(url, headers=h, timeout=timeout, verify=False)
                if int(r.status_code) == 200:
                    return r.text or ''
            except Exception:
                pass
        try:
            import urllib.request as _ur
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
    def _json(cls, url, headers=None, timeout=10):
        t = cls._net(url, headers, timeout)
        if not t or _json is None:
            return {}
        try:
            d = _json.loads(t)
            return d if isinstance(d, dict) else {}
        except Exception:
            return {}

    @staticmethod
    def _md5(s):
        if _hashlib is None:
            return ''
        try:
            return _hashlib.md5(str(s).encode('utf-8')).hexdigest()
        except Exception:
            return ''

    @staticmethod
    def _clean(s):
        s = str(s or '')
        if _re is not None:
            try:
                s = _re.sub(r'<[^>]+>', '', s)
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
            if _json is not None:
                try:
                    txt = (_json.loads(rc) or {}).get('text') or ''
                except Exception:
                    txt = ''
        up = it.get('updateInfo') or ''
        out = cls._clean(txt)
        if out and up:
            out += ' '
        return (out + cls._clean(up)).strip()

    # ------------------------------------------------------------ \u9996\u9875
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

    # ------------------------------------------------------------ \u5206\u7c7b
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
                ('sort', ext.get('sort') or 'c1'),
                ('chargeInfo', 'a1'), ('kind', 'all'), ('area', 'all'),
                ('edition', 'all'), ('feature', 'all'), ('fitAge', 'all'),
            ]
            d = self._json(self.API_LIST + '?' + _qs(q),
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

    # ------------------------------------------------------------ \u8be6\u60c5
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
            eps = []
            total = 0
            seen = {}
            for pg in (1, 2):
                q = [('page', str(pg)), ('size', '50'), ('video_id', pid),
                     ('_support', '10000000')]
                d = self._json(self.API_EPISODE + '?' + _qs(q),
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
                    mm = None
                    if _re is not None:
                        try:
                            mm = _re.search(r'/b/(\d+)/(\d+)\.html', u)
                        except Exception:
                            mm = None
                    if not mm:
                        continue
                    lab = e.get('t4') or e.get('t3') or ''
                    lab = self._clean(lab)
                    idx = 0
                    if _re is not None:
                        try:
                            mi = _re.match(r'^\u7b2c\s*(\d+)\s*\u96c6$', lab)
                            idx = int(mi.group(1)) if mi else 0
                        except Exception:
                            idx = 0
                    if idx and idx in seen:
                        continue
                    if idx:
                        seen[idx] = 1
                    eps.append({'idx': idx, 'lab': lab,
                                'cid': mm.group(1), 'pid': mm.group(2)})
                if total and len(seen) >= total:
                    break
            if any(e['idx'] for e in eps):
                eps.sort(key=lambda x: (x['idx'] == 0, x['idx']))

            page = ''
            if cid:
                page = self._net('%s/b/%s/%s.html' % (self.WEB, cid, pid),
                                 {'User-Agent': UA_MB}, timeout=8)
            title = ''
            pic = ''
            content = ''
            if page and _re is not None and _json is not None:
                try:
                    m = _re.search(
                        r'window\.__INITIAL_STATE__\s*=\s*(\{.*?\})</script>',
                        page, _re.S)
                    if m:
                        st = _json.loads(m.group(1))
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
                if _re is not None:
                    try:
                        title = _re.sub(
                            r'\s*\u7b2c\s*\d+\s*[\u96c6\u671f]\s*$', '',
                            title).strip()
                    except Exception:
                        pass
            play = []
            for e in eps:
                play.append('%s$%s_%s' % (e['lab'], e['cid'], e['pid']))
            if not play and cid:
                play.append('\u6b63\u7247$%s_%s' % (cid, pid))
            if not play:
                play.append('\u6b63\u7247$%s_%s' % (cid, pid))
            vod = {
                'vod_id': key,
                'vod_name': title or key,
                'vod_pic': pic,
                'vod_remarks': '',
                'vod_content': content or title,
                'vod_play_from': self.NAME,
                'vod_play_url': '#'.join(play),
            }
            return {'list': [vod]}
        except Exception:
            return {'list': []}

    # ------------------------------------------------------------ \u641c\u7d22
    def _sign(self, q, pn, did, ts, nonce):
        s = '%s|%s|%s|%s|%s|%s|1' % (did, ts, '1', nonce, q, pn)
        return self._md5(s + '|cf03b95969454cb6bcb388762459354d')

    def searchContent(self, key, quick=False, pg='1'):
        try:
            try:
                pg_i = int(str(pg).strip() or 1)
            except Exception:
                pg_i = 1
            q = self._clean(key)
            if _time is None or _random is None:
                return {'list': [], 'page': pg_i, 'pagecount': pg_i,
                        'limit': 10, 'total': 0}
            did = self._md5('%s%d' % (q, _time.time()))[:32]
            ts = _time.strftime('%Y-%m-%dT%H:%M:%SZ', _time.gmtime())
            nonce = self._md5('%f%d' % (_random.random(),
                                        _random.randint(1, 10 ** 8)))[:16]
            prm = [
                ('did', did), ('timestamp', ts), ('signVersion', '1'),
                ('signNonce', nonce), ('q', q), ('pn', str(pg_i)),
                ('pc', '10'), ('corr', '1'), ('_support', '10000000'),
                ('signature', self._sign(q, str(pg_i), did, ts, nonce)),
            ]
            d = self._json(self.API_SEARCH + '?' + _qs(prm))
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
                        u = str(s.get('url') or '')
                        if _re is None:
                            break
                        try:
                            mm = _re.search(r'/b/(\d+)/(\d+)\.html', u)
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

    # ------------------------------------------------------------ \u64ad\u653e
    def playerContent(self, flag, did, vipFlags=None):
        try:
            did = str(did or '')
            page = ''
            if '://' in did:
                page = did
            elif '_' in did:
                cid, pid = did.split('_', 1)
                page = '%s/b/%s/%s.html' % (self.WEB, cid, pid or '1')
            elif did:
                page = '%s/b/%s/1.html' % (self.WEB, did)
            else:
                page = self.WEB
            return {'parse': 1, 'url': page, 'jx': 1,
                    'header': {'User-Agent': UA_MB,
                               'Referer': 'https://www.mgtv.com/'}}
        except Exception:
            return {'parse': 0, 'url': '', 'jx': 0, 'header': ''}
