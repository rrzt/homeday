# -*- coding: utf-8 -*-
"""壳环境最小自检源 —— 只回答一个问题：cs.py 这条链路本身通不通。

用法：把本文件内容整份覆盖到你的 cs.py（不要追加），刷新源。1
  * 主页出现「自检通过」这一个栏目  → 壳链路正常，问题在完整产物里，继续二分。
  * 主页仍然空白                    → 壳没加载到这个文件（缓存 / 路径 / 拷贝），
                                      和产物内容无关，先解决投递问题。

刻意做小：零 import 依赖（只用 json）、init 不联网、homeContent 纯本地、
无 f-string、无装饰器、方法签名与芒果一致。
"""

import json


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
        return json.dumps({'class': [
            {'type_id': 'selftest', 'type_name': '自检通过'},
        ]}, ensure_ascii=False)

    def homeVideoContent(self):
        return json.dumps({'list': []}, ensure_ascii=False)

    def categoryContent(self, tid, pg, filter=False, extend=None):
        return json.dumps({'list': [], 'page': 1, 'pagecount': 1,
                           'limit': 0, 'total': 0}, ensure_ascii=False)

    def searchContent(self, key, quick=False, pg='1'):
        return json.dumps({'list': []}, ensure_ascii=False)

    def detailContent(self, ids):
        return json.dumps({'list': []}, ensure_ascii=False)

    def playerContent(self, flag, did, vipFlags=None):
        return json.dumps({'parse': 0, 'url': ''}, ensure_ascii=False)
