# -*- coding: utf-8 -*-
# ======================================================================
# sx4k_guest.py   v2.5
# 星影4K（sx4k CMS）× 网盘分享站（4kzn.com / pomo.mom）· 免登录取 4K / 高码率
# ----------------------------------------------------------------------
# 版本号有两个地方，改一处必须同步另一处：
#   (1) 本注释标题行        (2) VERSION = '2.5'
#   运行时以 VERSION 为准，详情页内容首行会打印【sx4k_guest v2.5】。
# ----------------------------------------------------------------------
# v2.5 改动（4K 通道已通，但只有少数新片有夸克源 → 补 1080P 兜底，任何片都能播）：
#   1) 新增 SX4K-1080P 组：夸克分享没命中时，从 3 个公开采集接口（modu/bdzy/zuid）
#      按片名取 m3u8 直链。老片、冷门片因此也能播，画质 1080p。
#      夸克命中时这条也留着——4K 码率超带宽时可以切它流畅看。
#   2) 备用源挂 2 条（FB_WANT=2）：实测采集节点会 503 抖动（modu 时好时坏），
#      两条能互相顶替；只保留 .m3u8/.mp4 结尾的真直链，/play/ 这种网页一律丢弃。
#   3) 预算：夸克 6.0s 优先（给够，别把 4K 挤掉），备用源 3.5s（FB_BUDGET）。
#      详情页首次约 7~18s，命中后有缓存的第二次会快得多。
# ----------------------------------------------------------------------
# v2.4 改动（有画面了但卡顿 → 卡的原因量出来了，是「走错通道」+「游客限速」）：
#   1) 关掉 -DIRECT。实测夸克对「直连单连接」只给 ~100KB/s，用户看到的
#      115K/s 就是它；同一条链走本机代理能到 2.8~3.0MB/s，快 25 倍。
#   2) 实测夸克免登录通道总量封顶约 2MB/s(16Mbps)，并发加到 16 也还是 2MB/s，
#      所以并发定 4（已打满）、分片定 1MB（首片 0.5s 出画面，4MB 要等 2s）。
#      实测结果：1MB×4 连续读 2.83~2.95MB/s ≈ 23Mbps。
#   3) 自检取样 8MB→12MB、判据放宽（实测是下限，实际播放更顺），
#      并在结果里标出「免登录通道总量封顶约 16Mbps」。
# ----------------------------------------------------------------------
# v2.3 改动（P1-P7 能播、真片不能播 → 把「播不了」的原因量化到你这台设备上）：
#   1) 详情页自检升级：通过本地代理真读 8MB，打印「本机实测 X MB/s ≈ Y Mbps」，
#      再和本片估算码率对比，直接给「够播 ✓ / 勉强 / 不够 ✗ 差几倍」。这是判据，
#      不用再猜——播放器吃的就是这条代理通道。
#   2) 代理 URL 带真实扩展名（.../s/xxx.mkv），并按扩展名强制 Content-Type。
#      夸克直链是 hash 结尾没有后缀，部分壳靠后缀认容器，没后缀就不播。
#   3) 详情页加「[先试这条] 本片最省带宽的是 X（约 N Mbps）」——多文件时先点它，
#      能出画面即证明链路通，再往上试高码率原盘。
#   4) 分片并发按实测调优：16MB 取样的四种组合里 4MB×8 最快（3.36MB/s），
#      1MB×8 只有 2.27，所以定 PROXY_CHUNK=4MB / PROXY_THREADS=8。
# ----------------------------------------------------------------------
# v2.2 改动（专治「点真实影片播不了」，把原因变得看得见）：
#   1) ISO 单独成组 SX4K-ISO，永远排在最后，并在详情页顶部直接告知：
#      ISO 是 UDF 光盘镜像，TVBox/影视仓的播放器基本不支持，点它必失败。
#   2) 每条线路标签后面标容器：[ISO] [MKV] [MP4] [TS] …——一眼看出该点哪条。
#   3) 关掉 -SAFE：夸克转码档接口 sharepage/video/preview 实测已 404 下线
#      （两种 Referer 都返回 No message available），留着只会多一条空线。
#   4) 码率提示改写：把「播不动」拆成带宽不够 / 播放器解不动 10bit·杜比视界 两条，
#      并指明 -DIRECT 走的是你自己家里的网速，不是本机代理速度。
# ----------------------------------------------------------------------
# v2.1 改动（7 条探针全通、只有真实影片不行 → 问题在「文件本身/带宽」）：
#   1) 新增 -SAFE 线：走夸克转码档（通常 720p/1080p，码率低），慢网也能播，
#      用来先确认「夸克链路通、能出画面」，再看要不要上原盘。
#   2) 每条线标签标出估算码率（电影按 2h、剧集单集按 45min）；码率 >40Mbps 时
#      详情页直接提示「本机代理约 2MB/s，原盘多半带不动」。
#   3) ISO 原盘镜像排到最后并标 [ISO镜像]——ISO 是 UDF 镜像，多数播放器打不开，
#      这类「播不了」跟源无关。
# ----------------------------------------------------------------------
# v2.0 改动（探针能播了，说明播放通路正常；这一步专治「画质不对」）：
#   1) 所有直链调用都区分「通道」：rich_text = 原盘（4K 原文件），
#      video/preview = 转码档（普遍 480p~1080p）。默认 ALLOW_PREVIEW=0，
#      只要原盘；拿不到原盘就明确报错，绝不偷偷给低画质糊过去。
#   2) 实测壳不认 HLS(m3u8)，回落时带 m3u8 的地址一律丢弃。
#   3) -RAWLINK 只在拿到原盘时才填；转码档不直填（避免「能播但不是4K」）。
#   4) 探针标签直接标 360P，并说明它是小样片、画质低属正常。
#   5) 详情页【自检】显示本次拿到的是「原盘」还是「转码档」。
# ----------------------------------------------------------------------
# v1.9 改动（对「P1-P5 全灭」最可能的解释下手）：
#   1) play_obj 不再要求 id 里必须有 $。标准壳传 label$code，但也有的壳自己把 $
#      拆掉只传 code——旧版第一行就 return「播放参数无法识别」，等于所有线路全灭。
#      现在兼容：label$code / 只有 code / 整段 from(含 # 分集) 三种形状。
#   2) 新增「-RAWLINK」线：把夸克真链直接写进 vod_play_url。有些壳根本不调
#      playerContent，只认 vod_play_url 里的裸地址——这时只有这条线能播。
#   3) id 是 http 开头时直接当播放地址返回（直填线路的配套）。
#   4) 探针补两条：P6 明文 http（测壳是否只吃 http）、P7 裸 URL 直填。
# ----------------------------------------------------------------------
# v1.8 改动（探针全灭 → 问题一定在「壳怎么调用/要什么形状」，不在夸克）：
#   1) 所有线路 from 名改成纯 ASCII：SX4K-4K-DV / -HQ / -SDR / -SD / -TICKET / -PROBE。
#      from 会原样回传给 playerContent，中文和「·」「▷」在部分壳里会被过滤或编码错。
#   2) 探针改成「返回值形状矩阵」5 条，全部用公网固定素材，与夸克无关：
#      P1 只给 url（无 header）  P2 header 传字符串  P3 header 传字典
#      P4 走本机代理             P5 换成 m3u8 形态
#      哪个能播，就说明壳要的是那个形状，照它改真实线路即可。
# ----------------------------------------------------------------------
# v1.7 改动（直击「黑屏/一直缓冲」）：
#   1) 代理发响应头之前先真读 256KB。夸克真链过期时回 502 而不是「200 + 空体」，
#      播放器会立刻报错或切线路，不再黑屏干等。（200 空体是「播不了」的典型表现）
#   2) 播放时若探不到直链大小，判定直链过期，自动重取一次再试；仍不行清缓存。
#   3) 直链缓存 5 小时收敛到 3 小时，避开夸克 6 小时的有效期临界点。
#   4) 探针改三条：A1/A2 两条不同 CDN 的公网直链 + B 公网经代理。
# ----------------------------------------------------------------------
# v1.6 改动（继续攻「播不了」，把不可观测变成可观测）：
#   1) 详情页末尾多一组「▷ 播放探针」：A 公网直链、B 公网经代理。
#      三条真实线路两两对比，就能判定断点：
#        A 也播不了      → 壳的播放通路问题 / 本源被壳限制（与夸克无关）
#        A 能播 B 不能   → 壳连不上本机代理端口
#        A、B 能播，夸克不能 → 夸克真链本身的问题
#   2) 代理改为监听 0.0.0.0（只放行 127./10./192.168./172. 网段），
#      这样壳如果把 127.0.0.1 改写成本机局域网 IP 也照样能连；
#      也可用 ext {"play_host":"192.168.1.5"} 直接指定返给壳的主机名。
#   3) 新增开关：PROBE_LINES / PLAY_HOST / PROXY_BIND / DIRECT_LINE / DIAG。
# ----------------------------------------------------------------------
# v1.5 改动（修「能出详情/线路但播不了」）：
#   1) 每组第一条额外给一条「·直连」线路：不经本机代理，直接把夸克真链交给
#      播放器（带 UA/Referer）。代理没起来、或壳连不上 127.0.0.1 时用它兜底。
#   2) 详情页内容里打一行【自检】：直链几秒拿到、代理端口有没有起来
#      （DIAG=2 时再真读 4MB 测速）。播不了时截详情页就能看出断在哪一环。
#   3) 新增开关：DIRECT_LINE / DIAG / DIAG_BUDGET，ext 可覆盖
#      {"direct_line":1,"diag":1}。
# ----------------------------------------------------------------------
# v1.4 改动（修「能出线路但点播放一直转圈」）：
#   1) 播放全链路限时：PLAY_BUDGET=8 秒。playerContent 里每一次 HTTP 请求
#      都被裁到 min(6 秒, 剩余预算)，预算见底立刻返回可读的中文错误，
#      绝不让壳停在「正在获取播放信息」。（旧版夸克接口挂住时会等 80 秒+）
#   2) 直链取两个域：drive.quark.cn 不通就换 drive-h.quark.cn；
#      请求数从最多 7 次压到 3 次。
#   3) 返回播放地址前先探一次直链（≤4 秒），播放器首字节从 6.5 秒降到 0.0 秒。
#   4) 代理响应加 Connection: close；源站不支持 Range 时 seek 直接断开，
#      不再让播放器挂在 keep-alive 上。
#   5) 详情页内容首行打印版本号，方便核对壳里跑的是哪一版。
# ----------------------------------------------------------------------
# v1.3 改动（解决「加载不出来」）：
#   1) 文件顶层只 import 6 个最基础的库（sys/os/re/json/time/base64），
#      和能加载的那个骨架源一样「轻」。urllib、ssl、threading、http.server、
#      socketserver、concurrent.futures 全部改成「调用时才导入」，导入失败
#      就关掉对应能力（没 urllib 不能联网；没 http.server 不起代理只给直链）。
#   2) 不再 `from base.spider import Spider`，直接 `class Spider(object)`，
#      和骨架源完全一致——不碰壳的 base 模块，避免导入期互相影响。
#   3) 所有导入守卫从 `except Exception` 升级成 `except BaseException`：
#      某些壳的受限运行时会抛非 Exception 的异常，原来的写法兜不住，
#      一抛就是「加载失败」。
#   4) 保留 v1.2 的成果：没有 __main__ 自测块、没有加载期网络请求。
# ----------------------------------------------------------------------
# 播放逻辑与 v1.0 相同：
#   片单/分类/搜索 → sx4k 苹果CMS 接口；播放票据 XYTY-xxxx 本地播不了
#   → 用片名去分享站找同名文章拿 pan.quark.cn 链接
#   → 夸克「游客直链」换 dl-c-*.drive.quark.cn 真链（免 Cookie/会员）
#   → 内置多线程分片代理解决单连接限速（环境不支持自动降级直链）
# ----------------------------------------------------------------------
# 线路分组：夸克4K·杜比视界 / 夸克4K·高码率 / 夸克4K·SDR / 夸克·普画
#   没匹配到分享 → 回落一条「源站票据」线路，详情页不空。
# ext 可覆盖：{"sx4k_api":"…","k4_site":"…","pomo_site":"…","k4_try":3,
#             "proxy":1,"threads":10,"chunk":4194304,"timeout":20,
#             "play_budget":8,"play_timeout":6}
# ======================================================================

import sys
import os
import re
import json
import time
import base64

VERSION = '2.5'
NAME = 'SX4K-游客版'

# ----------------------------------------------------------------------
# 参数区（改这里就够）
# ----------------------------------------------------------------------
SX4K_API = 'http://8.134.205.252:39466/pz/sx4k.php/api.php/provide/vod/'
K4_SITE = 'https://4kzn.com'
POMO_SITE = 'https://pomo.mom'

PROVIDERS = ('4kzn', 'pomo')

# 备用直链源（公开采集接口，返回 m3u8）：夸克分享没命中时兜底，
# 保证「任何一部片子都能点开看」，只是画质是 1080p 而不是 4K
FB_APIS = (('modu', 'https://caiji.moduapi.cc/api.php/provide/vod/'),
           ('bdzy', 'https://api.apibdzy.com/api.php/provide/vod/'),
           ('zuid', 'https://api.zuidapi.com/api.php/provide/vod/'))
FB_MAX = 60                    # 单部最多保留多少集（剧集防爆）
FALLBACK_LINE = 1              # 是否给 1080P 备用组（兜底，保证每部片都能播）
FB_WANT = 2                    # 备用源凑够 2 条就停（多挂几条能互相顶替，又不拖慢详情）
FB_BUDGET = 3.5                # 备用源整体墙钟上限（秒）：宁可少一条，也不让详情页卡住
K4_MAX_TRY = 3                 # 每个片子最多试几篇文章
FIND_BUDGET = 6.0              # 找分享的时间预算（秒）：夸克 4K 优先，预算要给够
CACHE_TTL = 6 * 3600           # 片名→分享 缓存
SHARE_TTL = 3 * 3600           # 夸克直链缓存（官方约 6 小时，留足安全余量）

PROXY_ON = True                # 多线程分片代理（环境不支持自动降级）
PROXY_THREADS = 4              # 夸克游客通道总量封顶~2MB/s，4 并发已打满，再加只是排队
PROXY_CHUNK = 1 << 20          # 单片 1MB：首片只等 0.5s 就出画面（4MB 要等 2s）
TIMEOUT = 20

# —— 播放链路硬时限（v1.4 新增）——
# playerContent 必须在 PLAY_BUDGET 内返回，否则壳会一直停在「正在获取播放信息」
PLAY_BUDGET = 8.0              # 整个 playerContent 的墙钟上限（秒）
PLAY_REQ_TIMEOUT = 6.0         # 播放阶段单次 HTTP 上限（秒）
PROBE_TIMEOUT = 4.0            # 直链预探测上限（秒），提前做掉让播放器首帧快
DIRECT_LINE = 0                # -DIRECT 默认关：实测夸克对直连单连接只给~100KB/s，比代理慢10倍
RAW_LINE = 1                   # 每组第一条额外给一条 -RAWLINK 线（真链直接写进 vod_play_url）
RAW_BUDGET = 4.0               # 详情页取直链填 RAW 线的总预算（秒），超了就不填
ALLOW_PREVIEW = 0              # 是否允许回落到「转码档」：0 只给原盘 4K（推荐），1 允许低画质兜底
SAFE_LINE = 0                  # -SAFE 线（夸克转码档）：实测 video/preview 已 404 下线，默认关
DIAG = 2                       # 详情页打印播放链路自检：0 关 / 1 直链+代理 / 2 再拉 4MB 测速
DIAG_BUDGET = 6.0              # 自检本身的墙钟上限（秒）

# —— v1.6：分辨「壳能不能播这个源」的二分探针 ——
PROBE_LINES = 1                # 详情页末尾附一组「▷ 播放探针」，两条公网测试线路
PROBE_URL = ('https://test-videos.co.uk/vids/bigbuckbunny/mp4/h264/360/'
             'Big_Buck_Bunny_360_10s_1MB.mp4')      # 991KB / 10s，Range 实测稳
PROBE_URL2 = 'https://vjs.zencdn.net/v/oceans.mp4'  # 23MB，备用
PROBE_M3U8 = 'https://test-streams.mux.dev/x36xhzz/x36xhzz.m3u8'  # HLS 形态探针
PROBE_HTTP = 'http://vjs.zencdn.net/v/oceans.mp4'   # 明文 http，不跳转，实测 206
PROXY_BIND = '0.0.0.0'         # 代理监听全网卡：壳若把 127.0.0.1 改写成本机局域网 IP 也能连
PLAY_HOST = '127.0.0.1'        # 返给壳的地址主机名；壳改写 host 时也可填本机局域网 IP

UA_PC = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
         "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
QUARK_UA = UA_PC
# 夸克按 UA 给码率：必须客户端 UA 才给 4k / 原文件直链
UA_DL = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
         "(KHTML, like Gecko) quark-cloud-drive/2.5.20 Chrome/100.0.4896.160 "
         "Electron/18.3.5.4-b478491100 Safari/537.36 Channel/pckk_other_ch")

QK_TOKEN = ('https://drive-h.quark.cn/1/clouddrive/share/sharepage/token'
            '?pr=ucpro&fr=pc&uc_param_str=')
QK_DETAIL = 'https://drive-h.quark.cn/1/clouddrive/share/sharepage/detail?'
# 直链两个域族：主域慢/不通时换 -h 域（目录接口本来就走的 -h，连通性通常更好）
QK_RICH_HOSTS = ('https://drive.quark.cn', 'https://drive-h.quark.cn')
QK_RICH_PATH = '/1/clouddrive/share/sharepage/rich_text/preview'
QK_RICH = QK_RICH_HOSTS[0] + QK_RICH_PATH
QK_VDEO = 'https://drive.quark.cn/1/clouddrive/share/sharepage/video/preview'

RE_SHARE = re.compile(
    r'https?://(?:pan\.quark\.cn|drive\.uc\.cn|pan\.baidu\.com)/s/[A-Za-z0-9_-]+'
    r'(?:\?pwd=[A-Za-z0-9]+)?')
RE_SX_TICKET = re.compile(r'^[A-Z]{2,6}-[0-9a-f]{16,}$', re.I)
RE_POMO_CARD = re.compile(
    r'<a\s+href="(https?://pomo\.mom/(\d+))"[^>]*class="[^"]*block h-full flex flex-col[^"]*"[^>]*>(.*?)</a>',
    re.S | re.I)

VIDEO_EXT = ('.mp4', '.mkv', '.avi', '.mov', '.flv', '.wmv', '.ts', '.m2ts',
             '.m3u8', '.rmvb', '.webm', '.mpg', '.mpeg', '.iso')

FALLBACK_CLASSES = [{'type_id': '1', 'type_name': '4K新电影'},
                    {'type_id': '2', 'type_name': '新电视剧4K'},
                    {'type_id': '3', 'type_name': '4K国漫'},
                    {'type_id': '4', 'type_name': '综艺'},
                    {'type_id': '20', 'type_name': '老电影4K'},
                    {'type_id': '23', 'type_name': '老剧4K'}]

_DEBUG = False


def log(*a):
    if _DEBUG:
        try:
            sys.stderr.write('[sx4k] ' + ' '.join([str(x) for x in a]) + '\n')
        except BaseException:
            pass


# ----------------------------------------------------------------------
# 惰性导入：用到才导，导不到就关掉对应能力（连 BaseException 一起兜）
# ----------------------------------------------------------------------
_LAZY = {}


def _lz(key, mods):
    if key in _LAZY:
        return _LAZY[key]
    try:
        got = [__import__(m, fromlist=['*']) for m in mods]
    except BaseException:
        got = None
    _LAZY[key] = got
    return got


def _urq():
    """(urllib.request, urllib.parse) 或 (None, None)"""
    v = _lz('urq', ('urllib.request', 'urllib.parse'))
    if not v:
        return (None, None)
    return (v[0], v[1])


def _sslmod():
    v = _lz('ssl', ('ssl',))
    return v[0] if v else None


def _thr():
    v = _lz('thr', ('threading',))
    return v[0] if v else None


def _httpd():
    """(http.server, socketserver) 或 (None, None)"""
    v = _lz('httpd', ('http.server', 'socketserver'))
    if not v:
        return (None, None)
    return (v[0], v[1])


def _fut():
    v = _lz('fut', ('concurrent.futures',))
    return v[0] if v else None


def _uq(d):
    """urlencode 的安全包装；拿不到 urllib 就手工拼（简单键值）"""
    rq, ps = _urq()
    if ps is not None:
        try:
            return ps.urlencode(d)
        except BaseException:
            pass
    try:
        return '&'.join(['%s=%s' % (k, v) for k, v in d.items()])
    except BaseException:
        return ''


def _quote(s):
    rq, ps = _urq()
    if ps is not None:
        try:
            return ps.quote(str(s))
        except BaseException:
            pass
    return str(s)


# ----------------------------------------------------------------------
# 基础 HTTP
# ----------------------------------------------------------------------
_SSL_CTX = [None, False]
# 墙钟预算：>0 表示当前处在「必须限时返回」的调用里（播放阶段）
_DL = [0.0]


def _remain():
    """剩余预算秒数；不在限时调用里返回 None"""
    if _DL[0] <= 0:
        return None
    return _DL[0] - time.time()


def _ctx():
    if not _SSL_CTX[1]:
        _SSL_CTX[1] = True
        m = _sslmod()
        if m is not None:
            try:
                c = m.create_default_context()
                c.check_hostname = False
                c.verify_mode = m.CERT_NONE
                _SSL_CTX[0] = c
            except BaseException:
                _SSL_CTX[0] = None
    return _SSL_CTX[0]


def http(url, method='GET', headers=None, data=None, timeout=None, params=None):
    """返回 (status, headers(dict lower), bytes)。永不抛异常。"""
    rq, ps = _urq()
    if rq is None:
        return (0, {}, b'')
    h = {'User-Agent': UA_PC, 'Accept-Encoding': 'identity'}
    if headers:
        try:
            for k, v in headers.items():
                if v:
                    h[k] = v
        except BaseException:
            pass
    if params:
        url = url + ('&' if '?' in url else '?') + _uq(params)
    to = timeout or TIMEOUT
    rm = _remain()
    if rm is not None:                     # 播放阶段：单次请求不许超过剩余预算
        if rm <= 0.8:
            return (0, {}, b'')
        to = min(to, rm)
        if PLAY_REQ_TIMEOUT:
            to = min(to, PLAY_REQ_TIMEOUT)
        to = max(1.0, to)
    body = None
    try:
        if data is not None:
            if isinstance(data, (dict, list)):
                body = json.dumps(data, ensure_ascii=False).encode('utf-8')
                if 'Content-Type' not in h:
                    h['Content-Type'] = 'application/json'
            elif isinstance(data, str):
                body = data.encode('utf-8')
            else:
                body = data
        req = rq.Request(url, data=body, headers=h,
                         method=(method or 'GET').upper())
        r = rq.urlopen(req, timeout=to, context=_ctx())
        code = 200
        try:
            code = r.getcode() or 200
        except BaseException:
            pass
        hd = {}
        try:
            for k, v in r.headers.items():
                hd[k.lower()] = v
        except BaseException:
            pass
        return (code, hd, r.read() or b'')
    except BaseException as e:
        hd = {}
        try:
            for k, v in e.headers.items():
                hd[k.lower()] = v
        except BaseException:
            pass
        body = b''
        try:
            body = e.read() or b''
        except BaseException:
            pass
        code = getattr(e, 'code', 0) or 0
        if not body and not code:
            log('http err', str(url)[:70], str(e)[:60])
        return (code, hd, body)


def jload(b):
    try:
        return json.loads(b.decode('utf-8', 'replace'))
    except BaseException:
        return None


def txt(b):
    if not b:
        return ''
    for enc in ('utf-8', 'gb18030'):
        try:
            return b.decode(enc)
        except BaseException:
            continue
    try:
        return b.decode('utf-8', 'replace')
    except BaseException:
        return ''


# ----------------------------------------------------------------------
# 小工具
# ----------------------------------------------------------------------
_MEM = {}
_MEM_LOCK = [None, False]


def _mlock():
    if not _MEM_LOCK[1]:
        _MEM_LOCK[1] = True
        th = _thr()
        if th is not None:
            try:
                _MEM_LOCK[0] = th.Lock()
            except BaseException:
                _MEM_LOCK[0] = None
    return _MEM_LOCK[0]


def cache_get(key):
    lk = _mlock()
    try:
        if lk:
            lk.acquire()
        it = _MEM.get(key)
        if not it:
            return None
        if it[0] < time.time():
            _MEM.pop(key, None)
            return None
        return it[1]
    finally:
        if lk:
            lk.release()


def cache_set(key, val, ttl):
    lk = _mlock()
    try:
        if lk:
            lk.acquire()
        _MEM[key] = (time.time() + ttl, val)
        if len(_MEM) > 400:
            for k, _ in sorted(_MEM.items(), key=lambda x: x[1][0])[:100]:
                _MEM.pop(k, None)
    finally:
        if lk:
            lk.release()


def is_video(name):
    return str(name or '').lower().endswith(VIDEO_EXT)


def fmt_size(n):
    try:
        n = int(n or 0)
    except BaseException:
        n = 0
    if n <= 0:
        return ''
    for u, s in (('TB', 1 << 40), ('GB', 1 << 30), ('MB', 1 << 20), ('KB', 1 << 10)):
        if n >= s:
            return '%.1f%s' % (n / float(s), u)
    return '%dB' % n


def clean_label(name):
    s = str(name or '')
    s = re.sub(r'\.\w{2,5}$', '', s)      # 去扩展名
    s = re.sub(r'[\$#]+', ' ', s)          # $ # 是线路分隔符
    s = re.sub(r'[\[\]【】]', ' ', s)
    s = re.sub(r'\s+', ' ', s).strip()
    return (s[:60].strip() or '视频')


def norm_title(s):
    s = str(s or '')
    s = re.sub(r'[\s·:：!！?？,，.。\-_/\\|()（）\[\]【】"“”\'’~]+', '', s)
    return s.lower()


G_DV, G_HB, G_SDR, G_PU = 'SX4K-4K-DV', 'SX4K-4K-HQ', 'SX4K-4K-SDR', 'SX4K-SD'
G_ISO = 'SX4K-ISO'

# 扩展名 → Content-Type：夸克直链路径是 hash 结尾没有扩展名，
# 部分壳/播放器靠 URL 后缀或 Content-Type 判断容器，两个都给上最保险
CT_MAP = {'.mkv': 'video/x-matroska', '.mp4': 'video/mp4', '.m4v': 'video/mp4',
          '.ts': 'video/mp2t', '.mov': 'video/quicktime', '.avi': 'video/x-msvideo',
          '.flv': 'video/x-flv', '.rmvb': 'application/vnd.rn-realmedia-vbr',
          '.iso': 'application/octet-stream'}
G_ORDER = (G_DV, G_HB, G_SDR, G_PU)


def group_of(name, size=0):
    n = str(name or '').lower()
    if ('杜比' in n) or ('dovi' in n) or ('dolby' in n) or re.search(r'[\.\s\-]dv[\.\s\-]', n):
        return G_DV
    if 'sdr' in n:
        return G_SDR
    if ('高码率' in n) or ('remux' in n) or ('原盘' in n) or ('2160' in n) \
            or ('uhd' in n) or ('bluray' in n) or ('blu-ray' in n) \
            or n.endswith('.iso'):
        return G_HB
    try:
        if int(size or 0) > 12 * (1 << 30):
            return G_HB
    except BaseException:
        pass
    return G_PU


def ep_key(name):
    s = str(name or '')
    m = re.search(r'[Ss](\d{1,2})[Ee](\d{1,4})', s)
    if m:
        return (int(m.group(1)), int(m.group(2)))
    m = re.search(r'第\s*(\d{1,4})\s*[集话期]', s)
    if m:
        return (0, int(m.group(1)))
    m = re.search(r'(?:^|[^\d])(\d{1,4})\s*(?:\.(?:mp4|mkv|ts))?$', s)
    if m:
        return (0, int(m.group(1)))
    return (0, 9999)


# ----------------------------------------------------------------------
# 夸克：游客直链（全程无 Cookie）
# ----------------------------------------------------------------------
def qk_parse_share(link):
    m = re.search(r'/s/([A-Za-z0-9_-]+)', str(link or ''))
    sid = m.group(1) if m else ''
    pwd = ''
    m2 = re.search(r'[?&]pwd=([A-Za-z0-9]+)', str(link or ''))
    if m2:
        pwd = m2.group(1)
    return sid, pwd


def _walk_urls(o):
    if isinstance(o, str):
        if o.startswith('http'):
            yield o
    elif isinstance(o, dict):
        for v in o.values():
            for x in _walk_urls(v):
                yield x
    elif isinstance(o, (list, tuple)):
        for v in o:
            for x in _walk_urls(v):
                yield x


class Quark(object):
    def stoken(self, link):
        sid, pwd = qk_parse_share(link)
        if not sid:
            raise RuntimeError('不是夸克分享链接')
        key = 'st:%s:%s' % (sid, pwd)
        hit = cache_get(key)
        if hit:
            return sid, hit
        st, msg = '', ''
        for data in ({'pwd_id': sid, 'passcode': pwd},
                     {'pwd_id': sid, 'passcode': pwd,
                      'support_visit_limit_private_share': 'true'}):
            code, hd, body = http(QK_TOKEN, 'POST',
                                  headers={'User-Agent': QUARK_UA,
                                           'Referer': 'https://pan.quark.cn/',
                                           'Content-Type': 'application/json'},
                                  data=data)
            d = jload(body) or {}
            st = ((d.get('data') or {}).get('stoken')) or ''
            msg = d.get('message') or ''
            if st:
                break
        if not st:
            raise RuntimeError(msg or '分享已失效或需要提取码')
        cache_set(key, st, CACHE_TTL)
        return sid, st

    def _list(self, sid, st, pdir='0'):
        out = []
        page = 1
        while page <= 50:
            q = _uq({'pr': 'ucpro', 'fr': 'pc', 'uc_param_str': '', 'ver': '2',
                     'pwd_id': sid, 'stoken': st, 'pdir_fid': pdir,
                     'force': '0', '_page': str(page), '_size': '100',
                     '_sort': 'file_type:asc,file_name:asc'})
            code, hd, body = http(QK_DETAIL + q,
                                  headers={'User-Agent': QUARK_UA,
                                           'Referer': 'https://pan.quark.cn/'})
            d = jload(body) or {}
            if d.get('status') != 200 or d.get('code') not in (0, None):
                break
            lst = ((d.get('data') or {}).get('list') or [])
            out.extend(lst)
            if len(lst) < 100:
                break
            page += 1
        return out

    def scan(self, link):
        """返回 (分享名, [文件字典])"""
        sid, st = self.stoken(link)
        vids, name = [], ''
        queue, seen = ['0'], set()
        while queue:
            pdir = queue.pop(0)
            if pdir in seen:
                continue
            seen.add(pdir)
            for it in self._list(sid, st, pdir):
                fn = it.get('file_name') or ''
                if it.get('dir'):
                    if not name:
                        name = fn
                    queue.append(it.get('fid') or '')
                    continue
                if not is_video(fn):
                    continue                     # RAR5/7z 防和谐包跳过
                vids.append({'fid': it.get('fid') or '',
                             'file_name': fn,
                             'size': it.get('size') or 0,
                             'pdir_fid': it.get('pdir_fid') or '',
                             'share_fid_token': it.get('share_fid_token') or '',
                             'shareId': sid, 'stoken': st})
        uniq, seen2 = [], set()
        for v in vids:
            k = (v['file_name'], v['size'])
            if k in seen2:
                continue
            seen2.add(k)
            uniq.append(v)
        uniq.sort(key=lambda x: (ep_key(x['file_name']), -int(x['size'] or 0)))
        if not name and uniq:
            name = clean_label(uniq[0]['file_name'])
        return name, uniq

    def _refresh_tok(self, v):
        """share_fid_token 是一次性的：重列一次目录取当前有效值（结果缓存 10 分钟）"""
        key = 'tk:%s' % v['fid']
        hit = cache_get(key)
        if hit is not None:
            return hit
        try:
            for it in self._list(v['shareId'], v['stoken'], v.get('pdir_fid') or '0'):
                if it.get('fid') == v['fid']:
                    t = it.get('share_fid_token') or ''
                    if t:
                        cache_set(key, t, 600)
                        return t
        except BaseException:
            pass
        return ''

    def _want_time(self):
        """播放阶段：剩余时间还够不够再发一次请求（每次请求本身会被 http() 裁到预算内）"""
        rm = _remain()
        return rm is None or rm > 1.0

    def direct(self, v):
        sid, st = v['shareId'], v['stoken']
        toks = []
        for t in (v.get('share_fid_token') or '', self._refresh_tok(v)):
            if t and t not in toks:
                toks.append(t)
        h = {'User-Agent': UA_PC,
             'Accept': 'application/json, text/plain, */*',
             'Referer': 'https://vt.quark.cn/', 'Origin': 'https://vt.quark.cn',
             'x-clouddrive-st': 'null'}
        base = {'fid': v['fid'], 'fr': 'h5', 'pr': 'ucpro',
                'pwd_id': sid, 'stoken': st}
        # 1) rich_text：拿的是「原文件直链」——这才是 4K 原盘，优先走这条
        t0 = toks[0] if toks else ''
        for host in QK_RICH_HOSTS:
            if not self._want_time():
                return ('', '')
            p = dict(base)
            p['fid_token'] = t0
            code, hd, body = http(host + QK_RICH_PATH + '?' + _uq(p), headers=h)
            d = jload(body) or {}
            if d.get('code') == 0:
                u = (d.get('data') or {}).get('download_url') or ''
                if u.startswith('http'):
                    return (u, 'raw')
        # 2) 回落：video/preview —— 这是「转码档」，普遍只有 480p~1080p，画质明显低于原盘。
        #    壳里的 m3u8 也播不了（实测 P5 不行），所以带 m3u8 的一律不要。
        if not ALLOW_PREVIEW:
            return ('', '')
        for site, fr in (('https://vt.quark.cn', 'h5'), ('https://pan.quark.cn', 'pc')):
            if not self._want_time():
                return ('', '')
            p = dict(base)
            p['fid_token'] = t0
            p['fr'] = fr
            p['resolution'] = 'low,normal,high,super,2k,4k'
            p['supports'] = 'fmp4,dolby_vision'
            hh = dict(h)
            hh['Referer'] = site + '/'
            hh['Origin'] = site
            code, hd, body = http(QK_VDEO + '?' + _uq(p), headers=hh)
            d = jload(body) or {}
            for u in _walk_urls(d.get('data') or {}):
                if 'quark.cn' in u and '.m3u8' not in u.lower():
                    return (u, 'preview')
        return ('', '')

    def play_headers(self):
        return {'User-Agent': UA_DL, 'Referer': 'https://pan.quark.cn/', 'Accept': '*/*'}


_QK = Quark()


# ----------------------------------------------------------------------
# 本地多线程分片代理（环境不支持就自动跳过）
# ----------------------------------------------------------------------
class _Stream(object):
    def __init__(self, url, headers):
        self.url = url
        self.headers = headers
        self.total = 0
        self.ctype = ''
        self.range_ok = False
        self.ts = 0


def _proxy_ok():
    if not PROXY_ON:
        return False
    hs, ss = _httpd()
    return bool(hs is not None and ss is not None and _thr() is not None
                and _urq()[0] is not None)


def _open(url, headers, rng=None, timeout=25):
    rq, ps = _urq()
    h = dict(headers or {})
    if rng:
        h['Range'] = rng
    req = rq.Request(url, headers=h)
    return rq.urlopen(req, timeout=timeout, context=_ctx())


def _probe(st, timeout=None):
    """探测直链大小/类型。0-0 比 0-1 更通用；部分节点不支持 Range 时退回 200。"""
    if st.ts and time.time() - st.ts < 300 and st.total:
        return
    try:
        r = _open(st.url, st.headers, 'bytes=0-0', timeout=timeout or PROBE_TIMEOUT)
        st.range_ok = (r.getcode() == 206)
        st.ctype = r.headers.get('Content-Type') or ''
        cr = r.headers.get('Content-Range') or ''
        m = re.search(r'/(\d+)\s*$', cr)
        if m:
            st.total = int(m.group(1))
        else:
            try:
                st.total = int(r.headers.get('Content-Length') or 0)
            except BaseException:
                st.total = 0
        try:
            r.close()
        except BaseException:
            pass
        st.ts = time.time()
    except BaseException as e:
        log('probe fail', str(e)[:60])


_POOL = [None, False]


def _pool():
    if not _POOL[1]:
        _POOL[1] = True
        m = _fut()
        if m is not None:
            try:
                _POOL[0] = m.ThreadPoolExecutor(max_workers=max(4, PROXY_THREADS + 2))
            except BaseException:
                _POOL[0] = None
    return _POOL[0]


def _seg(url, headers, a, b, retry=2):
    for i in range(retry + 1):
        try:
            r = _open(url, headers, 'bytes=%d-%d' % (a, b))
            data = r.read()
            try:
                r.close()
            except BaseException:
                pass
            if data:
                return data
        except BaseException as e:
            if i >= retry:
                log('seg fail', a, b, str(e)[:50])
    return b''


def _pipe(st, start, end, wfile):
    if end is None:
        end = st.total - 1
    if end is None or end < start:
        return
    if start > 0 and not st.range_ok:
        return                            # 源不支持 Range，seek 无解，宁可断开也别给错位数据
    chunk = max(1 << 20, int(PROXY_CHUNK))
    segs = [(p, min(p + chunk - 1, end)) for p in range(start, end + 1, chunk)]
    pool = _pool()
    if pool is None:                     # 没有线程池：顺序拉
        for s in segs:
            data = _seg(st.url, st.headers, s[0], s[1])
            if not data:
                return
            try:
                wfile.write(data)
            except BaseException:
                return
        return
    win = max(2, int(PROXY_THREADS))
    pending = {}
    it = iter(segs)
    for _ in range(win):
        try:
            s = next(it)
        except StopIteration:
            break
        pending[s] = pool.submit(_seg, st.url, st.headers, s[0], s[1])
    for s in segs:
        fut = pending.pop(s, None)
        if fut is None:
            fut = pool.submit(_seg, st.url, st.headers, s[0], s[1])
        try:
            data = fut.result()
        except BaseException:
            data = b''
        if not data:
            return
        try:
            wfile.write(data)
        except BaseException:
            return                       # 播放器断开（seek/关闭）
        try:
            ns = next(it)
            pending[ns] = pool.submit(_seg, st.url, st.headers, ns[0], ns[1])
        except StopIteration:
            pass


_PROXY = {'srv': None, 'port': 0, 'items': {}, 'lock': None}


def _make_handler():
    hs, ss = _httpd()
    if hs is None:
        return None
    Base = hs.BaseHTTPRequestHandler

    class _Handler(Base):
        protocol_version = 'HTTP/1.1'

        def log_message(self, *a):
            pass

        def do_HEAD(self):
            self._serve(False)

        def do_GET(self):
            self._serve(True)

        def _client_ok(self):
            # 监听 0.0.0.0 后只放行本机/内网，别把通道暴露给外网
            try:
                ip = (self.client_address or ('',))[0]
            except BaseException:
                ip = ''
            return (ip.startswith('127.') or ip == '::1' or ip.startswith('10.')
                    or ip.startswith('192.168.') or ip.startswith('172.')
                    or ip.startswith('::ffff:127.') or ip.startswith('::ffff:192.168')
                    or ip.startswith('::ffff:10.'))

        def _serve(self, body):
            try:
                if not self._client_ok():
                    self.send_response(403)
                    self.send_header('Content-Length', '0')
                    self.send_header('Connection', 'close')
                    self.close_connection = True
                    self.end_headers()
                    return
                sid = (self.path or '').split('?')[0].rstrip('/').rsplit('/', 1)[-1]
                st = _PROXY['items'].get(sid)
                if st is None and '.' in sid:      # id 尾巴上的 .mkv/.mp4 是给播放器看的
                    st = _PROXY['items'].get(sid.rsplit('.', 1)[0])
                if st is None:
                    self.send_response(404)
                    self.send_header('Content-Length', '0')
                    self.end_headers()
                    return
                _probe(st)
                rng = self.headers.get('Range') or ''
                start, end = 0, (st.total - 1 if st.total else None)
                if rng.startswith('bytes='):
                    a, b = (rng[6:].split('-', 1) + [''])[:2]
                    if a.strip():
                        start = int(a)
                    if b.strip():
                        end = int(b)
                    elif st.total:
                        end = st.total - 1
                if st.total and end is None:
                    end = st.total - 1
                if end is not None and end < start:
                    end = st.total - 1 if st.total else start
                length = (end - start + 1) if (end is not None) else None
                self.send_response(206 if (rng and st.range_ok) else 200)
                _ct = CT_MAP.get(os.path.splitext(sid)[1].lower()) or st.ctype \
                    or 'application/octet-stream'
                self.send_header('Content-Type', _ct)
                if st.range_ok and st.total:
                    self.send_header('Content-Range',
                                     'bytes %d-%d/%d' % (start, end, st.total))
                if length is not None:
                    self.send_header('Content-Length', str(length))
                self.send_header('Accept-Ranges', 'bytes')
                # 每请求一条连接：大小未知时也不会让播放器等在 keep-alive 上干耗
                self.send_header('Connection', 'close')
                self.close_connection = True
                if not body or length == 0:
                    self.end_headers()
                    return
                # 发头之前先真读一小段：夸克真链过期时给 502，
                # 播放器会立刻报错/重试，而不是收到 200 空体后黑屏干等
                head_len = min(262144, length)
                first = _seg(st.url, st.headers, start,
                             start + head_len - 1, retry=1)
                if not first:
                    st.ts = 0                     # 让下次重新探测
                    self.send_response(502)
                    self.send_header('Content-Length', '0')
                    self.end_headers()
                    return
                self.end_headers()
                try:
                    self.wfile.write(first)
                except BaseException:
                    return
                _pipe(st, start + len(first), end, self.wfile)
            except BaseException as e:
                log('handler err', str(e)[:80])

    return _Handler


def _proxy_start():
    if not _proxy_ok():
        return 0
    if _PROXY['srv'] is not None:
        return 0 if _PROXY['srv'] is False else _PROXY['port']
    th = _thr()
    hs, ss = _httpd()
    if _PROXY['lock'] is None and th is not None:
        try:
            _PROXY['lock'] = th.Lock()
        except BaseException:
            _PROXY['lock'] = None
    lk = _PROXY['lock']
    if lk:
        lk.acquire()
    try:
        if _PROXY['srv'] is not None:
            return 0 if _PROXY['srv'] is False else _PROXY['port']
        try:
            class _Srv(ss.ThreadingMixIn, hs.HTTPServer):
                daemon_threads = True
                allow_reuse_address = True
            srv = _Srv((PROXY_BIND, 0), _make_handler())
            _PROXY['port'] = srv.server_address[1]
            t = th.Thread(target=srv.serve_forever, kwargs={'poll_interval': 0.3})
            t.daemon = True
            t.start()
            _PROXY['srv'] = srv
            log('proxy on', _PROXY['port'])
            return _PROXY['port']
        except BaseException as e:
            log('proxy start fail', str(e)[:80])
            _PROXY['srv'] = False       # 标记失败，别再反复重试
            return 0
    finally:
        if lk:
            lk.release()


def _proxy_add_st(st, ext=''):
    """把一个已探测过的 _Stream 挂到代理表里，返回路径 id。
    ext 会拼在 id 后面（如 abc.mkv），让播放器能从 URL 后缀认出容器。"""
    try:
        sid = base64.urlsafe_b64encode(os.urandom(9)).decode().replace('=', '')
    except BaseException:
        sid = str(int(time.time() * 1000)) + str(len(_PROXY['items']))
    ext = str(ext or '').lower().lstrip('.')
    if ext in ('mkv', 'mp4', 'ts', 'mov', 'avi', 'flv', 'rmvb', 'm4v', 'iso'):
        sid = sid + '.' + ext
    st.ts = time.time()
    _PROXY['items'][sid] = st
    if len(_PROXY['items']) > 300:
        for k, _ in sorted(_PROXY['items'].items(), key=lambda x: x[1].ts)[:80]:
            _PROXY['items'].pop(k, None)
    return sid


def _proxy_add(url, headers, ext=''):
    try:
        sid = base64.urlsafe_b64encode(os.urandom(9)).decode().replace('=', '')
    except BaseException:
        sid = str(int(time.time() * 1000)) + str(len(_PROXY['items']))
    ext = str(ext or '').lower().lstrip('.')
    if ext in ('mkv', 'mp4', 'ts', 'mov', 'avi', 'flv', 'rmvb', 'm4v', 'iso'):
        sid = sid + '.' + ext
    st = _Stream(url, dict(headers or {}))
    st.ts = time.time()
    _PROXY['items'][sid] = st
    if len(_PROXY['items']) > 300:
        for k, _ in sorted(_PROXY['items'].items(), key=lambda x: x[1].ts)[:80]:
            _PROXY['items'].pop(k, None)
    return sid


# ----------------------------------------------------------------------
# 分享站：片名 → 夸克分享
# ----------------------------------------------------------------------
def k4_search(kw):
    """4kzn.com：wp-json 优先（HTML 搜索页会 429）"""
    kw = str(kw or '').strip()
    if not kw:
        return []
    key = 'k4s:%s' % kw
    hit = cache_get(key)
    if hit is not None:
        return hit
    out = []
    api = (K4_SITE.rstrip('/') + '/wp-json/wp/v2/book?search=' +
           _quote(kw) + '&per_page=8&_fields=id,date,link,title')
    code, hd, body = http(api, headers={'User-Agent': UA_PC})
    d = jload(body)
    if isinstance(d, list):
        for it in d:
            t = it.get('title')
            if isinstance(t, dict):
                t = t.get('rendered') or ''
            out.append({'title': re.sub(r'<[^>]+>', '', str(t or '')),
                        'link': it.get('link') or '',
                        'date': it.get('date') or ''})
    if not out:
        h = txt(http(K4_SITE.rstrip('/') + '/?post_type=book&s=' +
                     _quote(kw), headers={'User-Agent': UA_PC})[2])
        for m in re.finditer(r'<a[^>]+href="(https?://4kzn\.com/book/\d+\.html)"[^>]*>(.*?)</a>',
                             h, re.S):
            out.append({'title': re.sub(r'<[^>]+>', '', m.group(2)).strip(),
                        'link': m.group(1), 'date': ''})
    out.sort(key=lambda x: x.get('date') or '', reverse=True)
    uniq, seen = [], set()
    for it in out:
        if not it['link'] or it['link'] in seen:
            continue
        seen.add(it['link'])
        uniq.append(it)
    cache_set(key, uniq, CACHE_TTL)
    return uniq


def pomo_search(kw):
    """pomo.mom：/?keyword=xx，卡片 <a href="/id"><img alt="片名">"""
    kw = str(kw or '').strip()
    if not kw:
        return []
    key = 'ps:%s' % kw
    hit = cache_get(key)
    if hit is not None:
        return hit
    url = POMO_SITE.rstrip('/') + '/?keyword=' + _quote(kw)
    code, hd, body = http(url, headers={'User-Agent': UA_PC,
                                        'Referer': POMO_SITE + '/',
                                        'Accept': 'text/html,application/xhtml+xml,*/*'})
    h = txt(body)
    out, seen = [], set()
    for m in RE_POMO_CARD.finditer(h):
        link, gid, seg = m.group(1), m.group(2), m.group(3)
        if gid in seen:
            continue
        am = re.search(r'alt="([^"]{1,80})"', seg)
        nm = am.group(1) if am else ''
        if not nm:
            hm = re.search(r'<h3[^>]*>(.*?)</h3>', seg, re.S)
            nm = re.sub(r'<[^>]+>', '', hm.group(1)) if hm else ''
        seen.add(gid)
        out.append({'title': nm.strip(), 'link': link, 'date': ''})
    cache_set(key, out, CACHE_TTL)
    return out


def k4_links(link):
    """拉文章页，抽网盘分享链接（夸克优先）"""
    code, hd, body = http(link, headers={'User-Agent': UA_PC})
    h = txt(body)
    links = []
    for x in RE_SHARE.findall(h):
        if x not in links:
            links.append(x)
    return ([x for x in links if 'quark' in x] +
            [x for x in links if 'uc.cn' in x] +
            [x for x in links if 'baidu' in x])


def find_share(name, year=''):
    """片名(+年份) → (分享链接, 夸克文件列表, 来源标题)。失败返回 None"""
    nm = norm_title(name)
    if not nm:
        return None
    key = 'fs:%s|%s|%s' % (nm, year or '', ''.join(PROVIDERS))
    hit = cache_get(key)
    if hit is not None:
        return hit or None
    short = re.split(r'[:：\-–—]', str(name))[0].strip()
    t0 = time.time()
    for pname in PROVIDERS:
        if time.time() - t0 > FIND_BUDGET:
            log('find_share 预算用尽', name)
            break
        sfn = {'4kzn': k4_search, 'pomo': pomo_search}.get(pname)
        if sfn is None:
            continue
        try:
            cands = sfn(name)
            if not cands and short and short != str(name):
                cands = sfn(short)          # 去副标题再搜一次
        except BaseException:
            continue
        if not cands:
            continue
        picked, loose = [], []
        for c in cands:
            cn = norm_title(c['title'])
            if not cn:
                continue
            if cn == nm or nm in cn or cn in nm:
                picked.append(c)
            elif year and str(year) in str(c['title']) and nm[:4] in cn:
                picked.append(c)
            else:
                loose.append(c)
        picked = picked or loose[:2]        # 兜底：拿前两篇试一下
        tried = 0
        for c in picked:
            if tried >= int(K4_MAX_TRY) or (time.time() - t0) > FIND_BUDGET:
                break
            tried += 1
            for link in k4_links(c['link']):
                if 'quark' not in link:
                    continue                # 本期只做夸克
                try:
                    movie, files = _QK.scan(link)
                except BaseException as e:
                    log('scan fail', link[:50], str(e)[:40])
                    continue
                if not files:
                    continue
                val = (link, files, '%s·%s' % (pname, c['title']))
                cache_set(key, val, CACHE_TTL)
                return val
    cache_set(key, None, 1800)              # 失败也缓存 30 分钟
    return None


def _parse_play_url(pu):
    """把采集接口的 vod_play_url 解析成 [(集名, m3u8 url)]。
    形状：'正片$https://x/index.m3u8#第2集$https://y/2.m3u8'（可能带 $$$ 多线路）"""
    out = []
    pu = str(pu or '')
    for grp in pu.split('$$$'):
        for ep in grp.split('#'):
            ep = ep.strip()
            if not ep or '$' not in ep:
                continue
            lab, u = ep.rsplit('$', 1)
            u = u.strip()
            if not u.startswith('http'):
                continue
            # 只留能直接播的：采集站有的给的是 /play/xxx 网页，壳播不了
            low = u.lower().split('?')[0]
            if not (low.endswith('.m3u8') or low.endswith('.mp4')):
                continue
            out.append((clean_label(lab) or '正片', u))
        if out:
            break                      # 只取第一条线路，避免集数爆炸
    return out[:FB_MAX]


def fb_search_all(name, year=''):
    """夸克分享没命中时的兜底：从多个公开采集接口按片名取 m3u8 直链。
    返回 [(源名, 片名, [(集名,url)], 备注)]，各源都可能给出（某节点 503 时能切另一条）。"""
    nm = norm_title(name)
    if not nm:
        return []
    key = 'fb:%s' % nm
    hit = cache_get(key)
    if hit is not None:
        return hit or []
    short = re.split(r'[:：\-–—]', str(name))[0].strip()
    out, seen = [], set()
    _t0 = time.time()
    for pname, api in FB_APIS:
        if len(out) >= int(FB_WANT) or (time.time() - _t0) > FB_BUDGET:
            break
        got = None
        for wd in ([name, short] if short and short != str(name) else [name]):
            if not wd or got:
                continue
            try:
                d = cms({'ac': 'detail', 'wd': wd}, timeout=min(6.0, max(2.0, FB_BUDGET - (time.time() - _t0))), api=api)
            except BaseException:
                continue
            for v in (d.get('list') or [])[:5]:
                cn = norm_title(v.get('vod_name') or '')
                if not cn or not (cn == nm or nm in cn or cn in nm):
                    continue
                eps = _parse_play_url(v.get('vod_play_url'))
                if eps:
                    got = (pname, v.get('vod_name') or name, eps,
                           str(v.get('vod_remarks') or ''))
                    break
        if got and got[2][0][1] not in seen:
            seen.add(got[2][0][1])
            out.append(got)
    cache_set(key, out, CACHE_TTL if out else 1800)
    return out


# ----------------------------------------------------------------------
# 星影4K（CMS）
# ----------------------------------------------------------------------
def cms(params, timeout=None, api=None):
    d = jload(http(api or SX4K_API, headers={'User-Agent': UA_PC}, params=params,
                   timeout=timeout or TIMEOUT)[2]) or {}
    return d if isinstance(d, dict) else {}


def cms_classes():
    hit = cache_get('sx4k:classes')
    if hit is not None:
        return hit
    d = cms({'ac': 'list'})
    out = []
    for c in (d.get('class') or []):
        tid = str(c.get('type_id') or '')
        nm = str(c.get('type_name') or '')
        if tid and nm:
            out.append({'type_id': tid, 'type_name': nm})
    if not out:
        out = [dict(x) for x in FALLBACK_CLASSES]   # 拿不到也别让源变空
        log('classes 取不到，用内置表')
    else:
        cache_set('sx4k:classes', out, 3600)
    return out


def cms_list(tid='', pg='1', wd='', limit=20):
    p = {'ac': 'detail'}
    if wd:
        p['wd'] = wd
    else:
        p['t'] = str(tid or '1')
    p['pg'] = str(pg or '1')
    d = cms(p)
    lst = d.get('list') or []
    out = []
    for v in lst[:limit]:
        out.append({'vod_id': str(v.get('vod_id') or ''),
                    'vod_name': v.get('vod_name') or '',
                    'vod_pic': v.get('vod_pic') or '',
                    'vod_remarks': v.get('vod_remarks') or '',
                    'vod_year': str(v.get('vod_year') or '')})
    try:
        page = int(d.get('page') or pg or 1)
    except BaseException:
        page = 1
    try:
        pagecount = int(d.get('pagecount') or 1)
    except BaseException:
        pagecount = 1
    try:
        total = int(d.get('total') or len(out))
    except BaseException:
        total = len(out)
    return out, page, pagecount, total


def cms_detail(vid):
    d = cms({'ac': 'detail', 'ids': str(vid)})
    lst = d.get('list') or []
    for v in lst:
        if str(v.get('vod_id')) == str(vid):
            return v
    return lst[0] if lst else {}


# ----------------------------------------------------------------------
# 组装
# ----------------------------------------------------------------------
def _pack(info):
    try:
        return base64.urlsafe_b64encode(
            json.dumps(info, ensure_ascii=False).encode('utf-8')).decode().rstrip('=')
    except BaseException:
        return ''


def _unpack(s):
    try:
        s = str(s or '')
        s += '=' * (-len(s) % 4)
        return json.loads(base64.urlsafe_b64decode(s.encode()).decode('utf-8'))
    except BaseException:
        return {}


_RAW_BUDGET = [0.0]


def _raw_link(f):
    """把夸克真链直接写进 vod_play_url（不经过 playerContent）。
    有些壳拿到 id 后不调 playerContent，而是直接把播放地址交给播放器；
    这时只有「直填」线路能播。直链有时效，重进详情即刷新。"""
    if not RAW_LINE:
        return ''
    if _RAW_BUDGET[0] and time.time() > _RAW_BUDGET[0]:
        return ''
    ck = 'dl:%s' % f.get('fid')
    u = cache_get(ck)
    if not u:
        try:
            u, kind = _QK.direct({'fid': f['fid'], 'shareId': f['shareId'],
                                  'stoken': f['stoken'],
                                  'share_fid_token': f.get('share_fid_token') or '',
                                  'pdir_fid': f.get('pdir_fid') or ''})
        except BaseException:
            u, kind = '', ''
        if u:
            cache_set(ck, u, SHARE_TTL)
            cache_set('dk:' + str(f.get('fid')), kind, SHARE_TTL)
    if not u or ('$' in u or '#' in u):
        return ''
    if cache_get('dk:' + str(f.get('fid'))) == 'preview':
        return ''                      # 转码档不直填，避免用户看到低画质还以为源坏了
    return u


def est_mbps(size, name=''):
    """粗估码率：电影按 2 小时、剧集单集按 45 分钟。只为让用户判断带宽够不够。"""
    try:
        size = int(size or 0)
    except BaseException:
        return 0
    if size <= 0:
        return 0
    n = str(name or '').lower()
    dur = 2700.0 if (re.search(r'[Ss]\d{1,2}[Ee]\d{1,3}', n) or '第' in n) else 7200.0
    return (size * 8.0 / dur) / 1e6


def _mk_info(f, mode):
    return {'pan': 'quark', 'fid': f['fid'], 'shareId': f['shareId'],
            'stoken': f['stoken'], 'tok': f.get('share_fid_token') or '',
            'pf': f.get('pdir_fid') or '', 'm': mode,
            'x': os.path.splitext(f['file_name'])[1].lower().lstrip('.')}


def build_quark_lines(files):
    groups, iso = {}, []
    for f in files:
        if f['file_name'].lower().endswith('.iso'):
            iso.append(f)          # ISO 是 UDF 光盘镜像，绝大多数播放器打不开，单独成组
            continue
        groups.setdefault(group_of(f['file_name'], f.get('size') or 0), []).append(f)
    if iso:
        groups[G_ISO] = iso
    froms, urls, notes = [], [], []
    for g in list(G_ORDER) + ([G_ISO] if iso else []):
        arr = groups.get(g) or []
        if not arr:
            continue
        # 普通视频排前面，ISO 原盘镜像排最后（ISO 是 UDF 镜像，多数播放器打不开）
        arr.sort(key=lambda x: (x['file_name'].lower().endswith('.iso'),
                                -int(x.get('size') or 0), ep_key(x['file_name'])))
        eps, rates = [], []
        for i, f in enumerate(arr):
            sz = fmt_size(f.get('size'))
            label = clean_label(f['file_name'])
            _ext = os.path.splitext(f['file_name'])[1].lower()
            if _ext in ('.iso', '.mkv', '.mp4', '.ts', '.avi', '.rmvb', '.mov'):
                label += ' [%s]' % _ext[1:].upper()
            if sz:
                label = '%s (%s)' % (label, sz)
            mb = est_mbps(f.get('size'), f['file_name'])
            if mb:
                tag = '%s≈%.0fMbps' % (clean_label(f['file_name'])[:16], mb)
                if f['file_name'].lower().endswith('.iso'):
                    tag += '(ISO镜像)'
                rates.append(tag)
            eps.append('%s$%s' % (label, _pack(_mk_info(f, 'p'))))
            if i == 0:
                # 附加线路都用纯 ASCII 标签，避免壳对中文/符号的处理差异
                if DIRECT_LINE:
                    eps.append('%s-DIRECT$%s' % (label, _pack(_mk_info(f, 'd'))))
                if SAFE_LINE:
                    # -SAFE 走夸克转码档（通常 720p/1080p）：码率低，慢网也能播
                    eps.append('%s-SAFE$%s' % (label, _pack(_mk_info(f, 's'))))
                raw = _raw_link(f)
                if raw:
                    eps.append('%s-RAWLINK$%s' % (label, raw))
        froms.append(g)
        urls.append('#'.join(eps))
        n = '%s：%d 个文件' % (g, len(arr))
        if rates:
            n += '（' + '，'.join(rates[:3]) + '）'
        notes.append(n)
    return froms, urls, notes


def _diag(files):
    """详情页里的播放链路自检。关键是「通过本机代理实测速度」——
    播放器真正吃数据的路径就是代理，所以这里测出来的 MB/s 就是它能不能播的判据。"""
    if not DIAG or not files:
        return ''
    f0 = files[0]
    t0 = time.time()
    ck = 'dl:%s' % f0['fid']
    u = cache_get(ck)
    if not u:
        u, kind = _QK.direct({'fid': f0['fid'], 'shareId': f0['shareId'],
                              'stoken': f0['stoken'],
                              'share_fid_token': f0.get('share_fid_token') or '',
                              'pdir_fid': f0.get('pdir_fid') or ''})
        if u:
            cache_set(ck, u, SHARE_TTL)
            cache_set('dk:' + str(f0.get('fid')), kind, SHARE_TTL)
    dt = time.time() - t0
    out = []
    if not u:
        out.append('[自检] 直链 %.1fs 为空 ✗（网盘限流/分享失效）' % dt)
        return '｜'.join(out)
    out.append('[自检] 直链 %.1fs ✓' % dt)
    port = 0
    try:
        port = _proxy_start()
    except BaseException:
        port = 0
    if not port:
        out.append('代理未启动（壳里没 http.server/线程），只能给直连')
        return '｜'.join(out)
    out.append('代理:%d ✓' % port)
    if int(DIAG) < 2:
        return '｜'.join(out)
    # 通过代理真读一段，量出这台设备实际能到多少 MB/s
    try:
        h = _QK.play_headers()
        st = _Stream(u, h)
        _probe(st, timeout=min(PROBE_TIMEOUT, 3.0))
        if not st.range_ok:
            out.append('代理探测未拿到 206（可能被限流）')
            return '｜'.join(out)
        sid = _proxy_add_st(st, os.path.splitext(f0['file_name'])[1] or '')
        pu = 'http://%s:%d/s/%s' % (PLAY_HOST, port, sid)
        budget = max(3.0, min(DIAG_BUDGET, 6.0) - (time.time() - t0))
        need = 12 << 20          # 取 12MB：足够体现并发吞吐，又不至于把详情页拖太久
        _u = _urq()[0]
        if _u is None:
            return '｜'.join(out + ['无 urllib，测不了速'])
        req = _u.Request(pu, headers={'Range': 'bytes=0-%d' % (need - 1),
                                      'User-Agent': UA_PC})
        t1 = time.time()
        got = b''
        try:
            rp = _u.urlopen(req, timeout=max(2.0, budget))
            while len(got) < need:
                b = rp.read(min(262144, need - len(got)))
                if not b:
                    break
                got += b
                if time.time() - t1 > budget:
                    break
            try:
                rp.close()
            except BaseException:
                pass
        except BaseException:
            pass
        sec = max(0.05, time.time() - t1)
        mbs = (len(got) / 1048576.0) / sec
        if not got:
            out.append('代理试读 0 字节 ✗（真链过期或夸克拒绝）')
            return '｜'.join(out)
        out.append('本机实测 %.2fMB/s≈%.0fMbps（%dKB/%.1fs；免登录通道总量封顶约16Mbps）'
                   % (mbs, mbs * 8, len(got) // 1024, sec))
        # 和片源码率对照，直接给「能不能播」的结论
        sz = int(f0.get('size') or 0)
        mb = est_mbps(sz, f0['file_name']) if sz else 0
        if mb:
            have = mbs * 8
            ratio = mb / max(0.1, have)
            if ratio <= 0.9:
                out.append('本片约 %.0fMbps vs 实测 %.0fMbps → 够播 ✓' % (mb, have))
            elif ratio <= 1.3:
                out.append('本片约 %.0fMbps vs 实测 %.0fMbps → 勉强（会频繁缓冲）' % (mb, have))
            else:
                out.append('本片约 %.0fMbps vs 实测 %.0fMbps → 不够，差 %.1f 倍 ✗'
                           '（必卡/黑屏；点最省带宽那条或换小体积分享）'
                           % (mb, have, ratio))
    except BaseException as e:
        out.append('试读异常 %s' % str(e)[:40])
    return '｜'.join(out)


def detail_obj(vid):
    _RAW_BUDGET[0] = time.time() + max(0.0, float(RAW_BUDGET or 4))
    v = cms_detail(vid)
    if not v:
        return {'list': [{'vod_id': str(vid), 'vod_name': '获取失败',
                          'vod_content': 'sx4k 详情接口没有返回这条'}]}
    name = v.get('vod_name') or ''
    year = str(v.get('vod_year') or '')
    ticket_from = v.get('vod_play_from') or ''
    ticket_url = v.get('vod_play_url') or ''

    parts, meta = [], []
    for k, lbl in (('vod_year', '年份'), ('vod_area', '地区'),
                   ('vod_actor', '主演'), ('vod_director', '导演'),
                   ('vod_remarks', '备注')):
        if v.get(k):
            meta.append('%s：%s' % (lbl, str(v.get(k))[:80]))
    if meta:
        parts.append(' / '.join(meta))
    if v.get('vod_content'):
        parts.append(str(v.get('vod_content')))
    parts.insert(0, '【sx4k_guest v%s】' % VERSION)   # 详情页首行标版本，方便核对壳里跑的是哪一版

    froms, urls = [], []
    got = None
    try:
        got = find_share(name, year)
    except BaseException as e:
        parts.append('[夸克匹配异常：%s]' % str(e)[:60])

    if got:
        link, files, title = got
        froms, urls, notes = build_quark_lines(files)
        parts.append('夸克来源：%s %s' % (title, link))
        if notes:
            parts.append('线路：' + '；'.join(notes) + '（-DIRECT 给真链，-RAWLINK 直填播放地址）')
        parts.append('免登录游客直链，走本机多线程代理；每组第一条另有 -DIRECT / -SAFE 线')
        _n_iso = len([f for f in files if f['file_name'].lower().endswith('.iso')])
        if _n_iso:
            parts.append('[建议] 本片含 ISO 光盘镜像（%d 个，在最后一组 SX4K-ISO）：'
                         'TVBox/影视仓的播放器基本不支持 ISO，点它多半播不了；'
                         '优先点带 [MKV] / [MP4] 的线路。' % _n_iso)
        _mbs = [est_mbps(f.get('size'), f['file_name']) for f in files]
        _mx = max(_mbs) if _mbs else 0
        # 先点最省带宽那条：大原盘 4K 在带宽/解码不够的设备上必失败，
        # 让它先播出来确认「链路通」，再往上试高码率
        _mn = None
        for f in files:
            if f['file_name'].lower().endswith('.iso'):
                continue
            m = est_mbps(f.get('size'), f['file_name'])
            if m and (_mn is None or m < _mn[0]):
                _mn = (m, f['file_name'], str(f.get('size') or 0))
        if _mn and len([f for f in files if not f['file_name'].lower().endswith('.iso')]) > 1:
            parts.append('[先试这条] 本片最省带宽的是「%s」约 %.0fMbps——'
                         '带宽或解码不够时，从这条开始点，能出画面就说明链路通。'
                         % (clean_label(_mn[1])[:40], _mn[0]))
        if _mx > 40:
            parts.append('[提示] 最高约 %.0f Mbps。播不动的两条常见原因：①带宽不够 '
                         '(壳走 -DIRECT 直连夸克，用的才是你自己的网速)；'
                         '②播放器解不动 10bit/杜比视界。先点 -DIRECT 那条试；若本片只有 ISO 没有 MKV/MP4，换一部片子验证。' % _mx)
        try:
            dg = _diag(files)
            if dg:
                parts.append(dg)
        except BaseException:
            pass
    else:
        parts.append('[暂未匹配到可用的夸克分享，先给源站票据线路；'
                     '此线路通常播不了，稍后重试或换源]')
        if ticket_from and ticket_url:
            froms = ['SX4K-TICKET']
            urls = [ticket_url]

    # 1080P 备用组：公开采集接口的 m3u8 直链。夸克 4K 没命中时它就是主线，
    # 夸克命中了也留着——4K 码率超出带宽时可以切它流畅看
    if FALLBACK_LINE:
        _fbs = []
        try:
            _fbs = fb_search_all(name, year)
        except BaseException:
            _fbs = []
        if _fbs:
            _line, _names = [], []
            for _pname, _vn, _eps, _rem in _fbs:
                if len(_eps) > 3:                  # 剧集：只挂第一个源，避免集数翻倍
                    if _names:
                        break
                _names.append(_pname)
                for _i, (_lb, _u) in enumerate(_eps):
                    _tag = ('[备·%s]%s' % (_pname, _lb)) if _i == 0 \
                        else ('[备·%s]%d.%s' % (_pname, _i + 1, _lb))
                    _line.append('%s$%s' % (_tag[:44], _pack({'k': 'fb', 'u': _u})))
            if _line:
                froms = list(froms) + ['SX4K-1080P']
                urls = list(urls) + ['#'.join(_line)]
                parts.append('[1080P 备用] 来自 %s，共 %d 条｜夸克 4K 没命中时靠它，'
                             '4K 卡顿或某节点 503 时也可以切另一条流畅看。'
                             % ('/'.join(_names), len(_line)))
        elif not got:
            parts.append('[1080P 备用也没搜到：这个片名在备用接口里同样没有，'
                         '可能片名不一致或该片无网络资源]')

    if PROBE_LINES:
        eps = []
        for lab, k in (('P1-PLAIN-360P', 'plain'), ('P2-HDR-STR-360P', 'hdrs'),
                       ('P3-HDR-MAP-360P', 'hdrm'), ('P4-PROXY-360P', 'prox'),
                       ('P5-M3U8-HLS', 'm3u8'), ('P6-HTTP-360P', 'http'),
                       ('P7-RAWLINK-360P', 'raw')):
            if k == 'raw':
                eps.append('%s$%s' % (lab, PROBE_URL))   # 裸 URL，模拟「直填」
            else:
                eps.append('%s$%s' % (lab, _pack({'k': k})))
        froms = list(froms) + ['SX4K-PROBE']
        urls = list(urls) + ['#'.join(eps)]
        parts.append('[探针] 最后一组 SX4K-PROBE 是 360P 公网小样片（几百KB~23MB），'
                     '画质本来就低，只用来验证「能不能播」；要看 4K 请点上面 SX4K-4K-* 组。')

    vod = dict(v)
    vod['vod_play_from'] = '$$$'.join(froms)
    vod['vod_play_url'] = '$$$'.join(urls)
    vod['vod_content'] = '\n'.join([x for x in parts if x])
    return {'list': [vod]}


def play_obj(flag, pid):
    raw = str(pid or '').strip()
    if not raw:
        return {'parse': 0, 'url': '', 'error': '播放参数为空'}
    # 不同壳传进来的形状不一样，这里全部兼容：
    #   label$code（标准）/ 只有 code（壳自己拆过 $）/ 整段 from（含 # 分集）
    if '#' in raw:
        raw = raw.split('#')[0].strip()
    if '$' in raw:
        label, code = raw.split('$', 1)
        if '$' in code:                     # 极少见：多段 $
            code = code.split('$')[0]
    else:
        label, code = '', raw
    code = code.strip()
    if code.startswith('http'):             # 「直填」线：vod_play_url 里就是真链
        return {'parse': 0, 'url': code, 'header': _QK.play_headers()}
    info = _unpack(code)
    if not info:
        if RE_SX_TICKET.match(code.strip()) or RE_SX_TICKET.match(raw.strip()):
            return {'parse': 0, 'url': '',
                    'error': '这是源站的网盘票据（%s），本站不放真链、本地播不了；'
                             '等本源匹配到夸克分享后再点这个片子' % code.strip()[:16]}
        return {'parse': 0, 'url': '', 'error': '播放参数解析失败'}
    k = info.get('k')
    if k:
        ua = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 ' \
             '(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        hh = {'User-Agent': ua}
        if k in ('pub', 'pub2'):
            return {'parse': 0, 'url': PROBE_URL2 if k == 'pub2' else PROBE_URL,
                    'header': hh}
        if k == 'plain':                       # 最简：只有 url，没有 header
            return {'parse': 0, 'url': PROBE_URL}
        if k == 'hdrs':                        # header 用字符串形式
            return {'parse': 0, 'url': PROBE_URL, 'header': 'User-Agent$' + ua}
        if k == 'hdrm':                        # header 用字典形式
            return {'parse': 0, 'url': PROBE_URL, 'header': hh}
        if k == 'm3u8':                        # 换成 m3u8 形态试
            return {'parse': 0, 'url': PROBE_M3U8, 'header': hh}
        if k == 'prox':                        # 走本机代理
            port = _proxy_start()
            if port:
                sid = _proxy_add(PROBE_URL, hh, 'mp4')
                return {'parse': 0, 'url': 'http://%s:%d/s/%s' % (PLAY_HOST, port, sid),
                        'header': hh}
            return {'parse': 0, 'url': PROBE_URL, 'header': hh}
        if k == 'http':                        # 明文 http，测壳是否只吃 http
            return {'parse': 0, 'url': PROBE_HTTP, 'header': hh}
        if k == 'fb':                          # 1080P 备用：采集接口给的 m3u8 直链
            u = str(info.get('u') or '')
            if not u.startswith('http'):
                return {'parse': 0, 'url': '', 'error': '备用直链为空'}
            return {'parse': 0, 'url': u,
                    'header': {'User-Agent': ua,
                               'Referer': u.rsplit('/', 1)[0] + '/'}}
        if k == 'raw':                         # 真链直填：不经 playerContent 也能播
            return {'parse': 0, 'url': PROBE_URL, 'header': hh}
        if k == 'pubp':
            port = _proxy_start()
            if port:
                sid = _proxy_add(PROBE_URL, hh)
                return {'parse': 0, 'url': 'http://%s:%d/s/%s' % (PLAY_HOST, port, sid),
                        'header': hh}
            return {'parse': 0, 'url': PROBE_URL, 'header': hh}
        return {'parse': 0, 'url': PROBE_URL, 'header': hh}
    if info.get('pan') != 'quark':
        return {'parse': 0, 'url': '', 'error': '暂只支持夸克线路'}

    # v1.4：整个播放链路限时，绝不让壳停在「正在获取播放信息」
    _DL[0] = time.time() + max(3.0, float(PLAY_BUDGET or 8))
    try:
        return _play_core(info)
    except BaseException as e:
        return {'parse': 0, 'url': '', 'error': '播放异常：%s' % str(e)[:80]}
    finally:
        _DL[0] = 0.0


def _play_core(info):
    ck = 'dl:%s' % info.get('fid')
    mode = str(info.get('m') or 'p')
    ck = ('dlp:%s' % info.get('fid')) if mode == 's' else ck
    u = cache_get(ck)
    if not u:
        v = {'fid': info.get('fid'), 'shareId': info.get('shareId'),
             'stoken': info.get('stoken'), 'share_fid_token': info.get('tok') or '',
             'pdir_fid': info.get('pf') or ''}
        try:
            if mode == 's':
                global ALLOW_PREVIEW
                _old_ap = ALLOW_PREVIEW
                ALLOW_PREVIEW = 1
                try:
                    u, kind = _QK.direct(v)
                finally:
                    ALLOW_PREVIEW = _old_ap
            else:
                u, kind = _QK.direct(v)
        except BaseException as e:
            return {'parse': 0, 'url': '', 'error': '取直链失败：%s' % str(e)[:70]}
        if not u:
            rm = _remain()
            why = '取直链超时（网络到夸克不通或被限流）' if (rm is not None and rm <= 1.2) \
                else '夸克免登直链为空（分享失效/被限流）'
            return {'parse': 0, 'url': '', 'error': why + '，稍后重试或换其它源'}
        cache_set(ck, u, SHARE_TTL)

    h = _QK.play_headers()
    v = {'fid': info.get('fid'), 'shareId': info.get('shareId'),
         'stoken': info.get('stoken'), 'share_fid_token': info.get('tok') or '',
         'pdir_fid': info.get('pf') or ''}
    st = _Stream(u, h)
    _probe(st, timeout=min(PROBE_TIMEOUT, max(1.5, _remain() or 4)))
    # 直链可能已过期（夸克约 6 小时）：探不到大小就重取一次，别拿死链给播放器
    if not st.total and (_remain() is None or _remain() > 2.0):
        try:
            u2, _k2 = _QK.direct(v)
        except BaseException:
            u2 = ''
        if u2 and u2 != u:
            u = u2
            cache_set(ck, u, SHARE_TTL)
            st = _Stream(u, h)
            _probe(st, timeout=min(PROBE_TIMEOUT, max(1.5, _remain() or 4)))
        else:
            cache_set(ck, None, 1)             # 清掉坏缓存

    if str(info.get('m') or 'p') == 'd':        # 「·直连」线：不经代理，直接给夸克真链
        return {'parse': 0, 'url': u, 'header': h}
    port = _proxy_start()
    if port:
        sid = _proxy_add_st(st, info.get('x') or '')
        return {'parse': 0, 'url': 'http://%s:%d/s/%s' % (PLAY_HOST, port, sid),
                'header': h}
    return {'parse': 0, 'url': u, 'header': h}


# ----------------------------------------------------------------------
# 对外入口：模块级函数 + Spider 类（不继承壳的 base，和骨架源一致）
# ----------------------------------------------------------------------
def init(extend=''):
    global SX4K_API, K4_SITE, POMO_SITE, K4_MAX_TRY, PROXY_ON
    global PROXY_THREADS, PROXY_CHUNK, TIMEOUT, PLAY_BUDGET, PLAY_REQ_TIMEOUT
    global DIRECT_LINE, DIAG, PROBE_LINES, PLAY_HOST, PROXY_BIND
    try:
        ext = extend
        if isinstance(ext, str):
            ext = ext.strip()
            if ext.startswith('?'):
                ext = ext[1:].strip()
            ext = json.loads(ext) if ext.startswith('{') else {}
        if not isinstance(ext, dict):
            ext = {}
        SX4K_API = str(ext.get('sx4k_api') or SX4K_API)
        K4_SITE = str(ext.get('k4_site') or K4_SITE)
        POMO_SITE = str(ext.get('pomo_site') or POMO_SITE)
        K4_MAX_TRY = int(ext.get('k4_try') or K4_MAX_TRY)
        PROXY_ON = bool(int(ext.get('proxy', 1)))
        PROXY_THREADS = int(ext.get('threads') or PROXY_THREADS)
        PROXY_CHUNK = int(ext.get('chunk') or PROXY_CHUNK)
        TIMEOUT = int(ext.get('timeout') or TIMEOUT)
        PLAY_BUDGET = float(ext.get('play_budget') or PLAY_BUDGET)
        PLAY_REQ_TIMEOUT = float(ext.get('play_timeout') or PLAY_REQ_TIMEOUT)
        DIRECT_LINE = int(ext.get('direct_line', DIRECT_LINE))
        DIAG = int(ext.get('diag', DIAG))
        PROBE_LINES = int(ext.get('probe_lines', PROBE_LINES))
        PLAY_HOST = str(ext.get('play_host') or PLAY_HOST)
        PROXY_BIND = str(ext.get('proxy_bind') or PROXY_BIND)
    except BaseException:
        pass
    return True


def getName():
    return NAME


def homeContent(filter=False):
    try:
        return {'class': cms_classes(), 'filters': {}}
    except BaseException:
        return {'class': [dict(x) for x in FALLBACK_CLASSES], 'filters': {}}


def homeVideoContent():
    try:
        return {'list': cms_list('1', '1')[0]}
    except BaseException:
        return {'list': []}


def categoryContent(tid, pg='1', filter=False, extend=None):
    try:
        lst, page, pagecount, total = cms_list(str(tid or '1'), str(pg or '1'))
    except BaseException:
        lst, page, pagecount, total = [], 1, 1, 0
    return {'list': lst, 'page': page, 'pagecount': pagecount,
            'limit': len(lst), 'total': max(total, len(lst))}


def searchContent(key, quick=False, pg='1'):
    try:
        lst, page, pagecount, total = cms_list(wd=str(key or ''), pg=str(pg or '1'))
    except BaseException:
        lst, page, pagecount, total = [], 1, 1, 0
    return {'list': lst, 'page': page, 'pagecount': pagecount,
            'limit': len(lst), 'total': max(total, len(lst))}


def detailContent(ids):
    try:
        vid = ids[0] if isinstance(ids, (list, tuple)) and ids else ids
        return detail_obj(str(vid or ''))
    except BaseException as e:
        log('detail err', str(e)[:80])
        return {'list': [{'vod_id': str(ids), 'vod_name': '详情获取失败',
                          'vod_content': '详情获取失败：%s' % str(e)[:80]}]}


def playerContent(flag, id, vipFlags=None):
    try:
        return play_obj(flag, id)
    except BaseException as e:
        return {'parse': 0, 'url': '', 'error': '播放出错：%s' % str(e)[:80]}


class Spider(object):
    """不继承 base.spider，避免导入期和壳互相影响；壳只按方法名调用。"""

    def __init__(self):
        pass

    def getName(self):
        return getName()

    def init(self, extend=''):
        return init(extend)

    def homeContent(self, filter=False):
        return homeContent(filter)

    def homeVideoContent(self):
        return homeVideoContent()

    def categoryContent(self, tid, pg='1', filter=False, extend=None):
        return categoryContent(tid, pg, filter, extend)

    def searchContent(self, key, quick=False, pg='1'):
        return searchContent(key, quick, pg)

    def detailContent(self, ids):
        return detailContent(ids)

    def playerContent(self, flag, id, vipFlags=None):
        return playerContent(flag, id, vipFlags)

    def destroy(self):
        return None
