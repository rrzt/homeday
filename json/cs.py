# 【已验证 · s8 五项全通 100 分 2026-12-16 15:42】由 D 档向导生成于 2026-12-16 15:41
# 站点：https://dongpian20.com
# [自动] 签名实测命中：拼法 {m}\n{p}{q}\n{ts}\n{n} → SIGN_FIELDS=method,path+search,ts,nonce、SIGN_SEP='\n'、SIGN_ALGO=hmac-sha256、SIGN_MODE=header；已填升级 SIGN_* 7/5 项
# -*- coding: utf-8 -*-
# 接口形态：REST 分页目录（browse/catalog）（rest_catalog）
#   列表 /v1/browse/catalog?kind={tid}&page={pg}&offset={off}&limit={lim}&sort=heat_desc
#   搜索 /v1/browse/catalog?q={key}
#   详情 /v1/catalog/{id}
#   签名 hmac-sha256 / header / 密钥 8b9a908a…
#   播放 两段式 resolve→resolve-line
# 向导源 · 通用 JSON 接口源
# 由 tvtool 生成于 2026-12-16 15:41   站点：https://dongpian20.com
#
# 接口路径里的 {tid} {pg} {key} {id} 是占位，运行时替换。
# 改站点：改 HOSTS / API，必要时改下面四个 PATH。
#
# 怎么挂进影视仓 / TVBox：
#   1) 本文件扔进播放器的 py 目录（一般是 .../TVBox/py/ 或 影视仓/py/）
#   2) 配置 json 的 sites 里加一行，type=3、api=py://文件名（不带 .py）
#   3) 例子：{"key":"dongpian20","name":"向导源","type":3,
#            "api":"py://dongpian20","searchable":1,"quickSearch":1,"filterable":1}
#   4) 改了文件名，api 里也要跟着改；想多个站并存，文件名别重复

def _read_text(fp):
    """读响应体：服务端没理会 identity 照样压 gzip 的情况自己解，
    否则 decode 出来是乱码，正则一条都匹配不上。
    """
    b = fp.read()
    try:
        if b[:2] == b'\x1f\x8b':
            import gzip
            b = gzip.decompress(b)
        elif b[:2] in (b'\x78\x9c', b'\x78\x01'):
            import zlib
            b = zlib.decompress(b)
    except Exception:
        pass
    try:
        return b.decode('utf-8', 'ignore')
    except Exception:
        return ''


def _ssl_ctx():
    """手机壳里没有 CA 证书：默认上下文会 CERTIFICATE_VERIFY_FAILED，
    请求全变空。这里统一返回不校验的上下文，失败就退回默认值。
    """
    try:
        import ssl
        return ssl._create_unverified_context()
    except Exception:
        return None


HOSTS = [
    'https://dongpian20.com',
]
API = ''
PATH_LIST = '/v1/browse/catalog?kind={tid}&page={pg}&offset={off}&limit={lim}&sort=heat_desc'
PATH_DETAIL = '/v1/catalog/{id}'
PATH_SEARCH = '/v1/browse/catalog?q={key}'

# ---- 两段式播放（token 换票）----
# 有些站不直接给 m3u8：先 GET PLAY_RESOLVE 拿线路表，再 POST PLAY_LINE_API
# 把 ticket 换成真实地址。留空就沿用"直链直放，其余交给播放器嗅探"。
PLAY_RESOLVE = '/v1/playback/resolve/{token}'        # 形如 /v1/playback/resolve/{token}
PLAY_RESOLVE_Q = '?view=compact'    # 第一段的 query，形如 ?view=compact
PLAY_LINE_API = '/v1/playback/resolve-line'      # 形如 /v1/playback/resolve-line
PLAY_LINE_Q = '?view=compact'
PLAY_LINES_KEY = 'line_options'   # 线路表在响应里的键
PLAY_LINE_KEY = 'line'            # 第二段结果里真实地址所在的键
PLAY_TICKET = 'resolve://'        # 线路 url 的 ticket 前缀
PLAY_LINE_SEP = '@@'  # 详情里 token<分隔>线路id，留空表示不分

UA = 'Mozilla/5.0 (Linux; Android 12; SM-G991B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Mobile Safari/537.36'
REFERER = 'https://dongpian20.com/'
COOKIE = ''              # 空则不带头；WAF/登录站把采到的 cookie 粘这里
USE_REQUESTS = True
TIMEOUT = 8
NAME = '向导源'

# 固定请求头：真站常校验 x-client-name / x-client-version 这类，缺一个就 401。
# 抓包样本里除签名/时间戳/cookie 以外的头，向导会自动挑进来。
EXTRA_HEADERS = {'x-ai-movie-build-version': 'dongpiandi-v2026.12.14.3-episode-fullscreen-fb7a7813c5dd-web', 'x-ai-movie-protocol-version': '2026-07-05.library-v2.playback-v1', 'x-ai-movie-client-version': '1.0.0', 'x-ai-movie-site-host': '{host}', 'x-ai-movie-client-name': 'movie-search-frontend'}

# ---- 签名（C3/D4/P7）----
# 站点要求带 sign 才给数据。规则各站不同：拼什么字段、用什么分隔符、算 md5 还是
# hmac、放 query 还是放 header。全部提到顶部，换站只改这一段。
SIGN_MODE = 'header'          # '' 不签；'query' 拼到 URL；'header' 放请求头
SIGN_KEY = '8b9a908a05eac640e1ee06f52acaa741bfe4ba9e004eeffdbeb635e532e06666'           # 签名密钥
SIGN_FIELDS = 'method,path+search,ts,nonce'        # 参数字段，逗号分隔按源码顺序；path+query 表示中间不加分隔
SIGN_ALGO = 'hmac-sha256'       # md5 / sha1 / sha256 / hmac_sha256 / hmac_sha1
SIGN_SEP = '\n'           # 字段分隔符：'' 直连；'\n' 换行；'&'
SIGN_HEADERS = 'x-ai-movie-signature=sign,x-ai-movie-timestamp=ts,x-ai-movie-nonce=nonce'       # header 模式：真名=逻辑名，如 X-Sign=sign,X-Timestamp=ts
SIGN_TS_UNIT = 'ms'     # 时间戳：ms 毫秒 / s 秒
SIGN_NONCE_LEN = 32     # nonce 的十六进制长度（站点会校验长度的改这里）

# 从接口响应里取列表 / 分类的键路径，按站点实际返回改
KEY_LIST = 'data.list'
KEY_CLASS = 'data.class'
KEY_PAGE = 'data.pagecount'

# 详情里内嵌剧集不全时补页的路径（形如 /v1/catalog/{id}/episodes），留空不补
PATH_EPISODES = '/v1/catalog/{id}/episodes'
EPISODES_LIMIT = 48
# 每页条数：搜索/翻页兜底用
PAGE_LIMIT = 30
# 详情里要不要拉线路表做多列（见 _vod 里说明；关掉更快更稳）
DETAIL_LINES = True     # 详情里拉线路表做多列（官方线可切换）；resolve 有 3 秒上限
LINE_LIMIT = 0          # 详情页最多列几条线路（0 = 不限，按实全列）。10 条 x 30 集时
                        # vod_play_url 有 33KB，壳端解析和传输都吃这个体积；
                        # 超过 60KB 时程序会自动减线路保体积（长番才撞上）
# 分类筛选（榜单/地区/年份这类），壳端渲染成下拉；空则不出筛选
FILTERS = []
# 每个分类各自的筛选项（{tid: [{'key','name','value':[{'n','v'}]}]}）。
# 有的站一部电影和一部短剧的筛选行完全不一样（zhaoju4：电影 分类/地区/语言/年份/排序，
# 短剧还要多 状态/形式），一份 FILTERS 套所有分类会张冠李戴，所以这里按 tid 分开。
FILTERS_TID = {'movie': [{'key': 'genre', 'name': '分类', 'value': [{'n': '喜剧', 'v': '喜剧'}, {'n': '爱情', 'v': '爱情'}, {'n': '动作', 'v': '动作'}, {'n': '犯罪', 'v': '犯罪'}, {'n': '科幻', 'v': '科幻'}, {'n': '奇幻', 'v': '奇幻'}, {'n': '冒险', 'v': '冒险'}, {'n': '灾难', 'v': '灾难'}, {'n': '恐怖', 'v': '恐怖'}, {'n': '惊悚', 'v': '惊悚'}, {'n': '剧情', 'v': '剧情'}, {'n': '战争', 'v': '战争'}, {'n': '歌舞', 'v': '歌舞'}, {'n': '经典', 'v': '经典'}, {'n': '悬疑', 'v': '悬疑'}, {'n': '动画', 'v': '动画'}, {'n': '同性', 'v': '同性'}, {'n': '网络电影', 'v': '网络电影'}]}, {'key': 'area', 'name': '地区', 'value': [{'n': '大陆', 'v': '中国大陆'}, {'n': '香港', 'v': '中国香港'}, {'n': '台湾', 'v': '中国台湾'}, {'n': '日本', 'v': '日本'}, {'n': '韩国', 'v': '韩国'}, {'n': '欧美', 'v': '欧美'}, {'n': '英国', 'v': '英国'}, {'n': '泰国', 'v': '泰国'}, {'n': '其它', 'v': '其它'}]}, {'key': 'language', 'name': '语言', 'value': [{'n': '国语', 'v': '国语'}, {'n': '粤语', 'v': '粤语'}, {'n': '英语', 'v': '英语'}, {'n': '韩语', 'v': '韩语'}, {'n': '日语', 'v': '日语'}, {'n': '西班牙语', 'v': '西班牙语'}, {'n': '法语', 'v': '法语'}, {'n': '德语', 'v': '德语'}, {'n': '意大利语', 'v': '意大利语'}, {'n': '泰国语', 'v': '泰国语'}, {'n': '其它', 'v': '其它'}]}, {'key': 'year', 'name': '年份', 'value': [{'n': '今年', 'v': '2026'}, {'n': '去年', 'v': '2025'}, {'n': '更早', 'v': 'year_lte=2024'}, {'n': '90年代', 'v': 'year_gte=1990&year_lte=1999'}, {'n': '80年代', 'v': 'year_gte=1980&year_lte=1989'}, {'n': '1980年以前', 'v': 'year_lte=1979'}]}, {'key': 'sort', 'name': '排序', 'value': [{'n': '最新', 'v': 'updated_desc'}, {'n': '最热', 'v': 'heat_desc'}]}], 'series': [{'key': 'genre', 'name': '分类', 'value': [{'n': '偶像', 'v': '偶像'}, {'n': '爱情', 'v': '爱情'}, {'n': '言情', 'v': '言情'}, {'n': '古装', 'v': '古装'}, {'n': '历史', 'v': '历史'}, {'n': '玄幻', 'v': '玄幻'}, {'n': '谍战', 'v': '谍战'}, {'n': '历险', 'v': '历险'}, {'n': '都市', 'v': '都市'}, {'n': '科幻', 'v': '科幻'}, {'n': '军旅', 'v': '军旅'}, {'n': '喜剧', 'v': '喜剧'}, {'n': '武侠', 'v': '武侠'}, {'n': '江湖', 'v': '江湖'}, {'n': '罪案', 'v': '罪案'}, {'n': '青春', 'v': '青春'}, {'n': '家庭', 'v': '家庭'}, {'n': '战争', 'v': '战争'}, {'n': '悬疑', 'v': '悬疑'}, {'n': '穿越', 'v': '穿越'}, {'n': '宫廷', 'v': '宫廷'}, {'n': '神话', 'v': '神话'}, {'n': '商战', 'v': '商战'}, {'n': '警匪', 'v': '警匪'}, {'n': '动作', 'v': '动作'}, {'n': '惊悚', 'v': '惊悚'}, {'n': '剧情', 'v': '剧情'}, {'n': '同性', 'v': '同性'}, {'n': '奇幻', 'v': '奇幻'}]}, {'key': 'area', 'name': '地区', 'value': [{'n': '大陆', 'v': '中国大陆'}, {'n': '香港', 'v': '中国香港'}, {'n': '台湾', 'v': '中国台湾'}, {'n': '日本', 'v': '日本'}, {'n': '韩国', 'v': '韩国'}, {'n': '欧美', 'v': '欧美'}, {'n': '英国', 'v': '英国'}, {'n': '泰国', 'v': '泰国'}, {'n': '其它', 'v': '其它'}]}, {'key': 'language', 'name': '语言', 'value': [{'n': '国语', 'v': '国语'}, {'n': '粤语', 'v': '粤语'}, {'n': '英语', 'v': '英语'}, {'n': '韩语', 'v': '韩语'}, {'n': '日语', 'v': '日语'}, {'n': '西班牙语', 'v': '西班牙语'}, {'n': '法语', 'v': '法语'}, {'n': '德语', 'v': '德语'}, {'n': '意大利语', 'v': '意大利语'}, {'n': '泰国语', 'v': '泰国语'}, {'n': '其它', 'v': '其它'}]}, {'key': 'year', 'name': '年份', 'value': [{'n': '今年', 'v': '2026'}, {'n': '去年', 'v': '2025'}, {'n': '更早', 'v': 'year_lte=2024'}, {'n': '90年代', 'v': 'year_gte=1990&year_lte=1999'}, {'n': '80年代', 'v': 'year_gte=1980&year_lte=1989'}, {'n': '1980年以前', 'v': 'year_lte=1979'}]}, {'key': 'sort', 'name': '排序', 'value': [{'n': '最新', 'v': 'updated_desc'}, {'n': '最热', 'v': 'heat_desc'}]}], 'anime': [{'key': 'genre', 'name': '分类', 'value': [{'n': '热血', 'v': '热血'}, {'n': '格斗', 'v': '格斗'}, {'n': '机战', 'v': '机战'}, {'n': '少女', 'v': '少女'}, {'n': '竞技', 'v': '竞技'}, {'n': '科幻', 'v': '科幻'}, {'n': '魔幻', 'v': '魔幻'}, {'n': '爆笑', 'v': '爆笑'}, {'n': '推理', 'v': '推理'}, {'n': '冒险', 'v': '冒险'}, {'n': '恋爱', 'v': '恋爱'}, {'n': '校园', 'v': '校园'}, {'n': '治愈', 'v': '治愈'}, {'n': '泡面', 'v': '泡面'}, {'n': '穿越', 'v': '穿越'}, {'n': '灵异', 'v': '灵异'}, {'n': '耽美', 'v': '耽美'}, {'n': '剧场版', 'v': '剧场版'}, {'n': '其它', 'v': '其它'}]}, {'key': 'area', 'name': '地区', 'value': [{'n': '大陆', 'v': '中国大陆'}, {'n': '香港', 'v': '中国香港'}, {'n': '台湾', 'v': '中国台湾'}, {'n': '日本', 'v': '日本'}, {'n': '韩国', 'v': '韩国'}, {'n': '欧美', 'v': '欧美'}, {'n': '英国', 'v': '英国'}, {'n': '泰国', 'v': '泰国'}, {'n': '其它', 'v': '其它'}]}, {'key': 'language', 'name': '语言', 'value': [{'n': '国语', 'v': '国语'}, {'n': '粤语', 'v': '粤语'}, {'n': '英语', 'v': '英语'}, {'n': '韩语', 'v': '韩语'}, {'n': '日语', 'v': '日语'}, {'n': '西班牙语', 'v': '西班牙语'}, {'n': '法语', 'v': '法语'}, {'n': '德语', 'v': '德语'}, {'n': '意大利语', 'v': '意大利语'}, {'n': '泰国语', 'v': '泰国语'}, {'n': '其它', 'v': '其它'}]}, {'key': 'year', 'name': '年份', 'value': [{'n': '今年', 'v': '2026'}, {'n': '去年', 'v': '2025'}, {'n': '更早', 'v': 'year_lte=2024'}, {'n': '90年代', 'v': 'year_gte=1990&year_lte=1999'}, {'n': '80年代', 'v': 'year_gte=1980&year_lte=1989'}, {'n': '1980年以前', 'v': 'year_lte=1979'}]}, {'key': 'sort', 'name': '排序', 'value': [{'n': '最新', 'v': 'updated_desc'}, {'n': '最热', 'v': 'heat_desc'}]}], 'variety': [{'key': 'genre', 'name': '分类', 'value': [{'n': '真人秀', 'v': '真人秀'}, {'n': '选秀', 'v': '选秀'}, {'n': '网综', 'v': '网综'}, {'n': '脱口秀', 'v': '脱口秀'}, {'n': '搞笑', 'v': '搞笑'}, {'n': '竞技', 'v': '竞技'}, {'n': '情感', 'v': '情感'}, {'n': '访谈', 'v': '访谈'}, {'n': '演唱会', 'v': '演唱会'}, {'n': '晚会', 'v': '晚会'}, {'n': '其它', 'v': '其它'}]}, {'key': 'area', 'name': '地区', 'value': [{'n': '大陆', 'v': '中国大陆'}, {'n': '香港', 'v': '中国香港'}, {'n': '台湾', 'v': '中国台湾'}, {'n': '日本', 'v': '日本'}, {'n': '韩国', 'v': '韩国'}, {'n': '欧美', 'v': '欧美'}, {'n': '英国', 'v': '英国'}, {'n': '泰国', 'v': '泰国'}, {'n': '其它', 'v': '其它'}]}, {'key': 'language', 'name': '语言', 'value': [{'n': '国语', 'v': '国语'}, {'n': '粤语', 'v': '粤语'}, {'n': '英语', 'v': '英语'}, {'n': '韩语', 'v': '韩语'}, {'n': '日语', 'v': '日语'}, {'n': '西班牙语', 'v': '西班牙语'}, {'n': '法语', 'v': '法语'}, {'n': '德语', 'v': '德语'}, {'n': '意大利语', 'v': '意大利语'}, {'n': '泰国语', 'v': '泰国语'}, {'n': '其它', 'v': '其它'}]}, {'key': 'year', 'name': '年份', 'value': [{'n': '今年', 'v': '2026'}, {'n': '去年', 'v': '2025'}, {'n': '更早', 'v': 'year_lte=2024'}, {'n': '90年代', 'v': 'year_gte=1990&year_lte=1999'}, {'n': '80年代', 'v': 'year_gte=1980&year_lte=1989'}, {'n': '1980年以前', 'v': 'year_lte=1979'}]}, {'key': 'sort', 'name': '排序', 'value': [{'n': '最新', 'v': 'updated_desc'}, {'n': '最热', 'v': 'heat_desc'}]}], 'short_drama': [{'key': 'genre', 'name': '分类', 'value': [{'n': '真人剧', 'v': 'exclude_genres=AI漫剧'}, {'n': '漫剧', 'v': 'AI漫剧'}, {'n': '偶像', 'v': '偶像'}, {'n': '爱情', 'v': '爱情'}, {'n': '言情', 'v': '言情'}, {'n': '古装', 'v': '古装'}, {'n': '历史', 'v': '历史'}, {'n': '玄幻', 'v': '玄幻'}, {'n': '谍战', 'v': '谍战'}, {'n': '都市', 'v': '都市'}, {'n': '历险', 'v': '历险'}, {'n': '科幻', 'v': '科幻'}, {'n': '军旅', 'v': '军旅'}, {'n': '喜剧', 'v': '喜剧'}, {'n': '武侠', 'v': '武侠'}, {'n': '江湖', 'v': '江湖'}, {'n': '罪案', 'v': '罪案'}, {'n': '青春', 'v': '青春'}, {'n': '家庭', 'v': '家庭'}, {'n': '战争', 'v': '战争'}, {'n': '悬疑', 'v': '悬疑'}, {'n': '穿越', 'v': '穿越'}, {'n': '宫廷', 'v': '宫廷'}, {'n': '神话', 'v': '神话'}, {'n': '商战', 'v': '商战'}, {'n': '警匪', 'v': '警匪'}, {'n': '动作', 'v': '动作'}, {'n': '惊悚', 'v': '惊悚'}, {'n': '剧情', 'v': '剧情'}, {'n': '同性', 'v': '同性'}, {'n': '奇幻', 'v': '奇幻'}, {'n': '女性', 'v': '女性'}, {'n': '系统', 'v': '系统'}, {'n': '逆袭', 'v': '逆袭'}, {'n': '无敌', 'v': '无敌'}, {'n': '乡村', 'v': '乡村'}, {'n': '古风', 'v': '古风'}, {'n': '赘婿', 'v': '赘婿'}, {'n': '萌宝', 'v': '萌宝'}, {'n': '种田', 'v': '种田'}, {'n': '犯罪', 'v': '犯罪'}, {'n': '年代', 'v': '年代'}, {'n': '志怪', 'v': '志怪'}, {'n': '战神', 'v': '战神'}, {'n': '婚姻', 'v': '婚姻'}, {'n': '现言', 'v': '现言'}, {'n': '宫斗', 'v': '宫斗'}, {'n': '友情', 'v': '友情'}, {'n': '职场', 'v': '职场'}, {'n': '民国', 'v': '民国'}, {'n': '法律', 'v': '法律'}, {'n': '抗战', 'v': '抗战'}, {'n': '时空', 'v': '时空'}, {'n': '反转', 'v': '反转'}, {'n': '仙侠', 'v': '仙侠'}, {'n': '末世', 'v': '末世'}, {'n': '体育', 'v': '体育'}, {'n': '刑侦', 'v': '刑侦'}, {'n': '成长', 'v': '成长'}, {'n': '游戏', 'v': '游戏'}, {'n': '脑洞', 'v': '脑洞'}, {'n': '冒险', 'v': '冒险'}, {'n': '恐怖', 'v': '恐怖'}, {'n': '古代', 'v': '古代'}, {'n': '医疗', 'v': '医疗'}, {'n': '推理', 'v': '推理'}, {'n': '灾难', 'v': '灾难'}, {'n': '搞笑', 'v': '搞笑'}, {'n': '玄学', 'v': '玄学'}, {'n': '轻喜剧', 'v': '轻喜剧'}, {'n': '家族', 'v': '家族'}, {'n': '超凡', 'v': '超凡'}, {'n': '日常', 'v': '日常'}, {'n': '伦理', 'v': '伦理'}, {'n': '重生', 'v': '重生'}, {'n': '经营', 'v': '经营'}, {'n': '温情', 'v': '温情'}, {'n': '横屏', 'v': '横屏'}, {'n': '竖屏', 'v': '竖屏'}]}, {'key': 'area', 'name': '地区', 'value': [{'n': '大陆', 'v': '中国大陆'}, {'n': '香港', 'v': '中国香港'}, {'n': '台湾', 'v': '中国台湾'}, {'n': '日本', 'v': '日本'}, {'n': '韩国', 'v': '韩国'}, {'n': '欧美', 'v': '欧美'}, {'n': '英国', 'v': '英国'}, {'n': '泰国', 'v': '泰国'}, {'n': '其它', 'v': '其它'}]}, {'key': 'language', 'name': '语言', 'value': [{'n': '国语', 'v': '国语'}, {'n': '粤语', 'v': '粤语'}, {'n': '英语', 'v': '英语'}, {'n': '韩语', 'v': '韩语'}, {'n': '日语', 'v': '日语'}, {'n': '西班牙语', 'v': '西班牙语'}, {'n': '法语', 'v': '法语'}, {'n': '德语', 'v': '德语'}, {'n': '意大利语', 'v': '意大利语'}, {'n': '泰国语', 'v': '泰国语'}, {'n': '其它', 'v': '其它'}]}, {'key': 'year', 'name': '年份', 'value': [{'n': '今年', 'v': '2026'}, {'n': '去年', 'v': '2025'}, {'n': '更早', 'v': 'year_lte=2024'}, {'n': '90年代', 'v': 'year_gte=1990&year_lte=1999'}, {'n': '80年代', 'v': 'year_gte=1980&year_lte=1989'}, {'n': '1980年以前', 'v': 'year_lte=1979'}]}, {'key': 'status', 'name': '状态', 'value': [{'n': '全集', 'v': '全集'}, {'n': '连载中', 'v': '连载中'}]}, {'key': 'orientation', 'name': '形式', 'value': [{'n': '横屏', 'v': '横屏'}, {'n': '竖屏', 'v': '竖屏'}]}, {'key': 'sort', 'name': '排序', 'value': [{'n': '最新', 'v': 'updated_desc'}, {'n': '最热', 'v': 'heat_desc'}]}]}
FILTER_DEFAULT = ''
# 会话缺失时自动开的游客会话（官方线路要这个）
SELFTEST = True         # 列表页第一张卡角标显示"详情链路自检"结果（查完改 False 即可）
PLAY_EXT = ('.m3u8', '.mp4', '.flv', '.ts', '.mkv')
PLAY_IMG = ('.jpg', '.jpeg', '.png', '.webp', '.gif', '.bmp', '.avif')
                        # 换票回来的地址得是视频；站点在额度耗尽/线路挂掉时会
                        # 回一张 .jpg 占位图，那种地址壳端播不了，要换下一条线
_SELFTEST_DONE = []

GUEST_PATHS = ('/v1/users/anonymous', '/api/users/anonymous', '/v1/anonymous',
               '/users/anonymous', '/anonymous')

FIELD = {
    "id": "id",
    "name": "title",
    "year": "year",
    "area": "area",
    "lang": "language",
    "actor": "actors",
    "pic": "poster_url",
    "remarks": "remarks"
}

CLASSES = [
    ('all', '全部'),
    ('movie', '电影'),
    ('series', '剧集'),
    ('short_drama', '短剧'),
    ('anime', '动漫'),
    ('variety', '综艺'),
]

import json
import os
import re
import time
import uuid
import urllib.parse
import urllib.request


def _sign_ctx(url, method='GET'):
    """按顶部规则算出 (ts, nonce, sign)。"""
    import hashlib
    import hmac
    import time
    p = urllib.parse.urlsplit(url)
    _pth = (p.path or '/').rstrip('/') or '/'
    ts = str(int(time.time() * (1000 if SIGN_TS_UNIT == 'ms' else 1)))
    if SIGN_NONCE_LEN == 12:
        nonce = '%012x' % (int(time.time() * 1e6) & 0xffffffffffff)
    else:
        # 站点校验 nonce 长度时按配置生成（dongpian17 是 16 字节 = 32 位 hex）
        nonce = os.urandom(48).hex()[:max(6, SIGN_NONCE_LEN)]
    vals = {
        'method': method.upper(), 'path': _pth, 'url': _pth, 'uri': _pth,
        'query': p.query or '', 'qs': p.query or '',
        # search 带问号：站点多半按 path+search 拼，少了 ? 签名就对不上
        'search': ('?' + p.query) if p.query else '',
        'ts': ts, 'timestamp': ts, 'time': ts,
        'nonce': nonce, 'secret': SIGN_KEY, 'key': SIGN_KEY,
    }
    sep = SIGN_SEP.replace('\\n', '\n').replace('\\t', '\t')
    parts = []
    for grp in [x.strip().lower() for x in SIGN_FIELDS.split(',') if x.strip()]:
        # path+query 这种写法表示两段直接相连，中间不加分隔符（找剧/懂片帝就是这样）
        if '+' in grp:
            parts.append(''.join(str(vals.get(g.strip(), SIGN_KEY))
                                 for g in grp.split('+')))
        else:
            parts.append(str(vals.get(grp, SIGN_KEY)))
    raw = sep.join(parts) or (SIGN_KEY + _pth + ts)
    algo = (SIGN_ALGO or 'md5').lower()
    if algo.startswith('hmac'):
        h = algo.split('_')[-1] if '_' in algo else 'sha256'
        sign = hmac.new(SIGN_KEY.encode(), raw.encode(),
                        getattr(hashlib, h, hashlib.sha256)).hexdigest()
    else:
        sign = getattr(hashlib, algo, hashlib.md5)(raw.encode()).hexdigest()
    return ts, nonce, sign


def _signed(url, method='GET'):
    """query 模式：把 ts/nonce/sign 拼到 URL 上；没配就原样返回。"""
    if SIGN_MODE != 'query' or not SIGN_KEY:
        return url
    ts, nonce, sign = _sign_ctx(url, method)
    kv = []
    for f in [x.strip().lower() for x in SIGN_FIELDS.split(',') if x.strip()]:
        if f in ('ts', 'timestamp', 'time'):
            kv.append('ts=' + ts)
        elif f == 'nonce':
            kv.append('nonce=' + nonce)
    kv.append('sign=' + sign)
    p = urllib.parse.urlsplit(url)
    sep = '&' if p.query else '?'
    return url + sep + '&'.join(kv)


def _signed_headers(url, method='GET'):
    """header 模式：返回要加的请求头（sign 在头里，不在 URL）。"""
    if SIGN_MODE != 'header' or not SIGN_KEY:
        return {}
    ts, nonce, sign = _sign_ctx(url, method)
    pool = {'ts': ts, 'timestamp': ts, 'nonce': nonce, 'sign': sign}
    out = {}
    for item in (SIGN_HEADERS or '').split(','):
        item = item.strip()
        if '=' not in item:
            continue
        real, logical = item.split('=', 1)
        out[real.strip()] = pool.get(logical.strip().lower(), sign)
    if not out:
        out['X-Sign'] = sign
    return out



def _cur_dom():
    """当前域名，给 {host} 占位用。不触发探活 —— 探活本身要发请求、
    请求要带请求头，这里再调 _host() 就是死循环。"""
    try:
        if _CUR and _CUR[0]:
            return _CUR[0].split('://')[-1].rstrip('/')
    except Exception:
        pass
    return (HOSTS[0] if HOSTS else '').split('://')[-1].rstrip('/')


PARSE_API = ''    # 外挂解析站：http://解析站/api/index?appid=10001&videoUrl=


def _parse_wrap(u):
    # 最终地址若是网页、或站点自定义协议（lvdou+xxx 这种壳不认的），
    # 就交给第三方解析服务；PARSE_API 留空则完全保持原行为。
    if not PARSE_API or not u:
        return None
    s = str(u)
    if re.search(r'\.(m3u8|mp4|flv)(\?|$)', s, re.I):
        return None
    return {'parse': 1, 'jx': 1,
            'url': PARSE_API + urllib.parse.quote(s, ''),
            'header': _play_header()}


def _play_header():
    """给播放器的请求头：只放 UA。

    原版懂片帝只回 {'User-Agent': ua}；这里以前把 _headers() 的 10 个 API
    头（x-ai-movie-*、Accept-Encoding: identity、Referer…）全塞进去，播放器
    照样带着这些去请求 CDN 的分片，属于多余且不可控。
    """
    return {'User-Agent': UA}


def _headers():
    h = {'Accept-Language': 'zh-CN,zh;q=0.9', 'Accept-Encoding': 'identity', 'User-Agent': UA, 'Accept': 'application/json, text/plain, */*'}
    if COOKIE:
        h['Cookie'] = COOKIE
    if REFERER:
        h['Referer'] = REFERER
    if EXTRA_HEADERS:
        h.update(EXTRA_HEADERS)
        # site-host 这类头写的是"我是哪个域名"：生成时留 {host}，运行时按
        # 当前域名填。写死成抓包那天的域名，换域名/多域名就全被服务端
        # 当成另一个站，详情直接回前端页面
        for _k, _v in list(h.items()):
            if isinstance(_v, str) and '{host}' in _v:
                h[_k] = _v.replace('{host}', _cur_dom())
    return h


_LAST = {'err': ''}      # 最后一次请求为什么没成，详情页空了要能说出原因


def _raw(url, timeout=None):
    to = timeout or TIMEOUT
    url = _signed(url)                    # query 模式：签名拼到 URL 上
    _hd = _headers()
    _hd.update(_signed_headers(url))      # header 模式：签名放请求头
    if USE_REQUESTS:
        try:
            import requests
            _s = _sess()
            r = _s.get(url, headers=_hd, timeout=to)
            if r.status_code == 200:
                _LAST['err'] = ''
                return r.text
            _LAST['err'] = 'HTTP %s' % r.status_code
        except Exception as _e:
            _LAST['err'] = '%s: %s' % (type(_e).__name__, str(_e)[:80])
            # 超时别再拿 urllib 重试一遍：那等于把超时翻倍（实测详情 1 秒
            # 变 6.7 秒），壳端 5 秒就判"没找到数据"。只有证书/协议这类
            # 换实现真有可能好的，才继续往下走
            if 'Timeout' in type(_e).__name__:
                return ''
    try:
        req = urllib.request.Request(url, headers=_hd)
        with urllib.request.urlopen(req, timeout=to, context=_ssl_ctx()) as r:
            _LAST['err'] = ''
            return _read_text(r)
    except Exception as _e:
        if not _LAST['err']:
            _LAST['err'] = '%s: %s' % (type(_e).__name__, str(_e)[:80])
        return ''


def _json(url, timeout=None):
    txt = _raw(url, timeout)
    if not txt:
        return {}
    try:
        j = json.loads(txt)
        return j if isinstance(j, dict) else {}
    except Exception:
        return {}


def _dig(obj, path):
    """按 'a.b.c' 取嵌套值，取不到返回 None。"""
    cur = obj
    for part in str(path or '').split('.'):
        if not part:
            continue
        if isinstance(cur, dict):
            cur = cur.get(part)
        elif isinstance(cur, list) and part.isdigit():
            i = int(part)
            cur = cur[i] if i < len(cur) else None
        else:
            return None
        if cur is None:
            return None
    return cur



def _looks_vod(d):
    """一条记录像不像"影片"：有名字字段 + 有 id 字段。"""
    if not isinstance(d, dict):
        return False
    ks = set(k.lower() for k in d.keys())
    has_name = bool(ks & set(['name', 'title', 'vod_name', 'subject', '显示名']))
    has_id = bool(ks & set(['id', 'vid', 'vod_id', 'key', 'slug', 'uuid']))
    return has_name and has_id


def _find_list(obj, depth=0):
    """不认死 KEY_LIST：递归找出响应里第一个"影片数组"。

    站点各接口结构不一样（首页是 sections[0].cards、分类是 cards、详情是单个对象），
    写死一个键路径换个接口就空。这里是自动兜底，KEY_LIST 配对了仍然优先用它。
    """
    if depth > 5 or obj is None:
        return []
    if isinstance(obj, list):
        if obj and _looks_vod(obj[0]):
            return obj
        for x in obj[:3]:
            r = _find_list(x, depth + 1)
            if r:
                return r
        return []
    if isinstance(obj, dict):
        for v in obj.values():
            r = _find_list(v, depth + 1)
            if r:
                return r
    return []


def _items(j):
    """列表接口的条目：先按配置的 KEY_LIST 取，取不到就自适应找。"""
    try:
        got = _dig(j, KEY_LIST)
    except Exception:
        got = None
    if isinstance(got, list) and got:
        return got
    return _find_list(j)


def _is_official(ln):
    """官方线路判定：label 含"官方"，或 provider_id 是 official-*/bytevod-*。"""
    label = str(ln.get('label') or '')
    prov = str(ln.get('provider_id') or '').lower()
    return ('官方' in label or prov.startswith('official')
            or prov.startswith('bytevod'))


def _line_name(ln):
    """线路名简化：'1080P-官方Z · 普通话' → '官方Z'；带 4K 的保留 4K 前缀。"""
    label = str(ln.get('label') or ln.get('play_from')
                or ln.get('provider_id') or '线路').strip()
    if '官方' in label:
        base = label.split('·')[0].strip()
        for seg in reversed(base.split('-')):
            if '官方' in seg:
                nm = seg.strip()
                if '4K' in base.upper() and not nm.upper().startswith('4K'):
                    nm = '4K' + nm
                return nm
    return label


_LINES_CACHE = {}     # 集 token → 线路表（同一集重复进详情不再请求）


def _multi_lines(eps, budget=None):
    """整季按"线路"克隆成多列，让影视仓能切线路。

    真站详情只给一串 token，线路在 GET PLAY_RESOLVE 的 line_options 里。
    取前几条（官方/4K 优先），每列写成 第N集$token@@线路id，播放时按 id 选线。
    线路少或没配 PLAY_LINE_SEP 就返回 None，沿用单列。
    """
    if not (PLAY_RESOLVE and PLAY_LINE_SEP) or not eps:
        return None
    t0 = _ep_url(eps[0])
    if not t0:
        return None
    if budget is not None and budget < 0.6:
        # 只剩不到 0.6 秒就别试了；只要还有 0.6 秒以上就值得拉一次 ——
        # 实测热连接 0.3~0.6 秒能回，冷启动失败也只是这一次没线路 tab，不影响打开
        return None
    # 冷启动第一次要握手 1.5 秒，给 1.2 秒必失败；失败就老实回单列 ——
    # 单列照播（playerContent 自己会换票），只是详情页少几个线路 tab。
    # 网络热了（第二次进、或缓存命中）自然就 10 条全出来
    _to_l = min(TIMEOUT, 3) if budget is None else max(0.8, min(1.2, budget - 0.3))
    j = _LINES_CACHE.get(t0) if len(_LINES_CACHE) < 60 else None
    if j is None:
        for _att in (0, 1):
            try:
            # 这里多一次请求只为拿到"线路表"。详情页本来 0.3 秒能出，被这条
            # 拖到 4 秒以上壳端就超时了（实测抖动 0.6~4.3s），所以给短超时，
            # 慢就退回单列 —— 少几个线路 tab 也比详情页空白强
                j = _json(_url(PLAY_RESOLVE, token=t0) + PLAY_RESOLVE_Q,
                          timeout=_to_l)
                if j:
                    break
            except Exception:
                j = None
            if _att == 0:
                # 冷启动第一次要握手，偶尔卡满 3 秒；再给一次就稳了。一次失败
                # 直接退回单列，壳里少七八条线路，看着像"多源没了"
                try:
                    time.sleep(0.2)
                except Exception:
                    pass
        if not j:
            return None
        if j and len(_LINES_CACHE) < 60:
            _LINES_CACHE[t0] = j      # 同一集再进详情不再拉线路表
    lines = _dig(j, PLAY_LINES_KEY)
    if not isinstance(lines, list):
        return None
    pre = PLAY_TICKET or 'resolve://'
    pick = [x for x in lines
            if isinstance(x, dict) and x.get('id')
            and str(x.get('url') or '').startswith(pre)]
    if len(pick) < 1:
        return None
    # 官方线路优先：够两条就只留官方的（普通资源站线路码率低、常 503）
    _off = [x for x in pick if _is_official(x)]
    if len(_off) >= 2:
        pick = _off

    def _sc(ln):
        _s = 2
        if _is_official(ln):
            _s -= 2
        if '4K' in str(ln.get('label') or '').upper():
            _s -= 1
        return _s

    pick.sort(key=_sc)
    froms, urls = [], []
    _used = {}
    if LINE_LIMIT:
        pick = pick[:LINE_LIMIT]
    for ln in pick:          # LINE_LIMIT=0 时按实全列（13 条就 13 条）
        lid = str(ln.get('id'))
        nm = _line_name(ln)
        if nm in _used:                 # 同名线路加序号，壳端才分得清
            _used[nm] += 1
            nm = '%s%d' % (nm, _used[nm])
        else:
            _used[nm] = 1
        parts = []
        for i, e in enumerate(eps):
            u = _ep_url(e)
            if u:
                parts.append('%s$%s%s%s' % (_ep_name(e, i), u, PLAY_LINE_SEP, lid))
        if parts:
            froms.append(nm or '线路%d' % (len(froms) + 1))
            urls.append('#'.join(parts))
    if not froms:
        return None
    while len('$$$'.join(urls)) > 150000 and len(urls) > 3:
        # 壳端要把整串 vod_play_url 塞进详情页的线段表。200 集以上的长番乘十几条
        # 线路能到 300KB，解析明显发卡，所以要设上限；但**至少保 3 条**，不能砍成
        # 单列 —— 用户要的就是能切线路。150KB 约等于 250 集 × 3 线。
        froms.pop()
        urls.pop()
    return '$$$'.join(froms), '$$$'.join(urls)


def _vod_score(d):
    """给一个 dict 打"像不像影片详情"的分。

    详情响应常见 {"card": {...}} / {"data": {...}}；如果只找"第一个数组"，
    会落进剧集数组（{title, token}），详情直接空 —— dongpian17 就是这样丢的。
    """
    ks = set(k.lower() for k in d.keys())
    s = 0
    if ks & set(['episodes', 'lines', 'play_url', 'plays', 'sources', 'videos']):
        s += 4
    if ks & set(['pic', 'poster', 'cover', 'image', 'thumb']):
        s += 3
    if ks & set(['remarks', 'score', 'year', 'area', 'actors', 'director']):
        s += 2
    if ks & set(['content', 'desc', 'description', 'intro', 'blurb']):
        s += 2
    return s


def _bad(vid, why=''):
    """详情取不到时回一条"说清原因"的记录。

    以前直接回空 list，壳里就是"没找到数据"，用户只能截图问人；
    现在片名位置会写着具体原因（超时/HTTP 401/字段不对），一看就知道下一步该改哪。
    """
    return {'vod_id': str(vid or ''),
            'vod_name': _s('⚠ ' + str(why or '详情为空')),
            'vod_pic': '',
            'vod_content': '详情没取到：%s' % (why or ''),
            # 播放地址给一条"用 id 直接换票"的：壳端只要看到 vod_play_url 非空
            # 就会渲染详情页，不会整页判"没找到数据"。播放时 _play_two_step
            # 拿这个 id 去 resolve 一样能换出真地址。
            'vod_play_from': '线路',
            'vod_play_url': ('正片$%s' % vid) if vid else '',
            'vod_remarks': '详情超时'}


def _one(j):
    """详情接口：本身是影片对象，或藏在 card/data/... 里的那一条。"""
    if _looks_vod(j):
        return j
    best, bs = {}, -1

    def walk(o, depth=0):
        nonlocal best, bs
        if depth > 5 or o is None:
            return
        if isinstance(o, dict):
            if _looks_vod(o):
                sc = _vod_score(o)
                if sc > bs:
                    best, bs = o, sc
            for v in o.values():
                walk(v, depth + 1)
        elif isinstance(o, list):
            for x in o[:6]:
                walk(x, depth + 1)

    walk(j)
    return best


def _unwrap(v):
    """外层记录套着内层卡片时，自动下钻一层。

    真站上一条影片常长这样（前端自己拍平，接口并不拍平）：
        {"variant_id":"av_x","card":{"title":"...","poster_url":"..."}}
    若 FIELD 记的是外层键名（name=title），取值永远是空 —— 影视仓里就是
    一片灰框、没名字没图。这里在名字取不到时往常见容器键钻一层救回来；
    FIELD 已经带点号（card.title）时原样放行。
    """
    if not isinstance(v, dict):
        return {}
    _fn = FIELD.get('name') or ''
    if not _fn:
        return v
    if _pick(v, _fn, '') not in ('', None):
        return v
    _leaf = _fn.split('.')[-1]
    for _k in ('card', 'subject', 'item', 'info', 'data', 'vod', 'movie',
               'video', 'variant'):
        _in = v.get(_k)
        if isinstance(_in, dict) and _pick(_in, _leaf, '') not in ('', None):
            return _in
    return v


def _pick(v, key, dft=''):
    if not key:
        return dft
    got = _dig(v, key)
    return dft if got is None else got


def _post_json(url, obj):
    """POST JSON（签名按 POST 算）。两段式播放的第二段要用。"""
    _body = json.dumps(obj).encode('utf-8')
    url2 = _signed(url, 'POST')
    hd = _headers()
    hd['Content-Type'] = 'application/json'
    hd.update(_signed_headers(url, 'POST'))
    if USE_REQUESTS:
        try:
            import requests
            r = _sess().post(url2, headers=hd, data=_body, timeout=TIMEOUT)
            if 200 <= r.status_code < 300:
                return json.loads(r.text)
            # 401/403 也要把 body 交回去：站点用
            # {"code":"playback_user_session_required"} 表示"缺游客会话"，
            # 以前这里直接吞掉、返回 {}，调用方看不到这个 code，就永远不会去
            # POST /users/anonymous 开会话 —— 结果是换票一直失败、只能拿直链
            # 兜底，清晰度就掉到别的线路（4K 变 1080P 就是这么来的）
            try:
                _e = json.loads(r.text)
                if isinstance(_e, dict):
                    return _e
            except Exception:
                pass
        except Exception:
            pass
    try:
        req = urllib.request.Request(url2, data=_body, headers=hd, method='POST')
        with urllib.request.urlopen(req, timeout=TIMEOUT, context=_ssl_ctx()) as r:
            return json.loads(_read_text(r))
    except Exception as _ex:
        _bd = getattr(_ex, 'read', None)
        if _bd:
            try:
                _j = json.loads(_bd().decode('utf-8', 'ignore'))
                if isinstance(_j, dict):
                    return _j
            except Exception:
                pass
        return {}


_GUEST_TRIED = [False, 0.0]   # [是否开过, 上次尝试时间]


def _guest():
    """站点要游客会话时，POST 一次匿名会话，把 cookie 存回 COOKIE。

    官方线路按游客配额计费，有会话就能免登录拿到 m3u8；换票返回
    playback_user_session_required 时靠它自动恢复，不用人去粘 cookie。
    """
    global COOKIE
    if COOKIE:
        return True
    # 以前是一次性开关：第一次开会话失败（网络抖动/503/429）就永久放弃，
    # 整个进程剩下的时间只能走直链 → 清晰度一直 1080P。原版 _logged_in 是
    # 失败还能再来，这里改成"20 秒内不连打，过了就重试"。
    _now = time.time()
    if _GUEST_TRIED[1] and _now - _GUEST_TRIED[1] < 20:
        return False
    _GUEST_TRIED[1] = _now
    _GUEST_TRIED[0] = True
    for p in GUEST_PATHS:
        _u = _host() + API + p
        # 先用 requests.Session：站点一次回三条 Set-Cookie，第一条是清除指令
        # （ai_movie_session= 空值），urllib 只认第一条 → 会话等于没建，换票依旧
        # 401，最后只能退直链、4K 掉成 1080P。Session 的 cookie jar 会取到最后
        # 那条有效的 JWT；顺带 urllib 打这个端点还会被 nginx 回 405。
        if USE_REQUESTS:
            try:
                hd = _headers()
                hd['Content-Type'] = 'application/json'
                hd.update(_signed_headers(_u, 'POST'))
                _s = _sess()
                r = _s.post(_u, headers=hd,
                            json={'anonymous_id': 'web_%s' % uuid.uuid4()},
                            timeout=min(TIMEOUT, 15))
                if 200 <= r.status_code < 300:
                    _ck = ''
                    try:
                        _ck = _s.cookies.get('ai_movie_session') or ''
                    except Exception:
                        _ck = ''
                    if not _ck:
                        for _v in (r.headers.get('set-cookie') or '').split(','):
                            if _v.strip().startswith('ai_movie_session=') and len(_v.strip()) > 40:
                                _ck = _v.strip().split(';')[0]
                    if _ck:
                        COOKIE = ('ai_movie_session=' + _ck) if '=' not in _ck else _ck
                        return True
                    return True
            except Exception:
                pass
        try:
            body = json.dumps({'anonymous_id': 'web_%s' % uuid.uuid4()}).encode('utf-8')
            hd = _headers()
            hd['Content-Type'] = 'application/json'
            hd.update(_signed_headers(_u, 'POST'))
            req = urllib.request.Request(_u, data=body, headers=hd, method='POST')
            with urllib.request.urlopen(req, timeout=TIMEOUT, context=_ssl_ctx()) as r:
                ck = ''
                for k, v in r.headers.items():
                    if k.lower() == 'set-cookie' and len(v) > 40:
                        ck = v.split(';')[0]
                        break
                if ck:
                    COOKIE = (COOKIE + '; ' + ck) if COOKIE else ck
                    return True
                if 200 <= r.status < 300:
                    return True
        except Exception:
            continue
    return False


def _pagecount(j, pg, n):
    """翻页上限：响应给 pagecount 就用它，其次看 pagination.has_more，
    最后按"这页塞满了就还有下一页"兜底。

    以前只认 KEY_PAGE，REST 站根本没有这个字段 → pagecount 恒 1，
    影视仓只能翻一页，后面几万条内容全看不到。
    """
    v = _dig(j, KEY_PAGE)
    try:
        if v:
            return int(v)
    except Exception:
        pass
    pm = j.get('pagination') if isinstance(j, dict) else None
    if isinstance(pm, dict) and ('has_more' in pm):
        return pg + 1 if pm.get('has_more') else pg
    if isinstance(j, dict):
        # 有的站把 pageCount 放在最外层（323433ssdfd 的 filter/vod）。
        # 但它这个字段只按"当次请求"算（total 24 / pageCount 1），照抄就只剩
        # 一页；这页塞满了就至少还有下一页，按满页往前放一格。
        for k in ('pageCount', 'page_count', 'pagecount', 'pages'):
            if isinstance(j.get(k), int) and j.get(k) > 0:
                _pc = j[k]
                if _pc <= pg and n >= PAGE_LIMIT:
                    return pg + 1
                return _pc
        for k in ('total', 'count', 'total_count'):
            if isinstance(j.get(k), int) and j.get(k) > 0:
                return (j[k] + max(1, n) - 1) // max(1, n)
    return pg + 1 if n >= PAGE_LIMIT else pg


def _fill_episodes(v, vid, budget=None):
    """详情内嵌剧集不全时补页：/catalog/{id}/episodes?limit=48&offset=N 一直拉到没有。

    长剧（几十上百集）详情只内嵌前 N 集，不补齐后面几集的 token 全是空的。
    """
    if not PATH_EPISODES or not vid:
        return v
    eps = v.get('episodes') or v.get('playlist') or []
    if not isinstance(eps, list):
        return v
    try:
        total = int(v.get('episode_count') or v.get('total_episode_count') or 0)
    except Exception:
        total = 0
    if not total or total <= len(eps):
        return v
    out = list(eps)
    off = len(out)
    _t_f = time.time()
    for _ in range(4):      # 上限 4 页：几十集够补，别让一部长剧把详情拖成 20 秒
        if budget is not None and (budget - (time.time() - _t_f)) < 0.9:
            break           # 余量不够就带着现有集数先回去
        u = _url(PATH_EPISODES, id=vid)
        u += ('&' if '?' in u else '?') + 'limit=%d&offset=%d' % (EPISODES_LIMIT, off)
        try:
            j = _json(u)
        except Exception:
            break
        more = None
        for k in ('episodes', 'list', 'items'):
            if isinstance(j.get(k), list):
                more = j[k]
                break
        if not isinstance(more, list) or not more:
            break
        out.extend(more)
        pgm = j.get('episode_pagination') or j.get('pagination') or {}
        if isinstance(pgm, dict) and pgm.get('has_more') is False:
            break
        off += len(more)
    v['episodes'] = out
    return v


_SESS = []
_TLS = []


def _sess():
    """每个线程各复用一个 requests.Session。

    以前是全局一个 Session。电脑上单线程自测没事，但影视仓会同时拉几个
    分类、又在详情页并发请求，Session 的连接池是共享的，多线程一起用会串号
    或直接抛异常 —— 表现就是"栏目能出来，点进影片没数据"。
    改成线程局部：连接照样复用，线程之间互不干扰。
    """
    try:
        import threading
        if not _TLS:
            _TLS.append(threading.local())
        tls = _TLS[0]
        s = getattr(tls, 'sess', None)
        if s is not None:
            return s
        import requests
        s = requests.Session()
        s.verify = False
        tls.sess = s
        return s
    except Exception:
        return None


_CUR = []


def _host():
    """直接用 HOSTS[0]，不为"探活"多发一个请求（省一个来回）。"""
    if _CUR:
        return _CUR[0]
    _CUR.append(HOSTS[0] if HOSTS else '')
    return _CUR[0]


def _clean(s):
    return re.sub(r'<[^>]+>', '', str(s or '')).strip()


def _s(x):
    """把任何值收敛成字符串。

    TVBox 的 vod_* 字段是强类型字符串：接口给的 actors/directors 是数组，
    原样塞进 vod_actor，壳端反序列化遇到 BEGIN_ARRAY 会整个详情解析失败 ——
    表现正是"列表能翻、点进去没找到数据"。列表卡片不带这两个字段，所以列表
    一直是好的，只有详情崩。原版懂片帝用 "、".join() 处理过，模板漏了。
    """
    if isinstance(x, (list, tuple)):
        return '、'.join(_s(i) for i in x if i not in (None, '', []))
    if isinstance(x, dict) or x is None:
        return ''
    return str(x)


def _vod(v, full=False, budget=None):
    _outer = v
    v = _unwrap(v)
    # id 常留在外层（variant_id），下钻后取不到就往回找一次
    _vid = _pick(v, FIELD.get('id'), '') or _pick(_outer, FIELD.get('id'), '')
    d = {
        'vod_id': _s(_vid),
        'vod_name': _s(_pick(v, FIELD.get('name'), '')),
        'vod_pic': _s(_pick(v, FIELD.get('pic'), '')),
        'vod_remarks': _s(_pick(v, FIELD.get('remarks'), '')),
        'vod_year': _s(_pick(v, FIELD.get('year'), '')),
        'vod_area': _s(_pick(v, FIELD.get('area'), '')),
    }
    if full:
        # 简介：接口上是 description，原版就是 content→description→blurb 三级
        # 兜底；模板只认 FIELD['content']，这站 FIELD 里没这一项，简介一直空
        d['vod_content'] = _s(_clean(
            _pick(v, FIELD.get('content'), '') or _pick(v, 'description', '')
            or _pick(v, 'blurb', '') or _pick(v, 'summary', '')))
        d['vod_actor'] = _s(_pick(v, FIELD.get('actor'), ''))
        d['vod_director'] = _s(_pick(v, FIELD.get('director'), '')
                               or _pick(v, 'directors', ''))
        pf = _pick(v, FIELD.get('play_from'), '')
        pu = _pick(v, FIELD.get('play_url'), '')
        if not pu:
            # 顺序很关键：先拉线路表，再补页。
            # 以前是补页在前，长剧（26 集要补 2~3 页）把预算吃光，线路表那步
            # 挂着 budget<1.1 的闸门直接跳过 —— 结果详情页只有一个"线路"tab，
            # 而播放其实是好的。线路表只依赖第 1 集的 token，第 1 集一定在详情
            # 内嵌里，所以这一步随时能做。
            _eps0 = v.get('episodes') or v.get('playlist') or []
            _ml = _multi_lines(_eps0, budget=budget) if DETAIL_LINES else None
            # 补页要给长剧翻好几页，没有余量就跳过：详情先能打开最重要，
            # 少几集总比整页空白强（壳端 5 秒判空）
            if budget is None or budget > 0.9:
                try:
                    v = _fill_episodes(v, str(_pick(v, FIELD.get('id'), '')),
                                       budget=budget)
                except Exception:
                    pass
            _eps1 = v.get('episodes') or v.get('playlist') or []
            if _ml and len(_eps1) > len(_eps0):
                # 补页后集数变多，用补全的列表重拼一遍。线路表已在 _LINES_CACHE
                # 里，这一遍不再发请求，纯本地拼装 —— 0 额外耗时
                _ml2 = _multi_lines(_eps1, budget=None)
                if _ml2:
                    _ml = _ml2
            if _ml:
                pf, pu = _ml
            else:
                _pf2, _pu2 = _play_of(v)
                pf = pf or _pf2
                pu = pu or _pu2
        # 兜底：壳端拿到空的 vod_play_url，多数会直接把详情页画成"没找到数据"。
        # 详情接口本身一定带 id，用它拼一条播放项，最坏也知道片子是哪部。
        if not pu:
            _di = str(d.get('vod_id') or '')
            if _di:
                pf = pf or '线路'
                pu = '正片$%s' % _di
                _LAST['err'] = (_LAST.get('err') or '') + '|play_url空,已用id兜底'
        d['vod_play_from'] = pf
        d['vod_play_url'] = pu
    return d


def _ep_url(ep):
    for k in ('url', 'token', 'link', 'play_url', 'src', 'file', 'video_url'):
        v = ep.get(k)
        if v:
            return str(v)
    return ''


def _ep_name(ep, i=0):
    for k in ('name', 'title', 'display_name', 'episode_name'):
        if ep.get(k):
            return str(ep[k])
    n = ep.get('number')
    return ('第%s集' % n) if n not in (None, '') else ('第%d集' % (i + 1))


def _seg_of(eps):
    parts = []
    for i, e in enumerate(eps):
        u = _ep_url(e)
        if u:
            parts.append('%s$%s' % (_ep_name(e, i), u))
    return '#'.join(parts)


def _play_of(v):
    """没配 play_url 时的兜底：从 lines / episodes / playlist 拼出 TVBox 的两列。

    真站（dongpian17 这类）详情返回的是 lines[].episodes[].token，不是苹果CMS的
    vod_play_url 字符串，拼一下才能被影视仓认。
    """
    froms, urls = [], []
    lines = v.get('lines') or v.get('play_lines') or v.get('line_list') or []
    if isinstance(lines, dict):
        lines = [lines]
    if isinstance(lines, list):
        for ln in lines:
            if not isinstance(ln, dict):
                continue
            eps = ln.get('episodes') or ln.get('list') or ln.get('items') or []
            if not isinstance(eps, list) or not eps:
                continue
            seg = _seg_of([e for e in eps if isinstance(e, dict)])
            if seg:
                froms.append(str(ln.get('name') or ln.get('label')
                                 or ln.get('title') or '线路%d' % (len(froms) + 1)))
                urls.append(seg)
    if not froms:
        eps = (v.get('episodes') or v.get('playlist') or v.get('sources')
               or v.get('videos') or v.get('play_list') or [])
        if isinstance(eps, dict):
            eps = [x for x in eps.values() if isinstance(x, dict)] or []
        if isinstance(eps, list) and eps:
            seg = _seg_of([e for e in eps if isinstance(e, dict)])
            if seg:
                froms, urls = ['线路'], [seg]
    return '$$$'.join(froms), '$$$'.join(urls)



def _ext_q(ext):
    """壳端选中的筛选项拼成 query。空 extend 返回空串，等于老行为不变。

    这类站的筛选就是普通 query（genre=喜剧&area=大陆），不像苹果CMS 那样把
    条件塞进路径段。以前 categoryContent 只看 window，extend 里的条件一条都
    没发出去 —— UI 上有下拉、点了没反应，就是这里。
    """
    if not isinstance(ext, dict):
        return ''
    out = []
    for k, v in sorted(ext.items()):
        if v in (None, ''):
            continue
        k = str(k)
        if k in ('window', 'page', 'off', 'lim', 'pg'):   # 模板自己用的键，别带到接口上
            continue
        _sv = str(v)
        if '=' in _sv:
            # 筛选项本身就是参数串（年份"更早" = year_lte=2024），原样带过去；
            # 拼成 "year=year_lte%3D2024" 服务端不认，等于点了没反应
            out.append(_sv)
        else:
            out.append('%s=%s' % (urllib.parse.quote(k), urllib.parse.quote(_sv)))
    return ('&' + '&'.join(out)) if out else ''


def _url(path, **kw):
    p = path
    for k, v in kw.items():
        p = p.replace('{%s}' % k, urllib.parse.quote(str(v)))
    return _host() + API + p


def _merge_q(u, extra):
    """把筛选条件并到 URL 上，同名的以筛选为准。

    路径模板里常写死一个默认值（sort=heat_desc）。不剔掉就变成
    `?sort=heat_desc&...&sort=updated_desc`，服务端取哪个全看实现 ——
    用户在下拉里选"最新"却没反应，就是这么来的。
    """
    if not extra:
        return u
    base, _, q = u.partition('?')
    ek = set(e.split('=', 1)[0] for e in extra.lstrip('&').split('&') if e)
    keep = [seg for seg in (q or '').split('&')
            if seg and seg.split('=', 1)[0] not in ek]
    return base + '?' + '&'.join(keep + [extra.lstrip('&')])


def _search_url(key, pg):
    """搜索结果的分页：路径里没写 {pg} 就自己补 page/limit。

    以前搜索只带 q，结果只有第一页，等于搜不到老片。
    """
    # {off}/{lim} 也一起给：offset 分页的站没有这两个就永远只回第一页
    _lim = PAGE_LIMIT
    try:
        _pg = int(pg or 1)
    except Exception:
        _pg = 1
    u = _url(PATH_SEARCH, key=key, pg=pg,
             off=max(0, (_pg - 1) * _lim), lim=_lim)
    if '{pg}' not in PATH_SEARCH:
        u += ('&' if '?' in u else '?') + 'page=%d&limit=%d' % (_pg, _lim)
    return u


def _last_path_ok(low):
    """无扩展名直链的兜底判断：/vid/、/video/、/hls/、/tos-cn-v- 这类路径
    基本就是存储桶里的视频对象，直接放；其余匿名直链不敢乱认。"""
    for seg in ('/vid/', '/video/', '/hls/', '/m3u8/', '/tos-cn-v-', '/tos-cn-i-tlddhu82om/00'):
        if seg in low:
            return True
    return False


def _line_url(d2):
    """从换票响应里取真实播放地址。

    站点改过一次结构：早先是 {"line":{"url":"...m3u8"}}，现在也是这个键，
    但额度耗尽/该线挂了会回一张 jpg 占位图（url_kind 还是 mp4）。
    所以拿到 http 地址还不够，得看后缀像不像视频。
    """
    ln = _dig(d2, PLAY_LINE_KEY)
    if not isinstance(ln, dict):
        return ''
    for k in ('play_url', 'url', 'src', 'file', 'm3u8'):
        u = str(ln.get(k) or '')
        if not u.startswith('http'):
            continue
        low = u.split('?')[0].lower()
        # 对象存储直链（bytetos/onews 这类）根本没有扩展名，所以不能只认
        # .m3u8/.mp4；反过来 .jpg 占位图（byteimg + image 参数）必须剔掉
        if low.endswith(PLAY_IMG) or 'byteimg.com' in low or 'image.image' in u:
            continue
        if low.endswith(PLAY_EXT) or ln.get('url_kind') in ('mp4', 'm3u8', 'hls', 'video'):
            return u
        if _last_path_ok(low):
            return u
    return ''


def _play_two_step(raw, flag=''):
    """两段式换票：token → 线路表 → ticket → 真实地址。

    dongpian 的形状：GET /v1/playback/resolve/{token}?view=compact
    拿到 33 条 line_options（url 是 resolve://<ticket>），
    再 POST /v1/playback/resolve-line?view=compact {"ticket": ...}
    换出 mp4/m3u8。选线顺序：详情指定的 id → selected → 官方 → 其余。
    """
    token, line_id = str(raw or ''), ''
    if PLAY_LINE_SEP and PLAY_LINE_SEP in token:
        token, line_id = token.split(PLAY_LINE_SEP, 1)
    if '$' in token:
        # 壳端传过来的是 vod_play_url 里的一整段："第1集$av_xxx@@线路id"。
        # 不剥掉"第1集$"这层，token 就是中文+集名，resolve 直接 400 —— 这正是
        # "详情能开、点播放没反应"的根因：单列兜底时没有 @@线路id，必然带 $。
        token = token.split('$', 1)[1]
    try:
        j = _json(_url(PLAY_RESOLVE, token=token) + PLAY_RESOLVE_Q)
    except Exception:
        return ''
    lines = _dig(j, PLAY_LINES_KEY)
    if not isinstance(lines, list) or not lines:
        lines = _find_list(j)
    if not lines:
        return ''
    order = []
    if line_id:
        for ln in lines:
            if isinstance(ln, dict) and str(ln.get('id') or '') == str(line_id):
                order.append(ln)
    order += [x for x in lines if isinstance(x, dict) and x.get('selected')]
    order += [x for x in lines if isinstance(x, dict)]
    direct, tickets, spec_tk, spec_direct = [], [], '', ''
    for ln in order:
        url = str(ln.get('url') or '')
        need = bool(ln.get('resolve_required'))
        if url.startswith('http') and not need:
            if line_id and str(ln.get('id') or '') == str(line_id):
                spec_direct = url
            direct.append(url)
            continue
        if not PLAY_LINE_API:
            if url.startswith('http'):
                direct.append(url)
            continue
        tk = ''
        if PLAY_TICKET and url.startswith(PLAY_TICKET):
            tk = url[len(PLAY_TICKET):]
        elif url.startswith('resolve://'):
            tk = url.split('://', 1)[1]
        if tk and tk not in tickets:
            tickets.append(tk)
        if line_id and tk and not spec_tk and str(ln.get('id') or '') == str(line_id):
            # 记住用户点的那条线的 ticket：它必须优先，不能让别人顶上
            spec_tk = tk
    if spec_direct:
        # 用户点的那条线本身就是直链，直接给，别被别的线的直链顶掉
        return spec_direct
    tickets = tickets[:3]      # 每条换票都要计一次额度，别把 34 条全打一遍

    def _one(tk):
        for _att in (0, 1):
            try:
                d2 = _post_json(_host() + API + PLAY_LINE_API + PLAY_LINE_Q,
                                {'ticket': tk})
            except Exception:
                return ''
            if _att == 0 and str(d2.get('code') or '') == 'playback_user_session_required':
                # 官方线路要先有会话：开一次游客会话，带上 cookie 再换一次
                if _guest():
                    continue
            u2 = _line_url(d2)
            return u2
        return ''

    if not tickets:
        return ''
    _spec = spec_tk
    if not _spec and direct:
        # 没点具体线路（或该线没有 ticket）：直链优先，省一次换票
        return direct[0]
    if _spec:
        # 用户点的是哪条线就给哪条线的地址。以前这里直接并发抢票，10 条线
        # 谁的 ticket 先回来用谁 —— 点"专享4K-Y"实际播的是"官方B"（1080P），
        # 表现就是"同一线路原版 4K、这个源 1080P"。所以指定的先单独试。
        u = _one(_spec)
        if u:
            return u
        # 指定线路换票失败（额度/线路挂）才允许拿别的线顶上，保证能播
    # 串行换票，一次一张。原版就是一次播放只换用户选的那一条，所以永远不会
    # 撞限流；而这里原先并发 4 路去抢十几张票 —— 站点对并发换票直接回
    # 429 rate_limit_exceeded（实测 6 并发里 2 个 429），一旦撞上大部分线路
    # 就换不出来，最后退到直链，4K 又变成 1080P。
    for tk in tickets:
        u = _one(tk)
        if u:
            return u
        try:
            time.sleep(0.25)
        except Exception:
            pass
    return ''


def _nest_cats(j):
    """首页把"分类和片单套在一起"的形态：data.categories[].videos。

    这类 web 接口一次就回 {"data":{"categories":[{"type_id":1,
    "type_name":"电影","videos":[…]}, …]}}：分类在 data.categories，片单在
    每个分类的 videos 里。不单独认这个形状，homeContent 就只能捡到第一个
    分类的几条片子、分类列表空着（影视仓首页一片空白）。
    返回 (分类列表, 片单)。
    """
    d = j.get('data') if isinstance(j, dict) else None
    if not isinstance(d, dict):
        return [], []
    for v in d.values():
        if not (isinstance(v, list) and v and isinstance(v[0], dict)):
            continue
        c0 = v[0]
        if not ('type_id' in c0 or 'type_name' in c0):
            continue
        if not any(isinstance(x, list) and x for x in c0.values()):
            continue
        cls, vods = [], []
        for c in v:
            if not isinstance(c, dict):
                continue
            tid = c.get('type_id')
            if tid in (None, ''):
                tid = c.get('type_en') or ''
            nm = c.get('type_name') or c.get('name') or ''
            if str(tid) and nm:
                cls.append((str(tid), str(nm)))
            for x in c.values():
                if isinstance(x, list) and x and _looks_vod(x[0]):
                    vods.extend(x)
        return cls, vods
    return [], []


class Spider(object):
    def __init__(self):
        self.extend = ''

    def init(self, extend=''):
        self.extend = extend or ''
        # 预热：壳里第一次点详情时，DNS 解析 + TLS 握手常常一次吃掉 1.5~2 秒，
        # 加上详情本体和线路表就顶到 5 秒判空线上了。放在 init 里先把这一步做掉
        # （壳启动本来就慢，这里多花的钱不占详情的时间预算）。
        # 全程 try 包住：预热失败绝不能影响正常使用。
        try:
            import socket
            _h = (_host() or '').replace('https://', '').replace('http://', '').split('/')[0]
            if _h:
                socket.getaddrinfo(_h.split(':')[0], 443)
        except Exception:
            pass
        if USE_REQUESTS:
            try:
                _s = _sess()           # 建好 Session（连接池）
                _s.get(_host() + '/v1/runtime/bootstrap', headers=_headers(), timeout=1.5)
            except Exception:
                pass

    def getName(self):
        return NAME

    def homeContent(self, filter=False):
        cls = [{'type_id': str(t), 'type_name': n} for t, n in CLASSES]
        _nest = []
        if not cls:
            j = _json(_url(PATH_LIST, tid=1, pg=1, off=0, lim=PAGE_LIMIT))
            raw = _dig(j, KEY_CLASS) or []
            cls = [{'type_id': str(_pick(c, 'type_id', '')),
                    'type_name': _pick(c, 'type_name', '')} for c in raw]
            if not cls:
                _nc, _nest = _nest_cats(j)
                cls = [{'type_id': t, 'type_name': n} for t, n in _nc]
        out = {'class': cls}
        # 壳不一定用 filter=True 调 homeContent（有的只调 homeContent()）：
        # 只在 filter 时给的话界面里连筛选条都不出现。这里是纯内存拼装，零开销。
        out['filters'] = {}
        if FILTERS_TID:                     # 每个分类各自的筛选行（形状不一样时必须用它）
            for c in cls:
                g = FILTERS_TID.get(c['type_id']) or []
                if g:
                    out['filters'][c['type_id']] = [dict(f) for f in g]
        if FILTERS:                         # 榜单/地区这类，壳端渲染成下拉
            for c in cls:
                if out['filters'].get(c['type_id']):
                    continue
                out['filters'][c['type_id']] = [dict(f) for f in FILTERS]
        # 首页推荐：真拉一页，打开就有内容。取不到就空着，不影响分类
        try:
            _l = [_vod(x) for x in (_nest or [])][:PAGE_LIMIT]
            if not _l:
                _tid = cls[0]['type_id'] if cls else ''
                _l = [_vod(x) for x in _items(
                    _json(_url(PATH_LIST, tid=_tid, pg=1,
                               window=FILTER_DEFAULT, off=0, lim=PAGE_LIMIT)))]
            if _l:
                out['list'] = _l
        except Exception:
            pass
        return out

    def homeVideoContent(self):
        try:
            return {'list': self.homeContent(False).get('list') or []}
        except Exception:
            return {'list': []}

    def categoryContent(self, tid, pg, filter, extend):
        try:
            pg = int(pg or 1)
        except Exception:
            pg = 1
        _win = ''
        if isinstance(extend, dict):
            _win = str(extend.get('window') or '')
        # 分页三件套：{pg} 页码、{off} 偏移、{lim} 每页条数。
        # 有的站（zhaoju4 这类 REST）只认 offset+limit，page 反而可以不看；
        # 筛选条件走 _ext_q 拼到 query 上，不然下拉选了也不发出去
        _lim = PAGE_LIMIT
        u = _url(PATH_LIST, tid=tid, pg=pg, window=_win or FILTER_DEFAULT,
                 off=max(0, (pg - 1) * _lim), lim=_lim)
        # "全部"不是合法的 kind 值：真站 kind=all 直接 400。原版的做法是
        # tid=all 时干脆不带 kind，服务端就按全部出。这里把 kind=all 剔掉。
        if str(tid).lower() == 'all':
            u = re.sub(r'([?&])kind=all(&|$)', r'\1', u).replace('?&', '?').replace('&&', '&')
            u = u.rstrip('?&')
        u = _merge_q(u, _ext_q(extend))
        j = _json(u)
        items = _items(j)
        _out = [_vod(x) for x in items]
        if SELFTEST and _out and not _SELFTEST_DONE:
            # 详情页打不开时壳里一点线索都没有，所以在这里跑一次真实详情，
            # 把耗时/线路数/错误直接写进第一张卡的角标（列表页就能截图看见）
            _SELFTEST_DONE.append(1)
            try:
                _t0 = time.time()
                _d = self.detailContent([_out[0].get('vod_id')])
                _el = time.time() - _t0
                _x = (_d.get('list') or [{}])[0]
                _pf = str(_x.get('vod_play_from') or '')
                _pu = str(_x.get('vod_play_url') or '')
                _ln = len(_pf.split('$$$')) if _pf else 0
                _ep = len(_pu.split('$$$')[0].split('#')) if _pu else 0
                _nm = str(_x.get('vod_name') or '')
                if _ln and _ep:
                    _tag = '自检 %.1fs 线路%d 集%d' % (_el, _ln, _ep)
                else:
                    _tag = '自检 %.1fs 空:%s' % (_el, (_nm or '无返回')[:14])
                _out[0]['vod_remarks'] = _tag
            except Exception as _e:     # noqa: BLE001
                _out[0]['vod_remarks'] = '自检崩:%s' % (type(_e).__name__ + str(_e)[:16])
        return {
            'page': pg,
            'pagecount': _pagecount(j, pg, len(items)),
            'limit': len(items),
            'total': len(items),
            'list': _out,
        }

    def searchContent(self, key, quick, pg='1'):
        try:
            pg = int(pg or 1)
        except Exception:
            pg = 1
        j = _json(_search_url(key, pg))
        items = _items(j)
        if not items and pg == 1 and '{pg}' not in PATH_SEARCH:
            # 有的站带了 page/limit 就 0 条：退回"只带关键字"再问一次
            items = _items(_json(_url(PATH_SEARCH, key=key, pg=1)))
        return {'list': [_vod(x) for x in items], 'page': pg}

    def detailContent(self, ids):
        # 壳里只要这层抛一个异常，界面就只剩空页，一点线索都没有（0.18.12 现场：
        # 详情里 _multi_lines 抖一下就整页空白）。整段兜住，出问题也回一条
        # 写着异常名的记录，用户截图就能定位到底哪一步炸的。
        try:
            return self._detail(ids)
        except Exception as _e:
            _v = ids[0] if isinstance(ids, (list, tuple)) and ids else ids
            return {'list': [_bad(str(_v or ''), '详情异常 %s: %s'
                                  % (type(_e).__name__, str(_e)[:80]))]}

    def _detail(self, ids):
        vid = ids[0] if isinstance(ids, (list, tuple)) and ids else ids
        vid = str(vid or '').strip()
        _t0 = time.time()
        # 壳端点详情只等 5 秒左右。实测这站冷启动（尤其壳里没有 requests、只走
        # urllib 时每次都要重新握手）单条详情能到 6.3 秒，壳就直接判空、页面全白。
        # 所以给整段一个 3.6 秒预算：补页、拉线路表这些"可选的"活，剩余时间不够
        # 就跳过，但片名/集数/单列地址必须先回来 —— 宁可少几条线路 tab，也不能让
        # 详情页打不开。
        _budget = 3.6
        # 详情是整个源里最容易"点进去一片空白"的一步：网络抖一下、服务端限流
        # 一下就返回空，壳里只显示"没找到数据"，看不出是超时还是字段不对。
        # 这里重试一次；还是拿不到就回一条写明原因的记录，壳里直接能看见。
        j = {}
        for _i in (0, 1):
            # 每次 1.8 秒：壳端点详情只等 5 秒左右，冷启动握手就要 1.5 秒。
            # 两次机会 = 3.6 秒封顶，正好卡在壳端判空前，再久就只剩空白了
            _left = max(0.8, _budget - (time.time() - _t0))
            j = _json(_url(PATH_DETAIL, id=vid),
                      timeout=min(TIMEOUT, 1.8, _left))
            if j:
                break
            if (time.time() - _t0) > _budget - 0.8:
                break            # 预算见底，别再打第二次
            try:
                time.sleep(0.15)
            except Exception:
                pass
        one = _one(j)
        if one:
            d = _vod(one, full=True,
                     budget=max(0.0, _budget - (time.time() - _t0)))
            if d.get('vod_name'):
                return {'list': [d]}
            return {'list': [_bad(vid, '详情有响应，但取不到片名（字段映射要改）')]}
        if not vid:
            return {'list': [_bad('', '壳没把影片 id 传进来')]}
        return {'list': [_bad(vid, '详情接口没返回内容：%s' % (_LAST.get('err') or '空响应'))]}


    def playerContent(self, flag, id, vipFlags=None):
        u = str(id or '')
        if u.startswith('http') and re.search(r'\.(m3u8|mp4|flv)(\?|$)', u, re.I):
            return {'parse': 0, 'url': u, 'header': _play_header()}
        if PLAY_RESOLVE:
            got = _play_two_step(u, flag)
            if got:
                return {'parse': 0, 'url': got, 'header': _play_header()}
        _pw = _parse_wrap(u)
        if _pw:
            return _pw
        return {'parse': 1, 'url': u, 'jx': 1, 'header': _play_header()}


if __name__ == '__main__':
    s = Spider()
    s.init('')
    print('name  :', s.getName())
    print('home  :', len(s.homeContent(False).get('class') or []), '个分类')
    if CLASSES:
        # 分类 id 不一定是数字（这类站常是 movie/series 这种字符串），写死 1
        # 会拿到 0 条；而且第一个分类也未必可用（dongpian20 的 kind=all 是 400），
        # 所以挨个试前几个，哪个有数据就用哪个
        _l = []
        for _c in CLASSES[:3]:
            try:
                _l = s.categoryContent(_c[0], 1, False, {}).get('list') or []
            except Exception:
                _l = []
            if _l:
                print('cat   :', len(_l), '条  (分类 %s)' % _c[0])
                break
        else:
            print('cat   : 0 条')
        if _l:
            # 直接把名字/封面打出来：字段映射错了这里一眼就看见，不用等进影视仓
            print('   首条:', _l[0].get('vod_name') or '(名字空!字段映射不对)',
                  '|', str(_l[0].get('vod_pic') or '(封面空!)')[:48])
    print('search:', len(s.searchContent('爱', False, 1).get('list') or []), '条')
