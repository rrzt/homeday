# -*- coding: utf-8 -*-
# Pomo4K 修复版 | 站点 https://pomo.mom (4K原盘站)
#
# 本次修复（针对壳内 Decoding Failed）：
# 1. 主播放链路改为站点自带 HLS 聚合（plyr_player api.php），返回 .m3u8，壳/手机可直接解。
#    原版把夸克网盘里的 4K 原盘直链丢给播放器，容器是 Matroska(HEVC/杜比视界)，
#    设备硬解不了就报 Decoding Failed —— 这不是链接失效，是格式不兼容。
# 2. 修掉原版过滤器“两头落空”的 bug：hd/uhd 都为空时 videos 未被赋值，MKV 原样通过。
# 3. 只保留真正可播的原盘文件（MP4 且非杜比视界），MKV/ISO/DV 一律不推给播放器。
# 4. 修搜索：站点搜索结果走 pjax 片段，不加 pjax=1 会返回整页，导致搜索恒为空。
# 5. 详情页对每条 HLS 线路做首集探测，死线路不下发；播放时再按候选顺序逐个探测，
#    保证“点播即出真链”，失败时快速返回空地址+错误信息，不让播放器空转黑屏。
import os
import re
import ssl
import json
import time
import gzip
import zlib
import base64
import threading
import urllib.parse
import urllib.request
import urllib.error

try:
    from concurrent.futures import ThreadPoolExecutor
except Exception:
    ThreadPoolExecutor = None

try:
    import requests as _REQ
except Exception:
    _REQ = None

try:
    from base.spider import Spider as _Base
except Exception:
    class _Base(object):
        def init(self, extend=""):
            pass

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
UA_DL = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
         "(KHTML, like Gecko) quark-cloud-drive/2.5.20 Chrome/100.0.4896.160 "
         "Electron/18.3.5.4-b478491100 Safari/537.36 Channel/pckk_other_ch")
_CTX = ssl.create_default_context()
_CTX.check_hostname = False
_CTX.verify_mode = ssl.CERT_NONE

SITE = "https://pomo.mom"
_TAG = "Pomo4K"
AGG_API = SITE + "/content/plugins/plyr_player/api.php"
_AGG_H = {
    "User-Agent": UA,
    "Referer": SITE + "/",
    "Accept": "application/json, text/plain, */*",
    "X-Requested-With": "XMLHttpRequest",
}
# 站点聚合源的优先顺序（西瓜/暴风最稳，天堂/非凡域名常换）
_AGG_ORDER = ["西瓜", "暴风", "天堂", "非凡"]

_CACHE = {}
_CACHE_TTL = 900
_LOCK = threading.Lock()


def log(*a):
    try:
        print("[%s]" % _TAG, *a)
    except Exception:
        pass


def _jloads(s, default=None):
    if isinstance(s, (dict, list)):
        return s
    if not isinstance(s, str):
        return default
    try:
        return json.loads(s)
    except Exception:
        return default


def _jdumps(o):
    return json.dumps(o, ensure_ascii=False, separators=(",", ":"))


def _query(obj):
    return "&".join("%s=%s" % (k, urllib.parse.quote(str(v), safe=""))
                    for k, v in obj.items() if v is not None)


def _cache_get(key):
    with _LOCK:
        it = _CACHE.get(key)
    if it and time.time() - it[0] < _CACHE_TTL:
        return it[1]
    return None


def _cache_put(key, val):
    with _LOCK:
        _CACHE[key] = (time.time(), val)


class _Resp(object):
    def __init__(self, code, content, headers=None, url=""):
        self.code = code
        self.content = content
        self.headers = headers or {}
        self.url = url

    def json(self, default=None):
        try:
            return json.loads(self.content)
        except Exception:
            return default


def _http(url, method="GET", headers=None, body=None, timeout=20, retry=1):
    h = dict(headers or {})
    if _REQ is not None:
        if isinstance(body, (dict, list)):
            kw = {"json": body}
        elif body is not None:
            if not any(k.lower() == "content-type" for k in h):
                h["Content-Type"] = "application/json"
            kw = {"data": body}
        else:
            kw = {}
        last = ""
        for _ in range(max(1, retry + 1)):
            try:
                r = _REQ.request(method.upper(), url, headers=h, timeout=timeout, **kw)
                return _Resp(r.status_code, r.text,
                             {k.lower(): v for k, v in r.headers.items()},
                             getattr(r, "url", url))
            except Exception as e:
                last = e
        log("http fail", url[:100], str(last)[:80])
        return _Resp(0, "", {}, url)
    # urllib 兜底
    data = None
    if body is not None:
        data = (_jdumps(body) if isinstance(body, (dict, list)) else body)
        if isinstance(data, str):
            data = data.encode("utf-8")
        if not any(k.lower() == "content-type" for k in h):
            h["Content-Type"] = "application/json"
    req = urllib.request.Request(
        url, data=data,
        headers=dict({"User-Agent": UA, "Accept": "*/*"}, **h),
        method=method.upper())
    last = ""
    for _ in range(max(1, retry + 1)):
        try:
            with urllib.request.urlopen(req, timeout=timeout, context=_CTX) as r:
                raw = r.read()
                enc = (r.headers.get("Content-Encoding") or "").lower()
                if enc == "gzip":
                    try:
                        raw = gzip.decompress(raw)
                    except Exception:
                        pass
                elif enc == "deflate":
                    try:
                        raw = zlib.decompress(raw)
                    except Exception:
                        pass
                return _Resp(r.status, raw.decode("utf-8", "ignore"),
                             {k.lower(): v for k, v in r.headers.items()}, url)
        except urllib.error.HTTPError as e:
            try:
                txt = e.read().decode("utf-8", "ignore")
            except Exception:
                txt = ""
            return _Resp(e.code, txt, {}, url)
        except Exception as e:
            last = e
    log("http fail", url[:100], str(last)[:80])
    return _Resp(0, "", {}, url)


# ======================= pomo.mom 站点采集层 =======================
_CATS = [
    ("0", "最新", ""),
    ("1", "华语热门", "huayurm"),
    ("2", "家庭影院", "jiating"),
    ("3", "动画大电影", "donghuadadiany"),
    ("4", "冷门佳片", "lengmenjiapian"),
    ("5", "TOP250", "paihangbang"),
    ("6", "蓝光原盘", "sort/12"),
    ("7", "剧集", "dianshiju"),
]
_CLASSES = [{"type_id": t, "type_name": n} for t, n, _ in _CATS]
_CAT_PATH = dict((t, p) for t, n, p in _CATS)
_FILTERS = [{"key": "pan", "name": "线路",
             "value": [{"n": "全部", "v": ""}, {"n": "夸克", "v": "quark"}]}]

_CARD_A = re.compile(
    r'<a\s+href="(https?://[^\"]*/(\d+))"[^>]*class="[^"]*block h-full flex flex-col[^"]*"[^>]*>(.*?)</a>',
    re.S | re.I)
_IMG = re.compile(r'<img\s+[^>]*src="([^"]+)"[^>]*>', re.I)
_H3 = re.compile(r'<h3[^>]*>(.*?)</h3>', re.S | re.I)
_GRAY300 = re.compile(r'<div class="text-\[12px\] text-gray-300[^"]*">(.*?)</div>', re.S)
_GRAY400 = re.compile(r'<div class="text-\[12px\] text-gray-400[^"]*">(.*?)</div>', re.S)
_IMDB = re.compile(r'IMDB\s*<span class="highlight">([\d.]+)</span>', re.I)
_TITLE = re.compile(r'<h2 class="x-dbjs-title">(.*?)</h2>', re.S)
_POSTER = re.compile(r'<div class="x-dbjs-poster"><img[^>]*src="([^"]+)"', re.S | re.I)
_RATING = re.compile(r'rating-badge">(?:IMDB\s*)?([\d.]+)<', re.I)
_META_ROW = re.compile(r'<div class="meta-row"><span>(.*?)</span>(.*?)</div>', re.S)
_DESC = re.compile(r'电影描述</h3><p>(.*?)</p>', re.S)
_QUARK = re.compile(r'pan\.quark\.cn/s/([A-Za-z0-9]+)')


def _clean(s):
    s = re.sub(r"<[^>]+>", "", str(s or ""))
    s = (s.replace("&nbsp;", " ").replace("&amp;", "&")
         .replace("&quot;", '"').replace("&#39;", "'"))
    return re.sub(r"\s+", " ", s).strip()


def _fetch(path, timeout=20):
    if path.startswith("?"):
        url = SITE + "/" + path
    elif path.startswith("/"):
        url = SITE + path
    else:
        url = SITE + "/" + path
    return _http(url, headers={"User-Agent": UA,
                               "Accept": "text/html,application/xhtml+xml,*/*",
                               "Referer": SITE + "/"}, timeout=timeout, retry=1)


def _parse_cards(html):
    out, seen = [], set()
    for m in _CARD_A.finditer(html or ""):
        gid = m.group(2)
        body = m.group(3)
        if gid in seen:
            continue
        seen.add(gid)
        h3 = _H3.search(body)
        name = _clean(h3.group(1)) if h3 else ""
        g3 = _GRAY300.search(body)
        orig = _clean(g3.group(1)) if g3 else ""
        g4 = _GRAY400.search(body)
        gen = _clean(g4.group(1)) if g4 else ""
        im = _IMDB.search(body)
        score = im.group(1) if im else ""
        im2 = _IMG.search(body)
        pic = _clean(im2.group(1)) if im2 else ""
        if pic.startswith("//"):
            pic = "https:" + pic
        if not name:
            name = orig or ("Pomo-" + gid)
        remarks = " / ".join(x for x in (gen, ("IMDB " + score) if score else "") if x)
        out.append({"gid": gid, "name": name, "pic": pic, "remarks": remarks})
    return out


def _page_count(html):
    nums = [int(x) for x in re.findall(r"/page/(\d+)", html or "") if x.isdigit()]
    return max(nums) if nums else 1


def _enc(gid):
    s = _jdumps({"p": "pomo", "id": str(gid)})
    try:
        return base64.urlsafe_b64encode(s.encode()).decode().rstrip("=")
    except Exception:
        return str(gid)


def _dec(vid):
    s = str(vid or "")
    try:
        raw = base64.urlsafe_b64decode((s + "=" * (-len(s) % 4)).encode()).decode()
        obj = _jloads(raw, None)
        if isinstance(obj, dict) and obj.get("p") == "pomo":
            return str(obj.get("id") or "")
    except Exception:
        pass
    if s.isdigit():
        return s
    obj = _jloads(s, None)
    return str(obj.get("id") or "") if isinstance(obj, dict) else ""


def _card_vod(c):
    return {"vod_id": _enc(c["gid"]), "vod_name": c["name"][:80],
            "vod_pic": c["pic"], "vod_remarks": c["remarks"], "vod_year": ""}


def _diag(msg):
    return {"list": [{"vod_id": "", "vod_name": "【诊断】" + str(msg)[:60],
                      "vod_pic": "", "vod_remarks": "若空白请检查网络/域名"}]}


def _pl(obj):
    return base64.urlsafe_b64encode(_jdumps(obj).encode()).decode().rstrip("=")


def _dp(s):
    try:
        return _jloads(base64.urlsafe_b64decode(
            (str(s) + "=" * (-len(str(s)) % 4)).encode()).decode(), None)
    except Exception:
        return None


def _san(s, n=40):
    return re.sub(r"[#$]", " ", str(s or "")).strip()[:n]


# ======================= 站点 HLS 聚合层（真正的可播链路） =======================
def _norm_title(s):
    t = str(s or "")
    t = re.sub(r"[\(（\[【][^\)）\]】]{0,30}[\)）\]】]", "", t)
    t = re.sub(r"(第[一二三四五六七八九十百\d]+季|4K|UHD|HDR|杜比视界|DV|国语|粤语|中字|高清|蓝光)",
               "", t, flags=re.I)
    t = re.sub(r"[\s·・:：\-—_、,，.。!！?？'\"《》/]", "", t)
    return t.lower()


def _agg_search_raw(wd, timeout=18):
    key = ("agg_s", wd)
    hit = _cache_get(key)
    if hit is not None:
        return hit
    r = _http(AGG_API + "?type=auto_search&wd=" + urllib.parse.quote(wd),
              headers=_AGG_H, timeout=timeout, retry=1)
    d = r.json({}) or {}
    data = d.get("data") if isinstance(d.get("data"), dict) else {}
    if not data:
        log("agg search empty", wd, r.code, str(d.get("msg"))[:60])
    _cache_put(key, data)
    return data


def _agg_detail(site, iid, timeout=18):
    key = ("agg_d", site, str(iid))
    hit = _cache_get(key)
    if hit is not None:
        return hit
    r = _http(AGG_API + "?type=auto_detail&site=%s&id=%s" %
              (urllib.parse.quote(site), urllib.parse.quote(str(iid))),
              headers=_AGG_H, timeout=timeout, retry=1)
    d = r.json({}) or {}
    data = d.get("data") if isinstance(d.get("data"), dict) else {}
    routes = data.get("routes") or []
    _cache_put(key, routes)
    return routes


def _ep_label(name, idx):
    s = _clean(name)
    return _san(s or ("第%02d集" % (idx + 1)), 30)


def _kw_list(title):
    """站内片名常带英文/年份，聚合检索要多试几种写法"""
    out = []
    base = str(title or "")
    for t in (title,
              re.sub(r"[A-Za-z][A-Za-z0-9 .:\-']*$", "", base),
              re.split(r"\s+", base.strip())[0] if base.strip() else base,
              re.split(r"[（(\[【]", base)[0]):
        k = _norm_title(t)
        if k and k not in out:
            out.append(k)
    return out


_JUNK = re.compile(r"(解说|预告|花絮|片段|彩蛋|抢先看|幕后)", re.I)


def _safe(u):
    """把含中文/日文的路径做百分号编码，否则 urllib 与部分播放器会直接失败"""
    u = str(u or "").strip()
    if not u:
        return u
    try:
        u.encode("ascii")
        return u
    except Exception:
        pass
    try:
        return urllib.parse.quote(u, safe=":/?&=#%+@,;~!*'()[]$-_.")
    except Exception:
        return u


def _agg_picks(wd):
    data = _agg_search_raw(wd)
    if not data:
        return []
    picks = []
    for site in _AGG_ORDER:
        items = data.get(site) or []
        if not isinstance(items, list) or not items:
            continue
        pick = None
        best = -1
        for it in items[:8]:
            if _norm_title(it.get("name")) != wd:
                continue
            remarks = str(it.get("remarks") or "")
            score = 10
            if re.search(r"(TC|TS|抢先|预告|抢鲜)", remarks, re.I):
                score -= 8
            if re.search(r"(HD|高清|蓝光|完结|更新)", remarks, re.I):
                score += 3
            if score > best:
                best, pick = score, it
        if pick:
            picks.append((site, pick.get("id")))
    return picks


def _hls_lines(title):
    """向站点聚合接口取各源线路，返回 [(线路名, [(集名, m3u8)])]"""
    kws = _kw_list(title)
    if not kws:
        return []
    picks = []
    if ThreadPoolExecutor is not None and len(kws) > 1:
        with ThreadPoolExecutor(max_workers=len(kws)) as ex:
            futs = [(k, ex.submit(_agg_picks, k)) for k in kws]
            for k, f in futs:
                try:
                    got = f.result()
                except Exception:
                    got = []
                if got and not picks:
                    picks = got
    else:
        for k in kws:
            picks = _agg_picks(k)
            if picks:
                break
    if not picks:
        return []

    def _one(sp):
        site, iid = sp
        routes = _agg_detail(site, iid)
        better = None
        for rt in routes:
            eps = []
            for i, e in enumerate(rt.get("episodes") or []):
                u = str(e.get("url") or "")
                if not (".m3u8" in u and u.startswith("http")):
                    continue
                # 解说/预告/花絮不是正片，直接排除
                if _JUNK.search(u) or _JUNK.search(str(e.get("name") or "")):
                    continue
                eps.append((_ep_label(e.get("name"), i), _safe(u)))
            if eps and (better is None or len(eps) > len(better)):
                better = eps
        return (site, better) if better else None

    lines = []
    if ThreadPoolExecutor is not None and len(picks) > 1:
        with ThreadPoolExecutor(max_workers=min(4, len(picks))) as ex:
            for r in ex.map(_one, picks):
                if r:
                    lines.append(r)
    else:
        for sp in picks:
            r = _one(sp)
            if r:
                lines.append(r)
    lines.sort(key=lambda x: _AGG_ORDER.index(x[0]) if x[0] in _AGG_ORDER else 99)
    return lines


def _probe(url, timeout=6):
    """探测地址是否真能出数据：m3u8 要求首行 #EXTM3U"""
    url = _safe(url)
    if not url or not str(url).startswith("http"):
        return False
    try:
        req = urllib.request.Request(url, headers={
            "User-Agent": UA, "Range": "bytes=0-511", "Accept": "*/*"})
        with urllib.request.urlopen(req, timeout=timeout, context=_CTX) as r:
            head = r.read(512)
            ct = (r.headers.get("Content-Type") or "").lower()
        txt = head.decode("utf-8", "ignore")
        if "#EXTM3U" in txt[:256]:
            return True
        if "mpegurl" in ct:
            return True
        return False
    except Exception:
        return False


def _probe_many(urls, timeout=6, workers=8):
    res = {}
    if not urls:
        return res
    if ThreadPoolExecutor is None:
        for u in urls:
            res[u] = _probe(u, timeout)
        return res
    with ThreadPoolExecutor(max_workers=min(workers, len(urls))) as ex:
        futs = dict((u, ex.submit(_probe, u, timeout)) for u in urls)
        for u, f in futs.items():
            try:
                res[u] = bool(f.result())
            except Exception:
                res[u] = False
    return res


# ======================= 夸克免登录直链核心（仅保留可硬解格式） =======================
def _qk_stoken(pwd_id, passcode=""):
    r = _http("https://drive-h.quark.cn/1/clouddrive/share/sharepage/token?pr=ucpro&fr=pc&uc_param_str=",
              method="POST", headers={"User-Agent": UA},
              body={"pwd_id": pwd_id, "passcode": passcode}, timeout=15)
    d = r.json({}) or {}
    return ((d.get("data") or {}).get("stoken") or ""), (d.get("message") or "")


def _qk_detail(pwd_id, stoken, pdir_fid="0"):
    items, page = [], 1
    first = {}
    while page <= 20:
        params = {"pr": "ucpro", "fr": "pc", "uc_param_str": "", "ver": "2",
                  "pwd_id": pwd_id, "stoken": stoken, "pdir_fid": pdir_fid,
                  "force": "0", "_page": str(page), "_size": "100",
                  "_sort": "file_type:asc,file_name:asc"}
        r = _http("https://drive-h.quark.cn/1/clouddrive/share/sharepage/detail?" + _query(params),
                  headers={"User-Agent": UA}, timeout=15)
        d = r.json({}) or {}
        if not first:
            first = d
        if d.get("status") != 200 or d.get("code") != 0:
            break
        lst = ((d.get("data") or {}).get("list") or [])
        items.extend(lst)
        if len(lst) < 100:
            break
        page += 1
    if items:
        first.setdefault("data", {})["list"] = items
    return first


# 只有这些容器+编码是手机/盒子通用播放器能解的
_OK_EXT = re.compile(r"\.(mp4|m4v|mov|webm|m3u8)$", re.I)
_BAD_MARK = re.compile(r"(dolby|vision|dovi|dvcC|dvhe|dvav|杜比|视界|\bdv\b)", re.I)
_UHD_MARK = re.compile(r"(2160|4k|uhd|hdr|hevc|h\.?265|x265|10bit)", re.I)


def _quark_ok(name):
    n = str(name or "")
    if not _OK_EXT.search(n):
        return 0
    if _BAD_MARK.search(n):
        return 0
    score = 10
    if _UHD_MARK.search(n):
        score -= 3
    if re.search(r"(1080|full ?hd)", n, re.I):
        score += 3
    return score


_EP_PAT = re.compile(r"(?:S(\d{1,2}))?[Ee](\d{1,4})|第(\d{1,4})[集话期]|(\d{1,4})\.(?:mp4|mkv|avi|ts|m3u8|iso)", re.I)


def _ep_key(name):
    m = _EP_PAT.search(name or "")
    if m:
        if m.group(1) or m.group(2):
            return (int(m.group(1) or 0), int(m.group(2)))
        if m.group(3):
            return (0, int(m.group(3)))
        if m.group(4):
            ep = int(m.group(4))
            if ep in (480, 720, 1080, 2160) or ep > 500:
                return (0, 0)
            return (0, ep)
    return (0, 0)


def _scan_share(link):
    """返回 (可播视频列表, 标题)。注意：无兼容格式时返回空列表，绝不把 MKV 原盘塞给播放器。"""
    m = re.search(r"/s/([^/?#]+)", link or "")
    sid = m.group(1) if m else ""
    if not sid:
        return [], ""
    key = ("qk", sid)
    hit = _cache_get(key)
    if hit is not None:
        return hit
    stoken, msg = _qk_stoken(sid)
    if not stoken:
        raise RuntimeError(msg or "分享失效/需提取码")
    videos, queue, seen = [], ["0"], set()
    while queue and len(seen) < 30:
        fid = queue.pop(0)
        if fid in seen:
            continue
        seen.add(fid)
        d = _qk_detail(sid, stoken, fid)
        if d.get("status") != 200 or d.get("code") != 0:
            continue
        for it in ((d.get("data") or {}).get("list") or []):
            if it.get("dir"):
                queue.append(it.get("fid"))
            elif _quark_ok(it.get("file_name") or ""):
                videos.append({
                    "fid": it.get("fid"),
                    "file_name": it.get("file_name") or "",
                    "pdir_fid": it.get("pdir_fid") or "",
                    "size": it.get("size") or 0,
                    "share_fid_token": it.get("share_fid_token") or "",
                    "shareId": sid, "stoken": stoken,
                    "_score": _quark_ok(it.get("file_name") or ""),
                })
    # 排序：兼容度高的在前，再按集数、文件名
    videos.sort(key=lambda v: (-v.get("_score", 0), _ep_key(v["file_name"])[1], v["file_name"]))
    res = (videos, (re.sub(r"\.\w+$", "", videos[0]["file_name"]) if videos else ""))
    _cache_put(key, res)
    return res


def _guest_direct(fid, token, sid, stoken):
    h = {"User-Agent": UA, "Accept": "application/json, text/plain, */*",
         "Referer": "https://vt.quark.cn/", "Origin": "https://vt.quark.cn",
         "x-clouddrive-st": "null"}
    params = {"fid": fid, "fid_token": token or "", "fr": "h5", "pr": "ucpro",
              "pwd_id": sid, "stoken": stoken or ""}
    r = _http("https://drive.quark.cn/1/clouddrive/share/sharepage/rich_text/preview?" + _query(params),
              headers=h, timeout=15)
    d = r.json({}) or {}
    if d.get("code") == 0:
        u = (d.get("data") or {}).get("download_url") or ""
        if u.startswith("http"):
            return u
    return ""


def _refresh_token(fid, sid, stoken, pdir_fid=""):
    if not (fid and sid and stoken):
        return ""
    for pf in dict.fromkeys([pdir_fid or "0", "0"]):
        d = _qk_detail(sid, stoken, pf)
        if d.get("status") != 200 or d.get("code") != 0:
            continue
        for it in ((d.get("data") or {}).get("list") or []):
            if it.get("fid") == fid:
                return it.get("share_fid_token") or ""
    return ""


def _quark_url(c):
    try:
        fid = c.get("fid") or ""
        sid = c.get("shareId") or ""
        st = c.get("stoken") or ""
        tok = c.get("share_fid_token") or ""
        fresh = _refresh_token(fid, sid, st, c.get("pdir_fid") or "")
        for t in dict.fromkeys([x for x in (fresh, tok) if x]):
            u = _guest_direct(fid, t, sid, st)
            if u:
                return u
    except Exception as e:
        log("quark fail", str(e)[:80])
    return ""


# ======================= Spider 接口 =======================
def _home(filter=False):
    return {"class": _CLASSES,
            "filters": dict((c["type_id"], _FILTERS) for c in _CLASSES),
            "list": []}


def _home_vod():
    try:
        cards = _parse_cards(_fetch("/").content)
        return {"list": [_card_vod(c) for c in cards[:40]]}
    except Exception as e:
        log("homeVod fail", str(e)[:80])
        return _diag("首页:" + str(e))


def _category(tid="0", pg="1", filter=False, extend=None):
    try:
        tid = str(tid or "0")
        pg = str(pg or "1")
        if tid not in _CAT_PATH:
            tid = "0"
        path = _CAT_PATH.get(tid, "")
        suffix = ("/" + path) if path else ""
        url_path = (suffix + "/page/" + pg) if (pg and pg != "1") else (suffix or "/")
        r = _fetch(url_path)
        cards = _parse_cards(r.content)
        pc = _page_count(r.content)
        out = [_card_vod(c) for c in cards]
        if not out:
            return {"page": 1, "pagecount": 1, "limit": 0, "total": 0,
                    "list": _diag("分类空:" + str(r.code))["list"]}
        return {"page": int(pg) if pg.isdigit() else 1, "pagecount": pc,
                "limit": len(out), "total": pc * len(out) if out else 0, "list": out}
    except Exception as e:
        log("category fail", str(e)[:80])
        return {"page": 1, "pagecount": 1, "limit": 0, "total": 0,
                "list": _diag("分类:" + str(e))["list"]}


def _search(wd="", quick=False, pg="1"):
    word = str(wd or "").strip()
    if not word:
        return {"page": 1, "pagecount": 1, "limit": 0, "total": 0, "list": []}
    try:
        # 站点搜索结果只存在于 pjax 片段里，不带 pjax=1 拿到的整页没有结果卡片
        path = "?keyword=" + urllib.parse.quote(word)
        if pg and str(pg) != "1":
            path += "&page=" + str(pg)
        path += "&pjax=1"
        r = _fetch(path)
        cards = _parse_cards(r.content)
        out = [_card_vod(c) for c in cards]
        if not out:  # 极少数情况下站点直接返回整页
            r2 = _fetch("?keyword=" + urllib.parse.quote(word))
            cards = _parse_cards(r2.content)
            out = [_card_vod(c) for c in cards]
        return {"page": int(pg) if str(pg).isdigit() else 1,
                "pagecount": max(1, _page_count(r.content)),
                "limit": len(out), "total": len(out), "list": out}
    except Exception as e:
        log("search fail", str(e)[:80])
        return {"page": 1, "pagecount": 1, "limit": 0, "total": 0,
                "list": _diag("搜索:" + str(e))["list"]}


def _build_play(lines):
    """lines: [(线路名, [(集名, candidate)])] → (play_from, play_url, 说明)"""
    if not lines:
        return [], [], ""
    # 跨线路为同一集提供备选，取一条最稳的其他线路即可（避免播放串过大）
    fallback_of = {}
    for li, (nm, eps) in enumerate(lines):
        for k, (_lb, c) in enumerate(eps):
            fallback_of.setdefault(k, []).append((li, c))

    play_from, play_url = [], []
    for li, (nm, eps) in enumerate(lines):
        parts = []
        for k, (label, c) in enumerate(eps):
            cands = [c]
            for lj, c2 in fallback_of.get(k, []):
                if lj != li and _jdumps(c2) != _jdumps(c):
                    cands.append(c2)
                    break
            parts.append("%s$%s" % (_san(label, 30), _pl({"c": cands})))
        if parts:
            play_from.append(_san(nm, 20))
            play_url.append("#".join(parts))
    return play_from, play_url, ""


def _detail(ids):
    raw = ids[0] if isinstance(ids, (list, tuple)) and ids else ids
    gid = _dec(raw)
    if not gid:
        return _diag("详情参数无效")
    try:
        html = _fetch("/" + gid, timeout=25).content
    except Exception as e:
        return _diag("详情抓取:" + str(e))
    tm = _TITLE.search(html)
    title = _clean(tm.group(1)) if tm else ("Pomo-" + gid)
    name = re.sub(r"\s*[\(（]\d{4}[\)）]\s*$", "", title).strip() or title
    pm = _POSTER.search(html)
    pic = _clean(pm.group(1)) if pm else ""
    if pic.startswith("//"):
        pic = "https:" + pic
    rm = _RATING.search(html)
    score = rm.group(1) if rm else ""
    meta = {}
    for mm in _META_ROW.finditer(html):
        k, v = _clean(mm.group(1)).rstrip("：:"), _clean(mm.group(2))
        if k and v:
            meta[k] = v
    dm = _DESC.search(html)
    desc = _clean(dm.group(1)) if dm else ""

    lines = []          # [(线路名, [(集名, cand)])]
    notes = []

    links = ["https://pan.quark.cn/s/" + x for x in
             list(dict.fromkeys(_QUARK.findall(html or "")))]

    # ① HLS 聚合与 ② 夸克扫描并行，避免详情页长时间转圈
    def _task_hls():
        try:
            hls = _hls_lines(name)
        except Exception as e:
            log("hls fail", str(e)[:80])
            return []
        if not hls:
            return []
        urls = [eps[0][1] for (_s, eps) in hls]
        probe = _probe_many(urls, timeout=3)
        order = dict((s, i) for i, s in enumerate(_AGG_ORDER))
        alive = [(s, e) for (s, e) in hls if probe.get(e[0][1])]
        alive.sort(key=lambda x: order.get(x[0], 99))
        return alive

    def _task_quark():
        out = []
        for link in links:
            try:
                vids, _t = _scan_share(link)
            except Exception as e:
                log("scan fail", str(e)[:80])
                continue
            for v in vids:
                out.append((re.sub(r"\.\w+$", "", v["file_name"]),
                            {"t": "q", "fid": v["fid"],
                             "share_fid_token": v["share_fid_token"],
                             "pdir_fid": v["pdir_fid"], "shareId": v["shareId"],
                             "stoken": v["stoken"], "name": v["file_name"]}))
        return out

    # 先取 HLS 聚合（主链路）；只有 HLS 拿不到时才去扫夸克，避免详情页久等
    hls = []
    try:
        hls = _task_hls()
    except Exception as e:
        log("hls task fail", str(e)[:80])
    qk_eps = []
    if not hls:
        try:
            qk_eps = _task_quark()
        except Exception as e:
            log("quark task fail", str(e)[:80])

    for s, eps in hls:
        lines.append(("%s高清" % s, [(lb, {"t": "h", "u": u}) for lb, u in eps]))
    if not hls:
        notes.append("站点聚合源无《%s》的在线线路" % name)

    if qk_eps:
        lines.append(("夸克MP4", qk_eps))
    elif links:
        notes.append("夸克分享内只有 MKV/ISO/杜比视界原盘，设备无法硬解，已不再下发")

    vod = {"vod_id": _enc(gid), "vod_name": name, "vod_pic": pic,
           "vod_remarks": ("IMDB " + score) if score else ""}

    if not lines:
        vod["vod_content"] = "\n".join(x for x in [
            desc,
            "⚠️ 该片暂无可直接播放的线路（原盘仅 MKV/杜比视界，手机与盒子无法硬解）",
            *notes,
            "源站：%s/%s" % (SITE, gid)] if x)
        return {"list": [vod]}

    play_from, play_url, _ = _build_play(lines)
    if play_from:
        vod["vod_play_from"] = "$$$".join(play_from)
        vod["vod_play_url"] = "$$$".join(play_url)
    vod["vod_content"] = "\n".join(x for x in [
        desc,
        ("IMDB " + score) if score else "",
        *["%s：%s" % (k, meta[k]) for k in ("别名", "类型", "国家", "导演", "时间", "语言") if meta.get(k)],
        "线路：%s" % " / ".join(play_from),
        *notes,
        "源站：%s/%s" % (SITE, gid)] if x)
    return {"list": [vod]}


def _play(flag=None, id=None, vipFlags=None):
    data = _dp(id) if isinstance(id, str) else None
    if not isinstance(data, dict):
        data = _jloads(id, None)
    if not isinstance(data, dict):
        return {"parse": 0, "url": "", "error": "播放参数无效"}
    cands = data.get("c")
    if not isinstance(cands, list):
        cands = []
    if not cands:
        return {"parse": 0, "url": "", "error": "该集无可用地址"}
    errs = []
    for _round in range(2):  # 一轮失败多半是抖动，再试一次
        for c in cands:
            if not isinstance(c, dict):
                continue
            t = c.get("t")
            if t == "h":
                u = _safe(c.get("u") or "")
                if u and _probe(u, 5 if _round == 0 else 8):
                    return {"parse": 0, "url": u, "header": {"User-Agent": UA}}
                if "HLS不可用" not in errs:
                    errs.append("HLS不可用")
            elif t == "q":
                u = _quark_url(c)
                if u:
                    return {"parse": 0, "url": u,
                            "header": {"User-Agent": UA_DL, "Referer": "https://pan.quark.cn/"}}
                if "夸克直链失败" not in errs:
                    errs.append("夸克直链失败")
    msg = "全部线路都无法出流（%s）" % "、".join(dict.fromkeys(errs)) if errs else "无可用线路"
    return {"parse": 0, "url": "", "error": msg[:120]}


class Spider(_Base):
    def init(self, extend=""):
        return self

    def getName(self):
        return "Pomo4K"

    def setExtendInfo(self, extend=""):
        return None

    def homeContent(self, filter=False):
        return _home(filter)

    def homeVideoContent(self):
        return _home_vod()

    def categoryContent(self, tid, pg, filter=False, extend=None):
        return _category(tid, pg, filter, extend)

    def searchContent(self, key, quick=False, pg="1"):
        return _search(key, quick, pg)

    def searchContentPage(self, key, quick=False, pg="1"):
        return _search(key, quick, pg)

    def detailContent(self, ids):
        return _detail(ids)

    def playerContent(self, flag, id, vipFlags=None):
        return _play(flag, id, vipFlags)

    def localProxy(self, params=None):
        return None

    def isVideoFormat(self, url):
        return bool(url and ("m3u8" in str(url)))

    def manualVideoCheck(self):
        return False

    def destroy(self):
        pass


# 模块级转发（兼容按函数名加载的壳）
spider = Spider
_GI = None


def _gi():
    global _GI
    if _GI is None:
        _GI = Spider()
    return _GI


def init(extend=""):
    return _gi().init(extend)


def setExtendInfo(extend=""):
    return None


def homeContent(filter=False):
    return _gi().homeContent(filter)


def homeVideoContent():
    return _gi().homeVideoContent()


def categoryContent(tid, pg, filter=False, extend=None):
    return _gi().categoryContent(tid, pg, filter, extend)


def searchContent(key, quick=False, pg="1"):
    return _gi().searchContent(key, quick, pg)


def searchContentPage(key, quick=False, pg="1"):
    return _gi().searchContent(key, quick, pg)


def detailContent(ids):
    return _gi().detailContent(ids)


def playerContent(flag, id, vipFlags=None):
    return _gi().playerContent(flag, id, vipFlags)


def localProxy(params=None):
    return None


if __name__ == "__main__":
    d = _detail([_enc("3684")])["list"][0]
    print("片名:", d.get("vod_name"))
    print("线路:", d.get("vod_play_from"))
    pu = d.get("vod_play_url") or ""
    for seg in pu.split("$$$")[:2]:
        for e in seg.split("#")[:2]:
            lb, py = e.split("$", 1)
            r = _play("", py, None)
            print("  ", lb, "->", (r.get("url") or r.get("error"))[:110])
