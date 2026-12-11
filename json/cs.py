# -*- coding: utf-8 -*-
# Experiment 2: ASCII only. No Chinese characters at all.
# If this one loads but Experiment 1 does not, the problem is the file encoding
# (your editor saved it as GBK/ANSI or added a BOM), not the code.
try:
    from base.spider import Spider as _BaseSpider
except Exception:
    _BaseSpider = object


class Spider(_BaseSpider):
    NAME = 'ascii probe'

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
        return {'class': [{'type_id': 't1', 'type_name': 'TestA'},
                          {'type_id': 't2', 'type_name': 'TestB'}],
                'filters': {},
                'list': [{'vod_id': '1', 'vod_name': 'ascii ok',
                          'vod_pic': '', 'vod_remarks': 'ok'}]}

    def homeVideoContent(self):
        return {'list': self.homeContent()['list']}

    def categoryContent(self, tid, pg='1', filter=True, extend=None):
        return {'list': [{'vod_id': '1', 'vod_name': 'cat %s page %s' % (tid, pg),
                          'vod_pic': '', 'vod_remarks': ''}],
                'page': 1, 'pagecount': 1, 'total': 1, 'limit': 1}

    def detailContent(self, ids):
        return {'list': []}

    def searchContent(self, key, quick=False, pg='1'):
        return {'list': []}

    def playerContent(self, flag, id, vipFlags=None):
        return {'parse': 0, 'url': ''}
