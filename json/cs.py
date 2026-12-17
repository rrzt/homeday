# -*- coding: utf-8 -*-
"""豆瓣榜单 —— 从 ok.jar 的 csp_Douban 抽出

来源：com.github.catvod.spider.Douban（ok.jar，1682 类里的一个）

它只有 17 个方法，其中对外入口只有 homeContent / categoryContent / init，
**没有** detailContent、searchContent、playerContent。也就是说 jar 里的
csp_Douban 本身就是个「榜单浏览源」：出卡片、点进去靠 has_linewatch
跳小程序或系统浏览器，从来不在壳子里播片。

本文件忠实还原它的能力，并补上壳端需要的详情/搜索：

  ✔ 榜单卡片：豆瓣实时热门电影/剧集、分类推荐、官方片单
  ✔ 详情资料：海报、评分、简介、导演、演员、上映日期
  ✔ 搜索：豆瓣小程序搜索，只保留 movie / tv 两类实体
  ✘ 播放：豆瓣只给资料不放片源，线路区留空

关于「不能播」：这不是 bug。留空 vod_play_from / vod_play_url 之后，
壳端会显示「暂无线路」，比返回 parse:1 让播放器一直转圈要清楚得多。
想真看片，请用采集源（maccms）搜同名，或在壳里配 parses。

接口：https://frodo.douban.com/rexxar/api/v2/
  apikey 0ac44ae016490db2204ce0a042db2916 是微信小程序内置的公开 key，
  Referer 也必须是小程序页，否则一律 403。
"""

import json
import re

try:
    import requests
except ImportError:
    requests = None

# 浏览型源标记：playcheck 见到它就把线路四项判 SKIP，不判 FAIL
NO_PLAY = True

API = 'https://frodo.douban.com/rexxar/api/v2'
APIKEY = '0ac44ae016490db2204ce0a042db2916'
REFERER = 'https://servicewechat.com/wx2f9b06c1de1ccfca/84/page-frame.html'
UA = ('Mozilla/5.0 (Windows NT 6.1; WOW64) AppleWebKit/537.36 (KHTML, like Gecko) '
      'Chrome/53.0.2785.143 Safari/537.36 MicroMessenger/7.0.20.1781(0x6700143B) '
      'NetType/WIFI MiniProgramEnv/Windows WindowsWechat/WMPF')

HEADERS = {
    'User-Agent': UA,
    'Referer': REFERER,
    'Accept': 'application/json',
    'Connection': 'Keep-Alive',
}

# 分类表：(壳端 type_id, 显示名, 路径, 附加参数)
# 前四个走推荐接口，后两个走官方片单接口，返回体字段名也不同，_fetch 里分流。
CLASSES = [
    ('hot_movie', '热门电影', 'movie/hot_gaia', {'sort': 'recommend', 'area': ''}),
    ('hot_tv', '热播剧集', 'tv/recommend', {'sort': 'recommend', 'tags': ''}),
    ('hot_anime', '热门动漫', 'tv/recommend', {'sort': 'recommend', 'tags': '动画'}),
    ('hot_show', '热门综艺', 'tv/recommend', {'sort': 'recommend', 'tags': '综艺'}),
    ('rank_movie', '电影榜单', 'subject_collection/movie_real_time_hotest/items', {}),
    ('rank_tv', '电视剧榜单', 'subject_collection/tv_real_time_hotest/items', {}),
]
CMAP = dict((k, (n, p, q)) for k, n, p, q in CLASSES)
PAGE = 20


def _get(path, params=None):
    p = dict(params or {})
    p['apikey'] = APIKEY
    url = '%s/%s' % (API.rstrip('/'), path.lstrip('/'))
    r = requests.get(url, params=p, headers=HEADERS, timeout=15)
    if r.status_code != 200:
        return {}
    try:
        return r.json()
    except Exception:
        return {}


def _pic(it):
    """海报：pic.large 最稳；片单接口只给 cover_url，且是 m/public 小图，
    换成 m_ratio_poster 才是竖版海报，否则卡片是横条。"""
    pic = it.get('pic')
    u = ''
    if isinstance(pic, dict):
        u = pic.get('large') or pic.get('normal') or pic.get('small') or ''
    elif isinstance(pic, str):
        u = pic
    if not u:
        u = it.get('cover_url') or ''
    return u.replace('/view/photo/m/public/', '/view/photo/m_ratio_poster/public/')


def _rating(it):
    rt = it.get('rating')
    if isinstance(rt, dict):
        v = rt.get('value')
        if isinstance(v, (int, float)) and v:
            return float(v)
    return 0.0


def _split_sub(it):
    """card_subtitle 形如「2026 / 西班牙 / 剧情 悬疑 / 导演 / 演员」"""
    parts = [x.strip() for x in str(it.get('card_subtitle') or '').split('/')]
    year = parts[0] if parts and re.match(r'^\d{4}$', parts[0]) else str(it.get('year') or '')
    area = parts[1] if len(parts) > 1 else ''
    genre = parts[2] if len(parts) > 2 else ''
    return year, area, genre


def _card(it):
    """三种返回体（hot_gaia / recommend / subject_collection）归一成一张卡。"""
    sid = str(it.get('id') or '')
    if not sid:
        return None
    year, area, genre = _split_sub(it)
    score = _rating(it)
    cm = it.get('comment')
    if isinstance(cm, dict):
        cm = cm.get('comment') or ''
    desc = str(cm or it.get('description') or '').strip()
    rank = it.get('rank')
    remark = ('★%.1f' % score) if score else ''
    if rank and isinstance(rank, int) and rank > 0:
        remark = ('No.%d %s' % (rank, remark)).strip()
    card = {
        'vod_id': sid,
        'vod_name': str(it.get('title') or '').strip(),
        'vod_pic': _pic(it),
        'vod_remarks': remark,
        'vod_year': year,
        'vod_area': area,
        'vod_content': desc,
    }
    if genre:
        card['vod_remarks'] = (card['vod_remarks'] + ' ' + genre).strip()
    if not card['vod_name']:
        return None
    return card


class Spider(object):
    def __init__(self):
        self.host = API
        self.extend = ''

    def init(self, extend=''):
        self.extend = extend or ''
        return None

    def getName(self):
        return '豆瓣榜单'

    def isVideoFormat(self, url):
        return False

    def manualVideoCheck(self):
        return False

    def destroy(self):
        return None

    def localProxy(self, param):
        return None

    # ---------------------------------------------------------------- 首页
    def homeContent(self, filter=False):
        classes = [{'type_id': k, 'type_name': n} for k, n, _, _ in CLASSES]
        return {'class': classes, 'filters': {}}

    def homeVideoContent(self):
        r = self.categoryContent('hot_movie', '1', False, {})
        return {'list': r.get('list') or []}

    # ---------------------------------------------------------------- 分类
    def categoryContent(self, tid, pg, filter=False, extend=None):
        tid = str(tid or 'hot_movie')
        if tid not in CMAP:
            tid = 'hot_movie'
        name, path, extra = CMAP[tid]
        try:
            page = max(1, int(pg))
        except Exception:
            page = 1
        start = (page - 1) * PAGE

        params = {'start': start, 'count': PAGE}
        params.update(extra)
        j = _get(path, params)

        # 片单接口把条目放在 subject_collection_items，其余放在 items
        raw = j.get('items')
        if raw is None:
            raw = j.get('subject_collection_items') or []
        lst = []
        for it in raw:
            if not isinstance(it, dict):
                continue
            c = _card(it)
            if c:
                lst.append(c)

        total = j.get('total')
        try:
            total = int(total or 0)
        except Exception:
            total = 0
        if total <= 0:
            total = start + len(lst) + (PAGE if len(lst) >= PAGE else 0)

        return {
            'list': lst,
            'page': page,
            'pagecount': max(1, (total + PAGE - 1) // PAGE),
            'limit': PAGE,
            'total': total,
        }

    # ---------------------------------------------------------------- 详情
    def detailContent(self, ids):
        vid = ids[0] if isinstance(ids, (list, tuple)) and ids else ids
        vid = str(vid or '').strip()
        if not re.match(r'^\d+$', vid):
            return {'list': []}
        j = _get('subject/%s' % vid, {})
        if not j or not j.get('title'):
            return {'list': []}

        title = str(j.get('title') or '')
        year, area, genre = _split_sub(j)
        genres = j.get('genres') or []
        countries = j.get('countries') or []
        directors = [x.get('name') for x in (j.get('directors') or []) if isinstance(x, dict)]
        actors = [x.get('name') for x in (j.get('actors') or []) if isinstance(x, dict)]
        score = _rating(j)
        intro = str(j.get('intro') or '').strip()
        pubdate = ' / '.join([str(x) for x in (j.get('pubdate') or [])][:2])

        tip = ('【说明】本条目来自豆瓣，只提供资料与榜单，不含片源。'
               '要看片请在壳里用采集源搜「%s」。\n\n' % title)
        body = '%s\n%s' % (intro, ('上映：' + pubdate) if pubdate else '')

        one = {
            'vod_id': vid,
            'vod_name': title,
            'vod_pic': _pic(j),
            'vod_year': year,
            'vod_area': ' / '.join([str(x) for x in countries[:2]]) or area,
            'vod_lang': ' / '.join([str(x) for x in (j.get('languages') or [])][:2]),
            'vod_remarks': ('★%.1f' % score) if score else '',
            'vod_actor': ','.join([str(x) for x in actors if x][:12]),
            'vod_director': ','.join([str(x) for x in directors if x][:3]),
            'vod_content': tip + body,
            'vod_type': ' / '.join([str(x) for x in (genres or ([genre] if genre else []))]),
            # 线路留空：豆瓣不放片源。留空壳端显示「暂无线路」，
            # 给 parse:1 会让播放器一直转圈，那是假绿。
            'vod_play_from': '',
            'vod_play_url': '',
        }
        return {'list': [one]}

    # ---------------------------------------------------------------- 搜索
    def searchContent(self, key, quick=False, pg='1'):
        key = str(key or '').strip()
        if not key:
            return {'list': []}
        j = _get('search/weixin', {'q': key, 'start': 0, 'count': 20})
        out, seen = [], set()
        for it in (j.get('items') or []):
            if not isinstance(it, dict):
                continue
            # 搜索结果混着片单(doulist_cards)、人物、日记。target.target_type
            # 在实际响应里是 None，判不了类型，只能看外层 layout：subject
            # 才是影视条目，其余一律跳过。
            if str(it.get('layout') or '') != 'subject':
                continue
            tgt = it.get('target')
            if not isinstance(tgt, dict):
                continue
            if not re.match(r'^\d+$', str(tgt.get('id') or '')):
                continue
            c = _card(tgt)
            if c and c['vod_id'] not in seen:
                seen.add(c['vod_id'])
                out.append(c)
        return {'list': out}

    # ---------------------------------------------------------------- 播放
    def playerContent(self, flag, pid, vipFlags=None):
        # 明确不播，而不是假装能解析
        return {'parse': 1, 'jx': 0, 'url': '', 'header': ''}


if __name__ == '__main__':
    s = Spider()
    s.init('')
    print('name  :', s.getName())
    h = s.homeContent(False)
    print('class :', len(h.get('class') or []), '个分类')
    for tid, nm in [('hot_movie', '热门电影'), ('hot_tv', '热播剧集'),
                    ('rank_movie', '电影榜单')]:
        c = s.categoryContent(tid, '1', False, {})
        lst = c.get('list') or []
        print('  %-6s %2d 条 total=%-5s 首条=%s %s'
              % (nm, len(lst), c.get('total'), (lst[0]['vod_name'] if lst else '-'),
                 (lst[0]['vod_remarks'] if lst else '')))
    d = s.detailContent(['37854570'])
    one = (d.get('list') or [{}])[0]
    print('detail:', one.get('vod_name'), '|', one.get('vod_year'), '|',
          (one.get('vod_actor') or '')[:30])
    se = s.searchContent('狂飙', False, 1)
    print('search:', len(se.get('list') or []), '条',
          (se.get('list') or [{}])[0].get('vod_name') if se.get('list') else '')
