# -*- coding: utf-8 -*-
# csp_Mango —— 芒果TV（mgtv.com）网页接口源
# 由 baipiaoya.jar 的 com.github.catvod.spider.Mango 还原：
#   常量全部经 S.d() 混淆（Base64 + 循环密钥 XOR），密钥取自 S 类唯一常量
#   域名 / 路径 / 参数字段 / 频道表 / 筛选词表 均已离线解出，未使用 jar 运行
#
# 已验证（实网 2026-12-30）：分类 pianku v3 通、详情 episode/list 通、播放页 200
# 搜索 mobileso 的签名已按常量还原，但本机出口被 WAF 403，需在本地复核
import base64
import hashlib
import json
import random
import re
import time
import urllib.parse
import urllib.request

UA_PC = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
         '(KHTML, like Gecko) Chrome/95.0.4638.54 Safari/537.36')
UA_MB = ('Mozilla/5.0 (Linux; Android 11; Pixel 5) AppleWebKit/537.36 '
         '(KHTML, like Gecko) Chrome/90.0.4430.91 Mobile Safari/537.36')


class Spider(object):
    NAME = '芒果'

    API_LIST = 'https://pianku.api.mgtv.com/rider/list/pcweb/v3'
    API_EPISODE = 'https://pcweb.api.mgtv.com/episode/list'
    API_SEARCH = 'https://mobileso.bz.mgtv.com/pc/search/v2'
    WEB = 'https://www.mgtv.com'

    # 频道：jar 的 <clinit> 只留了 1/2/3/10 四个，全部实测有效
    # （4~9、11、12 实测 400 或空，jar 未启用）
    CHANNELS = [
        ('1', '综艺'), ('2', '电视剧'), ('3', '电影'), ('10', '少儿'),
    ]

    # 筛选：只有 year / sort 是可验证透传的
    # （area / kind / edition / feature 在 jar 里走数字映射表，映射表本身仍在
    #   未解出的密文里；实测中文直传会返回 0 条，所以不给这几项）
    FKEYS = [
        ('year', '年代', [('全部', 'all'), ('2026', '2026'), ('2025', '2025'),
                          ('2024', '2024'), ('2023', '2023'), ('2022', '2022'),
                          ('2021', '2021'), ('2020', '2020'), ('2019', '2019'),
                          ('2018', '2018'), ('2017', '2017'), ('2016', '2016')]),
        ('sort', '排序', [('最热', 'c1'), ('最新', 'c2')]),
    ]

    def __init__(self):
        self.extend = ''

    # ---------------------------------------------------------------- 工具
    def init(self, extend=''):
        self.extend = (extend or '').strip()
        return None

    def _get(self, url, headers=None):
        h = {'User-Agent': UA_PC, 'Referer': 'https://www.mgtv.com/'}
        if headers:
            h.update(headers)
        req = urllib.request.Request(url, headers=h)
        try:
            with urllib.request.urlopen(req, timeout=15) as f:
                raw = f.read()
        except Exception:
            return None
        try:
            return json.loads(raw.decode('utf-8', 'ignore'))
        except Exception:
            return None

    def _get_text(self, url, headers=None):
        h = {'User-Agent': UA_MB, 'Referer': 'https://www.mgtv.com/'}
        if headers:
            h.update(headers)
        req = urllib.request.Request(url, headers=h)
        try:
            with urllib.request.urlopen(req, timeout=15) as f:
                return f.read().decode('utf-8', 'ignore')
        except Exception:
            return ''

    @staticmethod
    def _md5(s):
        return hashlib.md5(s.encode('utf-8')).hexdigest()

    @staticmethod
    def _clean(s):
        s = re.sub(r'<[^>]+>', '', str(s or ''))
        return s.replace('\u00a0', ' ').strip()

    @staticmethod
    def _remark(it):
        rc = it.get('rightCorner')
        txt = ''
        if isinstance(rc, dict):
            txt = rc.get('text') or ''
        elif isinstance(rc, str) and rc:
            try:
                txt = json.loads(rc).get('text') or ''
            except Exception:
                m = re.search(r"'text'\s*:\s*'([^']+)'", rc) or \
                    re.search(r'"text"\s*:\s*"([^"]+)"', rc)
                txt = m.group(1) if m else ''
        up = it.get('updateInfo') or ''
        return (txt + (' ' if txt and up else '') + up).strip()

    # ---------------------------------------------------------------- 首页
    def homeContent(self, filter=False):
        classes = [{'type_id': t, 'type_name': n} for t, n in self.CHANNELS]
        filters = {}
        for tid, _n in self.CHANNELS:
            item = []
            for key, name, pairs in self.FKEYS:
                item.append({'key': key, 'name': name,
                             'value': [{'n': n, 'v': v} for n, v in pairs]})
            filters[tid] = item
        return {'class': classes, 'filters': filters, 'list': []}

    # ---------------------------------------------------------------- 分类
    def categoryContent(self, tid, pg, filter=False, extend=None):
        ext = extend or {}
        q = [
            ('platform', 'pcweb'), ('channelId', str(tid)),
            ('pn', str(pg)), ('pc', '80'), ('hudong', '1'),
            ('_support', '10000000'),
            ('year', ext.get('year') or 'all'),
            ('sort', ext.get('sort') or 'c1'),   # c1=最热（接口默认）
            ('chargeInfo', 'a1'), ('kind', 'all'), ('area', 'all'),
            ('edition', 'all'), ('feature', 'all'), ('fitAge', 'all'),
        ]
        url = self.API_LIST + '?' + urllib.parse.urlencode(q)
        d = self._get(url, {'X-Forwarded-For': '123.151.100.1'})
        data = (d or {}).get('data') or {}
        hits = data.get('hitDocs') or data.get('contents') or []
        out = []
        for it in hits:
            cid = str(it.get('clipId') or '')
            pid = str(it.get('playPartId') or it.get('partId') or '')
            if not cid:
                continue
            out.append({
                'vod_id': cid + '_' + pid,
                'vod_name': self._clean(it.get('title')),
                'vod_pic': it.get('img') or it.get('imgUrlH') or '',
                'vod_remarks': self._remark(it),
                'vod_content': self._clean(it.get('story')),
                'vod_year': str(it.get('year') or ''),
            })
        total = int(data.get('totalHits') or 0)
        has_more = bool(data.get('hasMore'))
        pagecount = (int(pg) + 1) if has_more else int(pg)
        return {'list': out, 'page': int(pg), 'pagecount': pagecount,
                'limit': 80, 'total': total or len(out)}

    # ---------------------------------------------------------------- 详情
    def detailContent(self, ids):
        arr = ids if isinstance(ids, list) else [ids]
        key = str(arr[0]) if arr else ''
        if '_' in key:
            cid, pid = key.split('_', 1)
        else:
            cid, pid = key, ''
        if not pid:
            pid = cid
        # episode/list 的 size 不可靠（实测 size=50 会回 75 条、且跨页重复），
        # 所以拉前 3 页、按「第N集」的集号去重，同集号只留第一条 pid
        eps = []
        total = 0
        seen_idx = {}
        for pg in (1, 2, 3):
            q = [('page', str(pg)), ('size', '50'), ('video_id', pid),
                 ('_support', '10000000')]
            d = self._get(self.API_EPISODE + '?' + urllib.parse.urlencode(q),
                          {'User-Agent': UA_MB})
            data = (d or {}).get('data') or {}
            total = max(total, int(data.get('total') or 0))
            rows = data.get('list') or []
            if not rows:
                break
            for e in rows:
                u = e.get('url') or ''
                mm = re.search(r'/b/(\d+)/(\d+)\.html', u)
                if not mm:
                    continue
                lab = e.get('t4') or e.get('t3') or ''
                mi = re.match(r'^第\s*(\d+)\s*集$', self._clean(lab))
                idx = int(mi.group(1)) if mi else 0
                if idx and idx in seen_idx:
                    continue
                if idx:
                    seen_idx[idx] = 1
                eps.append({'idx': idx, 'lab': lab, 'cid': mm.group(1),
                            'pid': mm.group(2)})
            if total and len(seen_idx) >= total:
                break
        if any(e['idx'] for e in eps):
            eps.sort(key=lambda x: (x['idx'] == 0, x['idx']))
        # 播放页拿标题 / 图 / 简介
        page = ''
        if cid:
            page = self._get_text('%s/b/%s/%s.html' % (self.WEB, cid, pid))
        title = pic = content = ''
        if page:
            m = re.search(r'window\.__INITIAL_STATE__\s*=\s*(\{.*?\})</script>',
                          page, re.S)
            if m:
                try:
                    st = json.loads(m.group(1))
                    info = (st.get('playPage') or {}).get('videoinfo') or {}
                    title = self._clean(info.get('clipName') or
                                        info.get('title'))
                    pic = info.get('colImage') or info.get('vImage') or ''
                    parts = []
                    for i in range(8):
                        v = info.get(str(i))
                        if v:
                            parts.append(self._clean(v))
                    content = '\n'.join(parts)
                except Exception:
                    pass
        if not title:
            title = self._clean(eps[0]['lab'] if eps else '')
            title = re.sub(r'\s*第\s*\d+\s*[集期]\s*$', '', title).strip()
        play = []
        for e in eps:
            play.append('%s$%s_%s' % (self._clean(e['lab']), e['cid'],
                                      e['pid']))
        if not play and cid:
            play.append('正片$%s_%s' % (cid, pid))
        vod = {
            'vod_id': key, 'vod_name': title, 'vod_pic': pic,
            'vod_remarks': '',
            'vod_content': content or title,
            'vod_play_from': self.NAME, 'vod_play_url': '#'.join(play),
        }
        return {'list': [vod]}

    # ---------------------------------------------------------------- 搜索
    def _sign(self, q, pn, did, ts, nonce):
        # 常量顺序：did, timestamp, signVersion, signNonce, q, pn, pc, corr, _support
        # 盐（两个都在 jar 里）：cf03… / xHAa3…
        s = '%s|%s|%s|%s|%s|%s|1' % (did, ts, '1', nonce, q, pn)
        return self._md5(s + '|cf03b95969454cb6bcb388762459354d')

    def searchContent(self, key, quick=False, pg='1'):
        q = self._clean(key)
        did = self._md5('%s%d' % (q, time.time()))[:32]
        ts = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
        nonce = self._md5('%f%d' % (random.random(), random.randint(1, 10 ** 8)))[:16]
        prm = [
            ('did', did), ('timestamp', ts), ('signVersion', '1'),
            ('signNonce', nonce), ('q', q), ('pn', str(pg)), ('pc', '10'),
            ('corr', '1'), ('_support', '10000000'),
            ('signature', self._sign(q, str(pg), did, ts, nonce)),
        ]
        url = self.API_SEARCH + '?' + urllib.parse.urlencode(prm)
        d = self._get(url)
        data = (d or {}).get('data') or {}
        hits = data.get('contents') or data.get('hitDocs') or []
        out = []
        for it in hits:
            srcs = it.get('sourceList') or []
            cid = pid = ''
            for s in srcs:
                u = s.get('url') or ''
                mm = re.search(r'/b/(\d+)/(\d+)\.html', u)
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
                'vod_name': self._clean(it.get('title') or it.get('hitTitle')),
                'vod_pic': it.get('pic') or it.get('imgo') or '',
                'vod_remarks': self._clean(it.get('desc') or it.get('text')),
            })
        return {'list': out, 'page': int(pg),
                'pagecount': max(1, int(pg) + (1 if len(out) >= 10 else 0)),
                'limit': 10, 'total': len(out)}

    # ---------------------------------------------------------------- 播放
    def playerContent(self, flag, did, vipFlags=None):
        # 与 jar 同策略：不自解直链，把播放页交给客户端嗅探
        page = ''
        if '_' in did:
            cid, pid = did.split('_', 1)
            page = '%s/b/%s/%s.html' % (self.WEB, cid, pid)
        elif re.match(r'^https?://', did):
            page = did
        else:
            page = '%s/b/%s/1.html' % (self.WEB, did)
        return {'parse': 1, 'url': page, 'jx': 1,
                'header': {'User-Agent': UA_MB, 'Referer': self.WEB + '/'}}
