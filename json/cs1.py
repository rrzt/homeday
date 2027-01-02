# -*- coding: utf-8 -*-
"""AppDrama  ——  tvtool 解析 JAR 还原器生成（0.25.26）

来源：666.jar  Lcom/github/catvod/spider/AppDrama;
站点类型：私有签名协议（threepart）
公钥：RSA-1024（来自类常量，可解析出 n/e）
报文：AES 封包 + protobuf（请求）/ protobuf（响应）
host：运行时从下发配置取（https://1851089669.cdn.123clouddisk.com/1851089669/44107727）

TODO: host 运行时优先从下发配置取，配置挂了可用 SPEC["hosts"]["main"]

参数自证（★按真实响应反推 ★?推断 ／ ☆同型默认——显示不对先查 ☆ 项）：
  详情字段号  ★ cover content lines name actor director area year remarks
  列表字段号  ★ id name pic remark
  pid 键名    vodPlayFrom / -（按方法名认的）
  报文体层号  wrap=3

这类源与「私有 JSON 接口源」的区别：常量是明文的，但**每次请求都要现算签名**，
且请求体是 protobuf。所以不能照 B1 的 GET 模板套，必须带着加密内核一起发。
改动优先看 SPEC；SPEC 里的密钥候选是从常量池按形态抽的，若某个站换了名称，
重新跑一次还原即可。

自检顺序（出问题时按这个查）：
1. 分类能不能出来 —— 出来说明 host 与明文 GET 通路正常
2. 列表能不能出来 —— 出来说明三签名与 AES 封包都对
3. 详情有没有剧集 —— 说明 protobuf 字段编号对
4. 播放能不能出直链 —— 说明解析接口通
"""

import json
import time

VERSION = '0.25.26'

SPEC = {'name': 'AppDrama',
 'class': 'Lcom/github/catvod/spider/AppDrama;',
 'jar': '666.jar',
 'kind': 'sigp',
 'style': 'threepart',
 'ua': 'okhttp/3.12.1',
 'hosts': {'main': 'http://43.241.18.119:18004',
           'config': 'https://1851089669.cdn.123clouddisk.com/1851089669/44107727'},
 'sign': {'pub': 'MIGfMA0GCSqGSIb3DQEBAQUAA4GNADCBiQKBgQCfb1zXXFdNP2sI2q2AWkrZ+PcKF9qCGZt5cnNWgKInqxMdoJRmXz6I2ihzoEJBfnAcY9QCho23XiPLiaeIasvMxnH1CaxUbmqb9MGncx1Qn8CrwphL9pp9UGINHs2jp2R8kBTD84I2MXEEmaLaRSJwoHZWqllNYlDaL0E4EmWDNwIDAQAB',
          'pub_bits': 1024,
          'body_key': 'V04XQZNYRWN6T0JODZFIAG5CTZB3PT0=',
          'iv': 'OC1A06E197EF10CF3F6058CA7A803B5E',
          'cbc_key': 'ed5fdsgucxumegqa',
          'vapp': '6001',
          'sig_key': 'sig',
          'rand_key': 'random_str',
          'ts_key': 'timestamp',
          'sig2_key': 'sig2',
          'sig3_key': 'sig3',
          'cut': 8,
          'rand_len': 16,
          'body_cut': 20,
          'body_pre': 8,
          'body_rand': 20},
 'wire': {'wrap': 3, 'items': 1, 'pagecount': 9999},
 'fields': {'list': {'id': 3,
                     'name': 5,
                     'pic': 2,
                     'remark': 13,
                     'page_size': 21,
                     'order_param': 'vodOrderBy',
                     'order_default': '最新',
                     'filter_map': {'地区': 'vodArea',
                                    '语言': 'vodLang',
                                    '类型': 'vodClass',
                                    '年份': 'vodYear'},
                     'size_param': 'pagesize',
                     'type_param': 'typeId1',
                     'page_param': 'page'},
            'detail': {'id_param': 'id',
                       'cover': 2,
                       'content': 6,
                       'lines': 29,
                       'name': 9,
                       'actor': 25,
                       'director': 12,
                       'area': 1,
                       'year': 18,
                       'remarks': 26,
                       'episodes': {'items': 1,
                                    'num': 2,
                                    'title': 3,
                                    'id': 4,
                                    'play_from': 9,
                                    'line_name': 11,
                                    'from': 10}},
            'search': {'key_param': 'searchKeys', 'page_size': 21},
            'play': {'id_param': 'playUrl', 'url': 1}},
 'paths': {'category': '/api/v3/drama/getCategory?orderBy=type_id',
           'list': '/api/proto/v5/drama/category',
           'detail': '/api/proto/v5/drama/getDetail',
           'search': '/api/proto/v5/drama/search',
           'play': '/api/proto/v5/videoUsableUrl',
           'zone': '/api/v5/find/app/zone'},
 'device': {'lang': 'vodClass',
            'country': 'CN',
            'cpuId': 'MT6893Z%2FCZA',
            'facturer': 'pkg',
            'resolution': '1080x2272',
            'mac': '02%3A00%3A00%3A00%3A00%3A00',
            'abid': '397',
            'plat': 'android',
            'dpi': '440',
            'net': '1',
            'density': '2.75',
            'cpu': 'arm64-v8a',
            'chid': '10000',
            'carrier': '%E8%81%94%E9%80%9A',
            'vOs': 'v',
            'tenantId': '.'},
 'meta': {'pkg': 'com.lxf.sncgtzxyx', 'app': '华谊', 'ver': '6.0.0.1'},
 'play': {'mode': 'p1',
          'why': '有播放取址接口 /api/proto/v5/videoUsableUrl，且 pid 需要先解码（加解密动作）',
          'src': 'dex',
          'from_key': 'vodPlayFrom',
          'url_key': 'playUrl'},
 'categories': [{'id': 21,
                 'name': '电影',
                 'converUrl': '{"class":"\\u559c\\u5267,\\u7231\\u60c5,\\u6050\\u6016,\\u52a8\\u4f5c,\\u79d1\\u5e7b,\\u5267\\u60c5,\\u6218\\u4e89,\\u8b66\\u532a,\\u72af\\u7f6a,\\u52a8\\u753b,\\u5947\\u5e7b,\\u6b66\\u4fa0,\\u5192\\u9669,\\u67aa\\u6218,\\u6050\\u6016,\\u60ac\\u7591,\\u60ca\\u609a,\\u7ecf\\u5178,\\u9752\\u6625,\\u6587\\u827a,\\u5fae\\u7535\\u5f71,\\u53e4\\u88c5,\\u5386\\u53f2,\\u8fd0\\u52a8,\\u519c\\u6751,\\u513f\\u7ae5,\\u7f51\\u7edc\\u7535\\u5f71","area":"\\u5927\\u9646,\\u9999\\u6e2f,\\u53f0\\u6e7e,\\u7f8e\\u56fd,\\u6cd5\\u56fd,\\u82f1\\u56fd,\\u65e5\\u672c,\\u97e9\\u56fd,\\u5fb7\\u56fd,\\u6cf0\\u56fd,\\u5370\\u5ea6,\\u610f\\u5927\\u5229,\\u897f\\u73ed\\u7259,\\u52a0\\u62ff\\u5927,\\u5176\\u4ed6","lang":"\\u56fd\\u8bed,\\u82f1\\u8bed,\\u7ca4\\u8bed,\\u95fd\\u5357\\u8bed,\\u97e9\\u8bed,\\u65e5\\u8bed,\\u6cd5\\u8bed,\\u5fb7\\u8bed,\\u5176\\u5b83","year":"2027,2026,2025,2024,2023,2022,2021,2020,2019,2018,2017,2016,2015,2014,2013,2012,2011,2010,2009,2008,2007,2006,2005,2004,2003,2002,2001,2000","star":"\\u738b\\u5b9d\\u5f3a,\\u9ec4\\u6e24,\\u5468\\u8fc5,\\u5468\\u51ac\\u96e8,\\u8303\\u51b0\\u51b0,\\u9648\\u5b66\\u51ac,\\u9648\\u4f1f\\u9706,\\u90ed\\u91c7\\u6d01,\\u9093\\u8d85,\\u6210\\u9f99,\\u845b\\u4f18,\\u6797\\u6b63\\u82f1,\\u5f20\\u5bb6\\u8f89,\\u6881\\u671d\\u4f1f,\\u5f90\\u5ce5,\\u90d1\\u607a,\\u5434\\u5f66\\u7956,\\u5218\\u5fb7\\u534e,\\u5468\\u661f\\u9a70,\\u6797\\u9752\\u971e,\\u5468\\u6da6\\u53d1,\\u674e\\u8fde\\u6770,\\u7504\\u5b50\\u4e39,\\u53e4\\u5929\\u4e50,\\u6d2a\\u91d1\\u5b9d,\\u59da\\u6668,\\u502a\\u59ae,\\u9ec4\\u6653\\u660e,\\u5f6d\\u4e8e\\u664f,\\u6c64\\u552f,\\u9648\\u5c0f\\u6625","director":"\\u51af\\u5c0f\\u521a,\\u5f20\\u827a\\u8c0b,\\u5434\\u5b87\\u68ee,\\u9648\\u51ef\\u6b4c,\\u5f90\\u514b,\\u738b\\u5bb6\\u536b,\\u59dc\\u6587,\\u5468\\u661f\\u9a70,\\u674e\\u5b89","state":"\\u6b63\\u7247,\\u9884\\u544a\\u7247,\\u82b1\\u7d6e","version":"\\u9ad8\\u6e05\\u7248,\\u5267\\u573a\\u7248,\\u62a2\\u5148\\u7248,OVA,TV,\\u5f71\\u9662\\u7248","extend_sort":"\\u6700\\u65b0,\\u6700\\u70ed,\\u597d\\u8bc4"}'},
                {'id': 22,
                 'name': '剧集',
                 'converUrl': '{"class":"\\u53e4\\u88c5,\\u6218\\u4e89,\\u9752\\u6625\\u5076\\u50cf,\\u559c\\u5267,\\u5bb6\\u5ead,\\u72af\\u7f6a,\\u52a8\\u4f5c,\\u5947\\u5e7b,\\u5267\\u60c5,\\u5386\\u53f2,\\u7ecf\\u5178,\\u4e61\\u6751,\\u60c5\\u666f,\\u5546\\u6218,\\u7f51\\u5267,\\u5176\\u4ed6","area":"\\u5185\\u5730,\\u97e9\\u56fd,\\u9999\\u6e2f,\\u53f0\\u6e7e,\\u65e5\\u672c,\\u7f8e\\u56fd,\\u6cf0\\u56fd,\\u82f1\\u56fd,\\u65b0\\u52a0\\u5761,\\u5176\\u4ed6","lang":"\\u56fd\\u8bed,\\u82f1\\u8bed,\\u7ca4\\u8bed,\\u95fd\\u5357\\u8bed,\\u97e9\\u8bed,\\u65e5\\u8bed,\\u5176\\u5b83","year":"2027,2026,2025,2024,2023,2022,2021,2020,2019,2018,2017,2016,2015,2014,2013,2012,2011,2010,2009,2008,2007,2006,2005,2004,2003,2002,2001,2000","star":"\\u738b\\u5b9d\\u5f3a,\\u80e1\\u6b4c,\\u970d\\u5efa\\u534e,\\u8d75\\u4e3d\\u9896,\\u5218\\u6d9b,\\u5218\\u8bd7\\u8bd7,\\u9648\\u4f1f\\u9706,\\u5434\\u5947\\u9686,\\u9646\\u6bc5,\\u5510\\u5ae3,\\u5173\\u6653\\u5f64,\\u5b59\\u4fea,\\u674e\\u6613\\u5cf0,\\u5f20\\u7ff0,\\u674e\\u6668,\\u8303\\u51b0\\u51b0,\\u6797\\u5fc3\\u5982,\\u6587\\u7ae0,\\u9a6c\\u4f0a\\u740d,\\u4f5f\\u5927\\u4e3a,\\u5b59\\u7ea2\\u96f7,\\u9648\\u5efa\\u658c,\\u674e\\u5c0f\\u7490","director":"\\u5f20\\u7eaa\\u4e2d,\\u674e\\u5c11\\u7ea2,\\u5218\\u6c5f,\\u5b54\\u7b19,\\u5f20\\u9ece,\\u5eb7\\u6d2a\\u96f7,\\u9ad8\\u5e0c\\u5e0c,\\u80e1\\u73ab,\\u8d75\\u5b9d\\u521a,\\u90d1\\u6653\\u9f99","state":"\\u6b63\\u7247,\\u9884\\u544a\\u7247,\\u82b1\\u7d6e","version":"\\u9ad8\\u6e05\\u7248,\\u5267\\u573a\\u7248,\\u62a2\\u5148\\u7248,OVA,TV,\\u5f71\\u9662\\u7248","extend_sort":"\\u6700\\u65b0,\\u6700\\u70ed,\\u597d\\u8bc4"}'},
                {'id': 25,
                 'name': '动漫',
                 'converUrl': '{"class":"\\u60c5\\u611f,\\u79d1\\u5e7b,\\u70ed\\u8840,\\u63a8\\u7406,\\u641e\\u7b11,\\u5192\\u9669,\\u841d\\u8389,\\u6821\\u56ed,\\u52a8\\u4f5c,\\u673a\\u6218,\\u8fd0\\u52a8,\\u6218\\u4e89,\\u5c11\\u5e74,\\u5c11\\u5973,\\u793e\\u4f1a,\\u539f\\u521b,\\u4eb2\\u5b50,\\u76ca\\u667a,\\u52b1\\u5fd7,\\u5176\\u4ed6","area":"\\u56fd\\u4ea7,\\u65e5\\u672c,\\u6b27\\u7f8e,\\u5176\\u4ed6","lang":"\\u56fd\\u8bed,\\u82f1\\u8bed,\\u7ca4\\u8bed,\\u95fd\\u5357\\u8bed,\\u97e9\\u8bed,\\u65e5\\u8bed,\\u5176\\u5b83","year":"2027,2026,2025,2024,2023,2022,2021,2020,2019,2018,2017,2016,2015,2014,2013,2012,2011,2010,2009,2008,2007,2006,2005,2004,2003,2002,2001,2000","star":"","director":"","state":"","version":"TV\\u7248,\\u7535\\u5f71\\u7248,OVA\\u7248,\\u771f\\u4eba\\u7248","extend_sort":"\\u6700\\u65b0,\\u6700\\u70ed,\\u597d\\u8bc4"}'},
                {'id': 26,
                 'name': '综艺',
                 'converUrl': '{"class":"\\u9009\\u79c0,\\u60c5\\u611f,\\u8bbf\\u8c08,\\u64ad\\u62a5,\\u65c5\\u6e38,\\u97f3\\u4e50,\\u7f8e\\u98df,\\u7eaa\\u5b9e,\\u66f2\\u827a,\\u751f\\u6d3b,\\u6e38\\u620f\\u4e92\\u52a8,\\u8d22\\u7ecf,\\u6c42\\u804c","area":"\\u5185\\u5730,\\u6e2f\\u53f0,\\u65e5\\u97e9,\\u6b27\\u7f8e","lang":"\\u56fd\\u8bed,\\u82f1\\u8bed,\\u7ca4\\u8bed,\\u95fd\\u5357\\u8bed,\\u97e9\\u8bed,\\u65e5\\u8bed,\\u5176\\u5b83","year":"2027,2026,2025,2024,2023,2022,2021,2020,2019,2018,2017,2016,2015,2014,2013,2012,2011,2010,2009,2008,2007,2006,2005,2004,2003,2002,2001,2000","star":"\\u4f55\\u7085,\\u6c6a\\u6db5,\\u8c22\\u5a1c,\\u5468\\u7acb\\u6ce2,\\u9648\\u9c81\\u8c6b,\\u5b5f\\u975e,\\u674e\\u9759,\\u6731\\u519b,\\u6731\\u4e39,\\u534e\\u5c11,\\u90ed\\u5fb7\\u7eb2,\\u6768\\u6f9c","director":"","state":"","version":"","extend_sort":"\\u6700\\u65b0,\\u6700\\u70ed,\\u597d\\u8bc4"}'},
                {'id': 27,
                 'name': '短剧',
                 'converUrl': '{"class":"\\u91cd\\u751f\\u6c11\\u56fd,\\u7a7f\\u8d8a\\u5e74\\u4ee3,\\u73b0\\u4ee3\\u8a00\\u60c5,\\u53cd\\u8f6c\\u723d\\u6587,\\u5973\\u604b\\u603b\\u88c1,\\u95ea\\u5a5a\\u79bb\\u5a5a,\\u90fd\\u5e02\\u8111\\u6d1e,\\u53e4\\u88c5\\u4ed9\\u4fa0,\\u5176\\u5b83","area":"","lang":"","year":"2027,2026,2025,2024,2023,2022,2021,2020,2019,2018,2017,2016,2015,2014,2013,2012,2011,2010,2009,2008,2007,2006,2005,2004,2003,2002,2001,2000","star":"","director":"","state":"","version":"","extend_sort":"\\u6700\\u65b0,\\u6700\\u70ed,\\u597d\\u8bc4"}'},
                {'id': 28,
                 'name': '漫剧',
                 'converUrl': '{"class":"","area":"","lang":"","year":"2027,2026,2025,2024,2023,2022,2021,2020,2019,2018,2017,2016,2015,2014,2013,2012,2011,2010,2009,2008,2007,2006,2005,2004,2003,2002,2001,2000","star":"","director":"","state":"","version":"","extend_sort":"\\u6700\\u65b0,\\u6700\\u70ed,\\u597d\\u8bc4"}'},
                {'id': 29,
                 'name': '直播',
                 'converUrl': '{"class":"","area":"","lang":"","year":"","star":"","director":"","state":"","version":"","extend_sort":"\\u6700\\u65b0,\\u6700\\u70ed,\\u597d\\u8bc4"}'},
                {'id': 30,
                 'name': '纪录片',
                 'converUrl': '{"class":"","area":"\\u5927\\u9646,\\u9999\\u6e2f,\\u53f0\\u6e7e,\\u7f8e\\u56fd,\\u6cd5\\u56fd,\\u82f1\\u56fd,\\u65e5\\u672c,\\u97e9\\u56fd,\\u5fb7\\u56fd,\\u6cf0\\u56fd,\\u5370\\u5ea6,\\u610f\\u5927\\u5229,\\u897f\\u73ed\\u7259,\\u52a0\\u62ff\\u5927,\\u5176\\u4ed6","lang":"\\u56fd\\u8bed,\\u82f1\\u8bed,\\u7ca4\\u8bed,\\u95fd\\u5357\\u8bed,\\u97e9\\u8bed,\\u65e5\\u8bed,\\u6cd5\\u8bed,\\u5fb7\\u8bed,\\u5176\\u5b83","year":"2027,2026,2025,2024,2023,2022,2021,2020,2019,2018,2017,2016,2015,2014,2013,2012,2011,2010,2009,2008,2007,2006,2005,2004,2003,2002,2001,2000","star":"","director":"","state":"","version":"","extend_sort":"\\u6700\\u65b0,\\u6700\\u70ed,\\u597d\\u8bc4"}'}],
 'todo': ['host 运行时优先从下发配置取，配置挂了可用 SPEC["hosts"]["main"]'],
 'verified': {'items': 21, 'cats': 8, 'first_keys': [2, 3, 4, 5, 7, 9, 10, 11, 12, 13, 14, 15]}}

# ------------------------------------------------------------------ base64

_B64C = ('ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/')


def b64encode(raw):
    """标准 base64 编码（带 = 补齐）。raw: bytes -> str"""
    if not isinstance(raw, (bytes, bytearray)):
        raw = raw.encode('utf-8')
    out = []
    n = len(raw)
    i = 0
    while i + 2 < n:
        a, b, c = raw[i], raw[i + 1], raw[i + 2]
        out.append(_B64C[a >> 2])
        out.append(_B64C[((a & 3) << 4) | (b >> 4)])
        out.append(_B64C[((b & 15) << 2) | (c >> 6)])
        out.append(_B64C[c & 63])
        i += 3
    rest = n - i
    if rest == 1:
        a = raw[i]
        out.append(_B64C[a >> 2])
        out.append(_B64C[(a & 3) << 4])
        out.append('==')
    elif rest == 2:
        a, b = raw[i], raw[i + 1]
        out.append(_B64C[a >> 2])
        out.append(_B64C[((a & 3) << 4) | (b >> 4)])
        out.append(_B64C[(b & 15) << 2])
        out.append('=')
    return ''.join(out)


def b64decode(s):
    """标准 base64 解码（容忍换行/空格/缺补齐）。str -> bytes"""
    if isinstance(s, (bytes, bytearray)):
        s = s.decode('ascii', 'ignore')
    s = ''.join(c for c in str(s) if c in _B64C or c == '=')
    s = s.rstrip('=')
    out = bytearray()
    buf = 0
    bits = 0
    for c in s:
        buf = (buf << 6) | _B64C.index(c)
        bits += 6
        if bits >= 8:
            bits -= 8
            out.append((buf >> bits) & 255)
    return bytes(out)


def hexlify(raw):
    """bytes -> 小写 hex 串（对应 Java 的 String.format("%02x")）"""
    if not isinstance(raw, (bytes, bytearray)):
        raw = raw.encode('utf-8')
    return ''.join('%02x' % b for b in raw)


def unhexlify(s):
    """hex 串 -> bytes（忽略非 hex 字符）"""
    s = ''.join(c for c in str(s) if c in '0123456789abcdefABCDEF')
    if len(s) % 2:
        s = s[:-1]
    return bytes(int(s[i:i + 2], 16) for i in range(0, len(s), 2))


# --------------------------------------------------------------------- AES

_SBOX = list(bytes.fromhex('637c777bf26b6fc53001672bfed7ab76ca82c97dfa5947f0add4a2af9ca472c0b7fd9326363ff7cc34a5e5f171d8311504c723c31896059a071280e2eb27b27509832c1a1b6e5aa0523bd6b329e32f8453d100ed20fcb15b6acbbe394a4c58cfd0efaafb434d338545f9027f503c9fa851a3408f929d38f5bcb6da2110fff3d2cd0c13ec5f974417c4a77e3d645d197360814fdc222a908846eeb814de5e0bdbe0323a0a4906245cc2d3ac629195e479e7c8376d8dd54ea96c56f4ea657aae08ba78252e1ca6b4c6e8dd741f4bbd8b8a703eb5664803f60e613557b986c11d9ee1f8981169d98e949b1e87e9ce5528df8ca1890dbfe6426841992d0fb054bb16'))
_INV_SBOX = None


def _invsbox():
    """逆 S 盒惰性构建。

    不在模块级建：产物内嵌到壳里时，模块加载期应当只做「定义」不做「执行」，
    任何模块级循环/大列表构造都可能让壳的加载器在渲染节目前就崩掉。
    """
    global _INV_SBOX
    if _INV_SBOX is None:
        t = [0] * 256
        for i, v in enumerate(_SBOX):
            t[v] = i
        _INV_SBOX = t
    return _INV_SBOX
_RCON = [0x01, 0x02, 0x04, 0x08, 0x10, 0x20, 0x40, 0x80, 0x1b, 0x36, 0x6c, 0xd8, 0xab, 0x4d]


def _xtime(a):
    a <<= 1
    if a & 0x100:
        a = (a ^ 0x1b) & 0xff
    return a


def _mul(a, b):
    """GF(2^8) 乘法"""
    r = 0
    for _ in range(8):
        if b & 1:
            r ^= a
        b >>= 1
        a = _xtime(a)
    return r


def _expand_key(key):
    """密钥扩展。key: bytes(16/24/32) -> (轮密钥 words 列表, 轮数)"""
    nk = len(key) // 4
    if nk not in (4, 6, 8):
        raise ValueError('AES key 长度必须是 16/24/32 字节，收到 %d' % len(key))
    nr = nk + 6
    w = [list(key[4 * i:4 * i + 4]) for i in range(nk)]
    for i in range(nk, 4 * (nr + 1)):
        t = list(w[i - 1])
        if i % nk == 0:
            t = t[1:] + t[:1]
            t = [_SBOX[b] for b in t]
            t[0] ^= _RCON[i // nk - 1]
        elif nk > 6 and i % nk == 4:
            t = [_SBOX[b] for b in t]
        w.append([w[i - nk][j] ^ t[j] for j in range(4)])
    return w, nr


def _add_round_key(s, w, rnd):
    for c in range(4):
        for r in range(4):
            s[r][c] ^= w[rnd * 4 + c][r]


def _encrypt_block(block, w, nr):
    s = [[block[r + 4 * c] for c in range(4)] for r in range(4)]
    _add_round_key(s, w, 0)
    for rnd in range(1, nr + 1):
        for r in range(4):
            for c in range(4):
                s[r][c] = _SBOX[s[r][c]]
        for r in range(1, 4):
            s[r] = s[r][r:] + s[r][:r]
        if rnd != nr:
            for c in range(4):
                a0, a1, a2, a3 = s[0][c], s[1][c], s[2][c], s[3][c]
                s[0][c] = _mul(a0, 2) ^ _mul(a1, 3) ^ a2 ^ a3
                s[1][c] = a0 ^ _mul(a1, 2) ^ _mul(a2, 3) ^ a3
                s[2][c] = a0 ^ a1 ^ _mul(a2, 2) ^ _mul(a3, 3)
                s[3][c] = _mul(a0, 3) ^ a1 ^ a2 ^ _mul(a3, 2)
        _add_round_key(s, w, rnd)
    return bytes(s[r][c] for c in range(4) for r in range(4))


def _decrypt_block(block, w, nr):
    s = [[block[r + 4 * c] for c in range(4)] for r in range(4)]
    _add_round_key(s, w, nr)
    for rnd in range(nr - 1, -1, -1):
        for r in range(1, 4):
            s[r] = s[r][-r:] + s[r][:-r]
        for r in range(4):
            for c in range(4):
                inv = _invsbox()
                s[r][c] = inv[s[r][c]]
        _add_round_key(s, w, rnd)
        if rnd != 0:
            for c in range(4):
                a0, a1, a2, a3 = s[0][c], s[1][c], s[2][c], s[3][c]
                s[0][c] = _mul(a0, 14) ^ _mul(a1, 11) ^ _mul(a2, 13) ^ _mul(a3, 9)
                s[1][c] = _mul(a0, 9) ^ _mul(a1, 14) ^ _mul(a2, 11) ^ _mul(a3, 13)
                s[2][c] = _mul(a0, 13) ^ _mul(a1, 9) ^ _mul(a2, 14) ^ _mul(a3, 11)
                s[3][c] = _mul(a0, 11) ^ _mul(a1, 13) ^ _mul(a2, 9) ^ _mul(a3, 14)
    return bytes(s[r][c] for c in range(4) for r in range(4))


def _pkcs7(data, bs=16):
    n = bs - len(data) % bs
    return data + bytes([n]) * n


def _unpkcs7(data, bs=16):
    if not data:
        return data
    n = data[-1]
    if 1 <= n <= bs and len(data) >= n and data[-n:] == bytes([n]) * n:
        return data[:-n]
    return data


def _as_bytes(v):
    return v.encode('utf-8') if isinstance(v, str) else bytes(v)


def aes_ecb_encrypt(data, key, pad=True):
    """AES-ECB 加密。data/key 可为 str 或 bytes。pad=False 时 data 必须是块对齐。"""
    data = _as_bytes(data)
    w, nr = _expand_key(_as_bytes(key))
    if pad:
        data = _pkcs7(data)
    elif len(data) % 16:
        raise ValueError('数据长度不是 16 的倍数')
    return b''.join(_encrypt_block(data[i:i + 16], w, nr) for i in range(0, len(data), 16))


def aes_ecb_decrypt(data, key, unpad=True):
    """AES-ECB 解密。"""
    data = _as_bytes(data)
    w, nr = _expand_key(_as_bytes(key))
    if len(data) % 16:
        raise ValueError('密文长度不是 16 的倍数')
    out = b''.join(_decrypt_block(data[i:i + 16], w, nr) for i in range(0, len(data), 16))
    return _unpkcs7(out) if unpad else out


def aes_cbc_encrypt(data, key, iv=None, pad=True):
    """AES-CBC 加密。iv 为空时用 key 本身（AppHT 的 aesCbcHex 就是 IV=key）。"""
    data = _as_bytes(data)
    key = _as_bytes(key)
    iv = _as_bytes(iv) if iv is not None else key
    w, nr = _expand_key(key)
    if pad:
        data = _pkcs7(data)
    elif len(data) % 16:
        raise ValueError('数据长度不是 16 的倍数')
    prev = iv[:16].ljust(16, b'\x00')
    out = []
    for i in range(0, len(data), 16):
        blk = bytes(a ^ b for a, b in zip(data[i:i + 16], prev))
        prev = _encrypt_block(blk, w, nr)
        out.append(prev)
    return b''.join(out)


def aes_cbc_decrypt(data, key, iv=None, unpad=True):
    """AES-CBC 解密。"""
    data = _as_bytes(data)
    key = _as_bytes(key)
    iv = _as_bytes(iv) if iv is not None else key
    w, nr = _expand_key(key)
    if len(data) % 16:
        raise ValueError('密文长度不是 16 的倍数')
    prev = iv[:16].ljust(16, b'\x00')
    out = []
    for i in range(0, len(data), 16):
        blk = data[i:i + 16]
        out.append(bytes(a ^ b for a, b in zip(_decrypt_block(blk, w, nr), prev)))
        prev = blk
    out = b''.join(out)
    return _unpkcs7(out) if unpad else out


# ------------------------------------------------------------------ AES 快线
# 为什么加这一段：上面的 aes_cbc_decrypt 是「逐字节 × 每轮重算 GF 乘」的实现，
# 正确但慢 —— 实测解一份 998KB 的详情要 37 秒。生成期（推导动作/字段）要解
# init 292KB + 详情 1.3MB 若干次，慢到会让「详情动作推不出来」这种误判出现。
# 下面这份用预计算乘法表，同一份数据 2 秒级；与 pycryptodome 逐字节比对通过。
# 只做新增，不动上面任何函数：别的族调的还是原来的实现，行为零漂移。
_FAST_T = None


def _fgmul(a, b):
    r = 0
    for _ in range(8):
        if b & 1:
            r ^= a
        hi = a & 0x80
        a = (a << 1) & 0xFF
        if hi:
            a ^= 0x1B
        b >>= 1
    return r


def _fast_tables():
    global _FAST_T
    if _FAST_T is not None:
        return _FAST_T
    inv = [0] * 256
    for i in range(1, 256):
        v, n, base = 1, 254, i
        while n:
            if n & 1:
                v = _fgmul(v, base)
            base = _fgmul(base, base)
            n >>= 1
        inv[i] = v
    sb = [0] * 256
    for i in range(256):
        x = inv[i]
        s = x
        for _ in range(4):
            x = ((x << 1) | (x >> 7)) & 0xFF
            s ^= x
        sb[i] = s ^ 0x63
    ib = [0] * 256
    for i in range(256):
        ib[sb[i]] = i
    _FAST_T = (sb, ib, [_fgmul(i, 9) for i in range(256)],
               [_fgmul(i, 11) for i in range(256)],
               [_fgmul(i, 13) for i in range(256)],
               [_fgmul(i, 14) for i in range(256)])
    return _FAST_T


def aes_cbc_decrypt_fast(data, key, iv=None, unpad=True):
    """AES-CBC 解密（表驱动）。语义与 aes_cbc_decrypt 一致，只是快十几倍。"""
    sb, ib, m9, m11, m13, m14 = _fast_tables()
    data = _as_bytes(data)
    key = _as_bytes(key)
    if iv is None:
        iv = b'\x00' * 16
    iv = _as_bytes(iv)
    nk = len(key) // 4
    if nk not in (4, 6, 8) or len(data) % 16:
        return aes_cbc_decrypt(data, key, iv, unpad)
    nr = nk + 6
    w = [list(key[4 * i:4 * i + 4]) for i in range(nk)]
    rc = 1
    for i in range(nk, 4 * (nr + 1)):
        t = list(w[i - 1])
        if i % nk == 0:
            t = t[1:] + t[:1]
            t = [sb[x] for x in t]
            t[0] ^= rc
            rc = _fgmul(rc, 2)
        elif nk > 6 and i % nk == 4:
            t = [sb[x] for x in t]
        w.append([w[i - nk][j] ^ t[j] for j in range(4)])
    rk = []
    for r in range(nr + 1):
        blk = []
        for c in range(4):
            blk += w[4 * r + c]
        rk.append(blk)
    prev = iv
    out = bytearray()
    for off in range(0, len(data), 16):
        blk = data[off:off + 16]
        st = [blk[i] ^ rk[nr][i] for i in range(16)]
        for rnd in range(nr - 1, 0, -1):
            ns = list(st)
            for r in range(1, 4):
                for c in range(4):
                    ns[r + 4 * c] = st[r + 4 * ((c - r) % 4)]
            ns = [ib[x] for x in ns]
            kk = rk[rnd]
            ns = [ns[i] ^ kk[i] for i in range(16)]
            res = []
            for c in range(4):
                a0, a1, a2, a3 = ns[4 * c], ns[4 * c + 1], ns[4 * c + 2], ns[4 * c + 3]
                res += [
                    m14[a0] ^ m11[a1] ^ m13[a2] ^ m9[a3],
                    m9[a0] ^ m14[a1] ^ m11[a2] ^ m13[a3],
                    m13[a0] ^ m9[a1] ^ m14[a2] ^ m11[a3],
                    m11[a0] ^ m13[a1] ^ m9[a2] ^ m14[a3],
                ]
            st = res
        ns = list(st)
        for r in range(1, 4):
            for c in range(4):
                ns[r + 4 * c] = st[r + 4 * ((c - r) % 4)]
        ns = [ib[x] for x in ns]
        kk = rk[0]
        pt = bytes([ns[i] ^ kk[i] for i in range(16)])
        out += bytes(a ^ b for a, b in zip(pt, prev))
        prev = blk
    out = bytes(out)
    return _unpkcs7(out) if unpad else out


# --------------------------------------------------------------------- RSA
# 只做「公钥加密」，因为 jar 里只放公钥。私钥不在客户端，没法也不需要解。

def _der_tlv(buf, pos=0):
    """读一个 DER TLV，返回 (tag, content_start, content_len, next_pos)"""
    tag = buf[pos]
    pos += 1
    ln = buf[pos]
    pos += 1
    if ln & 0x80:
        n = ln & 0x7f
        ln = 0
        for _ in range(n):
            ln = (ln << 8) | buf[pos]
            pos += 1
    return tag, pos, ln, pos + ln


def rsa_parse_public_key(spki_der):
    """解析 X.509 SubjectPublicKeyInfo，返回 (n, e) 两个大整数。

    spki_der: bytes（= Java 里 X509EncodedKeySpec 的那个 byte[]）。
    结构：SEQUENCE { SEQUENCE { OID, NULL }, BIT STRING { SEQUENCE { INTEGER n, INTEGER e } } }
    """
    tag, p, ln, _ = _der_tlv(spki_der, 0)          # 外层 SEQUENCE
    if tag != 0x30:
        raise ValueError('不是 DER SEQUENCE')
    tag2, p2, ln2, p2end = _der_tlv(spki_der, p)   # AlgorithmIdentifier
    p = p2end
    tag3, p3, ln3, _ = _der_tlv(spki_der, p)       # BIT STRING
    if tag3 != 0x03:
        raise ValueError('找不到 BIT STRING')
    p3 += 1                                        # 跳过 unused-bits 字节
    tag4, p4, ln4, _ = _der_tlv(spki_der, p3)      # 内层 SEQUENCE(RSAPublicKey)
    tag5, p5, ln5, _ = _der_tlv(spki_der, p4)      # INTEGER n
    n = int.from_bytes(spki_der[p5:p5 + ln5], 'big')
    tag6, p6, ln6, _ = _der_tlv(spki_der, p5 + ln5)  # INTEGER e
    e = int.from_bytes(spki_der[p6:p6 + ln6], 'big')
    return n, e


def rsa_public_key_from_b64(b64key):
    """从 jar 里那种 base64 公钥串解析出 (n, e)。"""
    return rsa_parse_public_key(b64decode(b64key))


def rsa_encrypt_pkcs1(data, n, e, seed=None):
    """RSA/ECB/PKCS1Padding 加密。返回定长密文字节。

    EM = 0x00 || 0x02 || PS(非零随机, >=8) || 0x00 || M
    对应 Java 的 Cipher.getInstance("RSA/ECB/PKCS1Padding")。
    """
    data = _as_bytes(data)
    k = (n.bit_length() + 7) // 8
    if len(data) > k - 11:
        raise ValueError('明文过长：%d > %d' % (len(data), k - 11))
    ps_len = k - 3 - len(data)
    if seed is None:
        # 不用 import os：产物是内嵌的，靠 __import__ 在任何 CPython 里都能取到
        _os = __import__('os')
        ps = bytes((b or 1) for b in _os.urandom(ps_len))
    else:
        ps = bytes((b or 1) for b in (seed * ps_len)[:ps_len])
    em = b'\x00\x02' + ps + b'\x00' + data
    m = int.from_bytes(em, 'big')
    c = pow(m, e, n)
    return c.to_bytes(k, 'big')


def rsa_encrypt_b64(data, b64key, seed=None):
    """一步到位：base64 公钥 + 明文 -> base64 密文（jar 里 rsaEncrypt 的行为）"""
    n, e = rsa_public_key_from_b64(b64key)
    return b64encode(rsa_encrypt_pkcs1(data, n, e, seed=seed))


# --------------------------------------------------------------- protobuf
# 只做 varint 与 length-delimited 两种线型，够覆盖私有客户端的公共参数封包。

def pb_varint(n):
    """整数 -> varint bytes（支持负数按 64 位补码，和 Java 的 long 一致）"""
    if n < 0:
        n += 1 << 64
    out = bytearray()
    while True:
        b = n & 0x7f
        n >>= 7
        if n:
            out.append(b | 0x80)
        else:
            out.append(b)
            return bytes(out)


def pb_int(field, n):
    """写一个 varint 字段（wire type 0）"""
    return pb_varint((field << 3) | 0) + pb_varint(n)


def pb_bytes(field, val):
    """写一个 length-delimited 字段（wire type 2）"""
    b = _as_bytes(val)
    return pb_varint((field << 3) | 2) + pb_varint(len(b)) + b


def pb_parse(buf):
    """解析 protobuf，返回 {field: [value, ...]}。

    值类型：wire 0 -> int，wire 2 -> bytes。wire 5/1 按 4/8 字节原样返回 bytes。
    遇到线型 3/4（已废弃的 group）就停止，不抛异常。
    """
    buf = _as_bytes(buf)
    out = {}
    i = 0
    n = len(buf)
    while i < n:
        key = 0
        shift = 0
        while True:
            if i >= n:
                return out
            b = buf[i]
            i += 1
            key |= (b & 0x7f) << shift
            shift += 7
            if not b & 0x80:
                break
        field = key >> 3
        wire = key & 7
        if wire == 0:
            v = 0
            shift = 0
            while True:
                if i >= n:
                    return out
                b = buf[i]
                i += 1
                v |= (b & 0x7f) << shift
                shift += 7
                if not b & 0x80:
                    break
            if v >= (1 << 63):
                v -= 1 << 64
            out.setdefault(field, []).append(v)
        elif wire == 2:
            ln = 0
            shift = 0
            while True:
                if i >= n:
                    return out
                b = buf[i]
                i += 1
                ln |= (b & 0x7f) << shift
                shift += 7
                if not b & 0x80:
                    break
            out.setdefault(field, []).append(buf[i:i + ln])
            i += ln
        elif wire == 5:
            out.setdefault(field, []).append(buf[i:i + 4])
            i += 4
        elif wire == 1:
            out.setdefault(field, []).append(buf[i:i + 8])
            i += 8
        else:
            return out
    return out


def pb_first(buf, field, default=None):
    """取某个字段的第一个值（对应 jar 里的 first(map, i)）"""
    vals = pb_parse(buf).get(field)
    if not vals:
        return default
    return vals[0]


def pb_all(buf, field):
    """取某个字段的全部值（对应 jar 里的 all(map, i)）"""
    return pb_parse(buf).get(field) or []


def to_text(v, default=''):
    """bytes/int 统一转字符串，解析响应字段时天天要用"""
    if v is None:
        return default
    if isinstance(v, (bytes, bytearray)):
        try:
            return v.decode('utf-8')
        except Exception:
            return default
    return str(v)



def _rnd(n):
    """对应 jar 里的 randomStr：n-1 个随机字符 + 结尾一个 '='。"""
    cs = '1234567890ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'
    _os = __import__('os')
    raw = _os.urandom(n)
    return ''.join(cs[b % 62] for b in raw[:max(0, n - 1)]) + '='


def _qs(s):
    """按 spec 的拼法把 dict 拼成 query（值做 urlencode，避免壳二次编码）。"""
    import urllib.parse as _up
    return _up.urlencode(s)


class Spider(object):
    NAME = 'AppDrama'
    VERSION = VERSION

    def __init__(self):
        self.extend = ''
        self._host = ''
        self._cache = {}

    def init(self, extend=''):
        try:
            self.extend = str(extend or '').strip()
        except Exception:
            self.extend = ''
        return None

    # ------------------------------------------------------------ 站点地址
    def _cfg(self):
        """ext 里给的键可以覆盖 SPEC，和 jar 里 init 的覆盖顺序一致。"""
        cfg = {}
        try:
            obj = json.loads(self.extend) if self.extend else {}
            if isinstance(obj, dict):
                cfg = obj
        except Exception:
            cfg = {}
        return cfg

    def _base(self):
        if self._host:
            return self._host
        cfg = self._cfg()
        # 1) ext 显式给的 host 优先（jar 里也是这个顺序）
        for k in ('host', 'base', 'url', 'domain', 'api'):
            v = cfg.get(k)
            if isinstance(v, str) and v.startswith('http'):
                self._host = v.rstrip('/')
                return self._host
        # 2) SPEC 里写死的（还原时探测得到的）
        host = str((SPEC.get('hosts') or {}).get('main') or '').rstrip('/')
        if host:
            self._host = host
            return host
        # 3) 现场从配置地址取：jar 就是先拉一份下发配置拿 domain
        curl = str((SPEC.get('hosts') or {}).get('config') or '')
        if curl:
            try:
                txt = self._plain(curl)
                obj = json.loads(txt)
                for k in ('domain', 'host', 'url', 'base'):
                    v = obj.get(k)
                    if isinstance(v, str) and v.startswith('http'):
                        self._host = v.rstrip('/')
                        return self._host
            except Exception:
                pass
        return ''

    # ---------------------------------------------------------------- 网络
    @classmethod
    def _plain(cls, url):
        h = {'User-Agent': SPEC.get('ua') or 'okhttp/3.12.1'}
        rq = cls._rq()
        if rq is not None:
            r = rq.get(url, headers=h, timeout=18, verify=False)
            return r.text or ''
        import urllib.request as _ru
        req = _ru.Request(url, headers=h)
        return _ru.urlopen(req, timeout=18).read().decode('utf-8', 'ignore')

    def _send(self, path, body=None, proto=True, timeout=18):
        """带三签名头发一次请求。body 为 None 就是明文 GET。返回文本或 bytes。"""
        host = self._base()
        if not host:
            return b'' if proto else ''
        url = host + path
        h = self._headers(proto)
        rq = self._rq()
        last = None
        for _ in range(2):
            try:
                if rq is not None:
                    if body is None:
                        r = rq.get(url, headers=h, timeout=timeout, verify=False)
                    else:
                        r = rq.post(url, data=body, headers=h, timeout=timeout, verify=False)
                    if int(getattr(r, 'status_code', 200) or 0) >= 400:
                        last = 'HTTP %s' % getattr(r, 'status_code', '')
                        continue
                    return (r.content if proto else (r.text or ''))
                import urllib.request as _ru
                req = _ru.Request(url, data=body, headers=h)
                raw = _ru.urlopen(req, timeout=timeout).read()
                return raw if proto else raw.decode('utf-8', 'ignore')
            except Exception as e:
                last = str(e)
                time.sleep(0.6)
        return b'' if proto else ''

    # ---------------------------------------------------------------- 签名
    def _headers(self, proto=True):
        sg = SPEC.get('sign') or {}
        dev = dict(SPEC.get('device') or {})
        mt = SPEC.get('meta') or {}
        # jar 的 device() 会带上版本/包名/应用名，缺了服务端会判「版本为空」
        dev['vName'] = mt.get('ver') or dev.get('vName') or ''
        dev['pkg'] = mt.get('pkg') or dev.get('pkg') or ''
        dev['appName'] = mt.get('app') or dev.get('appName') or ''
        ts = str(int(time.time() * 1000))
        rs = _rnd(int(sg.get('rand_len') or 16))
        vapp = str(sg.get('vapp') or '3019')
        # vApp 必须一起进设备指纹：服务端从 paramsData 里读它，
        # 只放进签名明文、不放进 JSON，就会报「客户端版本不能为空」
        dev['vApp'] = vapp
        # sig：RSA 公钥加密「时间戳 + 随机串 + 版本号」
        dev[str(sg.get('sig_key') or 'sig')] = rsa_encrypt_b64(
            ts + rs + vapp, sg.get('pub') or '')
        dev[str(sg.get('rand_key') or 'random_str')] = rs
        dev[str(sg.get('ts_key') or 'timestamp')] = int(ts)
        # sig2 / sig3：AES-ECB(时间戳+随机串) 的 base64，切 8 位 + 余下
        if sg.get('sig2_key'):
            t = b64encode(aes_ecb_encrypt((ts + rs).encode(), sg.get('iv') or ''))
            cut = int(sg.get('cut') or 8)
            dev[str(sg['sig2_key'])] = t[:min(cut, len(t))]
            if sg.get('sig3_key'):
                dev[str(sg['sig3_key'])] = (t[cut:] if len(t) > cut else '')
        # paramsData：设备指纹 JSON 整体 AES-CBC（IV=key），hex 输出
        pd = hexlify(aes_cbc_encrypt(
            json.dumps(dev, separators=(',', ':')),
            sg.get('cbc_key') or '', sg.get('cbc_key') or ''))
        pname = str(sg.get('params_key') or 'publicParams')
        pfield = str(sg.get('params_field') or 'paramsData')
        h = {'User-Agent': SPEC.get('ua') or 'okhttp/3.12.1'}
        h[pname] = json.dumps({pfield: pd}, separators=(',', ':'))
        h['Accept'] = 'application/x-protobuf' if proto else 'application/json; charset=utf-8'
        h['Content-Type'] = 'application/x-protobuf' if proto else 'application/json; charset=utf-8'
        return h

    def _body(self, params):
        """对应 jar 的 secureBody：参数串 + 时间戳 -> AES-ECB-B64 -> protobuf 五字段。"""
        sg = SPEC.get('sign') or {}
        ts = int(time.time() * 1000)
        # 前缀随机串与字段3随机串的长度由 SPEC 给（从 dex 读，换源会变）
        r8 = _rnd(int(sg.get('body_pre') or 8))
        r20 = _rnd(int(sg.get('body_rand') or 20))
        s = '&'.join('%s=%s' % (k, v) for k, v in params.items() if v not in (None, ''))
        t = r8 + b64encode(aes_ecb_encrypt((s + str(ts)).encode(), sg.get('body_key') or ''))
        cut = int(sg.get('body_cut') or 20)
        return (pb_bytes(1, t[:min(cut, len(t))]) + pb_bytes(2, (t[cut:] if len(t) > cut else ''))
                + pb_bytes(3, r20) + pb_int(4, ts) + pb_bytes(5, r8))

    # ------------------------------------------------------------ 响应解包
    @staticmethod
    def _api(resp):
        """对应 jar 的 apiData：响应的第 3 号字段才是业务数据。"""
        if not resp:
            return b''
        w = (SPEC.get('wire') or {}).get('wrap')
        w = 3 if w in (None, '') else int(w)
        if w <= 0:
            return resp
        try:
            v = pb_first(resp, w)
            return v if isinstance(v, bytes) else resp
        except Exception:
            return resp

    def _rows(self, resp):
        """把响应拆成条目数组。字段编号按 SPEC，取不到就依次试，
        因为有的站成功时直接回 field1，失败时回 {1:code,2:msg}。"""
        api = self._api(resp)
        if not api:
            return []
        w = SPEC.get('wire') or {}
        order = [int(w.get('items') or 1), 1, 2, 3]
        seen = []
        for f in order:
            if f in seen:
                continue
            seen.append(f)
            try:
                vals = pb_all(api, f)
            except Exception:
                continue
            if not vals:
                continue
            if not all(isinstance(v, (bytes, bytearray)) for v in vals):
                continue
            # 能解出片名的才算条目数组
            fm = SPEC.get('fields') or {}
            nf = int((fm.get('list') or {}).get('name') or 5)
            try:
                if isinstance(pb_first(vals[0], nf), bytes):
                    return vals
            except Exception:
                continue
        return []

    # ---------------------------------------------------------------- 分类
    def homeContent(self, filter=True):
        out = {'class': [], 'filters': {}}
        cats = SPEC.get('categories') or []
        if not cats:
            resp = self._send(str((SPEC.get('paths') or {}).get('category') or ''),
                              None, proto=False)
            cats = self._cats_from(resp)
        for c in cats:
            out['class'].append({'type_id': str(c.get('id')), 'type_name': c.get('name')})
        if filter:
            for c in cats:
                f = c.get('filters') or self._filters_of(c.get('converUrl'))
                if f:
                    out['filters'][str(c.get('id'))] = f
        return out

    def homeVideoContent(self):
        return {'list': []}

    # ---------------------------------------------------------------- 分类
    @staticmethod
    def _cats_from(txt):
        """分类接口回的 JSON：data 数组里每项有 id/name，筛选在 converUrl 里。"""
        try:
            obj = json.loads(txt)
        except Exception:
            return []
        data = obj.get('data') if isinstance(obj, dict) else None
        if not isinstance(data, list):
            return []
        out = []
        for it in data:
            if not isinstance(it, dict):
                continue
            cid = it.get('id')
            cname = it.get('name')
            if cid in (None, '') or not cname:
                continue
            rec = {'id': cid, 'name': cname}
            f = Spider._filters_of(it.get('converUrl'))
            if f:
                rec['filters'] = f
            out.append(rec)
        return out

    def categoryContent(self, tid, pg, filter, extend):
        fm = SPEC.get('fields') or {}
        lm = fm.get('list') or {}
        # 参数名从 SPEC 取（从 dex 认出来的），认不出才用这套默认
        params = {str(lm.get('size_param') or 'pagesize'): str(lm.get('page_size') or 21),
                  str(lm.get('type_param') or 'typeId1'): str(tid or ''),
                  str(lm.get('page_param') or 'page'): str(pg or 1)}
        params[str(lm.get('order_param') or 'vodOrderBy')] = \
            (extend or {}).get('排序') or lm.get('order_default') or '最新'
        for ck, pk in (lm.get('filter_map') or {}).items():
            params[pk] = (extend or {}).get(ck) or ''
        raw = self._send(str((SPEC.get('paths') or {}).get('list') or ''),
                         self._body(params), proto=True)
        rows = self._rows(raw)
        vlist = []
        for r in rows:
            it = {}
            try:
                it['vod_id'] = to_text(pb_first(r, int(lm.get('id') or 3)))
                it['vod_name'] = to_text(pb_first(r, int(lm.get('name') or 5)))
                pic = pb_first(r, int(lm.get('pic') or 2))
                it['vod_pic'] = self._pic(pic)
                it['vod_remarks'] = to_text(pb_first(r, int(lm.get('remark') or 13)))
            except Exception:
                continue
            if not it.get('vod_name'):
                continue
            self._cache[it['vod_id']] = it
            vlist.append(it)
        pc = int((SPEC.get('wire') or {}).get('pagecount') or 0)
        return {'list': vlist, 'page': int(pg or 1),
                'pagecount': (pc if pc else (9999 if vlist else 1)),
                'limit': int(lm.get('page_size') or 21), 'total': 9999}

    @staticmethod
    def _filters_of(conv):
        """converUrl 里嵌着一份参数组 JSON：{"排序":"最新",...} 或 {"class":"a,b,c"}。
        转成壳认的 filters: [{'key','name','value':[{'n','v'}]}]。"""
        if not conv:
            return []
        try:
            obj = json.loads(conv) if isinstance(conv, str) else conv
        except Exception:
            return []
        if not isinstance(obj, dict):
            return []
        out = []
        for k, v in obj.items():
            vals = []
            if isinstance(v, str):
                parts = [x for x in v.replace('，', ',').split(',') if x.strip()]
            elif isinstance(v, list):
                parts = [str(x) for x in v]
            else:
                continue
            vals.append({'n': '全部', 'v': ''})
            for p in parts:
                p = p.strip()
                if not p:
                    continue
                vals.append({'n': p, 'v': p})
            if len(vals) > 1:
                out.append({'key': k, 'name': k, 'value': vals})
        return out

    # ---------------------------------------------------------------- 列表
    @staticmethod
    def _pic(v):
        """封面字段有三种形态：直接 URL、JSON 串（{"path":...}）、嵌套 protobuf。

        AppHT 这类站是第三种：外层 2 号字段里再包一层 protobuf，URL 在内层。
        不认站，按「能不能解出 http」依次试。
        """
        if v is None:
            return ''
        if isinstance(v, (bytes, bytearray)):
            s = to_text(v)
            if not s.startswith('http'):
                try:
                    inner = pb_first(v, 2)
                    if isinstance(inner, (bytes, bytearray)):
                        s = to_text(inner)
                    elif inner is not None:
                        s = str(inner)
                except Exception:
                    pass
        else:
            s = str(v)
        s = s.strip()
        if s.startswith('{'):
            try:
                o = json.loads(s)
                for k in ('path', 'thumb', 'url', 'pic'):
                    if o.get(k):
                        return str(o[k])
            except Exception:
                return ''
        return s if s.startswith('http') else ''

    # ---------------------------------------------------------------- 详情
    def detailContent(self, ids):
        did = ''
        try:
            did = str(ids[0] if isinstance(ids, (list, tuple)) else ids)
        except Exception:
            did = str(ids or '')
        dm = (SPEC.get('fields') or {}).get('detail') or {}

        def _vd(x, frm=''):
            """集 id 的写法：P1 包成 base64(JSON)，其余形态原样。"""
            return b64encode(json.dumps({str(((SPEC.get('play') or {}).get('from_key')) or 'vodPlayFrom'): str(frm or ''), str(((SPEC.get('play') or {}).get('url_key')) or 'playUrl'): str(x or '')}, ensure_ascii=False, separators=(',', ':')))

        def _f(d, key, dflt):
            v = d.get(key)
            try:
                return int(v if v not in (None, '') else dflt)
            except Exception:
                return dflt

        raw = self._send(str((SPEC.get('paths') or {}).get('detail') or ''),
                         self._body({str(dm.get('id_param') or 'id'): did}), proto=True)
        api = self._api(raw)
        hit = self._cache.get(did) or {}
        vod = {'vod_id': did, 'vod_name': '', 'vod_pic': '', 'vod_actor': '',
               'vod_director': '', 'vod_area': '', 'vod_year': '', 'vod_remarks': '',
               'vod_content': '', 'vod_play_from': '', 'vod_play_url': ''}
        if not api:
            vod['vod_name'] = hit.get('vod_name') or did
            vod['vod_pic'] = hit.get('vod_pic') or ''
            vod['vod_remarks'] = hit.get('vod_remarks') or ''
            return {'list': [vod]}
        # 元信息：字段号全部来自 SPEC（默认值取自 smali 实测，不是猜的）
        for key, dflt in (('name', 9), ('actor', 25), ('director', 12), ('area', 1),
                          ('year', 18), ('remarks', 26), ('content', 6)):
            f = _f(dm, key, dflt)
            v = to_text(pb_first(api, f)) if f else ''
            if v:
                vod['vod_' + key] = v
        cov = pb_first(api, _f(dm, 'cover', 2))
        if cov:
            p = self._pic(cov)
            if p:
                vod['vod_pic'] = p
        if not vod['vod_name']:
            vod['vod_name'] = hit.get('vod_name') or ''
        if not vod['vod_pic']:
            vod['vod_pic'] = hit.get('vod_pic') or ''
        if not vod['vod_remarks']:
            vod['vod_remarks'] = hit.get('vod_remarks') or ''
        # ---- 剧集：外层 v29 是「集」数组，同一条线路的每一集各占一条。
        # 必须先按线路名分组聚合：否则 N 集 × M 条线路会摊成 N*M 条线路，
        # 壳里显示成一排重复的线路名（实测 214 条 → 6 条线路 × 36 集）。
        em = dm.get('episodes') or {}
        i_sub = _f(em, 'items', 1)
        i_num = _f(em, 'num', 2)
        i_title = _f(em, 'title', 3)
        i_id = _f(em, 'id', 4)
        i_from = _f(em, 'play_from', 9)
        i_tag = _f(em, 'from', 10)
        i_lname = _f(em, 'line_name', 11)
        groups = {}
        for line in pb_all(api, _f(dm, 'lines', 29)):
            if not isinstance(line, (bytes, bytearray)):
                continue
            lt = pb_parse(line)
            lfrom = to_text(pb_first(line, i_from))
            ltag = to_text(pb_first(line, i_tag))
            lname = to_text(pb_first(line, i_lname))
            disp = ltag or lfrom or lname or ('线路%d' % (len(groups) + 1))
            if lfrom and ltag and lfrom != ltag:
                disp = '%s (%s)' % (ltag, lfrom)
            plist = groups.setdefault(disp, [])
            subs = lt.get(i_sub) or []
            if subs:
                for ep in subs:
                    if not isinstance(ep, (bytes, bytearray)):
                        continue
                    pid = to_text(pb_first(ep, i_id))
                    if not pid:
                        continue
                    en = to_text(pb_first(ep, i_num)) or to_text(pb_first(ep, i_title))
                    plist.append('%s$%s' % (en or ('第%d集' % (len(plist) + 1)),
                                            _vd(pid, lfrom or disp)))
            else:
                pid = to_text(pb_first(line, i_id))
                if not pid:
                    continue
                en = to_text(pb_first(line, i_num)) or to_text(pb_first(line, i_title))
                plist.append('%s$%s' % (en or ('第%d集' % (len(plist) + 1)),
                                        _vd(pid, lfrom or disp)))
        froms = [k for k, v in groups.items() if v]
        urls = ['#'.join(v) for k, v in groups.items() if v]
        if froms:
            vod['vod_play_from'] = '$$$'.join(froms)
            vod['vod_play_url'] = '$$$'.join(urls)
        if not vod['vod_name']:
            vod['vod_name'] = did
        return {'list': [vod]}


    def searchContent(self, key, quick=False, pg=1):
        sm = (SPEC.get('fields') or {}).get('search') or {}
        params = {str(sm.get('key_param') or 'searchKeys'): str(key or ''),
                  'page': str(pg or 1)}
        if sm.get('page_size'):
            params[str((SPEC.get('fields') or {}).get('list', {}).get('size_param')
                       or 'pagesize')] = str(sm['page_size'])
        raw = self._send(str((SPEC.get('paths') or {}).get('search') or ''),
                         self._body(params), proto=True)
        lm = (SPEC.get('fields') or {}).get('list') or {}
        vlist = []
        for r in self._rows(raw):
            try:
                it = {'vod_id': to_text(pb_first(r, int(lm.get('id') or 3))),
                      'vod_name': to_text(pb_first(r, int(lm.get('name') or 5))),
                      'vod_pic': self._pic(pb_first(r, int(lm.get('pic') or 2))),
                      'vod_remarks': to_text(pb_first(r, int(lm.get('remark') or 13)))}
            except Exception:
                continue
            if it['vod_name']:
                self._cache[it['vod_id']] = it
                vlist.append(it)
        return {'list': vlist, 'page': int(pg or 1)}

    # ---------------------------------------------------------------- 播放
    @staticmethod
    def _rq():
        """惰性取请求库：模块加载期一个第三方模块都不碰。

        壳里不一定装了 requests；就算装了，在模块顶层 import 也可能让加载器
        在渲染节目前就崩掉（芒果第一版闪退就是这么来的）。
        """
        try:
            import requests as _r
            return _r
        except Exception:
            return None

    def playerContent(self, flag, pid, vipFlags=None):
        """P1 内部取直链型：pid → 参数表 → 签名接口 → 明文直链（parse=0）。

        与 jar 对齐的三点（少一步就换不出地址）：
          1. vod_play_url 里放的 pid 是 base64(JSON)，键为 vodPlayFrom + playUrl；
             这里先 b64 解回参数表，而不是把 pid 直接当请求参数发出去（那样必 400）。
          2. 请求参数就是解出来的整张表（jar 的 secureBody(map)），键名由服务端认，
             不按字段名猜。
          3. 响应 f1 是直链；只回内部 id（如 bytedance/youku 线路）时降 parse=1 交壳。
        """
        txt = str(pid or '').strip()
        ua = SPEC.get('ua') or 'okhttp/3.12.1'
        hdr = {'User-Agent': ua, 'Referer': (self._base() or '') + '/'}
        low = txt.lower().split('?')[0]
        if low.endswith(('.mp4', '.m3u8', '.flv', '.mkv', '.avi', '.ts',
                         '.mov', '.mpd', '.m4a', '.mp3')):
            return {'parse': 0, 'url': txt, 'header': json.dumps(hdr)}
        pm = (SPEC.get('fields') or {}).get('play') or {}
        params = {}
        data = ''
        try:
            if txt.startswith('{'):
                data = txt
            else:
                data = to_text(b64decode(txt)) or ''
            if data.strip().startswith('{'):
                for k, v in (json.loads(data) or {}).items():
                    if v is None or str(v) == 'null':
                        continue
                    params[str(k)] = str(v)
        except Exception:
            params = {}
        if not params:
            params = {str(pm.get('id_param') or 'playUrl'): txt}
        try:
            raw = self._send(str((SPEC.get('paths') or {}).get('play') or ''),
                             self._body(params), proto=True)
            api = self._api(raw)
            url = ''
            if api:
                url = to_text(pb_first(api, int(pm.get('url') or 1)))
                if not url.startswith('http'):
                    for f in (1, 2, 3, 4, 5):
                        s = to_text(pb_first(api, f))
                        if s.startswith('http'):
                            url = s
                            break
            if url.startswith('http'):
                return {'parse': 0, 'url': url, 'header': json.dumps(hdr)}
            # 服务端只回了内部标识：这条线路要靠壳的解析器，降级并保留原值
            return {'parse': 1, 'url': (url or txt), 'header': json.dumps(hdr)}
        except Exception:
            return {'parse': 1, 'url': txt, 'header': json.dumps(hdr)}


