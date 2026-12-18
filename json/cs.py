# -*- coding: utf-8 -*-
"""追番社（短剧）—— 从 macha.jar 的 csp_Zfs 抽出

jar 里 Zfs 继承 GateSpider，56 条常量，接口全在 zfs.601book.com。
它的结构比前面几个都干净：一个免注册登录拿 accessToken，然后搜索、
详情、直链 m3u8，**不需要签名、不需要网盘 cookie、不需要外部解析**。

  POST /api/fastApp/nologin/getOpenidByCode   随机 code 换 accessToken（免手机号）
  GET  /api/fastApp/drama/search              按关键词搜短剧
  GET  /api/fastApp/drama/getDrama            详情 + results.seriesList（每集一条直链）
  m3u8 直链                                    fastup-cdn-prod.601book.com/transcoded/...

几个实测结论（都影响实现）：

1. token 不绑定 code，随便一个 uuid 前 16 位就能换到，所以 init 里现取。
   换来的 accessToken 形如 `165119732_b924f553...`，memberType=7（游客）。
2. 接口**不支持分页**：page=1 和 page=2 返回同一批 26 条，pageSize 也不生效。
   所以分类页一次给完，pagecount 固定 1，别让壳端以为还能翻。
3. keyword 传空会 500，所以分类词必须非空 —— 正好 6 个分类就是 6 个热词。
4. 详情里 dramaObj 只是剧目介绍，**选集在 results.seriesList**（不是 dramaObj.seriesList），
   每集字段 seriesNum + url，url 就是带 auth_key 的 m3u8，约 30 分钟有效。
   因为 auth_key 会过期，detail 每次都要现打接口，不能缓存。
5. 播放走 parse:0 直连。jar 里还留了一条 QuarkApi 的兜底（'&accessCode='），
   实测直链能拉就先用直链，不碰网盘。
"""

import json
import random
import string

import requests

HOST = 'https://zfs.601book.com'
APPID = 'com.youmai.fan'
CHANNEL = '600002'
VERSION = '1.2.4'
UA = 'okhttp/4.11.0'

# jar 里 <clinit> 定的 6 个热词，就是首页的 6 个分类
CLASSES = ['穿越', '赘婿', '重生', '战神', '神医', '逆袭']
PAGE_SIZE = 20


def _rand(n=16):
    return ''.join(random.choice(string.ascii_lowercase + string.digits) for _ in range(n))


class Spider(object):
    def __init__(self):
        self.host = HOST
        self.token = ''
        self.extend = ''

    # ---------------------------------------------------------------- 基建
    def _headers(self, with_token=True):
        h = {
            'version': VERSION,
            'content-type': 'application/x-www-form-urlencoded',
            'user-agent': UA,
            'package_name': APPID,
            'channelNum': CHANNEL,
        }
        if with_token and self.token:
            h['access_token'] = self.token
        return h

    def _login(self):
        """免注册登录：随便给个 code 就发游客 token，不需要手机号"""
        form = {
            'code': _rand(16),
            'phoneOs': '1',
            'phoneBrand': 'OPPO_PGAM10_ANDROID_12',
            'appId': APPID,
            'channelNum': CHANNEL,
        }
        try:
            r = requests.post(HOST + '/api/fastApp/nologin/getOpenidByCode',
                              data=form, headers=self._headers(False), timeout=15)
            j = r.json()
        except Exception:
            return ''
        res = j.get('results') or {}
        sv = res.get('sessionVO') or res.get('sessionVo') or {}
        return str(sv.get('accessToken') or '')

    def _post(self, path, form):
        """带 token 的 POST；token 失效（code!=0）就重登一次再试"""
        if not self.token:
            self.token = self._login()
        for attempt in (0, 1):
            try:
                r = requests.post(HOST + path, data=form,
                                  headers=self._headers(True), timeout=20)
                j = r.json()
            except Exception:
                return {}
            if str(j.get('code')) == '0':
                return j.get('results') or {}
            if attempt == 0:
                self.token = self._login()
                if not self.token:
                    return {}
                continue
            return {}
        return {}

    def init(self, extend=''):
        self.extend = extend or ''
        self.token = self._login()
        return None

    def getName(self):
        return '追番社'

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
        return {
            'class': [{'type_id': k, 'type_name': k} for k in CLASSES],
            'filters': {},
        }

    def homeVideoContent(self):
        return {'list': (self.categoryContent(CLASSES[0], '1', False, {}).get('list') or [])}

    # ---------------------------------------------------------------- 分类
    def categoryContent(self, tid, pg, filter=False, extend=None):
        key = str(tid or '').strip() or CLASSES[0]
        try:
            page = max(1, int(pg))
        except Exception:
            page = 1
        # 接口不认分页（page=2 与 page=1 同结果），只有第一页给数据
        if page > 1:
            return {'list': [], 'page': page, 'pagecount': 1, 'limit': PAGE_SIZE, 'total': 0}
        res = self._post('/api/fastApp/drama/search',
                         {'keyword': key, 'page': 1, 'pageSize': PAGE_SIZE})
        raw = res.get('list') or []
        lst = []
        for it in raw:
            if not isinstance(it, dict):
                continue
            did = it.get('id')
            name = str(it.get('dramaName') or '').strip()
            if not did or not name:
                continue
            total = it.get('seriesNumAll') or 0
            upd = it.get('seriesNumUpdate') or 0
            remark = ''
            if total:
                remark = ('更新至%d集/共%d集' % (upd, total)) if upd and upd < total else ('共%d集' % total)
            lst.append({
                'vod_id': str(did),
                'vod_name': name,
                'vod_pic': str(it.get('dramaCover') or ''),
                'vod_remarks': remark,
                'vod_content': str(it.get('dramaIntroduce') or ''),
            })
        return {
            'list': lst,
            'page': 1,
            'pagecount': 1,
            'limit': PAGE_SIZE,
            'total': len(lst),
        }

    # ---------------------------------------------------------------- 详情
    def detailContent(self, ids):
        vid = ids[0] if isinstance(ids, (list, tuple)) and ids else ids
        vid = str(vid or '').strip()
        if not vid:
            return {'list': []}
        res = self._post('/api/fastApp/drama/getDrama', {'id': vid})
        d = res.get('dramaObj') or {}
        if not d:
            return {'list': []}
        # 选集在 results.seriesList，不是 dramaObj.seriesList —— 这点最容易写错
        series = res.get('seriesList') or []
        segs = []
        for s in series:
            if not isinstance(s, dict):
                continue
            u = str(s.get('url') or '').strip()
            if not u.startswith('http'):
                continue
            n = str(s.get('seriesNum') or len(segs) + 1)
            segs.append('第%s集$%s' % (n, u))
        name = str(d.get('dramaName') or '')
        total = d.get('seriesNumAll') or len(segs)
        one = {
            'vod_id': vid,
            'vod_name': name,
            'vod_pic': str(d.get('dramaCover') or ''),
            'vod_year': str(d.get('releaseDate') or '')[:4],
            'vod_remarks': ('共%s集' % total) if total else '',
            'vod_content': str(d.get('dramaIntroduce') or ''),
            'vod_type': '短剧',
            'vod_play_from': '追番社' if segs else '',
            'vod_play_url': '#'.join(segs),
        }
        return {'list': [one]}

    # ---------------------------------------------------------------- 搜索
    def searchContent(self, key, quick=False, pg='1'):
        key = str(key or '').strip()
        if not key:
            return {'list': []}
        res = self._post('/api/fastApp/drama/search',
                         {'keyword': key, 'page': 1, 'pageSize': PAGE_SIZE})
        out = []
        for it in (res.get('list') or []):
            if not isinstance(it, dict):
                continue
            did = it.get('id')
            name = str(it.get('dramaName') or '').strip()
            if not did or not name:
                continue
            total = it.get('seriesNumAll') or 0
            out.append({
                'vod_id': str(did),
                'vod_name': name,
                'vod_pic': str(it.get('dramaCover') or ''),
                'vod_remarks': ('共%d集' % total) if total else '',
                'vod_content': str(it.get('dramaIntroduce') or ''),
            })
        return {'list': out}

    # ---------------------------------------------------------------- 播放
    def playerContent(self, flag, pid, vipFlags=None):
        u = str(pid or '').strip()
        # 壳端可能把「第1集$地址」整段递进来
        if '$' in u:
            u = u.rsplit('$', 1)[-1].strip()
        if u.startswith('http'):
            return {
                'parse': 0,
                'jx': 0,
                'url': u,
                'header': {'User-Agent': UA},
            }
        return {'parse': 1, 'jx': 0, 'url': '', 'header': ''}


if __name__ == '__main__':
    s = Spider()
    s.init('')
    print('token:', (s.token[:24] + '...') if s.token else '(空)')
    h = s.homeContent(False)
    print('class:', len(h.get('class') or []), '个 ->',
          ' / '.join([c['type_name'] for c in h.get('class') or []]))
    for k in CLASSES[:3]:
        c = s.categoryContent(k, '1', False, {})
        l = c.get('list') or []
        print('  %-4s %2d 条 首条=%s %s' % (k, len(l), (l[0]['vod_name'][:22] if l else '-'),
                                            (l[0]['vod_remarks'] if l else '')))
    se = s.searchContent('战神', False, 1)
    print('search:', len(se.get('list') or []), '条')
    if se.get('list'):
        vid = se['list'][0]['vod_id']
        d = (s.detailContent([vid]).get('list') or [{}])[0]
        urls = str(d.get('vod_play_url') or '')
        n = len([x for x in urls.split('#') if x])
        print('detail:', d.get('vod_name'), '| 线路:', d.get('vod_play_from'), '| 集数:', n)
        if n:
            first = urls.split('#')[0]
            r = s.playerContent(d.get('vod_play_from'), first, None)
            print('play  :', r.get('parse'), str(r.get('url'))[:90])
