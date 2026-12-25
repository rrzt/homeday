# -*- coding: utf-8 -*-
# ======================================================================
# sx4k_ping.py —— 最小骨架源（不联网、不依赖任何第三方库）
# 用途：单独验证「影视仓 / TVBox 到底能不能加载这个 py 源」。
#   · 换上这个文件后能列出「★加载成功★」分类 → 壳和路径没问题，
#     那 sx4k_guest.py 加载不出来就是文件本身的问题，把报错发我。
#   · 换上也加载不出来 → 是放置路径 / api 写法 / 壳的 py 支持问题，
#     跟源代码无关。
# 配置示例（type 用 3）：
#   {"key":"ping","name":"PING自检","type":3,"api":"py://sx4k_ping.py"}
# ======================================================================

VERSION = '1.0'


class Spider(object):
    def __init__(self):
        pass

    def init(self, extend=''):
        return True

    def getName(self):
        return 'PING自检'

    def homeContent(self, filter=False):
        return {'class': [{'type_id': '1', 'type_name': '★加载成功★'}],
                'filters': {}}

    def homeVideoContent(self):
        return {'list': [self._one()]}

    def categoryContent(self, tid, pg='1', filter=False, extend=None):
        return {'list': [self._one()], 'page': 1, 'pagecount': 1,
                'limit': 1, 'total': 1}

    def searchContent(self, key, quick=False, pg='1'):
        return {'list': [self._one()], 'page': 1, 'pagecount': 1,
                'limit': 1, 'total': 1}

    def detailContent(self, ids):
        vid = ids[0] if isinstance(ids, (list, tuple)) and ids else ids
        return {'list': [{'vod_id': str(vid or '1'),
                          'vod_name': '加载成功-PING',
                          'vod_content': '看到这条说明 py 源被正常加载、'
                                         '首页/分类/搜索/详情都能走通。'
                                         '播放是空的，这是骨架源。',
                          'vod_play_from': '测试',
                          'vod_play_url': '第1集$ping'}]}

    def playerContent(self, flag, id, vipFlags=None):
        return {'parse': 0, 'url': '', 'error': '骨架源不提供播放'}

    def _one(self):
        return {'vod_id': '1', 'vod_name': '加载成功-PING', 'vod_pic': '',
                'vod_remarks': '能显示这条就说明 py 源加载正常'}
