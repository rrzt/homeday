# -*- coding: utf-8 -*-
"""XiaoBai4K  ——  tvtool 解析 JAR 还原器生成（0.25.16）

来源：666.jar  Lcom/github/catvod/spider/MiNOXSJ;
站点类型：会话派生 + 头签名 + GCM 报文（ecdhgcm）
host：http://43.248.128.122:578

本文件由 tvtool 按「形态识别 + 实探」生成，未标注 TODO 说明探测项都过了。



这条协议与「私有签名协议源（A3G）」不同，读代码前先记住三件事：

1. **没有写死的 AES key**。每次启动先握手换会话，用 ECDH(secp256r1) 算出共享
   密文，再 HKDF 派生出两把 32 字节钥匙：一把签请求头、一把解响应报文。
   所以握手失败 = 后面全废，自检先看第 1 条。

2. **服务端返回的 sign_key 不要用**。那是它给自己留的降级字段，客户端根本
   不读；用它算签名会稳定拿到「请更新到最新版本后重试」这类统一话术，
   看着像版本问题，其实是签名 key 错了。

3. **报文是 GCM，不是 CBC**。payload 解 url-safe base64 后，前 12 字节是
   iv、末 16 字节是 tag，中间的才是密文，改了 tag 就解不出来。

自检顺序（出问题按这个查，每次都从第 1 条重新看）：
1. 分类能不能出来 —— 出来说明握手成功、会话头被接受
2. 列表能不能出来 —— 出来说明签名原文的元素顺序与连接符都对
3. 详情有没有剧集 —— 说明详情的线路键名与字段号对
4. 播放能不能出直链 —— 说明 ticket 换链那一步对
"""

import base64
import json
import time

NAME = 'XiaoBai4K'
VERSION = '0.25.16'

SPEC = {'kind': 'ecdhgcm',
 'style': 'ecdhgcm',
 'name': 'XiaoBai4K',
 'jar': '666.jar',
 'klass': 'Lcom/github/catvod/spider/MiNOXSJ;',
 'host': 'http://43.248.128.122:578',
 'app_version': '1.0.13',
 'ua': 'okhttp/4.12.0',
 'device': {'platform': 'android',
            'brand': 'Xiaomi',
            'manufacturer': 'Xiaomi',
            'model': 'MI 8',
            'sig_src': 'java',
            'so_version': 13,
            'version_code': 13,
            'dev_len': 32},
 'paths': {'init': '/api/v1/security/init',
           'list': '/api/v1/category/videos',
           'detail': '/api/v1/video/detail',
           'search': '/api/v1/search',
           'ticket': '/api/v1/vod/ticket'},
 'hkdf': {'alg': 'sha256',
          'sign': 'bwv/apisec/ecdh-signkey/v1',
          'body': 'bwv/apisec/ecdh-bodykey/v1'},
 'sig': {'alg': 'sha256',
         'joiner': '\n',
         'order': ['method', 'path', 'query', 'body_sha', 'ts', 'nonce', 'dev', 'sid', 'ver'],
         'nonce_len': 32,
         'heads_map': {'sid': 'X-Session-Id',
                       'dev': 'X-Device-Id',
                       'version_code': 'X-Version-Code',
                       'app_version': 'X-App-Version',
                       'ts': 'X-Timestamp',
                       'nonce': 'X-Nonce',
                       'sign': 'X-Sign',
                       'body_sha': 'X-Body-Sha256'},
         'heads': {'X-Device-Risk': '5',
                   'app-os': 'android',
                   'app-api-verify-sign': '9D3F7BAD0E160DD63437A1D3267AE87C426700E376D505809E1055BBA42C15E9'},
         'retry': 2},
 'gcm': {'iv': 12, 'tag': 16},
 'query': {'list': 'page={pg}&page_size=20&type_id={tid}',
           'detail': 'id={id}',
           'search': 'page={pg}&wd={wd}'},
 'query_variants': {'list': ['page={pg}&page_size=20&type_id={tid}', 'type_id={tid}'],
                    'detail': ['id={id}'],
                    'search': ['page={pg}&wd={wd}']},
 'resp': {'list_key': 'videos',
          'search_key': 'hits',
          'total': 'pagination.total_pages',
          'count': 'pagination.total',
          'page_size': 20},
 'detail': {'info': 'vod_info',
            'lines': 'vod_url_with_player',
            'name_key': 'name',
            'url_key': 'url',
            'from_join': '$$$',
            'url_join': '$$$'},
 'fields': {'vod_name': ['vod_name', 'name'],
            'vod_pic': ['vod_pic'],
            'vod_remarks': ['vod_remarks'],
            'vod_year': ['vod_year'],
            'vod_area': ['vod_area'],
            'vod_actor': ['vod_actor'],
            'vod_director': ['vod_director'],
            'vod_content': ['vod_content']},
 'list': {'id': ['id', 'vod_id'],
          'name': ['title', 'vod_name'],
          'pic': ['vod_pic'],
          'remark': ['vod_remarks'],
          'year': ['vod_year']},
 'play': {'token_key': 'token', 'api_strip': ['\x02']},
 'channels': {'items': [[1, '电影'],
                        [2, '连续剧'],
                        [3, '综艺'],
                        [4, '动漫'],
                        [20, '短剧'],
                        [21, '少儿'],
                        [22, '漫剧'],
                        [23, '纪录片']]},
 'filters': {'keys': [['sort',
                       '排序',
                       [('全部', ''), ('最新', 'latest'), ('最热', 'hot'), ('评分', 'score')]],
                      ['area',
                       '地区',
                       [('全部', ''),
                        ('大陆', '大陆'),
                        ('香港', '香港'),
                        ('台湾', '台湾'),
                        ('美国', '美国'),
                        ('韩国', '韩国'),
                        ('日本', '日本'),
                        ('泰国', '泰国'),
                        ('英国', '英国'),
                        ('其它', '其它')]],
                      ['year',
                       '年份',
                       [('全部', ''),
                        ('2026', '2026'),
                        ('2025', '2025'),
                        ('2024', '2024'),
                        ('2023', '2023'),
                        ('2022', '2022'),
                        ('2021', '2021'),
                        ('2020', '2020'),
                        ('2019', '2019'),
                        ('2018', '2018'),
                        ('2017', '2017'),
                        ('2016', '2016'),
                        ('2015', '2015')]],
                      ['lang',
                       '语言',
                       [('全部', ''),
                        ('国语', '国语'),
                        ('粤语', '粤语'),
                        ('英语', '英语'),
                        ('日语', '日语'),
                        ('韩语', '韩语'),
                        ('其它', '其它')]],
                      ['class',
                       '类型',
                       [('全部', ''),
                        ('动作', '动作'),
                        ('喜剧', '喜剧'),
                        ('爱情', '爱情'),
                        ('科幻', '科幻'),
                        ('恐怖', '恐怖'),
                        ('剧情', '剧情'),
                        ('悬疑', '悬疑'),
                        ('犯罪', '犯罪'),
                        ('战争', '战争'),
                        ('动画', '动画'),
                        ('冒险', '冒险'),
                        ('武侠', '武侠'),
                        ('家庭', '家庭')]]]},
 '_rk_missing': []}

"""rev/gcm_kernel —— 纯标准库的 AES-GCM / secp256r1 / HKDF / HMAC

为什么不用第三方库：壳（TVBox/影视仓）的 Python 环境只带标准库，pycryptodome
一律没有。产物要能装壳运行，这套实现必须自带。

方向：只做**解密**。实测这类源的请求体是明文 JSON（加密的是响应体 enc=1），
所以内核只需要 GCM 解密 + 曲线点乘 + HKDF 派生，不做加密那一侧，省掉一半体积。

三块内容都不认站点，只认算法参数（曲线名、iv 长度、HKDF info 标签由 SPEC 传）。
"""

# 顶层刻意不 import 任何模块：本文件会被整段内联进产物，而壳的 Python 运行时是精简的，
# hashlib/hmac/os/struct 只要有任一个缺失，产物就在加载期 ModuleNotFoundError，
# 连 class Spider 都建不起来 —— 界面表现就是栏目一片空白。全部下沉到用到的函数里。

# ---------------------------------------------------------------- AES（加密块）
_SBOX = (
    0x63, 0x7C, 0x77, 0x7B, 0xF2, 0x6B, 0x6F, 0xC5, 0x30, 0x01, 0x67, 0x2B, 0xFE, 0xD7, 0xAB, 0x76,
    0xCA, 0x82, 0xC9, 0x7D, 0xFA, 0x59, 0x47, 0xF0, 0xAD, 0xD4, 0xA2, 0xAF, 0x9C, 0xA4, 0x72, 0xC0,
    0xB7, 0xFD, 0x93, 0x26, 0x36, 0x3F, 0xF7, 0xCC, 0x34, 0xA5, 0xE5, 0xF1, 0x71, 0xD8, 0x31, 0x15,
    0x04, 0xC7, 0x23, 0xC3, 0x18, 0x96, 0x05, 0x9A, 0x07, 0x12, 0x80, 0xE2, 0xEB, 0x27, 0xB2, 0x75,
    0x09, 0x83, 0x2C, 0x1A, 0x1B, 0x6E, 0x5A, 0xA0, 0x52, 0x3B, 0xD6, 0xB3, 0x29, 0xE3, 0x2F, 0x84,
    0x53, 0xD1, 0x00, 0xED, 0x20, 0xFC, 0xB1, 0x5B, 0x6A, 0xCB, 0xBE, 0x39, 0x4A, 0x4C, 0x58, 0xCF,
    0xD0, 0xEF, 0xAA, 0xFB, 0x43, 0x4D, 0x33, 0x85, 0x45, 0xF9, 0x02, 0x7F, 0x50, 0x3C, 0x9F, 0xA8,
    0x51, 0xA3, 0x40, 0x8F, 0x92, 0x9D, 0x38, 0xF5, 0xBC, 0xB6, 0xDA, 0x21, 0x10, 0xFF, 0xF3, 0xD2,
    0xCD, 0x0C, 0x13, 0xEC, 0x5F, 0x97, 0x44, 0x17, 0xC4, 0xA7, 0x7E, 0x3D, 0x64, 0x5D, 0x19, 0x73,
    0x60, 0x81, 0x4F, 0xDC, 0x22, 0x2A, 0x90, 0x88, 0x46, 0xEE, 0xB8, 0x14, 0xDE, 0x5E, 0x0B, 0xDB,
    0xE0, 0x32, 0x3A, 0x0A, 0x49, 0x06, 0x24, 0x5C, 0xC2, 0xD3, 0xAC, 0x62, 0x91, 0x95, 0xE4, 0x79,
    0xE7, 0xC8, 0x37, 0x6D, 0x8D, 0xD5, 0x4E, 0xA9, 0x6C, 0x56, 0xF4, 0xEA, 0x65, 0x7A, 0xAE, 0x08,
    0xBA, 0x78, 0x25, 0x2E, 0x1C, 0xA6, 0xB4, 0xC6, 0xE8, 0xDD, 0x74, 0x1F, 0x4B, 0xBD, 0x8B, 0x8A,
    0x70, 0x3E, 0xB5, 0x66, 0x48, 0x03, 0xF6, 0x0E, 0x61, 0x35, 0x57, 0xB9, 0x86, 0xC1, 0x1D, 0x9E,
    0xE1, 0xF8, 0x98, 0x11, 0x69, 0xD9, 0x8E, 0x94, 0x9B, 0x1E, 0x87, 0xE9, 0xCE, 0x55, 0x28, 0xDF,
    0x8C, 0xA1, 0x89, 0x0D, 0xBF, 0xE6, 0x42, 0x68, 0x41, 0x99, 0x2D, 0x0F, 0xB0, 0x54, 0xBB, 0x16,
)
_RCON = (0x01, 0x02, 0x04, 0x08, 0x10, 0x20, 0x40, 0x80, 0x1B, 0x36)


def _xt(a):
    a <<= 1
    return (a ^ 0x1B) & 0xFF if a & 0x100 else a


def _expand(key):
    """密钥扩展：返回 (轮密钥列表, 轮数)。支持 128/192/256。"""
    nk = len(key) // 4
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


def _enc_block(w, nr, blk):
    """AES 加密一个 16 字节块（state 按列主序，与标准 FIPS-197 一致）。"""
    s = [blk[4 * c + r] for c in range(4) for r in range(4)]
    for c in range(4):
        for r in range(4):
            s[4 * c + r] ^= w[c][r]
    for rnd in range(1, nr + 1):
        s = [_SBOX[b] for b in s]
        # ShiftRows：第 r 行左移 r 列
        t = s[:]
        for r in range(1, 4):
            for c in range(4):
                t[4 * c + r] = s[4 * ((c + r) % 4) + r]
        s = t
        if rnd != nr:
            t = s[:]
            for c in range(4):
                a0, a1, a2, a3 = t[4 * c], t[4 * c + 1], t[4 * c + 2], t[4 * c + 3]
                s[4 * c + 0] = _xt(a0) ^ (_xt(a1) ^ a1) ^ a2 ^ a3
                s[4 * c + 1] = a0 ^ _xt(a1) ^ (_xt(a2) ^ a2) ^ a3
                s[4 * c + 2] = a0 ^ a1 ^ _xt(a2) ^ (_xt(a3) ^ a3)
                s[4 * c + 3] = (_xt(a0) ^ a0) ^ a1 ^ a2 ^ _xt(a3)
        for c in range(4):
            for r in range(4):
                s[4 * c + r] ^= w[4 * rnd + c][r]
    return bytes(s[4 * c + r] for c in range(4) for r in range(4))


# ---------------------------------------------------------------- GCM 解密
def _gmul(x, y):
    """GF(2^128) 乘法（GCM 用 R = 0xe1 << 120）。"""
    z = 0
    v = y
    for i in range(128):
        if (x >> (127 - i)) & 1:
            z ^= v
        if v & 1:
            v = (v >> 1) ^ 0xE1000000000000000000000000000000
        else:
            v >>= 1
    return z


def _ghash(h, data):
    y = 0
    for i in range(0, len(data), 16):
        blk = data[i:i + 16]
        if len(blk) < 16:
            blk = blk + b'\x00' * (16 - len(blk))
        y = _gmul(y ^ int.from_bytes(blk, 'big'), h)
    return y


def gcm_decrypt(key, iv, ct, tag, aad=b''):
    """AES-GCM 解密。ct 不含 tag；tag 单独给。校验失败抛 ValueError。"""
    import struct   # 惰性导入：见文件头
    w, nr = _expand(key)
    h = int.from_bytes(_enc_block(w, nr, b'\x00' * 16), 'big')
    if len(iv) == 12:
        j0 = int.from_bytes(iv + b'\x00\x00\x00\x01', 'big')
    else:
        j0 = _ghash(h, iv + b'\x00' * ((16 - len(iv) % 16) % 16)
                    + struct.pack('>QQ', 0, len(iv) * 8))
    y = _ghash(h, aad + b'\x00' * ((16 - len(aad) % 16) % 16)
               + ct + b'\x00' * ((16 - len(ct) % 16) % 16)
               + struct.pack('>QQ', len(aad) * 8, len(ct) * 8))
    ek = int.from_bytes(_enc_block(w, nr, j0.to_bytes(16, 'big')), 'big')
    if (ek ^ y).to_bytes(16, 'big') != tag:
        raise ValueError('GCM 校验失败')
    out = bytearray()
    for i in range(0, len(ct), 16):
        blk = ct[i:i + 16]
        ctr = ((j0 & ~0xFFFFFFFF) | ((j0 + 1 + i // 16) & 0xFFFFFFFF)).to_bytes(16, 'big')
        ks = _enc_block(w, nr, ctr)
        out += bytes(a ^ b for a, b in zip(blk, ks))
    return bytes(out)


def gcm_encrypt(key, iv, pt, aad=b''):
    """AES-GCM 加密（生成期造测试向量用，产物不会调它）。"""
    import struct   # 惰性导入：见文件头
    w, nr = _expand(key)
    h = int.from_bytes(_enc_block(w, nr, b'\x00' * 16), 'big')
    j0 = int.from_bytes(iv + b'\x00\x00\x00\x01', 'big') if len(iv) == 12 else \
        _ghash(h, iv + b'\x00' * ((16 - len(iv) % 16) % 16) + struct.pack('>QQ', 0, len(iv) * 8))
    out = bytearray()
    for i in range(0, len(pt), 16):
        blk = pt[i:i + 16]
        ctr = ((j0 & ~0xFFFFFFFF) | ((j0 + 1 + i // 16) & 0xFFFFFFFF)).to_bytes(16, 'big')
        ks = _enc_block(w, nr, ctr)
        out += bytes(a ^ b for a, b in zip(blk, ks))
    y = _ghash(h, aad + b'\x00' * ((16 - len(aad) % 16) % 16)
               + bytes(out) + b'\x00' * ((16 - len(out) % 16) % 16)
               + struct.pack('>QQ', len(aad) * 8, len(out) * 8))
    ek = int.from_bytes(_enc_block(w, nr, j0.to_bytes(16, 'big')), 'big')
    return bytes(out), (ek ^ y).to_bytes(16, 'big')


# ---------------------------------------------------------------- secp256r1
_P = 0xffffffff00000001000000000000000000000000ffffffffffffffffffffffff
_A = (_P - 3) % _P
_G = (0x6b17d1f2e12c4247f8bce6e563a440f277037d812deb33a0f4a13945d898c296,
      0x4fe342e2fe1a7f9b8ee7eb4a7c0f9e162bce33576b315ececbb6406837bf51f5)
_N = 0xffffffff00000000ffffffffffffffffbce6faada7179e84f3b9cac2fc632551


def _padd(p, q):
    if p is None:
        return q
    if q is None:
        return p
    if p[0] == q[0]:
        if (p[1] + q[1]) % _P == 0:
            return None
        lam = (3 * p[0] * p[0] + _A) * pow(2 * p[1], _P - 2, _P) % _P
    else:
        lam = (q[1] - p[1]) * pow(q[0] - p[0], _P - 2, _P) % _P
    x = (lam * lam - p[0] - q[0]) % _P
    return x, (lam * (p[0] - x) - p[1]) % _P


def _pmul(k, p):
    r = None
    while k:
        if k & 1:
            r = _padd(r, p)
        p = _padd(p, p)
        k >>= 1
    return r


def ec_new():
    """生成私钥与未压缩公钥（65 字节，0x04||X||Y）——对应 jar 里 keyGen+rawPub。"""
    import os   # 惰性导入：见文件头
    d = int.from_bytes(os.urandom(32), 'big') % _N
    if d == 0:
        d = 1
    x, y = _pmul(d, _G)
    return d, b'\x04' + x.to_bytes(32, 'big') + y.to_bytes(32, 'big')


def ec_shared(d, peer_pub):
    """ECDH 共享密文：返回 x 坐标 32 字节，等价 JCE KeyAgreement("ECDH").generateSecret()。"""
    if len(peer_pub) != 65 or peer_pub[0] != 4:
        raise ValueError('对端公钥不是 65 字节未压缩点（%d 字节）' % len(peer_pub))
    px = int.from_bytes(peer_pub[1:33], 'big')
    py = int.from_bytes(peer_pub[33:65], 'big')
    pt = _pmul(d, (px, py))
    if pt is None:
        raise ValueError('对端公钥在曲线上无效（点乘得无穷远点）')
    return pt[0].to_bytes(32, 'big')


# ---------------------------------------------------------------- HKDF / HMAC
def hkdf(ikm, salt, info, hlen=None):
    """HKDF-Extract + Expand 单块：PRK=HMAC(salt, ikm)，OKM=HMAC(PRK, info||0x01)。"""
    import hashlib   # 惰性导入：见文件头
    import hmac
    h = hlen or 'sha256'
    prk = hmac.new(salt if salt else b'\x00' * hashlib.new(h).digest_size,
                   ikm, h).digest()
    return hmac.new(prk, info.encode('utf-8') + b'\x01', h).digest()


def hm_hex(key, msg, hlen=None):
    """HMAC 后转小写 hex（jar 里 hmac→hex 两步合一的等价）。"""
    import hmac   # 惰性导入：见文件头
    return hmac.new(key, msg, hlen or 'sha256').hexdigest()


def md5_hex(s):
    """jar 里 md5→hex 的等价（解析站 {md5} 占位要用）。"""
    import hashlib   # 惰性导入：见文件头
    return hashlib.md5(s.encode('utf-8') if isinstance(s, str) else s).hexdigest()


def sha256_hex(s):
    import hashlib   # 惰性导入：见文件头
    return hashlib.sha256(s.encode('utf-8') if isinstance(s, str) else s).hexdigest()


# ---------------------------------------------------------------- 内部契约
_ec_new = ec_new
_ec_shared = ec_shared
_hkdf = hkdf
_hm_hex = hm_hex
_sha256_hex = sha256_hex
_md5_hex = md5_hex
_gcm_decrypt = gcm_decrypt


def _ub64(s):
    """url-safe base64 解码：-→+ _→/ 去空白 补 =（对应 jar 的 ub64）。"""
    s = str(s or '').replace('-', '+').replace('_', '/')
    s = s.replace('\n', '').replace('\r', '').replace(' ', '')
    return base64.b64decode(s + '=' * ((4 - len(s) % 4) % 4))


def _dig(obj, path):
    """按 a.b.0.c 取值；取不到返回 None（缺 _pick 后各段共用这一个）。"""
    cur = obj
    for seg in str(path or '').split('.'):
        if not seg:
            continue
        if isinstance(cur, dict):
            cur = cur.get(seg)
        elif isinstance(cur, (list, tuple)) and seg.isdigit():
            i = int(seg)
            cur = cur[i] if i < len(cur) else None
        else:
            return None
    return cur



def _rnd(n):
    """对应 jar 的 hexRand(n)：(n+1)//2 字节随机 → 小写 hex → 取前 n 字符。"""
    import os as _os
    n = int(n or 32)
    return _os.urandom((n + 1) // 2).hex()[:n]

def _enc(s):
    """对应 jar 的 enc()：UTF-8 urlencode。签名与发出去的必须是同一串。"""
    import urllib.parse as _up
    return _up.quote(str('' if s is None else s), safe='')


def _canon(q):
    """canonicalQuery：按 '=' 前的 key 排序（jar 里是 String.compareTo）。"""
    items = [x for x in str(q or '').split('&') if x]
    items.sort(key=lambda s: s.split('=')[0])
    return '&'.join(items)


class Spider(object):
    NAME = NAME
    VERSION = VERSION

    def __init__(self):
        self.extend = ''
        self._host = SPEC.get('host') or ''
        self._dev = ''
        self._sess = None
        self._err = ''

    def init(self, extend=''):
        """extend 可带 host=…，给换线用；其余情况一律用 SPEC 里的 host。"""
        try:
            self.extend = str(extend or '').strip()
        except Exception:
            self.extend = ''
        self._host = SPEC.get('host') or ''
        for part in self.extend.replace('&', ',').split(','):
            part = part.strip()
            if part.lower().startswith('host='):
                self._host = part[5:].strip().rstrip('/')
        if not self._dev:
            self._dev = _rnd((SPEC.get('device') or {}).get('dev_len') or 32)
        return None

    @staticmethod
    def _clean(s):
        try:
            return re.sub(r'<[^>]+>', '', str(s or '')).replace('\u3000', ' ').strip()
        except Exception:
            return str(s or '')

    def _raw(self, url, method='GET', body=None, heads=None, timeout=20):
        """发一个请求，返回 (状态码, 文本)。requests 优先，urllib 兜底。"""
        h = {'User-Agent': (SPEC.get('ua') or 'okhttp/4.12.0')}
        for k, v in (heads or {}).items():
            if v in (None, ''):
                continue          # 抽不到值的头不发，避免空串去撞服务端校验
            h[k] = str(v)
        rq = self._rq()
        if rq is not None:
            try:
                r = rq.request(str(method).upper(), url,
                               data=(body.encode('utf-8') if body else None),
                               headers=h, timeout=timeout, verify=False)
                return int(getattr(r, 'status_code', 0) or 0), (getattr(r, 'text', '') or '')
            except Exception as e:
                self._err = 'requests 异常'
        try:
            import urllib.request as _u
            u = _u.Request(url, data=(body.encode('utf-8') if body else None),
                           headers=h, method=str(method).upper())
            r = _u.urlopen(u, timeout=timeout)
            return int(getattr(r, 'status', 200) or 200), r.read().decode('utf-8', 'ignore')
        except Exception:
            self._err = self._err or '网络失败'
            return 0, ''

    def _ensure(self):
        """握手换会话。返回 {'sk','bk','sid'}；失败返回 None 并记 self._err。

        会话有有效期（SPEC['sess']['expires'] 秒，服务端给多少用多少），
        这里按「提前 60s 过期」处理，避免卡在边界上被拒一次。
        """
        now = int(time.time())
        if self._sess and self._sess.get('exp', 0) > now:
            return self._sess
        dev = SPEC.get('device') or {}
        if not self._dev:
            self._dev = _rnd(dev.get('dev_len') or 32)
        d, cpub = _ec_new()
        # 身份值（brand/manufacturer/model/so_version）抽不到就不发：
        # 拿样本的 Xiaomi/MI 8 顶上，在别家站就是「冒充设备」，服务端一致性校验
        # 一开就整源 4604。少发字段顶多被要求补齐，发错字段是直接判死。
        # platform/sig_src 是协议语义（Android 端 / java 层签名），不是身份，保留缺省。
        _body = {
            'platform': dev.get('platform') or 'android',
            'version': SPEC.get('app_version') or '',
            'device_id': self._dev,
            'client_pub': base64.b64encode(cpub).decode('ascii'),
            'device_brand': dev.get('brand'),
            'device_manufacturer': dev.get('manufacturer'),
            'device_model': dev.get('model'),
            'sig_src': dev.get('sig_src') or 'java',
            'so_version': dev.get('so_version'),
        }
        body = json.dumps({k: v for k, v in _body.items() if v not in (None, '')},
                          separators=(',', ':'))
        st, txt = self._raw(self._host.rstrip('/') + str((SPEC.get('paths') or {}).get('init') or ''),
                            'POST', body, {'Content-Type': 'application/json; charset=utf-8'})
        j = {}
        try:
            j = json.loads(txt or '{}')
        except Exception:
            j = {}
        dd = j.get('data') if isinstance(j, dict) else None
        if not isinstance(dd, dict) or not dd.get('server_pub'):
            self._err = '握手失败（HTTP %s）' % st
            return None
        secret = _ec_shared(d, base64.b64decode(str(dd.get('server_pub') or '')))
        sid = str(dd.get('session_id') or '')
        hk = SPEC.get('hkdf') or {}
        s_ikm = hk.get('alg') or 'sha256'
        sk = _hkdf(secret, sid.encode('utf-8'), hk.get('sign') or '', s_ikm)
        bk = _hkdf(secret, sid.encode('utf-8'), hk.get('body') or '', s_ikm)
        ttl = 0
        try:
            ttl = int(dd.get('expires_in') or 0)
        except Exception:
            ttl = 0
        self._sess = {'sk': sk, 'bk': bk, 'sid': sid,
                      'exp': now + max(ttl - 60, 60)}
        return self._sess

    def _api(self, path, query='', method='GET', body=None):
        """签一个请求 + 解一层报文。返回响应里的 data（已解密）。

        返回 {} 表示没拿到可用数据，原因记在 self._err 里。绝不抛异常：
        壳会把异常吞掉只显示空白，留日志比留栈更容易定位。
        """
        if not self._ensure():
            return {}
        q = _canon(query)
        url = self._host.rstrip('/') + str(path or '')
        if q:
            url += ('&' if '?' in url else '?') + q
        sg = SPEC.get('sig') or {}
        hm = sg.get('heads_map') or {}
        hd = {'Content-Type': 'application/json; charset=utf-8',
              hm.get('sid') or 'X-Session-Id': (self._sess or {}).get('sid') or '',
              hm.get('dev') or 'X-Device-Id': self._dev,
              hm.get('app_version') or 'X-App-Version': str(SPEC.get('app_version') or ''),
              hm.get('version_code') or 'X-Version-Code': str((SPEC.get('device') or {}).get('version_code') or ''),
              'app-os': (SPEC.get('device') or {}).get('platform') or 'android'}
        hd.update(sg.get('heads') or {})
        hd.update(self._sign(str(path), q, method, body))

        rows = []
        for _i in range(int(sg.get('retry') or 1)):
            st, txt = self._raw(url, method, body, hd)
            if st == 200 and txt:
                try:
                    rows = [json.loads(txt)]
                except Exception:
                    rows = []
                if rows:
                    break
        if not rows:
            self._err = '请求空响应（%s %s）' % (method, path)
            return {}
        j = rows[0]
        if not isinstance(j, dict):
            self._err = '响应不是 JSON 对象（%s %s）' % (method, path)
            return {}
        dd = j.get('data')
        ok = j.get('code')
        if dd is None or (isinstance(dd, dict) and not dd and ok not in (None, 1, 0, 200)):
            self._err = '响应无 data：code=%s msg=%s' % (ok, str(j.get('msg') or '')[:40])
            return {}
        if isinstance(dd, dict) and dd.get('enc') and dd.get('payload'):
            raw = _ub64(str(dd.get('payload') or ''))
            gc = SPEC.get('gcm') or {}
            iv_n = int(gc.get('iv') or 12)
            tag_n = int(gc.get('tag') or 16)
            try:
                dd = json.loads(_gcm_decrypt((self._sess or {}).get('bk') or b'',
                                             raw[:iv_n], raw[iv_n:-tag_n],
                                             raw[-tag_n:]).decode('utf-8', 'ignore'))
            except Exception:
                self._err = '报文解密失败（GCM 校验不过，多半是 body key 不对）'
                return {}
        if not isinstance(dd, dict):
            self._err = 'data 不是对象（%s）' % type(dd).__name__
            return {}
        return dd

    def _rows(self, arr):
        """列表行映射：候选键按 SPEC['list'] 给的顺序取，第一非空胜出。

        不写死键名是因为同一 SDK 下不同站的自有字段名不一样（id/title 与
        vod_id/vod_name 两种都出现过），靠 SPEC 声明，改站时只改 SPEC。
        """
        lm = SPEC.get('list') or {}
        out = []
        for it in (arr or []):
            if not isinstance(it, dict):
                continue
            def g(key, dflt=''):
                for k in (lm.get(key) or []):
                    v = it.get(k)
                    if v not in (None, ''):
                        return v
                return dflt
            vid = str(g('id') or '')
            nm = str(g('name') or '')
            if not vid or not nm:
                continue
            pic = str(g('pic') or '')
            if pic.startswith('//'):
                pic = 'https:' + pic
            row = {'vod_id': vid, 'vod_name': nm, 'vod_pic': pic,
                   'vod_remarks': str(g('remark') or '')}
            yr = g('year', None)
            if yr not in (None, ''):
                row['vod_year'] = str(yr)
            for k, cand in (('vod_area', 'area'), ('vod_actor', 'actor'),
                            ('vod_director', 'director'), ('vod_score', 'score')):
                v = g(cand, None)
                if v not in (None, ''):
                    row[k] = str(v)
            out.append(row)
        return out

    def homeContent(self, filter=False):
        try:
            ch = (SPEC.get('channels') or {}).get('items') or []
            classes = [{'type_id': str(t), 'type_name': str(n)} for t, n in ch]
            if not classes:
                classes = [{'type_id': 'all', 'type_name': '全部'}]
            filters = {}
            fd = SPEC.get('filters') or {}
            bt = fd.get('by_tid') or {}
            for tid, _n in (ch or [['all', '全部']]):
                # jar 里每个频道的筛选组不同（电视剧没有「地区」，电影才有点播和院线），
                # 所以按 type_id 各给一套；没定义的频道就是空列表，壳里不显示筛选条。
                keys = bt.get(str(tid)) or ([] if bt else (fd.get('keys') or []))
                item = []
                for key, name, vals in keys:
                    if not vals:
                        continue
                    item.append({'key': key, 'name': name,
                                 'value': [{'n': v[0], 'v': v[1]} for v in vals]})
                filters[str(tid)] = item
            return {'class': classes, 'filters': filters, 'list': []}
        except Exception:
            return {'class': [{'type_id': 'all', 'type_name': '全部'}],
                    'filters': {}, 'list': []}

    def homeVideoContent(self):
        return {'list': []}

    # ---------------------------------------------------------------- 分类
    def categoryContent(self, tid, pg, filter=False, extend=None):
        """分类列表。query 模板、响应键名、页数字段全在 SPEC，换站只改 SPEC。"""
        try:
            t = str(tid or '1')
            if t == 'all':
                t = str((((SPEC.get('channels') or {}).get('items') or [['1']])[0][0]))
            p = int(str(pg).strip() or 1) if str(pg).strip().isdigit() else 1
            p = max(1, p)
            qm = SPEC.get('query') or {}
            q = str(qm.get('list') or 'page={pg}&page_size=20&type_id={tid}')
            q = q.replace('{pg}', str(p)).replace('{tid}', _enc(t))
            ext = extend if isinstance(extend, dict) else {}
            for k, v in ext.items():
                if v not in (None, ''):
                    q += '&' + str(k) + '=' + _enc(v)
            rs = SPEC.get('resp') or {}
            d = self._api(str((SPEC.get('paths') or {}).get('list') or ''), q)
            lst = self._rows(d.get(rs.get('list_key') or 'videos') or [])
            pc = _dig(d, rs.get('total') or 'pagination.total_pages')
            try:
                pc = int(pc or 0)
            except Exception:
                pc = 0
            if pc <= 0:
                pc = max(1, p + (1 if lst else 0))
            return {'list': lst, 'page': p, 'pagecount': pc,
                    'limit': int(rs.get('page_size') or 20),
                    'total': int(_dig(d, rs.get('count') or 'pagination.total') or 0) or pc * 20}
        except Exception:
            return {'list': [], 'page': 1, 'pagecount': 1, 'limit': 20, 'total': 0}

    def detailContent(self, ids):
        """详情。线路在 SPEC['detail']['lines'] 指定的键里（这个 SDK 放两层深），
        每元素有线路名与集串，集串用 SPEC['detail'] 的 ep_sep/ep_kv 分隔。"""
        did = ''
        try:
            did = str(ids[0] if isinstance(ids, (list, tuple)) else ids)
        except Exception:
            did = str(ids or '')
        dm = SPEC.get('detail') or {}
        q = str((SPEC.get('query') or {}).get('detail') or 'id={id}').replace('{id}', _enc(did))
        d = self._api(str((SPEC.get('paths') or {}).get('detail') or ''), q)
        info = d.get(dm.get('info') or 'vod_info') or {}
        if not isinstance(info, dict):
            info = {}
        fmap = SPEC.get('fields') or {}
        out = {'vod_id': did}
        for k, cands in fmap.items():
            v = ''
            for c in (cands if isinstance(cands, (list, tuple)) else [cands]):
                if info.get(c) not in (None, ''):
                    v = info.get(c)
                    break
            out[k] = v if k != 'vod_content' else self._clean(v)
        out.setdefault('vod_name', '')
        froms, urls = [], []
        for ln in (info.get(dm.get('lines') or 'vod_url_with_player') or []):
            if not isinstance(ln, dict):
                continue
            u = str(ln.get(dm.get('url_key') or 'url') or '')
            if not u:
                continue
            froms.append(str(ln.get(dm.get('name_key') or 'name') or ''))
            urls.append(u)
        out['vod_play_from'] = (dm.get('from_join') or '$$$').join(froms)
        out['vod_play_url'] = (dm.get('url_join') or '$$$').join(urls)
        return {'list': [out]}

    def _sign(self, path, query, method, body):
        """按 SPEC['sig']['order'] 逐项取原文 → 连接符拼接 → HMAC。

        元素顺序必须完全照 jar 的数组顺序：换 SDK 时这一项最容易变，
        而且错一位的结果是「签名错误」而不是「参数错误」，很难从报错看出来。
        """
        sg = SPEC.get('sig') or {}
        bb = (body or '').encode('utf-8') if body else b''
        ts = str(int(time.time()))
        nz = _rnd(sg.get('nonce_len') or 32)
        bsha = _sha256_hex(bb)
        ctx = {
            'method': str(method).upper(), 'path': str(path), 'query': str(query),
            'body_sha': bsha, 'ts': ts, 'nonce': nz,
            'dev': self._dev, 'sid': (self._sess or {}).get('sid') or '',
            'ver': str(SPEC.get('app_version') or ''),
        }
        order = sg.get('order') or ['method', 'path', 'query', 'body_sha',
                                    'ts', 'nonce', 'dev', 'sid', 'ver']
        src = (sg.get('joiner') or '\n').join(str(ctx.get(k, '')) for k in order)
        sk = (self._sess or {}).get('sk') or b''
        # 头名走 SPEC['sig']['heads_map']：同形态不同 SDK 的头名不一样，
        # 写死 X-Sign/X-Timestamp 就只能在源站对上。缺项退回同型默认名。
        hm = sg.get('heads_map') or {}
        return {hm.get('sign') or 'X-Sign': _hm_hex(sk, src.encode('utf-8'), sg.get('alg') or 'sha256'),
                hm.get('ts') or 'X-Timestamp': ts,
                hm.get('nonce') or 'X-Nonce': nz,
                hm.get('body_sha') or 'X-Body-Sha256': bsha}

    def searchContent(self, key, quick=False, pg='1'):
        try:
            p = int(str(pg).strip() or 1) if str(pg).strip().isdigit() else 1
            q = str((SPEC.get('query') or {}).get('search') or 'page={pg}&wd={wd}')
            q = q.replace('{pg}', str(max(1, p))).replace('{wd}', _enc(str(key or '')))
            rs = SPEC.get('resp') or {}
            d = self._api(str((SPEC.get('paths') or {}).get('search') or ''), q)
            lst = self._rows(d.get(rs.get('search_key') or 'hits') or [])
            pc = _dig(d, rs.get('total') or 'pagination.total_pages')
            try:
                pc = int(pc or 0)
            except Exception:
                pc = 0
            if pc <= 0:
                pc = max(1, p + (1 if lst else 0))
            return {'list': lst, 'page': max(1, p), 'pagecount': pc,
                    'limit': int(rs.get('page_size') or 20), 'total': pc * 20}
        except Exception:
            return {'list': [], 'page': 1, 'pagecount': 1, 'limit': 20, 'total': 0}

    @staticmethod
    def _rq():
        """请求库惰性获取：模块加载期 import 第三方模块会让壳渲染节目前就崩。"""
        try:
            import requests as _x
            return _x
        except Exception:
            return None

    @staticmethod
    def _ticket(tk, host):
        """ticket 两段：段0 是 base64(JSON)（含 data.url / data.parse_api），段1 是签名。"""
        txt = str(tk or '')
        seg = txt.split('.')[0] if txt else ''
        if not seg:
            return '', ''
        pad = '=' * ((4 - len(seg) % 4) % 4)
        try:
            j = json.loads(base64.b64decode(seg + pad).decode('utf-8', 'ignore'))
        except Exception:
            return '', ''
        dd = j.get('data') if isinstance(j, dict) else None
        if not isinstance(dd, dict):
            return '', ''
        url = str(dd.get('url') or '')
        # jar 实际生效的是 replace("\x02","")：站方在 parse_api 里插 \x02 当转义标记，
        # 客户端只负责删掉它。jar 里紧跟的 replace("\x026","&") 在删完 \x02 之后
        # 永远匹配不到，是死代码——照抄它会退化成「把所有 6 换成 &」，反而破坏 URL。
        # 标记字符放 SPEC['play']['api_strip']，换族可覆盖，缺省 \x02。
        pl = SPEC.get('play') or {}
        api = str(dd.get('parse_api') or '')
        for ch in (pl.get('api_strip') or ['\u0002']):
            if ch:
                api = api.replace(ch, '')
        if '{md5}' in api:
            # jar 里 {md5} 是「按传入串算 md5 再替换」，换站可能用到，先支持占位
            api = api.replace('{md5}', _md5_hex(url))
        if api.startswith('/'):
            api = str(host or '').rstrip('/') + api
        return url, api

    def playerContent(self, flag, did, vipFlags=None):
        """播放：pid 是 tk: 令牌时换链；本身就是 m3u8/mp4 时直接给。"""
        import re as _re
        txt = str(did or '').strip()
        ua = SPEC.get('ua') or 'okhttp/4.12.0'
        if _re.match(r'(?i)^https?://.*(\.m3u8|\.mp4)', txt):
            return {'parse': 0, 'url': txt, 'header': {'User-Agent': ua}}
        tok = txt
        if '|' not in tok:
            i = tok.rfind('$')
            if i >= 0:
                tok = tok[i + 1:]
        pl = SPEC.get('play') or {}
        if not tok:
            return {'parse': 1, 'url': txt, 'header': {'User-Agent': ua}}
        body = json.dumps({pl.get('token_key') or 'token': tok}, separators=(',', ':'))
        d = self._api(str((SPEC.get('paths') or {}).get('ticket') or ''), '', 'POST', body)
        url, api = self._ticket(d.get('ticket') or d.get('url') or '', self._host)
        # 换出来的不一定都是直链：同一 SDK 下有的线路回 zijian_ 这类编码串，
        # 得交给解析站二次解。判据只看形态（是不是 http(s) 直链），不认前缀——
        # 按前缀写死的话，服务端换个前缀这套逻辑就又废了。
        if url and _re.match(r'(?i)^https?://', url):
            return {'parse': 0, 'url': url, 'header': {'User-Agent': ua}}
        # 换出来的可能只是编码串（如 zijian_xxx），得交给解析接口二次解。
        # 这一步必须在源里自己做 GET：壳拿到 parse=1 会用自己的嗅探器去开这个地址，
        # 而这类 /api/?key=..&url=<编码串> 返回的是 JSON，嗅探器打不开，
        # 界面表现就是「这条线路点进去不出画面」。jar 里同样是自己 GET 再取 http 直链。
        # 候选顺序照 jar：{md5} 占位时 md5(url) 与 urlencode(url) 各试一次；
        # 没有占位就直接 api+urlencode(url)；最多试 resolve_tries（缺省 2）次。
        if url and api and pl.get('resolve', 1):
            _c = []
            if '{md5}' in api:
                _c.append(api.replace('{md5}', _md5_hex(url)))
                _c.append(api.replace('{md5}', _enc(url)))
            else:
                _c.append(api + _enc(url))
            for _u in _c[:int(pl.get('resolve_tries') or 2)]:
                try:
                    _st, _t = self._raw(_u, 'GET', None, {'User-Agent': ua}, 12)
                except Exception:
                    continue
                _t = (_t or '').strip()
                if not _t:
                    continue
                if _t.startswith('http'):
                    return {'parse': 0, 'url': _t.split('\n')[0].strip(),
                            'header': {'User-Agent': ua}}
                try:
                    _j = json.loads(_t)
                except Exception:
                    continue
                if not isinstance(_j, dict):
                    continue
                _direct = str(_j.get('url') or '')
                if not _direct:
                    _dd = _j.get('data')
                    if isinstance(_dd, dict):
                        _direct = str(_dd.get('url') or '')
                if _direct.startswith('http'):
                    return {'parse': 0, 'url': _direct, 'header': {'User-Agent': ua}}
        if url and api:
            return {'parse': 1, 'url': api + _enc(url), 'header': {'User-Agent': ua}}
        if api:
            return {'parse': 1, 'url': api + _enc(tok), 'header': {'User-Agent': ua}}
        return {'parse': 1, 'url': txt, 'header': {'User-Agent': ua}}

