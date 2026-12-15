# 网络自检源：只有一个目的 —— 在影视仓里看清楚「壳能不能取到这个站的网页」。
# 用法：导入后进「电影」栏目，屏幕上会出现一条影片，名字就是结果。
import re
import ssl
import urllib.request

URL = 'https://www.fofo33.com/dianying/0-0-0-0?page=1'
UA = ('Mozilla/5.0 (Linux; Android 12; SM-G991B) AppleWebKit/537.36 '
      '(KHTML, like Gecko) Chrome/122.0.0.0 Mobile Safari/537.36')


def _get(url, unverified=True):
    h = {'User-Agent': UA, 'Accept': 'text/html,*/*;q=0.8',
         'Accept-Language': 'zh-CN,zh;q=0.9', 'Accept-Encoding': 'identity'}
    req = urllib.request.Request(url, headers=h)
    kw = {}
    if unverified:
        try:
            kw['context'] = ssl._create_unverified_context()
        except Exception:
            kw = {}
    with urllib.request.urlopen(req, timeout=15, **kw) as r:
        return r.read()


class Spider(object):
    def __init__(self):
        pass

    def init(self, extend=''):
        pass

    def getName(self):
        return '网络自检(fofo33)'

    def homeContent(self, filter=False):
        return {'class': [{'type_id': 't', 'type_name': '点我-看结果'}]}

    def homeVideoContent(self):
        return {'list': []}

    def categoryContent(self, tid, pg, filter, extend):
        name, remark = '[空] 没走到请求', ''
        try:
            b, err = None, ''
            for i in range(3):
                try:
                    b = _get(URL)
                    break
                except Exception as e:
                    err = '%s: %s' % (type(e).__name__, str(e)[:100])
                    import time
                    time.sleep(0.8)
            if b is None:
                raise IOError(err)

            n = len(b)
            if b[:2] == b'\x1f\x8b':
                import gzip
                b = gzip.decompress(b)
                remark = 'gzip解压后 %d 字节' % len(b)
            txt = b.decode('utf-8', 'ignore')
            hits = len(re.findall(r'/(?:dianying|dianshiju|zongyi|dongman)/\d{3,12}', txt))
            name = '取到 %d 字节' % n
            remark = '卡片链接 %d 个；开头：%s' % (hits, re.sub(r'<[^>]+>', ' ', txt)[:80].strip())
        except Exception as e:
            name = '失败 %s' % type(e).__name__
            remark = str(e)[:120]
        return {'page': 1, 'pagecount': 1, 'limit': 1, 'total': 1,
                'list': [{'vod_id': 'x', 'vod_name': name, 'vod_pic': '',
                          'vod_remarks': remark}]}

    def detailContent(self, ids):
        return {'list': [{'vod_id': 'x', 'vod_name': '自检', 'vod_pic': '',
                          'vod_content': '看到「取到 XXXXX 字节」说明壳的取数是通的，'
                                         '问题在解析；看到「失败 XxxError」就是取数层。'}]}

    def searchContent(self, key, quick, pg='1'):
        return {'list': []}

    def playerContent(self, flag, id, vipFlags=None):
        return {'parse': 0, 'url': ''}
