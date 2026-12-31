# -*- coding: utf-8 -*-
"""Mango  ——  tvtool 解析 JAR 反混淆还原器生成（0.22.0）

来源：baipiaoya.jar  Lcom/github/catvod/spider/Mango;
常量解密：415/425（密钥 Bpy#7f3a9c21e58d04b6）
置信度：从 jar 还原：数组路径、集名、搜索签名；联网验过：分页

待核（生成时就标出来的，不是事后补的）：
  - 搜索签名按字典序 & k=v + salt 静态还原，未经联网验证
  - search 为静态还原，未经联网验证

栏目名取自 jar 字节码指令流里成对的「频道号+中文名」，并已逐个 channelId 实探有数据；改 SPEC["channels"] 可覆盖。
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

SPEC = {'schema': 'tvtool.rev.spec/1',
 'source': {'class': 'Lcom/github/catvod/spider/Mango;',
            'name': 'Mango',
            'jar': 'baipiaoya.jar'},
 'crypto': {'algo': 'base64+xor', 'key': 'Bpy#7f3a9c21e58d04b6', 'const_hit': '415/425'},
 'todo': ['搜索签名按字典序 & k=v + salt 静态还原，未经联网验证', 'search 为静态还原，未经联网验证'],
 'iface': {'list': {'url': 'https://pianku.api.mgtv.com/rider/list/pcweb/v3',
                    'params': [['platform', 'pcweb'],
                               ['channelId', 'all'],
                               ['pc', '80'],
                               ['hudong', '1'],
                               ['_support', '10000000'],
                               ['year', 'all'],
                               ['sort', 'c1'],
                               ['chargeInfo', 'a1'],
                               ['kind', 'all'],
                               ['area', 'all'],
                               ['edition', 'all'],
                               ['feature', 'all'],
                               ['fitAge', 'all']],
                    'from': 'dex+const-chain(probe)'},
           'detail': {'url': 'https://pcweb.api.mgtv.com/episode/list',
                      'params': [['page', '1'],
                                 ['size', '50'],
                                 ['video_id', ''],
                                 ['_support', '10000000']],
                      'from': 'dex+const-chain'},
           'search': {'url': 'https://mobileso.bz.mgtv.com/pc/search/v2',
                      'params': [],
                      'from': 'dex'},
           'web': 'https://www.mgtv.com',
           'others': ['https://pianku.api.mgtv.com',
                      'https://m.mgtv.com',
                      'https://pcweb.api.mgtv.com',
                      'https://www.mgtv.com',
                      'https://mobileso.bz.mgtv.com/pc/search/v2?',
                      'http://']},
 'resp': {'array': 'data.hitDocs',
          'map': {'id': 'playPartId',
                  'id2': 'clipId',
                  'name': 'title',
                  'pic': 'img',
                  'content': 'desc',
                  'remarks': 'updateInfo',
                  'year': 'year'},
          'from': {'array': 'dex',
                   'map': {'id': 'dex',
                           'id2': 'dex',
                           'name': 'dex',
                           'pic': 'dex',
                           'content': 'dex',
                           'remarks': 'dex',
                           'year': 'dex'},
                   'map_missing': ['content(desc)']},
          'seen_keys': ['clipId', 'playPartId', 'title', 'img', 'zhihuScore', 'year'],
          'extras': ['zhihuScore']},
 'paging': {'page': 'pn',
            'size': 'pc',
            'size_val': '80',
            'more': 'hasMore',
            'total': 'totalHits',
            'from': 'probe'},
 'channels': {'items': [['2', '电视剧'],
                        ['3', '电影'],
                        ['1', '综艺'],
                        ['50', '动漫'],
                        ['10', '少儿'],
                        ['51', '纪录片'],
                        ['115', '教育']],
              'from': 'probe+dex',
              'verified': True,
              'name_from': 'dex'},
 'filters': {'by_tid': {'2': [['chargeInfo',
                               '付费类型',
                               [['全部', 'all'], ['免费', 'b1'], ['vip', 'b2']]],
                              ['sort', '排序', [['全部', 'all'], ['最新', 'c1'], ['最热', 'c2']]],
                              ['year',
                               '年代',
                               [['全部', 'all'],
                                ['2026', '2026'],
                                ['2025', '2025'],
                                ['2024', '2024'],
                                ['2023', '2023'],
                                ['2022', '2022'],
                                ['2021', '2021'],
                                ['2020', '2020'],
                                ['2019', '2019']]],
                              ['kind',
                               '类型',
                               [['全部', 'a1'],
                                ['年代剧', '3116'],
                                ['爱情', '3094'],
                                ['都市', '3093'],
                                ['青春', '3003'],
                                ['奇幻', '3092'],
                                ['军旅', '3091'],
                                ['武侠', '3090'],
                                ['古装', '148'],
                                ['科幻', '3088'],
                                ['传奇', '3086'],
                                ['家庭', '3007'],
                                ['历史', '3085'],
                                ['仙侠', '3084'],
                                ['喜剧', '3005'],
                                ['革命', '3083'],
                                ['悬疑', '3002'],
                                ['民国', '3153'],
                                ['现实', '3082'],
                                ['乡村', '3010'],
                                ['权谋', '3080'],
                                ['商战', '3078'],
                                ['逆袭', '3077'],
                                ['神话', '3076']]]],
                        '3': [['chargeInfo',
                               '付费类型',
                               [['全部', 'all'], ['vip', 'b2'], ['免费', 'b1'], ['付费点播', 'b4']]],
                              ['sort',
                               '排序',
                               [['全部', 'all'], ['最热', 'c2'], ['最新', 'c1'], ['知乎高分', 'c4']]],
                              ['year',
                               '年代',
                               [['全部', 'all'],
                                ['2026', '2026'],
                                ['2025', '2025'],
                                ['2024', '2024'],
                                ['2023', '2023'],
                                ['2022', '2022'],
                                ['2021', '2021'],
                                ['2020', '2020'],
                                ['2019', '2019'],
                                ['2018', '2018'],
                                ['2017', '2017'],
                                ['2015', '2015'],
                                ['2014', '2014']]],
                              ['kind',
                               '类型',
                               [['全部', 'a1'],
                                ['经典', '3098'],
                                ['爱情', '175'],
                                ['喜剧', '176'],
                                ['青春', '39'],
                                ['奇幻', '3027'],
                                ['剧情', '3028'],
                                ['科幻', '178'],
                                ['动作', '177'],
                                ['励志', '34'],
                                ['古装', '35'],
                                ['犯罪', '3097'],
                                ['悬疑', '3029'],
                                ['冒险', '3099']]],
                              ['edition',
                               '版本',
                               [['全部', 'a1'], ['院线大片', '182'], ['独播影院', '183']]],
                              ['area', '地区', [['全部', 'a1'], ['内地', '27'], ['中国香港', '3036']]]],
                        '1': [['chargeInfo',
                               '付费类型',
                               [['全部', 'all'], ['vip', 'b2'], ['免费', 'b1'], ['VIP用券', 'b3']]],
                              ['sort', '排序', [['全部', 'all'], ['最新', 'c1'], ['最热', 'c2']]],
                              ['year',
                               '年代',
                               [['全部', 'all'],
                                ['2025', '2025'],
                                ['2024', '2024'],
                                ['2023', '2023'],
                                ['2022', '2022'],
                                ['2021', '2021'],
                                ['2020', '2020'],
                                ['2019', '2019'],
                                ['更早', '1989e']]],
                              ['kind',
                               '类型',
                               [['全部', 'a1'],
                                ['竞技', '174'],
                                ['音乐', '8'],
                                ['推理', '3075'],
                                ['生活', '9'],
                                ['情感', '7'],
                                ['旅游', '170'],
                                ['播客', '3157'],
                                ['文化', '3143'],
                                ['美食', '3011'],
                                ['语言', '3152'],
                                ['亲子', '179'],
                                ['游戏', '3144'],
                                ['演唱会', '4'],
                                ['表演', '180']]]],
                        '50': [['chargeInfo',
                                '付费类型',
                                [['全部', 'all'], ['vip', 'b2'], ['免费', 'b1'], ['付费点播', 'b4']]],
                               ['sort',
                                '排序',
                                [['全部', 'all'], ['最热', 'c2'], ['最新', 'c1'], ['知乎高分', 'c4']]],
                               ['year',
                                '年代',
                                [['全部', 'all'],
                                 ['2026', '2026'],
                                 ['2025', '2025'],
                                 ['2024', '2024'],
                                 ['2023', '2023'],
                                 ['2022', '2022'],
                                 ['2021', '2021'],
                                 ['2020', '2020'],
                                 ['2019', '2019'],
                                 ['2018', '2018'],
                                 ['2017', '2017'],
                                 ['2016', '2016'],
                                 ['2015', '2015'],
                                 ['2014', '2014'],
                                 ['2013', '2013'],
                                 ['2012', '2012'],
                                 ['2011', '2011'],
                                 ['2010', '2010'],
                                 ['2009', '2009'],
                                 ['2008', '2008'],
                                 ['2007', '2007'],
                                 ['2006', '2006'],
                                 ['2005', '2005'],
                                 ['2000-2009', '2009t2000'],
                                 ['90年代', '1990s']]],
                               ['kind',
                                '类型',
                                [['全部', 'a1'],
                                 ['经典', '71'],
                                 ['恋爱', '84'],
                                 ['冒险', '87'],
                                 ['魔法', '64'],
                                 ['青春', '63'],
                                 ['搞笑', '62'],
                                 ['玄幻', '3150'],
                                 ['武侠', '195'],
                                 ['科幻', '90'],
                                 ['悬疑', '3112']]]],
                        '10': [['chargeInfo',
                                '付费类型',
                                [['全部', 'all'], ['免费', 'b1'], ['vip', 'b2']]],
                               ['sort', '排序', [['全部', 'all'], ['最新', 'c1'], ['最热', 'c2']]],
                               ['year',
                                '年代',
                                [['全部', 'all'],
                                 ['2026', '2026'],
                                 ['2025', '2025'],
                                 ['2024', '2024'],
                                 ['2023', '2023'],
                                 ['2022', '2022'],
                                 ['2021', '2021'],
                                 ['2020', '2020'],
                                 ['2019', '2019']]],
                               ['kind',
                                '类型',
                                [['全部', 'a1'],
                                 ['科幻', '90'],
                                 ['儿歌', '184'],
                                 ['冒险', '87'],
                                 ['益智', '83'],
                                 ['机甲', '3104'],
                                 ['竞技', '88'],
                                 ['搞笑', '62'],
                                 ['励志', '194'],
                                 ['早教', '3101']]],
                               ['fitAge',
                                '适龄',
                                [['全部', 'a1'],
                                 ['7–10岁', '76'],
                                 ['0–3岁', '74'],
                                 ['4–6岁', '75'],
                                 ['11–14岁', '77']]]],
                        '51': [['chargeInfo',
                                '付费类型',
                                [['全部', 'all'], ['免费', 'b1'], ['vip', 'b2']]],
                               ['sort', '排序', [['全部', 'all'], ['最新', 'c1'], ['最热', 'c2']]],
                               ['year',
                                '年代',
                                [['全部', 'all'],
                                 ['2026', '2026'],
                                 ['2025', '2025'],
                                 ['2024', '2024'],
                                 ['2023', '2023'],
                                 ['2022', '2022'],
                                 ['2021', '2021'],
                                 ['2020', '2020'],
                                 ['2019', '2019'],
                                 ['2018', '2018'],
                                 ['2016', '2016'],
                                 ['2015', '2015']]],
                               ['kind',
                                '类型',
                                [['全部', 'a1'],
                                 ['运动', '104'],
                                 ['文化', '98'],
                                 ['励志', '99'],
                                 ['历史', '100'],
                                 ['生活', '97'],
                                 ['乡村', '3147'],
                                 ['职业', '3148'],
                                 ['青春', '3149'],
                                 ['旅游', '103'],
                                 ['科普', '3146'],
                                 ['军事', '101'],
                                 ['动物', '3026']]]],
                        '115': [['chargeInfo',
                                 '付费类型',
                                 [['全部', 'all'], ['免费', 'b1'], ['vip', 'b2'], ['付费', 'b4']]],
                                ['sort', '排序', [['全部', 'all'], ['最新', 'c1'], ['最热', 'c2']]],
                                ['year',
                                 '年代',
                                 [['全部', 'all'],
                                  ['2026', '2026'],
                                  ['2025', '2025'],
                                  ['2024', '2024'],
                                  ['2023', '2023'],
                                  ['2022', '2022'],
                                  ['2021', '2021'],
                                  ['2020', '2020'],
                                  ['2019', '2019'],
                                  ['2018', '2018'],
                                  ['2017', '2017'],
                                  ['2016', '2016']]],
                                ['kind',
                                 '类型',
                                 [['全部', 'a1'],
                                  ['公开课', '144'],
                                  ['幼儿', '134'],
                                  ['小学', '135'],
                                  ['初中', '136'],
                                  ['科普', '138'],
                                  ['兴趣', '139'],
                                  ['育儿', '140'],
                                  ['实用', '141'],
                                  ['外语', '143'],
                                  ['其他', '145']]]]},
             'keys': [['chargeInfo',
                       '付费类型',
                       [['全部', 'all'],
                        ['免费', 'b1'],
                        ['vip', 'b2'],
                        ['付费点播', 'b4'],
                        ['VIP用券', 'b3']]],
                      ['sort',
                       '排序',
                       [['全部', 'all'], ['最新', 'c1'], ['最热', 'c2'], ['知乎高分', 'c4']]],
                      ['year',
                       '年代',
                       [['全部', 'all'],
                        ['2026', '2026'],
                        ['2025', '2025'],
                        ['2024', '2024'],
                        ['2023', '2023'],
                        ['2022', '2022'],
                        ['2021', '2021'],
                        ['2020', '2020'],
                        ['2019', '2019'],
                        ['2018', '2018'],
                        ['2017', '2017'],
                        ['2016', '2016'],
                        ['2015', '2015'],
                        ['2014', '2014'],
                        ['2013', '2013'],
                        ['2012', '2012'],
                        ['2011', '2011'],
                        ['2010', '2010'],
                        ['2009', '2009'],
                        ['2008', '2008'],
                        ['2007', '2007'],
                        ['2006', '2006'],
                        ['2005', '2005'],
                        ['2000-2009', '2009t2000'],
                        ['90年代', '1990s'],
                        ['更早', '1989e']]],
                      ['kind',
                       '类型',
                       [['全部', 'a1'],
                        ['年代剧', '3116'],
                        ['爱情', '3094'],
                        ['都市', '3093'],
                        ['青春', '3003'],
                        ['奇幻', '3092'],
                        ['军旅', '3091'],
                        ['武侠', '3090'],
                        ['古装', '148'],
                        ['科幻', '3088'],
                        ['传奇', '3086'],
                        ['家庭', '3007'],
                        ['历史', '3085'],
                        ['仙侠', '3084'],
                        ['喜剧', '3005'],
                        ['革命', '3083'],
                        ['悬疑', '3002'],
                        ['民国', '3153'],
                        ['现实', '3082'],
                        ['乡村', '3010'],
                        ['权谋', '3080'],
                        ['商战', '3078'],
                        ['逆袭', '3077'],
                        ['神话', '3076'],
                        ['经典', '3098'],
                        ['爱情', '175'],
                        ['喜剧', '176'],
                        ['青春', '39'],
                        ['奇幻', '3027'],
                        ['剧情', '3028'],
                        ['科幻', '178'],
                        ['动作', '177'],
                        ['励志', '34'],
                        ['古装', '35'],
                        ['犯罪', '3097'],
                        ['悬疑', '3029'],
                        ['冒险', '3099'],
                        ['竞技', '174'],
                        ['音乐', '8'],
                        ['推理', '3075'],
                        ['生活', '9'],
                        ['情感', '7'],
                        ['旅游', '170'],
                        ['播客', '3157'],
                        ['文化', '3143'],
                        ['美食', '3011'],
                        ['语言', '3152'],
                        ['亲子', '179'],
                        ['游戏', '3144'],
                        ['演唱会', '4'],
                        ['表演', '180'],
                        ['经典', '71'],
                        ['恋爱', '84'],
                        ['冒险', '87'],
                        ['魔法', '64'],
                        ['青春', '63'],
                        ['搞笑', '62'],
                        ['玄幻', '3150'],
                        ['武侠', '195'],
                        ['科幻', '90'],
                        ['悬疑', '3112'],
                        ['儿歌', '184'],
                        ['益智', '83'],
                        ['机甲', '3104'],
                        ['竞技', '88'],
                        ['励志', '194'],
                        ['早教', '3101'],
                        ['运动', '104'],
                        ['文化', '98'],
                        ['励志', '99'],
                        ['历史', '100'],
                        ['生活', '97'],
                        ['乡村', '3147'],
                        ['职业', '3148'],
                        ['青春', '3149'],
                        ['旅游', '103'],
                        ['科普', '3146'],
                        ['军事', '101'],
                        ['动物', '3026'],
                        ['公开课', '144'],
                        ['幼儿', '134'],
                        ['小学', '135'],
                        ['初中', '136'],
                        ['科普', '138'],
                        ['兴趣', '139'],
                        ['育儿', '140'],
                        ['实用', '141'],
                        ['外语', '143'],
                        ['其他', '145']]],
                      ['edition', '版本', [['全部', 'a1'], ['院线大片', '182'], ['独播影院', '183']]],
                      ['area', '地区', [['全部', 'a1'], ['内地', '27'], ['中国香港', '3036']]],
                      ['fitAge',
                       '适龄',
                       [['全部', 'a1'],
                        ['7–10岁', '76'],
                        ['0–3岁', '74'],
                        ['4–6岁', '75'],
                        ['11–14岁', '77']]]],
             'from': 'dex',
             'verified': True},
 'meta_api': {'url': 'https://pcweb.api.mgtv.com/video/info',
              'params': [['vid', '{pid}'], ['cid', '{cid}']],
              'pick': 'data.info.detail'},
 'episode': {'label_regex': '第(\\d+)集',
             'single_regex': '^\\d+:\\d+$',
             'single_label': '正片',
             'from': 'dex'},
 'headers': {'User-Agent': 'Mozilla/5.0 (Linux; Android 11; Pixel 5) AppleWebKit/537.36 '
                           '(KHTML, like Gecko) Chrome/90.0.4430.91 Mobile Safari/537.36',
             'from': 'dex'},
 'resolve': {'api': 'https://niubi.69mini.com/api',
             'key': 'a8aedfa1837e55e413d615246ee1af91',
             'param': 'url',
             'from': 'dex:ParseHelper',
             'class': 'Lcom/github/catvod/spider/ParseHelper;'},
 'sign': {'algo': 'md5_sorted_kv_salt',
          'params': ['did',
                     'timestamp',
                     'signVersion',
                     'signNonce',
                     'q',
                     'pn',
                     'pc',
                     'corr',
                     '_support'],
          'salt': 'xHAa3YZflWLogZUOzl',
          'from': 'dex',
          'verified': False,
          'note': '静态还原，未联网自证（本机出口被目标路径拒绝）'}}

NAME = 'Mango'
VERSION = '0.22.0'


def _qs(s):
    """按 spec 的拼法把 dict 拼成 query（值做 urlencode，避免壳二次编码）。"""
    import urllib.parse as _up
    return _up.urlencode(s)


class Spider(object):
    NAME = NAME
    VERSION = VERSION

    def __init__(self):
        self.extend = ''
        self._last_resolve = ''

    def init(self, extend=''):
        try:
            self.extend = str(extend or '').strip()
        except Exception:
            self.extend = ''
        return None

    # ---------------------------------------------------------------- 网络
    @staticmethod
    def _req(url, params=None, headers=None, timeout=10):
        h = {'User-Agent': (SPEC.get('headers') or {}).get('User-Agent')
             or 'Mozilla/5.0'}
        try:
            for k, v in (headers or {}).items():
                if v:
                    h[k] = v
        except Exception:
            pass
        if _RQ is not None:
            try:
                r = _RQ.get(url, params=params, headers=h, timeout=timeout,
                            verify=False)
                if int(getattr(r, 'status_code', 200) or 0) == 200:
                    return getattr(r, 'text', '') or ''
            except Exception:
                pass
        try:
            import urllib.request
            u = url
            if params:
                u = url + ('&' if '?' in url else '?') + _qs(params)
            rq = urllib.request.Request(u, headers=h)
            return urllib.request.urlopen(rq, timeout=timeout).read().decode('utf-8', 'ignore')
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

    @classmethod
    def _params(cls, extra=None):
        """spec 的参数表 + 覆盖值，拼成请求参数 dict。"""
        out = {}
        for k, v in (SPEC['iface']['list'].get('params') or []):
            out[k] = v
        for k, v in (extra or {}).items():
            out[k] = v
        return {k: str(v) for k, v in out.items() if v not in (None, '')}

    # ---------------------------------------------------------------- 栏目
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
            t = str(tid)
            if t == 'all':
                t = ((SPEC.get('channels') or {}).get('items') or [['1']])[0][0]
            try:
                p = int(str(pg).strip() or 1)
            except Exception:
                p = 1
            ext = extend if isinstance(extend, dict) else {}
            pg_key = ((SPEC.get('paging') or {}).get('page') or 'page')
            prm = self._params({'channelId': t, 'tid': t, 'pn': str(p),
                                'page': str(p), 'pg': str(p)})
            for k, v in ext.items():
                if v not in (None, '') and v != 'all':
                    prm[str(k)] = str(v)
            url = SPEC['iface']['list'].get('url') or ''
            d = self._j(self._req(url, prm))
            arr = self._pick(d, (SPEC.get('resp') or {}).get('array') or '')
            if not isinstance(arr, list):
                arr = []
            f = (SPEC.get('resp') or {}).get('map') or {}
            out = []
            for it in arr:
                if not isinstance(it, dict):
                    continue
                vid = str(it.get(f.get('id') or '') or '')
                rid = str(it.get(f.get('id2') or '') or '')
                if not vid:
                    continue
                out.append({
                    'vod_id': (rid + '_' + vid) if (rid and rid != vid) else vid,
                    'vod_name': self._clean(it.get(f.get('name') or '')),
                    'vod_pic': str(it.get(f.get('pic') or '') or ''),
                    'vod_remarks': self._clean(it.get(f.get('remarks') or '')),
                    'vod_content': self._clean(it.get(f.get('content') or '')),
                })
            more = self._pick(d, 'data.' + ((SPEC.get('paging') or {}).get('more') or ''))
            total = self._pick(d, 'data.' + ((SPEC.get('paging') or {}).get('total') or ''))
            try:
                total = int(total or 0)
            except Exception:
                total = 0
            if isinstance(more, str):
                more = more.lower() in ('1', 'true', 'yes')
            pagecount = p + 1 if more else p
            return {'list': out, 'page': p, 'pagecount': pagecount,
                    'limit': len(out) or 20,
                    'total': total if total > 0 else len(out)}
        except Exception:
            return {'list': [], 'page': 1, 'pagecount': 1, 'limit': 20, 'total': 0}

    # ---------------------------------------------------------------- 详情
    def _ep_label(self, e):
        """集名：电影类接口的 t4 是时长（91:34），剧集的 t4 才是「第N集」。"""
        try:
            t4 = self._clean(e.get('t4') or '')
            t3 = self._clean(e.get('t3') or '')
            t1 = self._clean(e.get('t1') or '')
            single_re = (SPEC.get('episode') or {}).get('single_regex') or r'^\d{1,3}:\d{2}'
            label_re = (SPEC.get('episode') or {}).get('label_regex') or r'第\s*(\d+)\s*集'
            if t4 and re.match(single_re, t4):
                return (SPEC.get('episode') or {}).get('single_label') or '正片', 1
            mi = re.match(label_re, t4)
            if mi:
                try:
                    return t4, int(mi.group(1))
                except Exception:
                    return t4, 0
            if t4 and len(t4) <= 16:
                return t4, 0
            if t1 and t1 not in ('0', '1') and not t1.isdigit():
                return t1, 0
            return (t3 or '正片')[:16], 0
        except Exception:
            return '正片', 0

    # 播放条目数组的「像」判据：正片列表通常叫 list/episodes/eps/info；
    # 花絮/预告/推荐另有其名（short/trailer/recommend），必须排除。
    _EPS_GOOD = ('list', 'episodes', 'eps', 'info', 'playlist', 'urls')
    _EPS_BAD = ('short', 'trailer', 'recommend', 'relate', 'hot', 'banner',
                'history', 'like', 'guess')

    @classmethod
    def _find_eps(cls, obj):
        """在详情响应里找播放条目数组：先按字段名认，认不出再退回结构启发。"""
        cands = []

        def walk(node, key, d=0):
            if d > 6:
                return
            if isinstance(node, list) and node and isinstance(node[0], dict):
                good = [it for it in node[:300]
                        if isinstance(it, dict) and
                        str(it.get('url') or it.get('playUrl') or it.get('playurl') or '')]
                if good:
                    cands.append((str(key or '').lower(), good))
            elif isinstance(node, dict):
                for k, v in node.items():
                    walk(v, k, d + 1)
            elif isinstance(node, list):
                for v in node[:3]:
                    walk(v, key, d + 1)

        walk(obj, '', 0)
        if not cands:
            return []

        def score(item):
            key, rows = item
            sc = 0
            if key in cls._EPS_GOOD:
                sc += 100
            if key in cls._EPS_BAD:
                sc -= 100
            # 正片通常带集号/时长（t4），花絮多为长文案
            labeled = sum(1 for r in rows[:20]
                          if re.match(r'^\d{1,3}:\d{2}', str(r.get('t4') or ''))
                          or re.match(r'^第\s*\d+\s*集', str(r.get('t4') or '')))
            sc += min(labeled, 10)
            sc += min(len(rows), 5)
            return sc

        cands.sort(key=score, reverse=True)
        return cands[0][1]

    @classmethod
    def _dig(cls, obj, keys, depth=0):
        """在任意嵌套里按 key 名找第一个非空字符串值。"""
        if depth > 6 or obj is None:
            return ''
        if isinstance(obj, dict):
            for k in keys:
                v = obj.get(k)
                if isinstance(v, str) and v.strip():
                    return v.strip()
            for v in obj.values():
                r = cls._dig(v, keys, depth + 1)
                if r:
                    return r
        elif isinstance(obj, list):
            for v in obj[:6]:
                r = cls._dig(v, keys, depth + 1)
                if r:
                    return r
        return ''

    def _parse_meta(self, out):
        """把「类型：… / 地区：… / 年份：…」这几行抽成单列字段。

        芒果详情响应给的是整段拼串（类型/地区/[年份]/导演/演员/简介），壳的详情页
        却有独立的「年份/地区/类型」栏位，只给拼串那几个栏位是空的。这里就地解析，
        不额外发请求；抽不到就留空，宁缺不编。
        """
        try:
            for line in (out.get('content') or '').splitlines():
                m2 = re.match(r'^(\u7c7b\u578b|\u5730\u533a|\u5e74\u4efd)\s*[\uff1a:]\s*(.+)$',
                              line.strip())
                if not m2:
                    continue
                k, v = m2.group(1), m2.group(2).strip()
                if k == '\u7c7b\u578b' and not out.get('type'):
                    out['type'] = v
                elif k == '\u5730\u533a' and not out.get('area'):
                    out['area'] = v
                elif k == '\u5e74\u4efd' and not out.get('year'):
                    out['year'] = v
        except Exception:
            pass
        return out

    def _meta_of(self, d, cid, pid):
        """详情页的片名/图/简介：先看详情响应，再看播放页 HTML。"""
        out = {'title': '', 'pic': '', 'content': '',
               'type': '', 'area': '', 'year': ''}
        # 0) 站点元数据接口（known 表给的模板，如芒果 video/info?vid&cid）：
        #    一次请求就能拿到题材/地区/上映日期，比从简介拼串里抠准
        try:
            ma = SPEC.get('meta_api') or {}
            if ma.get('url') and pid:
                prm = {}
                for k, v in (ma.get('params') or []):
                    prm[k] = str(v).replace('{pid}', str(pid)).replace('{cid}', str(cid or pid))
                jj = self._j(self._req(ma.get('url'), prm))
                det = self._pick(jj, ma.get('pick') or 'data.info.detail')
                if isinstance(det, dict) and det:
                    out['type'] = self._clean(det.get('kind') or det.get('fstlvlType') or '')
                    out['area'] = self._clean(det.get('area') or '')
                    rt = str(det.get('releaseTime') or '')
                    out['year'] = (re.search(r'(19|20)\d{2}', rt).group(0)
                                   if re.search(r'(19|20)\d{2}', rt) else '')
                    out['title'] = self._clean(det.get('clipName') or det.get('plName') or '')
                    out['pic'] = str(det.get('clipImage') or det.get('plImage') or '')
                    out['content'] = self._clean(det.get('story') or '')
        except Exception:
            pass
        try:
            out['title'] = out['title'] or self._clean(self._dig(d, ('clipName', 'vodName', 'albumName', 'title', 'name')))
            out['pic'] = out['pic'] or str(self._dig(d, ('colImage', 'vImage', 'imgUrlH', 'img', 'pic', 'cover')) or '')
            out['content'] = out['content'] or self._clean(self._dig(d, ('story', 'desc', 'description', 'intro')))
        except Exception:
            pass
        # 简介也要：芒果的 info.desc 常是空，真正的「类型/地区/年份/导演/演员」
        # 只在播放页 __INITIAL_STATE__ 的 videoinfo["0".."7"] 里，缺哪项就去补哪项
        if out['title'] and out['pic'] and out['content']:
            return self._parse_meta(out)
        web = SPEC['iface'].get('web') or ''
        if not web or not cid:
            return self._parse_meta(out)
        try:
            html = self._req('%s/b/%s/%s.html' % (web, cid, pid or '1'),
                             headers={'User-Agent': (SPEC.get('headers') or {}).get('User-Agent') or 'Mozilla/5.0'})
        except Exception:
            return self._parse_meta(out)
        if not html:
            return self._parse_meta(out)
        try:
            m = re.search(r'window\.__INITIAL_STATE__\s*=\s*(\{.*?\})\s*</script>', html, re.S)
            if m:
                st = self._j(m.group(1))
                info = {}
                # videoinfo 常在 playPage 里（芒果就是 st["playPage"]["videoinfo"]），
                # 顶层与 playPage 都找一遍，别只看顶层
                for root in (st, st.get('playPage') or {}, st.get('data') or {}):
                    if not isinstance(root, dict):
                        continue
                    for k in ('videoinfo', 'videoInfo'):
                        if isinstance(root.get(k), dict):
                            info = root[k]
                            break
                    if info:
                        break
                if info:
                    out['title'] = out['title'] or self._clean(
                        info.get('clipName') or info.get('title') or '')
                    out['pic'] = out['pic'] or str(
                        info.get('colImage') or info.get('vImage') or '')
                    if not out['content']:
                        parts = [self._clean(info.get(str(i))) for i in range(8)]
                        out['content'] = '\n'.join([x for x in parts if x])
            if not out['title']:
                m2 = re.search(r'<meta[^>]+property=["\']og:title["\'][^>]+content=["\']([^"\']+)', html)
                if m2:
                    out['title'] = self._clean(m2.group(1))
            if not out['pic']:
                m3 = re.search(r'<meta[^>]+property=["\']og:image["\']+content=["\']([^"\']+)', html)
                if m3:
                    out['pic'] = m3.group(1)
        except Exception:
            pass
        return self._parse_meta(out)

    def detailContent(self, ids):
        try:
            arr = ids if isinstance(ids, list) else [ids]
            key = str(arr[0]) if arr else ''
            if '_' in key:
                cid, pid = key.split('_', 1)
            else:
                cid, pid = '', key
            if not pid:
                pid = cid
            di = SPEC['iface'].get('detail') or {}
            eps = []
            total = 0
            seen = {}
            seen_idx = {}
            if di.get('url') and pid:
                prm = {}
                for k, v in (di.get('params') or []):
                    prm[k] = v
                for k in list(prm.keys()):
                    if k.lower() in ('video_id', 'id', 'ids', 'vid', 'pid'):
                        prm[k] = pid
                if not any(k.lower() in ('video_id', 'id', 'ids', 'vid', 'pid')
                           for k in prm):
                    prm['id'] = pid
                for p in (1, 2):
                    for k in list(prm.keys()):
                        if k.lower() in ('page', 'pg', 'pn'):
                            prm[k] = str(p)
                    d = self._j(self._req(di.get('url'), prm))
                    try:
                        total = max(total, int(self._pick(d, 'data.total') or 0))
                    except Exception:
                        pass
                    for e in self._find_eps(d):
                        u = str(e.get('url') or e.get('playUrl') or '')
                        m = re.search(r'/b/(\d+)/(\d+)\.html', u)
                        ppid = m.group(2) if m else u
                        if not ppid or ppid in seen:
                            continue
                        lab, idx = self._ep_label(e)
                        # 集号也要去重：该站同一集会有多个片源/分段，只有 pid
                        # 去重会出「第1集」重复多次（v3.0 上机验证过的坑）
                        if idx and seen_idx.get(idx):
                            continue
                        seen[ppid] = 1
                        if idx:
                            seen_idx[idx] = 1
                        ecid = m.group(1) if m else cid
                        eps.append({'idx': idx, 'lab': lab, 'cid': ecid, 'pid': ppid})
                    # 单片判定：首页出现「正片」（t4 是时长）就停，别再去翻第二页
                    # —— 电影的第二页全是花絮/预告，会把「正片+2 个花絮」当 3 集，
                    # 花絮那两条解析接口拿不到直链（v3.0 上机验证过，只出正片）
                    if any(e['lab'] == ((SPEC.get('episode') or {}).get('single_label') or '正片')
                           for e in eps):
                        break
                    if not self._pick(d, 'data.list') or (total and len(eps) >= total):
                        break
            if any(e['idx'] for e in eps):
                eps.sort(key=lambda x: (x['idx'] == 0, x['idx']))
            play = ['%s$%s_%s' % (e['lab'], e['cid'], e['pid']) for e in eps]
            if not play:
                play = ['正片$%s_%s' % (cid or pid, pid)]
            meta = self._meta_of(d, cid, pid)
            title = meta.get('title') or ''
            if not title and eps:
                # 退一步：用首集名去掉「第N集/期」做片名，别把 id 当片名
                title = re.sub(r'\s*第\s*\d+\s*[集期]\s*$', '', eps[0]['lab'] or '').strip()
            vod = {
                'vod_id': key,
                'vod_name': title or key,
                'vod_pic': meta.get('pic') or '',
                'vod_remarks': '',
                'vod_content': meta.get('content') or title or '',
                'type_name': meta.get('type') or '',
                'vod_area': meta.get('area') or '',
                'vod_year': meta.get('year') or '',
                'vod_play_from': self.NAME,
                'vod_play_url': '#'.join(play),
            }
            vod['vod_content'] = (vod.get('vod_content') or '') + \
                '\n\n[' + NAME + ' ' + VERSION + ']'
            return {'list': [vod]}
        except Exception:
            return {'list': []}

    # ---------------------------------------------------------------- 搜索
    def _sign(self, q, pn, did, ts, nonce):
        """签名：按 spec 的规则（字典序 & k=v + salt 后 md5）。spec 没有就返回空。"""
        sg = SPEC.get('sign') or {}
        if not sg.get('algo'):
            return ''
        try:
            vals = {'q': q, 'pn': str(pn), 'did': did, 'timestamp': ts,
                    'signVersion': '1', 'signNonce': nonce, 'pc': '10',
                    'corr': '1', '_support': '10000000'}
            keys = sorted(sg.get('params') or list(vals.keys()))
            import urllib.parse as _up
            s = '&'.join(k + '=' + _up.quote(str(vals.get(k, '')), safe='')
                         for k in keys)
            salt = sg.get('salt') or ''
            return hashlib.md5((s + salt).encode('utf-8')).hexdigest()
        except Exception:
            return ''

    def searchContent(self, key, quick=False, pg='1'):
        try:
            si = SPEC['iface'].get('search') or {}
            if not si.get('url'):
                return {'list': [], 'page': 1, 'pagecount': 1, 'limit': 20, 'total': 0}
            try:
                p = int(str(pg).strip() or 1)
            except Exception:
                p = 1
            q = self._clean(key)
            did = hashlib.md5(('%s%d' % (q, time.time())).encode('utf-8')).hexdigest()
            ts = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
            nonce = hashlib.md5(('%f%d' % (random.random(),
                                           random.randint(1, 10 ** 8))).encode('utf-8')).hexdigest()[:16]
            prm = {'q': q, 'pn': str(p), 'pc': '10', 'did': did, 'timestamp': ts,
                   'signVersion': '1', 'signNonce': nonce, 'corr': '1',
                   '_support': '10000000'}
            sig = self._sign(q, p, did, ts, nonce)
            if sig:
                prm['signature'] = sig
            d = self._j(self._req(si.get('url'), prm))
            arr_path = (SPEC.get('resp') or {}).get('array') or ''
            arr = self._pick(d, arr_path)
            if not isinstance(arr, list):
                arr = self._pick(d, 'data.contents') or self._pick(d, 'data.list') or []
            f = (SPEC.get('resp') or {}).get('map') or {}
            out = []
            for it in arr:
                if not isinstance(it, dict):
                    continue
                vid = str(it.get(f.get('id') or '') or '')
                rid = str(it.get(f.get('id2') or '') or '')
                if not vid:
                    continue
                out.append({'vod_id': (rid + '_' + vid) if (rid and rid != vid) else vid,
                            'vod_name': self._clean(it.get(f.get('name') or '')),
                            'vod_pic': str(it.get(f.get('pic') or '') or ''),
                            'vod_remarks': '', 'vod_content': ''})
            return {'list': out, 'page': p, 'pagecount': p + 1 if out else p,
                    'limit': len(out) or 20, 'total': len(out)}
        except Exception:
            return {'list': [], 'page': 1, 'pagecount': 1, 'limit': 20, 'total': 0}

    # ---------------------------------------------------------------- 播放
    def _page_of(self, did):
        web = SPEC['iface'].get('web') or ''
        did = str(did or '')
        if '://' in did:
            return did
        if '_' in did:
            cid, pid = did.split('_', 1)
            return '%s/b/%s/%s.html' % (web, cid, pid or '1')
        if did:
            return '%s/b/%s/1.html' % (web, did)
        return web

    def _rq(self):
        return _RQ

    def _resolve(self, page):
        """调 jar 同款解析接口。四种调用形态依次试（兼容壳对 URL 二次编码）。"""
        rs = SPEC.get('resolve') or {}
        api = rs.get('api') or ''
        if not api:
            self._last_resolve = 'no-api'
            return ''
        key = rs.get('key') or ''
        pname = rs.get('param') or 'url'
        hdr = {'User-Agent': 'Mozilla/5.0'}
        import urllib.parse as _up
        hand = api + ('?' + _qs({'key': key, pname: page}) if key else '?' + _qs({pname: page}))
        tries = (
            (api, {'params': {'key': key, pname: page}, 'verify': False}),
            (api, {'params': {'key': key, pname: page}}),
            (hand, {'verify': False}),
            (hand, {}),
        )
        RQ = self._rq()
        for url, kw in tries:
            try:
                if RQ is None:
                    break
                r = RQ.get(url, headers=hdr, timeout=12, **kw)
                st = int(getattr(r, 'status_code', 0) or 0)
                if st and st != 200:
                    continue
                t = getattr(r, 'text', None) or ''
                if not t:
                    continue
                d = json.loads(t)
                if str(d.get('code')) == '200':
                    u = str(d.get('url') or '')
                    if u.startswith('http'):
                        self._last_resolve = 'ok'
                        return u
            except Exception as e:
                self._last_resolve = '%s: %s' % (type(e).__name__, str(e)[:60])
                continue
        if not self._last_resolve:
            self._last_resolve = 'fail'
        return ''

    def playerContent(self, flag, did, vipFlags=None):
        try:
            page = self._page_of(did)
            direct = self._resolve(page)
            if direct:
                return {'parse': 0, 'url': direct, 'jx': 0,
                        'header': {'User-Agent': 'Mozilla/5.0'}}
            return {'parse': 1, 'url': page, 'jx': 0,
                    'header': {'User-Agent': (SPEC.get('headers') or {}).get('User-Agent') or 'Mozilla/5.0'}}
        except Exception:
            return {'parse': 1, 'url': '', 'jx': 0, 'header': ''}
