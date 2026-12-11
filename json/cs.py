# -*- coding: utf-8 -*-
# 最小加载测试（不联网、不依赖任何源）
# 用途：判断"影视仓到底能不能跑 py"。
#   能出画面（两个分类 + 一行文字）  ->  影视仓-没问题，问题在合并文件
#   还是转圈                        -> 影视仓这边没跑起来 py（配置/路径/python 组件）
try:
    from base.spider import Spider as _BaseSpider
except Exception:
    _BaseSpider = object


class Spider(_BaseSpider):
    NAME = '最小测试'

    def __init__(self):
        pass

    def init(self, extend=''):
        return None

    def getName(self):
        return self.NAME

    def isVideoFormat(self, url):
        return False

    def manualVideoCheck(self):
        return False

    def homeContent(self, filter=True):
        return {'class': [{'type_id': 't1', 'type_name': '测试分类A'},
                          {'type_id': 't2', 'type_name': '测试分类B'}],
                'filters': {},
                'list': [{'vod_id': '1',
                          'vod_name': '能出这一行 = py 跑通了',
                          'vod_pic': '', 'vod_remarks': 'ok'}]}

    def homeVideoContent(self):
        return {'list': self.homeContent()['list']}

    def categoryContent(self, tid, pg='1', filter=True, extend=None):
        return {'list': [{'vod_id': '1',
                          'vod_name': '分类 %s 第 %s 页' % (tid, pg),
                          'vod_pic': '', 'vod_remarks': ''}],
                'page': 1, 'pagecount': 1, 'total': 1, 'limit': 1}

    def detailContent(self, ids):
        return {'list': []}

    def searchContent(self, key, quick=False, pg='1'):
        return {'list': []}

    def playerContent(self, flag, id, vipFlags=None):
        return {'parse': 0, 'url': ''}
