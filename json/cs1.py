# -*- coding: utf-8 -*-
"""Tencent  ——  tvtool 解析 JAR 还原器生成（0.20.0）

来源：baipiaoya.jar  Lcom/github/catvod/spider/Tencent;
站点类型：苹果CMS 协议（该类继承通用壳基类，采集逻辑在基类里，地址在密文常量中）
常量解密：2/3（密钥 Bpy#7f3a9c21e58d04b6）
base 地址：http://sspa8.top:8100/api.php?uid=cai&id=%E8%87%B3%E8%87%BB4k（来自 dex:crypto）

  - 分类/列表/详情为生成时联网实测结论，筛选条按苹果CMS 协议本身不带

这类源与「私有 JSON 接口源」不同：协议是公开的（ac=list / ac=detail），
字段也是标准 vod_*，所以不猜数组路径；只按实测确认的三件事生成。
改动优先看 SPEC，不用改下面的类。
"""

import json
import re

try:
    import requests as _RQ
except Exception:
    _RQ = None

VERSION = '0.20.0'

SPEC = {'api': {'base': 'http://sspa8.top:8100/api.php?uid=cai&id=%E8%87%B3%E8%87%BB4k',
         'from': 'dex:crypto',
         'sep': '&'},
 'classes': [['movie', '电影'],
             ['tv', '电视剧'],
             ['variety', '综艺'],
             ['cartoon', '动漫'],
             ['child', '少儿动画'],
             ['mini_series', '短剧'],
             ['doco', '纪录片']],
 'crypto': {'algo': 'base64+xor', 'const_hit': '2/3', 'key': 'Bpy#7f3a9c21e58d04b6'},
 'headers': {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, '
                           'like Gecko) Chrome/120.0 Safari/537.36'},
 'kind': 'maccms',
 'need_parse': True,
 'parse': {'from': 'dex:crypto',
           'key': 'a8aedfa1837e55e413d615246ee1af91',
           'param': 'url',
           'url': 'https://niubi.69mini.com/api'},
 'schema': 'tvtool.rev.spec/1',
 'source': {'class': 'Lcom/github/catvod/spider/Tencent;',
            'jar': 'baipiaoya.jar',
            'name': 'Tencent'},
 'todo': ['分类/列表/详情为生成时联网实测结论，筛选条按苹果CMS 协议本身不带'],
 'verified': {'class': True, 'detail': True, 'list': True, 'play': 'page'}}


class Spider(object):
    NAME = 'Tencent'
    VERSION = VERSION

    def __init__(self):
        self.extend = ''
        # 有些站的 ac=detail 不回 vod_name / vod_pic（实测这个站只回 10 个键），
        # 但列表里有。列表经过时把片名/图/备注记下来，详情缺什么就补什么，
        # 不额外发请求。壳重启后直接进详情时会缺，SPEC["todo"] 里已写明。
        self._cache = {}

    def init(self, extend=''):
        try:
            self.extend = str(extend or '').strip()
        except Exception:
            self.extend = ''
        return None

    # ---------------------------------------------------------------- 网络
    @staticmethod
    def _ua():
        return (SPEC.get('headers') or {}).get('User-Agent') or (
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
            '(KHTML, like Gecko) Chrome/120.0 Safari/537.36')

    @classmethod
    def _req(cls, params=None, timeout=None):
        """base + 参数。base 自带 `?` 就用 &，否则用 ?。"""
        api = SPEC.get('api') or {}
        base = str(api.get('base') or '')
        if not base:
            return ''
        sep = api.get('sep') or ('&' if '?' in base else '?')
        q = []
        for k, v in (params or {}).items():
            if v in (None, ''):
                continue
            q.append('%s=%s' % (k, v))
        url = base + (sep if q else '') + '&'.join(q)
        h = {'User-Agent': cls._ua(),
             'Accept-Encoding': 'identity'}
        if _RQ is not None:
            try:
                r = _RQ.get(url, headers=h, timeout=timeout or 12, verify=False)
                if int(getattr(r, 'status_code', 200) or 0) == 200:
                    return getattr(r, 'text', '') or ''
            except Exception:
                pass
        try:
            import urllib.request as _rq
            rq = _rq.Request(url, headers=h)
            return _rq.urlopen(rq, timeout=timeout or 12).read().decode('utf-8', 'ignore')
        except Exception:
            return ''

    @staticmethod
    def _j(text):
        try:
            return json.loads(text)
        except Exception:
            return {}

    @staticmethod
    def _clean(s):
        try:
            return re.sub(r'<[^>]+>', '', str(s or '')).replace('\u3000', ' ').strip()
        except Exception:
            return str(s or '')

    @classmethod
    def _rows(cls, d, key='list'):
        """苹果CMS 的列表永远是顶层 list；给了别的键就走一遍。"""
        arr = d.get(key) if isinstance(d, dict) else None
        if isinstance(arr, list):
            return arr
        if isinstance(d, dict):
            for v in d.values():
                if isinstance(v, list) and v and isinstance(v[0], dict):
                    return v
        return []

    @classmethod
    def _item(cls, it):
        if not isinstance(it, dict):
            return None
        vid = str(it.get('vod_id') or it.get('id') or '')
        if not vid:
            return None
        return {'vod_id': vid,
                'vod_name': cls._clean(it.get('vod_name')),
                'vod_pic': str(it.get('vod_pic') or ''),
                'vod_remarks': cls._clean(it.get('vod_remarks')),
                'vod_year': cls._clean(it.get('vod_year')),
                'vod_area': cls._clean(it.get('vod_area')),
                'vod_content': cls._clean(it.get('vod_content') or it.get('vod_blurb'))}

    def _remember(self, items):
        for it in (items or ()):
            try:
                vid = str(it.get('vod_id') or '')
                if vid:
                    self._cache[vid] = (it.get('vod_name') or '',
                                        it.get('vod_pic') or '',
                                        it.get('vod_remarks') or '')
            except Exception:
                continue
        return items

    # ---------------------------------------------------------------- 栏目
    def homeContent(self, filter=False):
        classes = []
        for c in (SPEC.get('classes') or []):
            try:
                classes.append({'type_id': str(c[0]), 'type_name': str(c[1])})
            except Exception:
                continue
        if not classes:
            # spec 没带分类（探测时接口没回 class），现场再要一次
            d = self._j(self._req({'ac': 'list'}))
            for c in (d.get('class') or []):
                if isinstance(c, dict) and c.get('type_id'):
                    classes.append({'type_id': str(c.get('type_id')),
                                    'type_name': self._clean(c.get('type_name'))})
        if not classes:
            classes = [{'type_id': 'movie', 'type_name': '电影'}]
        # 苹果CMS 协议本身不带筛选组（filterGroup 是私有接口才有的东西），
        # 硬造几行会让壳显示点了没反应的筛选项，所以这里给空。
        return {'class': classes, 'filters': {}, 'list': []}

    def homeVideoContent(self):
        try:
            first = (SPEC.get('classes') or [['movie']])[0][0]
            d = self._j(self._req({'ac': 'list', 't': str(first), 'pg': '1'}))
            out = [x for x in (self._item(i) for i in self._rows(d)) if x]
            self._remember(out)
            return {'list': out[:24]}
        except Exception:
            return {'list': []}

    # ---------------------------------------------------------------- 分类
    def categoryContent(self, tid, pg, filter=False, extend=None):
        try:
            try:
                p = int(str(pg).strip() or 1)
            except Exception:
                p = 1
            prm = {'ac': 'list', 't': str(tid or ''), 'pg': str(p)}
            if isinstance(extend, dict):
                for k, v in extend.items():
                    if v in (None, '', 'all'):
                        continue
                    prm[str(k)] = str(v)
            d = self._j(self._req(prm))
            arr = self._rows(d)
            out = [x for x in (self._item(i) for i in arr) if x]
            self._remember(out)
            total = 0
            try:
                total = int(d.get('total') or 0)
            except Exception:
                total = 0
            if total <= 0:
                total = len(out)
            # 苹果CMS 的 pagecount 常是假的（实测 9999），用「这页有没有满」判更实：
            # 有 12 条以上就认为还有下一页，空/不满就停。
            return {'list': out, 'page': p,
                    'pagecount': (p + 1) if len(out) >= 12 else p,
                    'limit': len(out) or 20, 'total': total}
        except Exception:
            return {'list': [], 'page': 1, 'pagecount': 1, 'limit': 20, 'total': 0}

    # ---------------------------------------------------------------- 详情
    def detailContent(self, ids):
        try:
            arr = ids if isinstance(ids, list) else [ids]
            key = str(arr[0]).strip() if arr else ''
            if not key:
                return {'list': []}
            d = self._j(self._req({'ac': 'detail', 'ids': key}))
            rows = self._rows(d)
            if not rows:
                return {'list': []}
            it = rows[0]
            out = self._item(it) or {'vod_id': key}
            out['type_name'] = self._clean(it.get('vod_class') or it.get('type_name'))
            out['vod_director'] = self._clean(it.get('vod_director'))
            out['vod_actor'] = self._clean(it.get('vod_actor'))
            out['vod_area'] = self._clean(it.get('vod_area'))
            out['vod_year'] = self._clean(it.get('vod_year'))
            out['vod_lang'] = self._clean(it.get('vod_lang'))
            out['vod_remarks'] = self._clean(it.get('vod_remarks'))
            out['vod_content'] = self._clean(it.get('vod_content') or it.get('vod_blurb'))
            # 苹果CMS 的 vod_play_from / vod_play_url 就是壳要的格式
            # （「线路名」与「第1集$地址#第2集$地址」用 $$$ 分隔），原样透传。
            # 详情不回片名/封面时，用列表经过时记下的补（同一部片按 vod_id 对上）
            c_name, c_pic, c_rem = self._cache.get(key) or ('', '', '')
            if not out.get('vod_name'):
                out['vod_name'] = c_name or key
            if not out.get('vod_pic'):
                out['vod_pic'] = c_pic
            if not out.get('vod_remarks'):
                out['vod_remarks'] = c_rem
            out['vod_play_from'] = str(it.get('vod_play_from') or '')
            out['vod_play_url'] = str(it.get('vod_play_url') or '')
            return {'list': [out]}
        except Exception:
            return {'list': []}

    # ---------------------------------------------------------------- 搜索
    def searchContent(self, key, quick=False, pg='1'):
        try:
            try:
                p = int(str(pg).strip() or 1)
            except Exception:
                p = 1
            q = self._clean(key)
            out = []
            for prm in ({'ac': 'detail', 'wd': q, 'pg': str(p)},
                        {'ac': 'list', 'wd': q, 'pg': str(p)}):
                d = self._j(self._req(prm))
                out = [x for x in (self._item(i) for i in self._rows(d)) if x]
                if out:
                    self._remember(out)
                    break
            return {'list': out, 'page': p,
                    'pagecount': (p + 1) if len(out) >= 12 else p,
                    'limit': len(out) or 20, 'total': len(out)}
        except Exception:
            return {'list': [], 'page': 1, 'pagecount': 1, 'limit': 20, 'total': 0}

    # ---------------------------------------------------------------- 播放
    @staticmethod
    def _parse_url(page):
        """把网页地址挂到解析接口上。四种拼法都留，兼容壳的二次编码。"""
        rs = SPEC.get('parse') or {}
        api = str(rs.get('url') or '')
        if not api:
            return ''
        try:
            import urllib.parse as _up
            q = _up.quote(str(page), safe='')
        except Exception:
            q = str(page)
        key = str(rs.get('key') or '')
        pname = str(rs.get('param') or 'url')
        sep = '&' if '?' in api else '?'
        if key:
            return api + sep + 'key=' + key + '&' + pname + '=' + q
        return api + sep + pname + '=' + q

    def playerContent(self, flag, id, vipFlags=None):
        try:
            url = str(id or '').strip()
            if not url:
                return {'parse': 0, 'playUrl': '', 'url': '', 'header': {}}
            ua = {'User-Agent': self._ua()}
            direct = ('.m3u8', '.mp4', '.flv')
            if url.lower().split('?')[0].endswith(direct) or not SPEC.get('need_parse'):
                return {'parse': 0, 'playUrl': '', 'url': url, 'header': ua}
            pu = self._parse_url(url)
            if not pu:
                # 没有解析接口就只能把网页交给壳，让它按内置规则处理
                return {'parse': 1, 'playUrl': '', 'url': url, 'header': ua}
            return {'parse': 1, 'playUrl': '', 'url': pu, 'header': ua}
        except Exception:
            return {'parse': 0, 'playUrl': '', 'url': str(id or ''), 'header': {}}
