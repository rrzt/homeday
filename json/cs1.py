# -*- coding: utf-8 -*-
"""壳环境最小自检源 v2 —— 只回答一个问题：cs.py 这条链路本身通不通。

v1 的错误：所有方法返回的是 json.dumps(...) 字符串。
影视仓的 py 接口约定是「直接返回 dict，壳自己序列化」。返回字符串时壳拿到的
是一段文本而不是对象，栏目就被吃掉了 —— 这正是主页空白的原因。
本版全部改为返回 dict，与芒果.py 完全同构。

用法：把本文件内容整份覆盖到你的 cs.py（不要追加），刷新源。
  * 主页出现「自检通过」 → 链路正常，直接用统一模板产物。
  * 主页仍空白          → 壳没加载到这份内容（缓存 / 路径 / 追加残留）。
"""


class Spider(object):
    def __init__(self):
        self.extend = ''

    def init(self, extend=''):
        try:
            self.extend = str(extend or '').strip()
        except Exception:
            self.extend = ''
        return None

    def getName(self):
        return '自检'

    def homeContent(self, filter=False):
        return {'class': [{'type_id': 'selftest', 'type_name': '自检通过'}],
                'filters': {}, 'list': []}

    def homeVideoContent(self):
        return {'list': []}

    def categoryContent(self, tid, pg, filter=False, extend=None):
        return {'list': [], 'page': int(pg or 1), 'pagecount': 1,
                'limit': 0, 'total': 0}

    def searchContent(self, key, quick=False, pg='1'):
        return {'list': []}

    def detailContent(self, ids):
        return {'list': []}

    def playerContent(self, flag, did, vipFlags=None):
        return {'parse': 0, 'url': '', 'header': ''}
