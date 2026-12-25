{
  "spider": "https://raw.giteeusercontent.com/rrzt188/home/raw/master/jar/xbpq260701.jar",
  "lives": [
    {
      "name": "live",
      "type": 0,
      "url": "https://gh-proxy.com/https://raw.githubusercontent.com/rrzt/home/master/zhibo/listx.txt",
      "playerType": 1,
      "epg": "http://epg.51zmt.top:8000/api/diyp/?ch={name}&date={date}",
      "logo": "https://epg.112114.xyz/logo/{name}.png"
    }
  ],
  "rules": [
    {
      "host": "*",
      "rule": [
        "iesdouyin.com/aweme",
        "video_id="
      ]
    },
    {
      "host": "*",
      "rule": [
        "huoshan.com",
        "/item/video/"
      ]
    },
    {
      "host": "*",
      "rule": [
        "http((?!http).){12,}?\\.(m3u8|mp4|flv|avi|mkv|rm|wmv|mpg|m4a)\\?.*"
      ]
    },
    {
      "host": "*",
      "rule": [
        "http((?!http).){12,}\\.(m3u8|mp4|flv|avi|mkv|rm|wmv|mpg|m4a)"
      ]
    }
  ],
  "sites": [
    {
      "key": "csp_LocalFile",
      "name": "💾本地视频",
      "type": 3,
      "api": "csp_LocalFile",
      "searchable": 0,
      "quickSearch": 0,
      "filterable": 0,
      "style": {
        "type": "rect",
        "ratio": 1.6
      }
    },
    {
      "key": "本地",
      "name": "本地存储",
      "type": 3,
      "api": "csp_Local",
      "searchable": 0,
      "changeable": 0
    },
    {
      "key": "drpy_js_Alist",
      "name": "网盘|Alist[js]",
      "type": 3,
      "api": "https://gitee.com/rrzt188/home/raw/master/jar/alist.min.js",
      "ext": "https://gitee.com/rrzt188/home/raw/master/jar/alist.json"
    },
    {
      "key": "AList",
      "name": "AList",
      "type": 3,
      "api": "csp_AList",
      "searchable": 1,
      "changeable": 0,
      "ext": "https://gitee.com/rrzt188/home/raw/master/jar/alist1.json"
    },
    {
      "key": "WebDAV",
      "name": "WebDAV",
      "type": 3,
      "api": "csp_WebDAV",
      "searchable": 1,
      "changeable": 0,
      "ext": "https://gitee.com/rrzt188/home/raw/master/jar/webdav.json"
    },
    {
      "key": "push_agent",
      "name": "🛴┃手机┃推送",
      "type": 3,
      "api": "csp_Push",
      "searchable": 0,
      "quickSearch": 0,
      "ext": "http://127.0.0.1:9978/file/tvbox/token.txt+4k|auto|fhd"
    },
                    {
      "key": "cs",
      "name": "测试",
      "type": 3,
      "api": "https://gh-proxy.org/https://github.com/rrzt/homeday/blob/master/json/fulcs.py",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "ext": ""
      // "jar": "https://gh-proxy.org/https://raw.githubusercontent.com/bestttfc/jiema/main/tao.jar"
    },
                {
      "key": "fuli1",
      "name": "综合1",
      "type": 3,
      "api": "https://dl.kstore.dev/download/11325/py/ful%E7%BB%BC%E5%90%881.py",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "ext": ""
      // "jar": "https://gh-proxy.org/https://raw.githubusercontent.com/bestttfc/jiema/main/tao.jar"
    },
                  {
      "key": "fuli2",
      "name": "综合2",
      "type": 3,
      "api": "https://dl.kstore.dev/download/11325/py/ful%E7%BB%BC%E5%90%882.py",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "ext": ""
         },
                           {
      "key": "fuli7",
      "name": "综合3",
      "type": 3,
      "api": "https://dl.kstore.dev/download/11325/py/ful%E7%BB%BC%E5%90%883.py",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "ext": ""
         },
                           {
      "key": "fuli3",
      "name": "东亚1",
      "type": 3,
      "api": "https://dl.kstore.dev/download/11325/py/ful%E4%B8%9C%E4%BA%9A.py",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "ext": ""
         },
                                    {
      "key": "fuli5",
      "name": "传媒合集",
      "type": 3,
      "api": "https://dl.kstore.dev/download/11325/py/ful%E4%BC%A0%E5%AA%92.py",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "ext": ""
         },
          "key": "fuli6",
      "name": "自拍合集",
      "type": 3,
      "api": "https://dl.kstore.dev/download/11325/py/ful%E8%87%AA%E6%8B%8D.py",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "ext": ""
         },
                   "key": "fuli9",
      "name": "自拍合集",
      "type": 3,
      "api": "https://dl.kstore.dev/download/11325/py/ful%E4%B8%89%E6%BA%90.py",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "ext": ""
         },
    {
      "key": "合集",
      "name": "合ㅤ集ㅤ⤵⤵⤵⤵⤵⤵⤵⤵⤵⤵⤵⤵⤵⤵ㅤ点击主页切换站源",
      "type": 4,
   //   "api": "https://gh-proxy.org/https://raw.githubusercontent.com/rrzt/home/master/json/合集.json",
     "api": "https://dl.kstore.dev/download/11325/json/%E5%90%88%E9%9B%861.json",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1
    },
    {
      "key": "cam4",
      "name": "cam4",
      "type": 4,
      "jar": "https://v4.gh-proxy.org/https://github.com/softttfc/sourcecollect/blob/master/yinshiyuan18/jar/xyqxbpq新.jar",
      "api": "https://zh.cam4.com",
      "searchable": 0,
      "quickSearch": 0
    },
    {
      "key": "csp_XYQHiker_stripchat直播",
      "name": "🔞StripChat直播(XYQHiker)",
      "type": 3,
      "api": "csp_XYQHiker",
      "jar": "https://v4.gh-proxy.org/https://github.com/softttfc/sourcecollect/blob/master/yinshiyuan18/jar/xyq202503缝合.jar",
      "searchable": 1,
      "quickSearch": 0,
      "filterable": 0,
      "ext": "https://gh-proxy.org/https://github.com/softttfc/sourcecollect/blob/master/yinshiyuan18/tv/XYQHiker/ys/stripchat直播.json",
      "style": {
        "type": "rect",
        "ratio": 1.6
      }
    },
    {
      "key": "csp_XBPQ_stripc直播",
      "name": "🔞SC直播(XBPQ)",
      "type": 3,
      "api": "csp_XBPQ",
      "jar": "https://v4.gh-proxy.org/https://github.com/softttfc/sourcecollect/blob/master/yinshiyuan18/jar/xyq202503缝合.jar",
      "searchable": 1,
      "quickSearch": 0,
      "filterable": 0,
      "ext": "https://gh-proxy.org/https://github.com/softttfc/sourcecollect/blob/master/yinshiyuan18/tv/XYQHiker/ys/sc直播.json",
      "style": {
        "type": "rect",
        "ratio": 1.6
      }
    },
    {
      "key": "csp_xbpq_s直播",
      "name": "StripChat直播(XBPQ)[免翻]",
      "type": 3,
      "api": "csp_XBPQ",
      "searchable": 0,
      "quickSearch": 0,
      "filterable": 0,
      "ext": "https://gh-proxy.org/https://github.com/softttfc/sourcecollect/blob/master/yinshiyuan18/tv/xbpq/StripChat直播xbpq.json",
      "style": {
        "type": "rect",
        "ratio": 1.65
      }
    },
    {
      "key": "csp_xbpq_s直播带票",
      "name": "StripChat直播🎫[免翻]",
      "type": 3,
      "api": "csp_XBPQ",
      "searchable": 0,
      "quickSearch": 0,
      "filterable": 0,
      "ext": "https://gh-proxy.org/https://github.com/softttfc/sourcecollect/blob/master/yinshiyuan18/tv/xbpq/stripchat直播带票.json",
      "style": {
        "type": "rect",
        "ratio": 1.65
      }
    },
    {
      "key": "py_Pandalive.py",
      "name": "Pandalive.py[免翻]",
      "type": 3,
      "api": "https://gh-proxy.org/https://github.com/softttfc/sourcecollect/blob/master/yinshiyuan18/tv/py/Pandalive.py",
      "searchable": 0,
      "quickSearch": 0,
      "filterable": 0,
      "style": {
        "type": "rect",
        "ratio": 1.65
      }
    },
    {
      "key": "csp_XYQHiker_bongacams直播",
      "name": "🔞bongacams直播(XYQHiker)",
      "type": 3,
      "api": "csp_XYQHiker",
      "jar": "https://v4.gh-proxy.org/https://github.com/softttfc/sourcecollect/blob/master/yinshiyuan18/jar/xyq202503缝合.jar",
      "searchable": 1,
      "quickSearch": 0,
      "filterable": 0,
      "ext": "https://gh-proxy.org/https://github.com/softttfc/sourcecollect/blob/master/yinshiyuan18/tv/XYQHiker/bongacams直播.json",
      "style": {
        "type": "rect",
        "ratio": 1.6
      }
    },
    {
      "key": "drpy_js_ss直播",
      "name": "直播大全[js]",
      "type": 3,
      "jar": "https://v4.gh-proxy.org/https://github.com/softttfc/sourcecollect/blob/master/yinshiyuan18/jar/xyq202503缝合.jar",
      "api": "https://gh-proxy.org/https://github.com/softttfc/sourcecollect/blob/master/yinshiyuan18/tv/js/lib/drpy2.min.js",
      "ext": "https://gh-proxy.org/https://github.com/softttfc/sourcecollect/blob/master/yinshiyuan18/tv/js/ss直播.js",
      "style": {
        "type": "rect",
        "ratio": 1.8
      }
    },
    {
      "key": "csp_XYQHiker_直播大全",
      "name": "🔞直播大全(XYQHiker)",
      "type": 3,
      "jar": "https://v4.gh-proxy.org/https://github.com/softttfc/sourcecollect/blob/master/yinshiyuan18/jar/xyq202503缝合.jar",
      "api": "csp_XYQHiker",
      "searchable": 1,
      "quickSearch": 0,
      "filterable": 0,
      "ext": "https://gh-proxy.org/https://github.com/softttfc/sourcecollect/blob/master/yinshiyuan18/tv/XYQHiker/直播大全.json",
      "style": {
        "type": "rect",
        "ratio": 1.6
      }
    },
    {
      "key": "Pandalive",
      "name": "🐬韩国Pandalive直播.py｜🔞",
      "type": 3,
      "api": "https://ghfast.top/https://raw.githubusercontent.com/FGBLH/GHK/refs/heads/main/py/Pandalive直播.py"
    },
        {
      "key": "AdultpornaAV",
      "name": "AdultpornaAV.py｜🔞",
      "type": 3,
      "api": "https://gh-proxy.org/https://github.com/ge6bu6/1/blob/main/py/AdultpornaAV.py"
    },
        {
      "key": "One",
      "name": "One.py｜🔞",
      "type": 3,
      "api": "https://gh-proxy.org/https://github.com/ge6bu6/1/blob/main/py/One.py"
    },
        {
      "key": "草榴社区",
      "name": "草榴社区(关梯).py｜🔞",
      "type": 3,
      "api": "https://gh-proxy.org/https://github.com/ge6bu6/1/blob/main/py/草榴社区.py"
    },
        {
      "key": "madou8",
      "name": "madou8.py｜🔞",
      "type": 3,
      "api": "https://gh-proxy.org/https://github.com/ge6bu6/1/blob/main/py/madou8.py"
    },
    {
  "key": "乐播资源",
  "name": "箐箐🍀乐播",
  "type": 1,
  "api": "https:lbapi9.com/api.php/provide/vod/at/json/",
  "searchable": 1,
  "changeable": 1
},
{
  "key": "采集G(杏吧资源)",
  "name": "箐箐🍀杏吧",
  "type": 0,
  "api": "https://xingba111.com/api.php/provide/vod/at/xml",
  "searchable": 1,
  "quickSearch": 0
},
       {
            "key": "黄库",
            "name": "🔞黄库[xbpq]",
            "type": 3,
            "api": "csp_XBPQ",
            "ext": "https://gh-proxy.org/https://github.com/ycc1195835265/18/blob/main/%E5%8D%81%E5%85%AB/json/%E9%BB%84%E5%BA%93.json"
        },
                {
            "key": "假miss",
            "name": "🔞假miss[xbpq]🪜",
            "type": 3,
            "api": "csp_XBPQ",
            "ext": "https://gh-proxy.org/https://github.com/ycc1195835265/18/blob/main/%E5%8D%81%E5%85%AB/json/假miss.json"
        },
    {
    "key": "黑色影视", 
    "name": "💞黑色影视💞", 
    "type": 1, 
    "api": "https://heiliaozyapi.com/api.php/provide/vod/", 
    "changeable": 1, 
    "group": "综合-采集站", 
    "searchable": 1
},
        {
      "key": "juese_py",
      "name": "绝色ᵖʸ｜🔞禁",
      "type": 3,
      "api": "https://gh-proxy.org/raw.githubusercontent.com/ssm123-coder/a/main/py/juese.py",
      "searchable": 0,
      "changeable": 0,
      "jar": "https://gh-proxy.org/https://raw.githubusercontent.com/bestttfc/jiema/main/macha.jar"
    },
        {
      "key": "ko4py",
      "name": "💥1ko4💥",
      "api": "https://gh-proxy.org/https://raw.githubusercontent.com/wliqi495-create/jaychouqq/refs/heads/main/yingshi/py9/ko4.py",
      "filterable": 1,
      "quickSearch": 1,
      "searchable": 1,
      "type": 3
    },
        {
      "key": "madou8_domestic.py",
      "name": "💥1madou8_domestic💥",
      "api": "https://gh-proxy.org/https://raw.githubusercontent.com/wliqi495-create/jaychouqq/refs/heads/main/yingshi/pytesx/madou8_domestic.py",
      "filterable": 1,
      "quickSearch": 1,
      "searchable": 1,
      "type": 3
    },
        {
      "key": "九合一.py",
      "name": "💥九合一💥",
      "api": "https://gh-proxy.org/https://raw.githubusercontent.com/wliqi495-create/jaychouqq/refs/heads/main/yingshi/py9/九合一.py",
      "filterable": 1,
      "quickSearch": 1,
      "searchable": 1,
      "type": 3
    },
	    {
      "key": "9g88x.py",
      "name": "💥9g88x💥",
      "api": "https://gh-proxy.org/https://raw.githubusercontent.com/wliqi495-create/jaychouqq/refs/heads/main/yingshi/py9/9g88x.py",
      "filterable": 1,
      "quickSearch": 1,
      "searchable": 1,
      "type": 3
    },
	{
    "key": "1AV",
    "name": "1AV",
    "type": 3,
    "api": "csp_XBPQ",
    "searchable": 1,
    "quickSearch": 1,
    "ext": {
        "分类url": "https://www.1av.fun/vodtype/{cateId}-{catePg}.html",
        "分类": "国产$1#自拍$2#偷拍$3#乱伦$13#亚洲$16#日韩$17#欧美$18#字幕$20#三级$21#熟女$25#强奸乱伦$27"
    }
},

        {
      "key": "xHamster888.py",
      "name": "💥xHamster888💥",
      "api": "https://gh-proxy.org/https://raw.githubusercontent.com/wliqi495-create/jaychouqq/refs/heads/main/yingshi/pytesx/xHamster.py",
      "filterable": 1,
      "quickSearch": 1,
      "searchable": 1,
      "type": 3
    },
        {
      "key": "推特APP12.py",
      "name": "💥推特55APP💥",
      "api": "https://gh-proxy.org/https://raw.githubusercontent.com/wliqi495-create/jaychouqq/refs/heads/main/yingshi/py9/推特APP.py",
      "filterable": 1,
      "quickSearch": 1,
      "searchable": 1,
      "type": 3
    },
        {
      "key": "小学妹.py",
      "name": "💥小学妹💥",
      "api": "https://gh-proxy.org/https://raw.githubusercontent.com/wliqi495-create/jaychouqq/refs/heads/main/yingshi/py9/小学妹.py",
      "filterable": 1,
      "quickSearch": 1,
      "searchable": 1,
      "type": 3
    },
        {
      "key": "骚女档案馆.py",
      "name": "💥骚女档案馆💥",
      "api": "https://gh-proxy.org/https://raw.githubusercontent.com/wliqi495-create/jaychouqq/refs/heads/main/yingshi/py9/骚女档案馆.py",
      "filterable": 1,
      "quickSearch": 1,
      "searchable": 1,
      "type": 3
    },
        {
      "key": "直播录屏.py",
      "name": "💥直播录屏💥",
      "api": "https://gh-proxy.org/https://raw.githubusercontent.com/wliqi495-create/jaychouqq/refs/heads/main/yingshi/py9/直播录屏.py",
      "filterable": 1,
      "quickSearch": 1,
      "searchable": 1,
      "type": 3
    },
        {
      "key": "熟妇天堂.py",
      "name": "💥熟妇天堂💥",
      "api": "https://gh-proxy.org/https://raw.githubusercontent.com/wliqi495-create/jaychouqq/refs/heads/main/yingshi/py9/熟妇天堂.py",
      "filterable": 1,
      "quickSearch": 1,
      "searchable": 1,
      "type": 3
    },
    {
      "key": "91情报局",
      "name": "🔞91情报局[xbpq]",
      "type": 3,
      "api": "csp_XBPQ",
      "searchable": 1,
      "ext": "https://gh-proxy.org/https://github.com/ycc1195835265/18/blob/main/十八/json/91情报.json"
    },
    {
      "key": "XMVideo",
      "name": "🔞熊猫视频",
      "type": 3,
      "api": "csp_XMVideo",
      "searchable": 1,
      "filterable": 1,
      "jar": "https://gh-proxy.org/https://github.com/aa123jg/tvbox-FL/blob/main/wyykFL/jar/182.jar"
    },
    {
      "key": "杏吧APP-py",
      "name": "杏吧APP[py]",
      "type": 3,
      "api": "https://gh-proxy.org/https://raw.githubusercontent.com/softttfc/sourcecollect/master/yinshiyuan18/tv/py/杏吧app.py",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 0,
      "changeable": 0,
      "jar": "https://gh-proxy.org/https://raw.githubusercontent.com/softttfc/sourcecollect/master/yinshiyuan18/jar/xbpqxyq.jar",
      "style": {
        "type": "rect",
        "ratio": 1.6
      }
    },
	    {
      "key": "QinAV.py",
      "name": "💥QinAV💥",
      "api": "https://gh-proxy.org/https://raw.githubusercontent.com/wliqi495-create/jaychouqq/refs/heads/main/yingshi/pytesx/QinAV.py",
      "filterable": 1,
      "quickSearch": 1,
      "searchable": 1,
      "type": 3
    },
	    {
      "key": "xHamster888.py",
      "name": "💥xHamster888💥",
      "api": "https://gh-proxy.org/https://raw.githubusercontent.com/wliqi495-create/jaychouqq/refs/heads/main/yingshi/pytesx/xHamster.py",
      "filterable": 1,
      "quickSearch": 1,
      "searchable": 1,
      "type": 3
    },
	    {
      "key": "精英突击.py",
      "name": "💥精英突击💥",
      "api": "https://gh-proxy.org/https://raw.githubusercontent.com/wliqi495-create/jaychouqq/refs/heads/main/yingshi/py9/精英突击.py",
      "filterable": 1,
      "quickSearch": 1,
      "searchable": 1,
      "type": 3
    },
	    {
      "key": "爆款片库去广.py",
      "name": "💥爆款片库💥",
      "api": "https://gh-proxy.org/https://raw.githubusercontent.com/wliqi495-create/jaychouqq/refs/heads/main/yingshi/py9/爆款片库去广.py",
      "filterable": 1,
      "quickSearch": 1,
      "searchable": 1,
      "type": 3
    },
	    {
      "key": "杏吧视频.py",
      "name": "💥杏吧视频💥",
      "api": "https://gh-proxy.org/https://raw.githubusercontent.com/wliqi495-create/jaychouqq/refs/heads/main/yingshi/py9/杏吧视频.py",
      "filterable": 1,
      "quickSearch": 1,
      "searchable": 1,
      "type": 3
    },
  //  {
  //   "key": "404",
 //    "name": "🔞404[xbpq]",
  //   "type": 3,
//     "api": "csp_XBPQ",
  //   "ext": "https://gh-proxy.org/https://github.com/ycc1195835265/18/blob/main/十八/json/404truvaze.json"
 //  },
    {
     "key": "404",
      "name": "🔞404[本地]",
     "type": 3,
     "api": "csp_XBPQ",
     "ext": "https://dl.kstore.dev/download/11325/json/404.json"
   },
    {
      "key": "csp_Live2Vod_2",
      "name": "┃🍓网络电视┃",
      "type": 3,
      "api": "https://gh-proxy.org/https://github.com/aa123jg/tvbox-FL/blob/main/wyykFL/lib/直播vod.js",
      "jar": "https://gh-proxy.org/https://github.com/aa123jg/tvbox-FL/blob/main/wyykFL/jar/candymuj.jar",
      "searchable": 0,
      "quickSearch": 0,
      "filterable": 0,
      "ext": "https://gh-proxy.org/https://github.com/aa123jg/tvbox-FL/blob/main/wyykFL/lib/直播.json"
    },
    {
      "key": "bdgvl",
      "name": "🚸Valley┃ColorF",
      "type": 3,
      "searchable": 1,
      "quickSearch": 0,
      "changeable": 1,
      "api": "csp_XBPQ",
      "ext": "https://gh-proxy.org/https://github.com/rrzt/home/blob/master/lib/3/valley.json"
    },
    {
      "key": "BBV",
      "name": "🚸BBV┃ColorF",
      "type": 3,
      "searchable": 1,
      "quickSearch": 1,
      "changeable": 1,
      "api": "csp_XBPQ",
      "ext": "https://gh-proxy.org/https://github.com/rrzt/home/blob/master/lib/3/bbv.json"
    },
    {
      "key": "BDSMvilla",
      "name": "🚸Villa┃ColorF",
      "type": 3,
      "searchable": 1,
      "quickSearch": 0,
      "changeable": 1,
      "api": "csp_XBPQ",
      "ext": "https://gh-proxy.org/https://github.com/rrzt/home/blob/master/lib/3/villa.json"
    },
    {
      "key": "cc",
      "name": "🚸MeCC┃Clips",
      "type": 3,
      "searchable": 1,
      "quickSearch": 1,
      "changeable": 1,
      "api": "csp_XBPQ",
      "ext": "https://gh-proxy.org/https://github.com/rrzt/home/blob/master/lib/3/bondage-me.json"
    },
    {
      "key": "AB",
      "name": "🚸AsianB┃Clips",
      "type": 3,
      "searchable": 1,
      "quickSearch": 1,
      "changeable": 1,
      "api": "csp_XBPQ",
      "ext": "https://gh-proxy.org/https://github.com/rrzt/home/blob/master/lib/3/AsianB.json"
    },
    {
      "key": "lB",
      "name": "🚸Liberation┃Clips",
      "type": 3,
      "searchable": 1,
      "quickSearch": 1,
      "changeable": 1,
      "api": "csp_XBPQ",
      "ext": "https://gh-proxy.org/https://github.com/rrzt/home/blob/master/lib/3/liberation.json"
    },
    {
      "key": "tjs",
      "name": "🚸tjs┃Clips",
      "type": 3,
      "searchable": 1,
      "quickSearch": 1,
      "changeable": 1,
      "api": "csp_XBPQ",
      "ext": "https://gh-proxy.org/https://github.com/rrzt/home/blob/master/lib/3/smtjs.json"
    },
    {
      "key": "bunkr",
      "name": "🚸Shiny┃ColorF",
      "type": 3,
      "searchable": 1,
      "quickSearch": 1,
      "changeable": 1,
      "api": "csp_XBPQ",
      "ext": "https://gh-proxy.org/https://github.com/rrzt/home/blob/master/lib/3/bunkr.si.json"
    },
    {
      "key": "bandao",
      "name": "🚸BDTV┃Pic",
      "type": 3,
      "searchable": 1,
      "quickSearch": 1,
      "changeable": 1,
      "api": "csp_XBPQ",
      "ext": "https://gh-proxy.org/https://github.com/rrzt/home/blob/master/lib/3/bdtv.json"
    },
    {
      "key": "HSCK",
      "name": "🚸HSCK┃ColorF",
      "type": 3,
      "searchable": 1,
      "quickSearch": 1,
      "changeable": 1,
      "api": "csp_XBPQ",
      "ext": "https://gh-proxy.org/https://github.com/rrzt/home/blob/master/lib/3/hsck.json"
    },
    {
      "key": "porn8",
      "name": "🚸P8┃ColorF",
      "type": 3,
      "searchable": 1,
      "quickSearch": 1,
      "changeable": 1,
      "api": "csp_XBPQ",
      "ext": "https://gh-proxy.org/https://github.com/rrzt/home/blob/master/lib/3/p8.json"
    },
    {
      "key": "noodle",
      "name": "🚸noodle┃ColorF",
      "type": 3,
      "searchable": 1,
      "quickSearch": 1,
      "changeable": 1,
      "api": "csp_XBPQ",
      "ext": "https://gh-proxy.org/https://github.com/rrzt/home/blob/master/lib/3/noodle.json"
    },
    {
      "key": "smtubegalore",
      "name": "🚸Galore┃ColorF",
      "type": 3,
      "searchable": 1,
      "quickSearch": 0,
      "changeable": 1,
      "api": "csp_XBPQ",
      "ext": "https://gh-proxy.org/https://github.com/rrzt/home/blob/master/lib/3/smtubegalore.json"
    },
    {
      "key": "pornlab-kb",
      "name": "🚸Pornlab-kb┃ColorF",
      "type": 3,
      "searchable": 1,
      "quickSearch": 0,
      "changeable": 1,
      "api": "csp_XBPQ",
      "ext": "https://gh-proxy.org/https://github.com/rrzt/home/blob/master/lib/3/pornlab-kb.json"
    },
    {
      "key": "CNPP",
      "name": "🚸CNPP┃ColorF",
      "type": 3,
      "searchable": 1,
      "quickSearch": 1,
      "changeable": 1,
      "api": "csp_XBPQ",
      "ext": "https://gh-proxy.org/https://github.com/rrzt/home/blob/master/lib/3/CNPP.json"
    },
    {
      "key": "IDLE",
      "name": "🚸idle┃ColorF",
      "type": 3,
      "searchable": 1,
      "quickSearch": 1,
      "changeable": 1,
      "api": "csp_XBPQ",
      "ext": "https://gh-proxy.org/https://github.com/rrzt/home/blob/master/lib/3/idle.json"
    },
    {
      "key": "mansion",
      "name": "🚸Mansion┃ColorF",
      "type": 3,
      "searchable": 1,
      "quickSearch": 1,
      "changeable": 1,
      "api": "csp_XBPQ",
      "ext": "https://gh-proxy.org/https://github.com/rrzt/home/blob/master/lib/3/mansion.json"
    },
    {
      "key": "91P",
      "name": "🚸91P┃ColorF",
      "type": 3,
      "searchable": 1,
      "quickSearch": 0,
      "changeable": 1,
      "api": "csp_XBPQ",
      "ext": "https://gh-proxy.org/https://github.com/rrzt/home/blob/master/lib/3/91p.json"
    },
    {
      "key": "PXXX",
      "name": "🚸PXXX┃ColorF",
      "type": 3,
      "searchable": 1,
      "quickSearch": 1,
      "changeable": 1,
      "api": "csp_XBPQ",
      "ext": "https://gh-proxy.org/https://github.com/rrzt/home/blob/master/lib/3/pxx.json"
    },
    {
      "key": "Plab",
      "name": "🚸Plab┃ColorF",
      "type": 3,
      "searchable": 1,
      "quickSearch": 1,
      "changeable": 1,
      "api": "csp_XBPQ",
      "ext": "https://gh-proxy.org/https://github.com/rrzt/home/blob/master/lib/3/plab.json"
    },
    {
      "key": "VK",
      "name": "🚸VK┃ColorF",
      "type": 3,
      "searchable": 1,
      "quickSearch": 0,
      "changeable": 1,
      "api": "csp_XBPQ",
      "ext": "https://gh-proxy.org/https://github.com/rrzt/home/blob/master/lib/3/vk.json"
    },
    {
      "key": "abjav",
      "name": "🚸abjav┃ColorF",
      "type": 3,
      "searchable": 1,
      "quickSearch": 1,
      "changeable": 1,
      "api": "csp_XBPQ",
      "ext": "https://gh-proxy.org/https://github.com/rrzt/home/blob/master/lib/3/abjav.json"
    },
    {
      "key": "cure",
      "name": "🚸Cure┃ColorF",
      "type": 3,
      "searchable": 1,
      "quickSearch": 0,
      "changeable": 1,
      "api": "csp_XBPQ",
      "ext": "https://gh-proxy.org/https://github.com/rrzt/home/blob/master/lib/3/cure.json"
    },
    {
      "key": "one",
      "name": "🚸One┃ColorF",
      "type": 3,
      "searchable": 1,
      "quickSearch": 1,
      "changeable": 1,
      "api": "csp_XBPQ",
      "ext": "https://gh-proxy.org/https://github.com/rrzt/home/blob/master/lib/3/bd.one.json"
    },
    {
      "key": "pornxxx",
      "name": "🚸PornXXX┃ColorF",
      "type": 3,
      "searchable": 1,
      "quickSearch": 1,
      "changeable": 1,
      "api": "csp_XBPQ",
      "ext": "https://gh-proxy.org/https://github.com/rrzt/home/blob/master/lib/3/pornxxx.json"
    },
    {
      "key": "PornLab",
      "name": "🚸PornLab┃ColorF",
      "type": 3,
      "searchable": 1,
      "quickSearch": 0,
      "changeable": 1,
      "api": "csp_XBPQ",
      "ext": "https://gh-proxy.org/https://github.com/rrzt/home/blob/master/lib/3/pornlab.json"
    },
    {
      "key": "pornXP",
      "name": "🚸pornXP┃ColorF",
      "type": 3,
      "searchable": 1,
      "quickSearch": 0,
      "changeable": 1,
      "api": "csp_XBPQ",
      "ext": "https://gh-proxy.org/https://github.com/rrzt/home/blob/master/lib/3/pornXP.json"
    },
    {
      "key": "aaxx",
      "name": "🚸AX┃ColorF",
      "type": 3,
      "searchable": 1,
      "quickSearch": 0,
      "changeable": 1,
      "api": "csp_XBPQ",
      "ext": "https://mirror.ghproxy.com/https://raw.githubusercontent.com/Johnisonn/tvbox/main/PantyHose/lib/gaoaa.json"
    },
    {
      "key": "aV",
      "name": "🚸IAV┃ColorF",
      "type": 3,
      "searchable": 1,
      "quickSearch": 0,
      "changeable": 1,
      "api": "csp_XBPQ",
      "ext": "https://gh-proxy.org/https://github.com/rrzt/home/blob/master/lib/3/iav.json"
    },
    {
      "key": "asianPorn",
      "name": "🚸Asian┃ColorF",
      "type": 3,
      "searchable": 1,
      "quickSearch": 0,
      "changeable": 1,
      "api": "csp_XBPQ",
      "ext": "https://gh-proxy.org/https://github.com/rrzt/home/blob/master/lib/3/asian.json"
    },
    {
      "key": "hamster",
      "name": "🚸Hamster┃ColorF",
      "type": 3,
      "searchable": 1,
      "quickSearch": 0,
      "changeable": 1,
      "api": "csp_XBPQ",
      "ext": "https://gh-proxy.org/https://github.com/rrzt/home/blob/master/lib/3/hamster.json"
    },
    {
      "key": "FM",
      "name": "疯猫┃ColorF",
      "type": 3,
      "searchable": 1,
      "quickSearch": 1,
      "changeable": 1,
      "api": "csp_XBPQ",
      "ext": "https://gh-proxy.org/https://github.com/rrzt/home/blob/master/lib/3/疯猫.json"
    },
    {
      "key": "十三合一",
      "name": "🔞十三合一[xbpq]",
      "type": 3,
      "api": "csp_XBPQ",
      "ext": "https://gh-proxy.org/https://github.com/ycc1195835265/18/blob/main/十八/json/十三合一.json"
    },
    {
      "key": "降龙十八掌",
      "name": "🔞降龙十八掌[xbpq]",
      "type": 3,
      "api": "csp_XBPQ",
      "ext": "https://gh-proxy.org/https://github.com/ycc1195835265/18/blob/main/十八/json/降龙十八掌.json"
    },
    {
      "key": "第一吃瓜网",
      "name": "🔞第一吃瓜网[xbpq]",
      "type": 3,
      "api": "csp_XBPQ",
      "ext": "https://gh-proxy.org/https://github.com/ycc1195835265/18/blob/main/十八/json/第一吃瓜网.json"
    },
    {
      "key": "18J",
      "name": "🔞18J[xbpq]",
      "type": 3,
      "api": "csp_XBPQ",
      "ext": "https://gh-proxy.org/https://github.com/ycc1195835265/18/blob/main/十八/json/18j.json"
    },
    {
      "key": "一起草",
      "name": "🔞一起草[xbpq]",
      "type": 3,
      "api": "csp_XBPQ",
      "ext": "https://gh-proxy.org/https://github.com/ycc1195835265/18/blob/main/十八/json/一起草.json"
    },
    {
      "key": "91黑料网",
      "name": "🔞91黑料网[xbpq]",
      "type": 3,
      "api": "csp_XBPQ",
      "ext": "https://gh-proxy.org/https://github.com/ycc1195835265/18/blob/main/十八/json/91黑料网.json"
    },
    {
      "key": "多杏",
      "name": "🔞多杏tv[xbpq]",
      "type": 3,
      "api": "csp_XBPQ",
      "ext": "https://gh-proxy.org/https://github.com/ycc1195835265/18/blob/main/十八/json/多杏tv.json"
    },
    {
      "key": "擦边",
      "name": "🔞擦边[xbpq]",
      "type": 3,
      "api": "csp_XBPQ",
      "ext": "https://gh-proxy.org/https://github.com/ycc1195835265/18/blob/main/十八/json/擦边.json"
    },
    {
      "key": "降龙十八掌",
      "name": "🔞降龙十八掌[xbpq]",
      "type": 3,
      "api": "csp_XBPQ",
      "ext": "https://gh-proxy.org/https://github.com/ycc1195835265/18/blob/main/十八/json/降龙十八掌.json"
    },
    {
      "key": "蜜桃",
      "name": "🔞蜜桃[xbpq]",
      "type": 3,
      "api": "csp_XBPQ",
      "ext": "https://gh-proxy.org/https://github.com/ycc1195835265/18/blob/main/十八/json/蜜桃.json"
    },
    {
      "key": "91吃瓜",
      "name": "🔞91吃瓜[xbpq]",
      "type": 3,
      "api": "csp_XBPQ",
      "ext": "https://gh-proxy.org/https://github.com/ycc1195835265/18/blob/main/十八/json/91吃瓜.json"
    },
    {
      "key": "51吃瓜",
      "name": "🔞51吃瓜[xbpq]",
      "type": 3,
      "api": "csp_XBPQ",
      "ext": "https://gh-proxy.org/https://github.com/ycc1195835265/18/blob/main/十八/json/51吃瓜.json"
    },
    {
      "key": "熊猫xbpq",
      "name": "🔞熊猫[xbpq]",
      "type": 3,
      "api": "csp_XBPQ",
      "ext": "https://gh-proxy.org/https://github.com/ycc1195835265/18/blob/main/十八/json/熊猫视频.json"
    },
    {
      "key": "montv",
      "name": "🔞MonTV[xbpq]",
      "type": 3,
      "api": "csp_XBPQ",
      "ext": "https://gh-proxy.org/https://github.com/ycc1195835265/18/blob/main/十八/json/montv.json"
    },
    {
      "key": "熄灯",
      "name": "🔞熄灯[xbpq]",
      "type": 3,
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "changeable": 1,
      "api": "csp_XBPQ",
      "ext": "https://gh-proxy.org/https://github.com/ycc1195835265/18/blob/main/十八/json/熄灯.json"
    },
    {
      "key": "小土豆",
      "name": "🔞小土豆[xbpq]",
      "type": 3,
      "api": "csp_XBPQ",
      "ext": "https://gh-proxy.org/https://github.com/ycc1195835265/18/blob/main/十八/json/小土豆.json"
    },
    {
      "key": "X采集",
      "name": "🔞X采集[xbpq]🪜",
      "type": 3,
      "api": "csp_XBPQ",
      "ext": "https://gh-proxy.org/https://github.com/ycc1195835265/18/blob/main/十八/json/X采集.json"
    },
    {
      "key": "青禾午夜",
      "name": "🔞青禾午夜[xbpq]🪜",
      "type": 3,
      "api": "csp_XBPQ",
      "ext": "https://gh-proxy.org/https://github.com/ycc1195835265/18/blob/main/十八/json/青禾午夜.json"
    },
    {
      "key": "拼多多",
      "name": "🔞拼多多[xbpq]",
      "type": 3,
      "api": "csp_XBPQ",
      "ext": "https://gh-proxy.org/https://github.com/ycc1195835265/18/blob/main/十八/json/拼多多.json"
    },
    {
      "key": "天天",
      "name": "🔞天天[xbpq]",
      "type": 3,
      "api": "csp_XBPQ",
      "ext": "https://gh-proxy.org/https://github.com/ycc1195835265/18/blob/main/十八/json/天天.json"
    },
    {
      "key": "十九岁",
      "name": "🔞十九岁[xbpq]",
      "type": 3,
      "api": "csp_XBPQ",
      "ext": "https://gh-proxy.org/https://github.com/ycc1195835265/18/blob/main/十八/json/十九岁影视.json"
    },
    {
      "key": "七猫",
      "name": "🔞七猫[xbpq]",
      "type": 3,
      "api": "csp_XBPQ",
      "ext": "https://gh-proxy.org/https://github.com/ycc1195835265/18/blob/main/十八/json/七猫.json"
    },
    {
      "key": "第一吃瓜网",
      "name": "🔞第一吃瓜网[xbpq]",
      "type": 3,
      "api": "csp_XBPQ",
      "ext": "https://gh-proxy.org/https://github.com/ycc1195835265/18/blob/main/十八/json/第一吃瓜网.json"
    },
    {
      "key": "猫娘动漫",
      "name": "🔞猫娘动漫[xbpq]",
      "type": 3,
      "api": "csp_XBPQ",
      "ext": "https://gh-proxy.org/https://github.com/ycc1195835265/18/blob/main/十八/json/猫娘动漫.json"
    },
    {
      "key": "黄库",
      "name": "🔞黄库[xbpq]",
      "type": 3,
      "api": "csp_XBPQ",
      "ext": "https://gh-proxy.org/https://github.com/ycc1195835265/18/blob/main/十八/json/黄库.json"
    },
    {
      "key": "十三合一",
      "name": "🔞十三合一[xbpq]",
      "type": 3,
      "api": "csp_XBPQ",
      "ext": "https://gh-proxy.org/https://github.com/ycc1195835265/18/blob/main/十八/json/十三合一.json"
    },
    {
      "key": "玩物",
      "name": "🔞玩物[xbpq]",
      "type": 3,
      "api": "csp_XBPQ",
      "ext": "https://gh-proxy.org/https://github.com/ycc1195835265/18/blob/main/十八/json/玩物.json"
    },
    {
      "key": "花都",
      "name": "🔞花都[xbpq]",
      "type": 3,
      "api": "csp_XBPQ",
      "ext": "https://gh-proxy.org/https://github.com/ycc1195835265/18/blob/main/十八/json/花都.json"
    },
    {
      "key": "爱了爱了",
      "name": "🔞爱了爱了[xbpq]",
      "type": 3,
      "api": "csp_XBPQ",
      "ext": "https://gh-proxy.org/https://github.com/ycc1195835265/18/blob/main/十八/json/爱了爱了.json"
    },
    {
      "key": "XSMJAV",
      "name": "🔞XSMJAV[xbpq]",
      "type": 3,
      "api": "csp_XBPQ",
      "ext": "https://gh-proxy.org/https://github.com/ycc1195835265/18/blob/main/十八/json/XSMJAV.json"
    },
    {
      "key": "truvaze",
      "name": "🔞truvaze[xbpq]",
      "type": 3,
      "api": "csp_XBPQ",
      "ext": "https://gh-proxy.org/https://github.com/ycc1195835265/18/blob/main/十八/json/truvaze.json"
    },
    {
      "key": "假miss",
      "name": "🔞假miss[xbpq]🪜",
      "type": 3,
      "api": "csp_XBPQ",
      "ext": "https://gh-proxy.org/https://github.com/ycc1195835265/18/blob/main/十八/json/假miss.json"
    },
    {
      "key": "极乐禁区",
      "name": "🔞极乐禁区[xbpq]",
      "type": 3,
      "api": "csp_XBPQ",
      "ext": "https://gh-proxy.org/https://github.com/ycc1195835265/18/blob/main/十八/json/极乐禁区.json"
    },
    {
      "key": "茶余瓜报",
      "name": "🔞茶余瓜报[xbpq]",
      "type": 3,
      "api": "csp_XBPQ",
      "ext": "https://gh-proxy.org/https://github.com/ycc1195835265/18/blob/main/十八/json/茶余瓜报.json"
    },
    {
      "key": "freesm",
      "name": "🚫Freebd┃TEST",
      "type": 3,
      "searchable": 1,
      "quickSearch": 0,
      "changeable": 1,
      "api": "csp_XBPQ",
      "ext": "https://gh-proxy.org/https://github.com/rrzt/home/blob/master/lib/3/freebd.json"
    },
    {
      "key": "海角网",
      "name": "🔞海角网[xbpq]",
      "type": 3,
      "api": "csp_XBPQ",
      "ext": "https://gh-proxy.org/https://github.com/ycc1195835265/18/blob/main/十八/json/海角网.json"
    },
    {
      "key": "少妇醉酒",
      "name": "🔞少女醉酒",
      "type": 3,
      "api": "csp_XBPQ",
      "ext": {
        "主页url": "https://1dpimsdt.shaofu10.xyz/奋发图强/",
        "分类url": "https://1dpimsdt.shaofu10.xyz/vodtype/{cateId}-{catePg}.html",
        "分类二次截取": "少妇醉酒&&随机精选",
        "分类数组": "<a&&/a",
        "分类标题": ">&&<",
        "分类ID": "/vodtype/&&.html",
        "数组": "<divclass=\"item\">&&</a",
        "标题": "<strong*>&&</strong>",
        "图片": "data-src=\"&&\"",
        "链接": "href=\"&&\"[替换:voddetail>>vodplay#.html>>-1-1.html]",
        "线路二次截取": "随机精选&&传送门",
        "线路数组": "<h2&&/h2>",
        "线路标题": "👀+>&&<",
        "播放二次截取": "varplayer_aaaa=&&</script>",
        "播放数组": "{&&}",
        "播放列表": "&&分割({})",
        "播放标题": "\"from\":\"&&\"",
        "播放链接": "\"url\":\"&&\"[工具:解unicode]"
      }
    },
    {
      "key": "xBPQ_爱喷射",
      "name": "🔞️爱喷射💚",
      "type": 3,
      "api": "csp_XBPQ",
      "searchable": 1,
      "quickSearch": 0,
      "filterable": 1,
      "ext": {
        "请求头": "User-Agent$MOBILE_UA",
        "编码": "UTF-8",
        "主页url": "https://apsapsapsapsapsaps.903286.xyz/",
        "搜索url": "https://apsapsapsapsapsaps.903286.xyz/index.php/vod/search.html?wd={wd}",
        "直接播放": "1",
        "分类url": "https://apsapsapsapsapsaps.903286.xyz/index.php/vod/type/id/{cateId}/page/{catePg}.html",
        "分类": "主播秀色$24#国产人妻$47#国产SM$48#国产丝袜$49#国产乱伦$50#明星换脸$51#同性恋$52#探花嫖娼$53#偷拍自拍$61#主播网红$62#门事件$63#探花系列$64#抖阴视频$65#网曝系列$57#自拍偷拍$58#精品推荐$59"
      }
    },
    {
      "key": "csp_XBPQ_高清SEX国产",
      "name": "🔞高清SEX国产",
      "type": 3,
      "api": "csp_XBPQ",
      "searchable": 1,
      "quickSearch": 0,
      "filterable": 1,
      "ext": {
        "请求头": "User-Agent$MOBILE_UA",
        "链接": "href=\"&&\"[替换:voddetail>>v#.html]",
        "编码": "UTF-8",
        "直接播放": "1",
        "搜索url": "https://day-egg-milk.sexav-102.com/s/?wd={wd}",
        "主页url": "https://day-egg-milk.sexav-102.com/ssss",
        "分类url": "https://day-egg-milk.sexav-102.com/t/{cateId}-{catePg}/",
        "分类": "国产视频$163#国产传媒$227#日韩仓库$1#国产剧情$114#网曝事件$5#女优专区$89#番号区$225#必射精选$18",
        "类型": "国产视频$163#国产精品$17#网曝黑料$232#主播大秀$236#国产自拍$48#抖阴视频$231#AV解说$233||综合传媒$227#麻豆合集$38#葫芦影业$109#天美传媒$111#果冻传媒$112#91制片厂$131#蜜桃传媒$113||日本有码$1#丝袜美腿$36#绝美少女$53#日本口爆$58#萝莉少女$234#强奸乱伦$6#日本巨乳$7#制服诱惑$9||精东影业$114#皇家华人$115#SWAG$116#兔子先生$120#大象传媒$125#糖心VLOG$128#星空传媒$130||日本无码$5#人妻熟女$10#日本调教$11#日本出轨$12#中文字幕$13#日本素人$16#巨乳无码$32#制服无码$35||波多野结衣$89#三上悠亚$87#葵司$90#桃乃木香奈$93#松本一香$103#篠田優$205#川上奈奈美$215||综合番号$225#200GANA$142#259LUXU$146#300MIUM$143#300MAAN$149#MIAA$190#SSIS$191#STARS$186||空"
      }
    },
    {
      "key": "csp_XYQHiker_鲨鱼AV",
      "name": "🔞鲨鱼AV",
      "type": 3,
      "api": "csp_XYQHiker",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 0,
      "ext": "https://ghproxy.net/https://raw.githubusercontent.com/softttfc/sourcecollect/master/yinshiyuan18/tv/XYQHiker/鲨鱼av.json"
    },
    {
      "key": "大奶子",
      "name": "🔞大奶子资源",
      "type": 1,
      "api": "https://apidanaizi.com/api.php/provide/vod",
      "searchable": 1,
      "style": {
        "type": "rect",
        "ratio": 1.33
      },
      "changeable": 1,
      "categories": [
        "精品推荐",
        "国产主播",
        "国产乱伦",
        "自拍偷拍",
        "制服丝袜",
        "网曝事件",
        "传媒探花",
        "清纯学生",
        "AV解说",
        "淫妻作乐",
        "港台辣妹",
        "足浴撩妹",
        "反差母狗",
        "AI换脸",
        "VR视角",
        "重口性癖",
        "制服诱惑",
        "丝袜美腿",
        "中文字幕",
        "无码流出",
        "多人群交",
        "凌辱快感",
        "角色剧情",
        "强奸乱伦",
        "韩国三级",
        "欧美激情",
        "人妻熟女",
        "主奴调教",
        "动漫卡通",
        "变性伪娘",
        "女同性恋",
        "野外露出"
      ]
    },
    {
      "key": "黑料资源",
      "name": "🔞黑料资源",
      "type": 1,
      "api": "https://www.heiliaozyapi.com/api.php/provide/vod/?ac=list",
      "searchable": 1,
      "quickSearch": 1
    },
    {
      "key": "*老鸭2资源",
      "name": "🔞老鸭资源",
      "type": 1,
      "api": "https://lbapi9.com/api.php/provide/vod",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 0
    },
    {
      "key": "乐播资源",
      "name": "🔞乐播资源",
      "type": 1,
      "api": "https://lbapi9.com/api.php/provide/vod/",
      "searchable": 1,
      "quickSearch": 1
    },
    {
      "key": "xBPQ_18j",
      "name": "🔞️18j视频",
      "type": 3,
      "api": "csp_XBPQ",
      "searchable": 1,
      "quickSearch": 0,
      "filterable": 1,
      "ext": {
        "请求头": "User-Agent$MOBILE_UA",
        "编码": "UTF-8",
        "主页url": "https://18zg.life/vod",
        "直接播放": "1",
        "分类url": "https://18zg.life/t/{cateId}/by/{by}/page/{catePg}/",
        "分类": "国产$1#日韩$2#伦理$4#欧美$3#另类$39",
        "类型": "国产自拍$5#主播大秀$6#国产探花$7#偷窥偷拍$8#乱伦系列$9#网爆吃瓜$10#抖音风格$11#国产AV$12#福利姬$20#主播诱惑$36#侵犯系列$37||日韩自拍$13#日韩无码$14#日本字幕$15#av解说$17#换脸明星$18||欧美自拍$21#欧美字幕$22||伦理三级$29#日韩伦理$30||同性恋系列$38#变性系列$40#重口味$23"
      }
    },
    {
      "key": "csp_XBPQ_母乱子伦",
      "name": "🔞母乱子伦",
      "type": 3,
      "api": "csp_XBPQ",
      "searchable": 1,
      "quickSearch": 0,
      "filterable": 1,
      "ext": {
        "请求头": "User-Agent$MOBILE_UA",
        "编码": "UTF-8",
        "直接播放": "1",
        "搜索url": "https://www.saaaa11.xyz/123/index.php/vod/search.html?wd={wd}",
        "主页url": "https://xssss8.xyz/123/index.php/vod/type/id/241.html",
        "分类url": "https://xssss8.xyz/123/index.php/vod/type/id/{cateId}/page/{catePg}.html",
        "分类": "制服诱惑$241#强奸乱伦$253#明星换脸$254#侵犯专区$256#家庭伦伦$257#SM专区$258#女同专区$259#AV解说$247#欧美专区$248#网曝门事件$249#中文字幕$240#无码专区$241#VR专区$242#明星淫梦$244#日韩专区$245#伦理三级$239#性感主播$238#国产视频$234#精品动漫$246#传媒视频$236#国产乱伦$237#约炮探花$265#极品学妹$266#乱伦极品$267#人妻极品$269#制服极品$270#独家调教$271"
      }
    },
    {
      "key": "XVideos",
      "name": "🔥XVideos🔥",
      "type": 3,
      "api": "csp_Xv",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "ext": "https://api.xv-api.com/api",
      "jar": "https://gitee.com/rrzt188/home/raw/master/jar/Xv250828.jar",
      "style": {
        "type": "rect",
        "ratio": 1.485
      }
    },
    {
      "key": "csp_XBPQ_PWXXX视频",
      "name": "🔞PWXXX视频",
      "type": 3,
      "api": "csp_XBPQ",
      "searchable": 1,
      "quickSearch": 0,
      "filterable": 1,
      "ext": {
        "请求头": "User-Agent$MOBILE_UA",
        "编码": "UTF-8",
        "直接播放": "1",
        "搜索url": "https://pwxxx.pwxxx33.fun/pwxxx/vod/search.html?wd={wd}",
        "主页url": "https://pwxxx.pwxxx33.fun/pwxxx/",
        "分类url": "https://pwxxx.pwxxx33.fun/pwxxx/vod/type/id/{cateId}/page/{catePg}.html",
        "分类": "国产大区$1#日韩大区$2#欧美大区$3#其它视频$4",
        "类型": "国产精品$13#网曝吃瓜$6#自拍偷拍$7#传媒出品$8#网红主播$9#大神探花$10#抖阴视频$11#国产其它$12||日韩精品$14#日韩无码$15#日韩有码$16#中文字幕$20#萝莉少女$21#人妻熟妇$22#韩国主播$23#日韩其它$24||欧美精品$5#欧美无码$25#欧美另类$26#欧美其它$27||AI换脸$28#AV解说$29#三级伦理$30#成人动漫$31"
      }
    },
    {
      "key": "csp_XBPQ_肉欲猫视频",
      "name": "🔞肉欲猫视频",
      "type": 3,
      "api": "csp_XBPQ",
      "searchable": 1,
      "quickSearch": 0,
      "filterable": 1,
      "ext": {
        "请求头": "User-Agent$MOBILE_UA",
        "编码": "UTF-8",
        "直接播放": "1",
        "": "",
        "搜索url": "https://zflmdh11fi.rumao-font.cyou/index.php/vodsearch/-------------.html?wd={wd}",
        "主页url": "https://zflmdh11fi.rumao-font.cyou/",
        "分类url": "https://zflmdh11fi.rumao-font.cyou/vodshow/{cateId}--{by}---{letter}---{catePg}---{year}.html",
        "分类": "国产$1#日本$2#欧美$5#动画视频$6",
        "类型": "国产传媒$160#国产精品$10#精品三级$11#主播大秀$12#抖阴视频$13#国模私拍$14#颜射瞬间$15#女神学生$16#美熟少妇$17#娇妻素人$18#空姐模特$19#国产乱伦$20#AI专题$26#自慰群交$21#野合车震$22#职场同事$23#国产名人$24#网曝门事件$25#偷拍自拍$57#北京天使$119||中文字幕$9#骑兵有码$27#步兵无码$28#制服师生$50#强奸乱伦$51#人妻熟女$53#三级剧情$55#丝袜美腿$56#亚洲情色$58||欧美性爱$29#性爱音乐视频$93#MomsTeachSex$95#男同$32#女同$33#FakeTaxi$83#Barzzers$87#WowGirls$117#FamilyStrokes$116#人兽$30#人妖$31||成人漫画$60#卡通动漫$49"
      }
    },
    {
      "key": "csp_XBPQ_WakuWaku",
      "name": "🔞WakuWaku",
      "type": 3,
      "api": "csp_XBPQ",
      "searchable": 1,
      "quickSearch": 0,
      "filterable": 1,
      "ext": {
        "请求头": "User-Agent$MOBILE_UA",
        "编码": "UTF-8",
        "链接": "href=\"&&\"[替换:voddetail>>v]",
        "直接播放": "1",
        "搜索url": "https://b9t9a-61362-sz0803.wakuwakutvww3.cfd/s/?wd={wd}",
        "主页url": "https://b9t9a-61362-sz0803.wakuwakutvww3.cfd/heartbeat",
        "分类url": "https://b9t9a-61362-sz0803.wakuwakutvww3.cfd/t/{cateId}-{catePg}/",
        "分类": "国产$20#日本有码$21#传媒系列$117#探花系列$153#上头黑料$155#令人上头$179#小清新$159#欧美$23#伦理$25#另类$41#",
        "类型": "国产精品$26#国产自拍$29#国产剧情$27#国产偷拍$30#国产女奴$81#国产主播$35#国模私拍$85||空||空||空||空||空||空||空||空||空||空||空"
      }
    },
    {
      "key": "细胞网资源",
      "name": "🔞细胞网资源",
      "type": 1,
      "api": "https://www.xxibaozyw.com/api.php/provide/vod/?ac=list",
      "searchable": 1,
      "quickSearch": 1
    },
    {
      "key": "csp_sssp",
      "name": "🔞傻傻视频",
      "type": 3,
      "api": "csp_XBPQ",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "jar": "https://gitee.com/rrzt188/home/raw/master/jar/o251109.jar",
      "ext": {
        "作者": "此人已黑化",
        "站名": "",
        "请求头": "User-Agent@Mozilla/5.0(WindowsNT10.0；；Win64；；x64)AppleWebKit/537.36(KHTML,likeGecko)Chrome/126.0.0.0Safari/537.36&&Cookie@_ga=GA1.1.1198337461.1757273068；；_ym_uid=1757273068362918472；；_ym_d=1757273068；；_ym_isad=2；；PHPSESSID=c23rigu9uj4kr27dlobne88j91；；_csrf=469db4f38b3a70a515ac5967115b7e0a4b592458372067b70f96618e897b88c7a%3A2%3A%7Bi%3A0%3Bs%3A5%3A%22_csrf%22%3Bi%3A1%3Bs%3A32%3A%22e_0DsNIn--zXAQmmP0i7QzQMyQctXRN6%22%3B%7D；；fpestid=NnqGltLvBsrE6SZgxpSjVICXZdiHOHHcxvBBfZBWKAsi3nd1zZKppL8j0VEU1cJcZqqtNQ；；_ga_6YT24FH6WH=GS2.1.s1757273067$o1$g1$t1757274581$j29$l0$h0&&Accept@text/html,application/xhtml+xml,application/xml；；q=0.9,image/avif,image/webp,image/apng,*/*；；q=0.8,application/signed-exchange；；v=b3；；q=0.7&&Accept-Language@zh-CN,zh；；q=0.9",
        "编码": "UTF-8",
        "图片代理": "0",
        "主页url": "https://www.shluekj.cn",
        "首页": "120",
        "起始页": "1",
        "分类url": "https://www.shluekj.cn/cat/{cateId}?page={catePg};;mrcd0",
        "分类": "国产自拍$263#中文字幕$48#日本无码$270#国产精品$249#强奸乱伦$13#日本有码$269#国产情色$119#欧美精品$260#制服诱惑$92#站长推荐$625#亚洲有码$105#萝莉少女$103#无字幕视$633#美女主播$264#最多观看$627#AV明星$401#成人动漫$274#自拍视频$98#无码专区$254#日韩无码$259#有码精品$616#抖阴视频$25#最火影片$626#巨乳美乳$93#动漫精品$86#欧美情色$265#骑兵有码$261#女优明星$438#国产主播$268#国产传媒$390#卡通动漫$130#女同性恋$115#亚洲情色$22#网红主播$88#偷拍自拍$278#亚洲无码$64#伦理三级$367#抖阴短片$514#欧美性爱$52#童颜巨乳$125#网曝门事$58#精品推荐$140#美乳巨乳$111#91探花$455#制服丝袜$248#无码典藏$632#国产视频$304#欧美极品$266#动漫卡通$149#激情动漫$453#AV解说$392#三级伦理$84#SWAG$452#性感人妻$425#日韩精品$275#国产乱伦$252#名优中字$37#大秀视频$89#邻家人妻$273#麻豆传媒$416#欧美-高$658#人妻熟女$23#熟女人妻$267#SM调教$375#绝美少女$109#主播网红$586#映画传媒$395#探花系列$433#Cosp$418#步兵无码$288#巨乳系列$99#女同性爱$132#国产裸聊$521#激情口交$134#多人群交$129#欧美专区$531#高清无码$280#网红头条$437#福利姬视$27#丝袜OL$424#黑丝诱惑$454#国产探花$482#调教中文$16#人妻系列$101#日本片商$403#国产-主$649#巨乳中文$292#乱伦中文$290#长腿丝袜$138#口交视频$110#日本素人$393#人妻中文$289#明星换脸$69#国产盗摄$522#传媒原创$370#欧美系列$131#高潮喷吹$96#群交淫乱$520#制服中文$291#韩国-主$653#VR视角$451#金发幼齿$262#日本精品$467#主播直播$303#国产色情$460#出轨中文$19#精品短视$36#独家DM$97#淫乱学生$583#空姐模特$5#网爆黑料$440#教师学生$128#伦理片视$644#主播秀色$417#传媒自拍$639#其他片商$536#传媒-糖$655#剧情片视$697#欧美激情$328#无码中文$293#口交颜射$374#禁漫视频$643#HEY诱$123#网曝黑料$483#SM重味$106#韩国伦理$44#传媒剧情$512#嫖妓全过$584#韩国明星$54#探花约炮$511#开心鬼传$506#偷拍偷窥$515#自慰群交$33#国模私拍$31#女神学生$250#素人自拍$419#女优系列$471#乱伦毁三$582#HEYZ$124#欧美无码$246#美熟少妇$8#主播诱惑$510#动漫肉番$315#网曝吃瓜$513#极骚萝莉$142#自慰系列$100#娇妻素人$15#燃烧荷尔$588#91大神$314#角色扮演$221#绿帽淫妻$524#职场同事$6#狼友探花$201#素人搭讪$450#口爆颜射$369#换脸明星$516#网红流出$457#日本女优$432#日本-中$657#国产名人$251#剧情介绍$415#AI换脸$357#主播大秀$253#人妖系列$477#恋腿狂魔$468#动漫-黄$674#韩国主播$158#日本-高$666#欺辱凌辱$466#日本-无$668#国产-自$664#国产大制$585#麻豆视频$490#抖音视频$441#东南亚A$472#剧情故事$587#三级自慰$143#黑料吃瓜$641#视频伦理$148#野合车震$24#网曝视频$547#强奸中文$30#日韩主播$317#伦理影片$120#国产-探$660#日本伦理$45#重口激情$518#国产伦理$285#日本-一$651#华语AV$642#女仆系列$402#3P合辑$126#学生校园$665#闷骚护士$469#台湾辣妹$461#唯美港姐$464#传媒-麻$650#韩国御姐$459#颜射系列$136#高清名优$394#风情旗袍$458#AV明星$439#重咸口味$144#多人多P$470#瑜伽裤视$410#喜剧片视$698#传媒-其$652#野外露出$456#可爱学生$465#国产-吃$682#精品动漫$534#岛国群交$391#日本-素$717#剧情动漫$517#三级片视$548#国产丝袜$629#香港伦理$61#SM重口$243#东南亚情$426#探花嫖娼$631#成人头条$499#三级字幕$442#制服师生$272#兽耳系列$463#动作片视$702#乐播传媒$495#古装扮演$462#美颜巨乳$378#精品素人$532#乌鸦传媒$498#国产人妻$628#口交潮吹$215#天美传媒$501#糖心Vl$503#虚拟VR$523#mini$500#蜜桃传媒$494#岛国素人$372#激情中字$598#丝袜美腿$169#动漫-里$648#首次亮相$135#韩国精品$55#91系列$429#黑料不打$581#星空传媒$497#多P3$423#童真萝莉$408#恋腿癖视$422#大象传媒$496#精东影业$504#凌辱束缚$421#热门大瓜$677#乱伦中出$645#媚黑母狗$589#3D动漫$591#韩国极品$57#日本乱伦$530#国产SM$630#女优合集$525#同性同志$152#主播自拍$208#贫乳小奶$436#翘臀美尻$434#韩美眉主$59#欧美视频$232#91制片$493#传媒出品$474#P站原创$62#韩国自拍$159#记录片视$699#骚货护士$420#国产直播$209#性感港姐$413#野外系列$407#同性女优$398#惊悚片视$701#台湾色情$412#学生中出$414#性感旗袍$406#高丽棒子$443#无码破解$70#吃瓜爆料$576#萝莉社视$508#名优写真$40#女同口交$595#兔子先生$505#乱伦背德$399#兽耳作品$427#及膝袜视$409#男同性恋$473#TS人妖$545#韩国唯美$56#人兽性交$141#杏吧原创$507#岛国女优$371#淫娃自慰$711#人妖视频$147#非亚洲视$50#国产-网$679#日本AV$171#重口调教$373#VR有码$18#性视界视$509#悬疑片视$706#百万三区$721#名优综艺$60#皇家华人$492#传媒-9$687#其他亚洲$287#国产女奴$71#明星淫梦$163#恐怖片视$700#传媒-蜜$661#极品媚黑$519#韩国直播$715#爱情片视$704#传媒-S$663#国产女王$72#日韩伦理$150#AI合成$400#科幻片视$710#传媒-扣$684#星空无限$533#监控摄像$592#成人综艺$593#国产-台$676#同人动漫$596#传媒-天$673#精选独家$435#性世界视$537#玩偶姐姐$502#VR无码$34#SM虐待$669#传媒-星$672#女同人妖$428#传媒-精$670#传媒-果$671#欧美-中$654#果冻传媒$535#SA国际$538#精选口爆$151#杏吧传媒$541#Psyc$491#香港三级$529#JVID$540#传媒-性$686#奇幻片视$708#黑人洋屌$647#三级剧情$276#欧美刺激$634#扣扣传媒$539#少女破处$557",
        "二次截取": "",
        "数组": "class=\"card&&</div",
        "标题": "alt=\"&&\"",
        "图片": "src=\"&&\"",
        "副标题": "",
        "链接": "href=\"&&\"",
        "线路二次截取": "",
        "直接播放": "1",
        "播放请求头": "",
        "嗅探词": ".mp4#.m3u8",
        "过滤词": "",
        "跳转播放链接": "varplayer_*url\":\"&&\"",
        "跳转解析": "",
        "搜索请求头": "手机",
        "搜索url": "https://www.shluekj.cn/q/{wd}?category_id=263&page={pg}",
        "搜索模式": "1",
        "搜索后缀": "",
        "搜索二次截取": ""
      }
    },
    {
      "key": "小姨子",
      "name": "🔞小姨子",
      "type": 3,
      "api": "csp_XBPQ",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "jar": "https://gitee.com/rrzt188/home/raw/master/jar/o251109.jar",
      "ext": {
        "播放数组": "play-list\"&&</div",
        "链接": "https://thchp.top/index.php/vod/play/id/+href=\"/index.php/vod/detail/id/&&.html\"+/sid/1/nid/1.html",
        "直接播放": "1",
        "分类url": "https://thchp.top/index.php/vod/type/id/{cateId}/page/{catePg}.html",
        "分类": "国产视频$1#日制服诱惑$6#中文字幕$2#网曝黑料$7#色国产主播$3#日本无码$8#激情动漫$4#伦理三级$5#国产传媒$13#抖阴视频$14#强奸伦理$15#欧美无码$9#韩国主播$16#少女萝莉$10#SM调教$11#网红头条$12"
      }
    },
    {
      "key": "xrbsp",
      "name": "🔞想日屄视频",
      "type": 0,
      "api": "https://www.xrbsp.com/api/xml.php",
      "quickSearch": 1,
      "searchable": 1,
      "filterable": 1
    },
    {
      "key": "直转点",
      "name": "🔞㊙️点播",
      "type": 3,
      "api": "https://gh-proxy.com/https://github.com/zhangfdzr/se/blob/9b601c0c3e9fea37595fce224c90a22a2579034e/js/apiv3425直转点.js",
      "ext": "https://gh-proxy.com/https://github.com/zhangfdzr/se/blob/9b601c0c3e9fea37595fce224c90a22a2579034e/js/直转点.txt"
    },
    {
      "key": "drpyS_草榴社区[密]",
      "name": "🔞草榴社区[密](DS)",
      "type": 4,
      "api": "http://drpy.mxlgsl.cn/api/草榴社区[密]",
      "searchable": 2,
      "filterable": 0,
      "quickSearch": 0,
      "ext": ""
    },
    {
      "key": "csp_XYQHiker_xvideos",
      "name": "🔞Xvideos(XYQHiker)",
      "type": 3,
      "api": "csp_XYQHiker",
      "searchable": 1,
      "quickSearch": 0,
      "filterable": 0,
      "ext": "https://gh-proxy.com/raw.githubusercontent.com/softttfc/sourcecollect/master/yinshiyuan18/tv/XYQHiker/xvideos.json",
      "style": {
        "type": "rect",
        "ratio": 1.6
      }
    },
    {
      "key": "csp_XYQHiker_pornhub",
      "name": "🔞Pornhub(XYQHiker)",
      "type": 3,
      "api": "csp_XYQHiker",
      "searchable": 1,
      "quickSearch": 0,
      "filterable": 0,
      "ext": "https://gh-proxy.com/raw.githubusercontent.com/softttfc/sourcecollect/master/yinshiyuan18/tv/XYQHiker/pornhub.json",
      "style": {
        "type": "rect",
        "ratio": 1.6
      }
    },
    {
      "key": "csp_XYQHiker_日日撸",
      "name": "🔞日日撸(XYQHiker)",
      "type": 3,
      "api": "csp_XYQHiker",
      "searchable": 1,
      "quickSearch": 0,
      "filterable": 0,
      "ext": "https://gh-proxy.com/raw.githubusercontent.com/softttfc/sourcecollect/master/yinshiyuan18/tv/XYQHiker/日日撸.json",
      "style": {
        "type": "rect",
        "ratio": 1.6
      }
    },
    {
      "key": "csp_XYQHiker_91吃瓜网",
      "name": "🔞91吃瓜网(XYQHiker)",
      "type": 3,
      "api": "csp_XYQHiker",
      "searchable": 1,
      "quickSearch": 0,
      "filterable": 0,
      "ext": "https://gh-proxy.com/raw.githubusercontent.com/softttfc/sourcecollect/master/yinshiyuan18/tv/XYQHiker/91吃瓜网.json",
      "style": {
        "type": "rect",
        "ratio": 1.8
      }
    },
    {
      "key": "csp_XYQHiker_小丑撸",
      "name": "🔞小丑🤡撸(XYQHiker)",
      "type": 3,
      "api": "csp_XYQHiker",
      "searchable": 1,
      "quickSearch": 0,
      "filterable": 0,
      "ext": "https://gh-proxy.com/raw.githubusercontent.com/softttfc/sourcecollect/master/yinshiyuan18/tv/XYQHiker/小丑撸.json",
      "style": {
        "type": "rect",
        "ratio": 1.6
      }
    },
    {
      "key": "XMVideo-公子",
      "name": "公子",
      "type": 3,
      "api": "csp_XMVideo",
      "jar": "https://gh-proxy.com/https://github.com/666tv/69/blob/main/jar/182.jar",
      "searchable": 1,
      "filterable": 1
    },
    {
      "key": "红桃-公子",
      "name": "🔞红桃",
      "type": 1,
      "api": "https://apidanaizi.com/api.php/provide/vod/",
      "searchable": 1,
      "changeable": 1
    },
    {
      "key": "高清xxxx黑料-公子",
      "name": "🔞51黑料",
      "type": 3,
      "api": "csp_XBPQ",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "ext": {
        "发布地址": "https://www.51heiliaofulishe.com",
        "主页url": "https://www.51heiliaofulishe.com/label/sort999?ck=",
        "数组": "class=\"item-box\">&&</a",
        "图片": "src=\"&&\"",
        "副标题": "<!--<small>&&</small>-->",
        "简介": "description\"content=\"&&|全站免费",
        "链接": "https://www.51heiliaofulishe.com/v/+href=\"/voddetail/&&/\"+/",
        "搜索模式": "1",
        "搜索url": "https://www.51heiliaofulishe.com/s/page/{pg}/wd/{wd}/",
        "分类数组": "<a&&/a",
        "分类标题": ">&&<",
        "分类ID": "/t/&&/",
        "分类url": "https://www.51heiliaofulishe.com/t/{cateId}-{catePg}/;;z"
      }
    },
    {
      "key": "乱伦群视频-公子",
      "name": "🔞乱伦群视频",
      "type": 3,
      "api": "csp_XBPQ",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "ext": {
        "发布地址": "https://luanlunqun.cc/",
        "主页url": "https://web.llq4.xyz/llq",
        "数组": "stui-vodlist__thumblazyload&&</a",
        "图片": "data-original=\"&&\"",
        "标题": "title=\"&&\"",
        "副标题": "text-right\">&&</span>",
        "简介": "description\"content=\"&&在线",
        "链接": "href=\"&&\"",
        "跳转播放链接": "varplayer_*url\":\"&&\"",
        "搜索模式": "1",
        "搜索url": "https://web.llq4.xyz/llq/index.php/vod/search/page/{pg}/wd/{wd}.html",
        "分类二次截取": "<!--分类列表-->&&<!--end分类列表-->",
        "分类数组": "<a&&</a",
        "分类标题": ">&&</a[不包含:更多]",
        "分类ID": "/llq/index.php/vod/*/id/&&.html",
        "分类url": "https://web.llq4.xyz/llq/index.php/vod/type/id/{cateId}/page/{catePg}.html;;z"
      }
    },
    {
      "key": "黄色仓库",
      "name": "🔞黄色仓库[采集]",
      "type": 1,
      "api": "https://hsckzy888.com/api.php/provide/vod/",
      "categories": [
        "网红主播",
        "国产传媒",
        "探花系列",
        "人妻熟女",
        "日本无码",
        "美乳巨乳",
        "强制侵犯",
        "制服诱惑",
        "绝色佳人",
        "风俗泡泡浴",
        "家庭乱伦",
        "AV解说",
        "三级电影",
        "少女萝莉",
        "SM调教",
        "绝顶潮吹",
        "魔镜系列",
        "时间停止",
        "催眠洗脑",
        "漫改系列",
        "电车痴汉",
        "淫欲痴女",
        "AI换脸",
        "网爆门",
        "TS专区",
        "女性向系列",
        "女同性恋",
        "男同性恋",
        "欧美精品",
        "国产自拍",
        "日本动漫",
        "3D动漫",
        "韩国主播",
        "泰国风情",
        "OnlyFans"
      ]
    },
    {
      "key": "*大地资源",
      "name": "🏆大地资源",
      "type": 0,
      "api": "https://dadiapi.com/api.php",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 0
    },
    {
      "key": "*AIvin",
      "name": "🔞AIvin",
      "type": 0,
      "api": "http://lbapiby.com/api.php/provide/vod/at/xml"
    },
    {
      "key": "香奶儿",
      "name": "🔞香奶儿",
      "type": 0,
      "api": "https://www.gdlsp.com/api/xml.php",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1
    },
    {
      "key": "yybf-公子",
      "name": "🔞一夜抱妇",
      "type": 3,
      "api": "csp_XBPQ",
      "jar": "https://gitee.com/rrzt188/home/raw/master/jar/CFlLnSbJ250211",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "ext": {
        "主页url": "https://icl.yybf2.lat/cn/home/web/",
        "数组": "",
        "直接播放": "1",
        "图片": "data-original=\"&&\"",
        "标题": "title=\"&&\"",
        "副标题": "❤️💞",
        "链接": "href=\"&&\"[替换:detail>>play#.html>>/sid/1/nid/1.html]",
        "搜索模式": "1",
        "搜索url": "https://icl.yybf2.lat/cn/home/web/index.php/vod/search/page/{pg}/wd/{wd}.html",
        "分类url": "https://icl.yybf2.lat/cn/home/web/index.php/vod/type/id/{cateId}/page/{catePg}.html",
        "分类": "绝美少女&激情口交&亚洲日韩&人妖激情&重咸口味&国产专区&日韩专区&欧美专区&卡通动漫&三级伦理",
        "分类值": "20&21&22&23&24&25&26&27&28&29"
      }
    },
    {
      "key": "laosebizy.com-高天流云9918",
      "name": "💕老色逼(直连)",
      "type": 1,
      "api": "https://apilsbzy1.com/api.php/provide/vod/?ac=list",
      "searchable": 1,
      "filterable": 1
    },
    {
      "key": "我爱AV",
      "name": "🔞我爱av",
      "type": 3,
      "api": "csp_XBPQ",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "ext": "https://gh-proxy.org/https://github.com/666tv/69/blob/main/mov/json/%E6%88%91%E7%88%B1AV.json"
    },
    {
      "key": "香奶儿资源",
      "name": "🔞香奶儿资源",
      "type": 0,
      "api": "https://www.gdlsp.com/api/xml.php",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1
    },
    {
      "key": "semaozy.com-高天流云9918",
      "name": "💕色猫(直连)",
      "type": 1,
      "api": "https://caiji.semaozy.net/inc/apijson_vod.php",
      "playurl": "https://jiexi.semaozy.cc/m3u8/?url=",
      "searchable": 1,
      "filterable": 1
    },
    {
      "key": "laosebizy.com-高天流云9918",
      "name": "💕老色逼(直连)",
      "type": 1,
      "api": "https://apilsbzy1.com/api.php/provide/vod/?ac=list",
      "searchable": 1,
      "filterable": 1
    },
    {
      "key": "喇叭",
      "name": "💕喇叭(直连)",
      "type": 0,
      "style": {
        "type": "rect",
        "ratio": 1.485
      },
      "api": "http://lbapiby.com/api.php/provide/vod/at/xml",
      "searchable": 1
    },
    {
      "key": "大地av",
      "name": "🔞大地AV",
      "type": 0,
      "api": "https://dadiapi.com/apple_m3u8.php",
      "playUrl": "https://play.dadiapi.com/watch?url=",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 0
    },
    {
      "key": "didizy.com-高天流云9918",
      "name": "🔞滴滴",
      "type": 1,
      "api": "https://api.ddapi.cc/api.php/provide/vod/?ac=list",
      "searchable": 1,
      "filterable": 1
    },
    {
      "key": "gdlsp",
      "name": "🔞老色胚",
      "type": 0,
      "api": "https://www.gdlsp.com/api/xml.php"
    },
    {
      "key": "csp_Live2Vod_2",
      "name": "┃网络🍓电视┃",
      "type": 3,
      "api": "https://gh-proxy.org/https://raw.githubusercontent.com/aa123jg/tvbox-FL/main/wyykFL/lib/直播vod.js",
      "jar": "https://gh-proxy.org/https://raw.githubusercontent.com/aa123jg/tvbox-FL/main/wyykFL/jars/candymuj.jar",
      "searchable": 0,
      "quickSearch": 0,
      "filterable": 0,
      "ext": "https://gh-proxy.org/https://raw.githubusercontent.com/aa123jg/tvbox-FL/main/wyykFL/lib/直播.json"
    },
    {
      "key": "WO❤AV",
      "name": "WO❤AV",
      "type": 3,
      "api": "csp_XBPQ",
      "ext": {
        "副标题": "播放+次数:&&</p>",
        "分类url": "https://vip.woaav.online:13097/vodtype/{cateId}-{catePg}.html",
        "分类数组": "<a&&/a>",
        "分类标题": ">&&<",
        "分类ID": "vodtype/&&.html"
      }
    },
    {
      "key": "A片风云",
      "name": "A片风云",
      "type": 3,
      "jar": "https://gh-proxy.org/https://raw.githubusercontent.com/rrzt/home/master/jar/XBPQ18.jar",
      "api": "csp_XBPQ",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "ext": {
        "发布地址": "ap.apfy.cc/ap/",
        "主页url": "https://ap.apfy.buzz/ap/",
        "数组": "stui-vodlist__thumblazyload&&</a",
        "图片": "data-original=\"&&\"",
        "标题": "title=\"&&\"",
        "副标题": "text-right\">&&</span>",
        "简介": "description\"content=\"&&在线",
        "链接": "href=\"&&\"",
        "跳转播放链接": "varplayer_*\"url\":\"&&\"",
        "搜索模式": "1",
        "搜索url": "https://ap.apfy.buzz/ap/index.php/vod/search/page/{pg}/wd/{wd}.html",
        "分类二次截取": "<!--分类列表-->&&<!--end分类列表-->",
        "分类数组": "<a&&/a>",
        "分类标题": ">&&</a[不包含:更多]",
        "分类ID": "/ap/index.php/vod/*/id/&&.html",
        "页面代理": "127.0.0.1:10072",
        "分类url": "https://ap.apfy.buzz/ap/index.php/vod/type/id/{cateId}/page/{catePg}.html;;z"
      }
    },
    {
      "key": "SOAV",
      "name": "🔞SOAV",
      "type": 3,
      "api": "csp_XBPQ",
      "jar": "https://gh-proxy.org/https://raw.githubusercontent.com/rrzt/home/master/jar/XBPQ18.jar",
      "style": {
        "type": "rect",
        "ratio": 1.5
      },
      "ext": {
        "主页url": "https://www.wantav.co/",
        "搜索url": "https://777080.xyz/?s={wd}",
        "数组": "data-video-uid=&&</div>",
        "图片": "data-src=\"&&\"",
        "页面代理": "127.0.0.1:10072",
        "标题": "alt=\"&&\"",
        "副标题": "</i>&&</span>",
        "链接": "href=\"&&\"",
        "简介": "⚠️少看点，再看你就废了！！！",
        "分类url": "https://777080.xyz/category/{cateId}/page/{catePg}/;;z",
        "分类": "國產精選$國產精選#探花約炮$探花約炮#日韓影片$日韓影片#無碼素人$無碼素人#歐美專區$歐美專區#中字動漫$中字動漫"
      }
    },
    {
      "key": "高清SEX国产",
      "name": "高清SEX国产",
      "type": 3,
      "jar": "https://gh-proxy.org/https://raw.githubusercontent.com/rrzt/home/master/jar/XBPQ18.jar",
      "api": "csp_XBPQ",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "ext": {
        "主页url": "https://boats-sail-smoothly.sexav1qqq111.xyz/ssss",
        "数组": "class=\"item-box&&</a",
        "图片": "src=\"&&\"",
        "标题": "title=\"&&\"",
        "副标题": "<small>&&</small",
        "简介": "description\"content=\"&&|",
        "链接": "href=\"&&\"[替换:voddetail>>v]",
        "跳转播放链接": "urlDecode(varplayer_*url\":\"&&\")",
        "搜索模式": "1",
        "搜索url": "https://boats-sail-smoothly.sexav1qqq111.xyz/s/page/{pg}/wd/{wd}/",
        "分类二次截取": "",
        "分类数组": "<a&&/a",
        "分类标题": ">&&<",
        "页面代理": "127.0.0.1:10072",
        "分类ID": "href=\"/t/&&/\"",
        "分类url": "https://boats-sail-smoothly.sexav1qqq111.xyz/t/{cateId}-{catePg}/;;z"
      }
    },
    {
      "key": "Bi8TV",
      "name": "Bi8TV",
      "type": 3,
      "api": "csp_XBPQ",
      "jar": "https://gh-proxy.org/https://raw.githubusercontent.com/rrzt/home/master/jar/XBPQ18.jar",
      "style": {
        "type": "rect",
        "ratio": 1.485
      },
      "ext": {
        "主页url": "https://v3.bi888.link/",
        "页面代理": "127.0.0.1:10072",
        "直接播放": "1",
        "图片": "imgsrc=\"&&\"",
        "标题": "alt=\"&&\"",
        "链接": "href=\"&&\"",
        "分类url": "https://v3.bi888.link/vodtype/{cateId}-{catePg}.html",
        "分类": "精品推荐$20#国产精品$21#日韩精品$22#欧美精品$23#中文字幕$24#日韩无码$25#日韩有码$26#网红主播$27#卡通动漫$28#探花系列$29#SM重味$30#自拍偷拍$31#强奸乱伦$32#口交视频$33#自慰系列$34#教师学生$35#3P合辑$36#巨乳系列$37#颜射系列$38#制服诱惑$39#萝莉少女$40#人兽之恋$41#人妻熟女$42#女同性恋$43#稀缺资源$45#三级伦理$44#空姐模特$48#国产盗摄$49#人妖系列$50#虚拟VR$51"
      }
    },
    {
      "key": "色播",
      "name": "📛TH┃直播",
      "type": 3,
      "api": "https://gitee.com/lyun_1_0/tb/raw/master/TS/色播.js",
      "searchable": 1,
      "changeable": 0
    },
    {
      "key": "pornhub.llc",
      "name": "撸铁🥥直播",
      "type": 3,
      "jar": "https://d.kstore.dev/download/12194/自用/BPQ.jar",
      "api": "csp_XBPQ",
      "ext": {
        "数组": "p:.js-pop||Categories--p:.relativeWrapper||Channels--p:.positionRelative",
        "标题": "p:img->alt",
        "图片": "p:img->src",
        "副标题": "||Categories--p:span.videoCount->text",
        "链接": "p:->href||Categories--p:->href+&page={catePg}||Channels--p:a->href+/videos?page={catePg}",
        "二级目录": "Channels|folder-0-0-H||Categories|folder-0-0-H",
        "二级ID": "",
        "特殊分类链接": "Channels$https://www.pornhub.llc/{cateId}#Categories$https://www.pornhub.llc/{cateId}",
        "线路数组": "",
        "线路标题": "👉VIP",
        "播放数组": "mediaDefinitions\":[&&]",
        "播放列表": "{&&},",
        "播放标题": "height\":&&,",
        "播放链接": "videoUrl\":\"&&\"",
        "分类": "Channels$channels#Categories$categories#18-25$categories/teen#FeaturedPornVideos$video#RecommendedVideos$recommended#Women$popularwithwomen#Hentai$categories/hentai#",
        "分类url": "https://www.pornhub.llc/{cateId}?page={catePg}",
        "搜索url": "https://www.pornhub.llc/video/search?search={wd}&page={pg}",
        "搜索模式": "1"
      }
    },
    {
      "key": "直播平台二级",
      "name": "撸铁🥥直播",
      "type": 3,
      "jar": "https://d.kstore.dev/download/12194/自用/BPQ.jar",
      "api": "csp_XBPQ",
      "ext": {
        "请求头": "User-Agent$Mozilla/5.0(Linux;Android10;ELE-AL00Build/HUAWEIELE-AL00;wv)AppleWebKit/537.36(KHTML,likeGecko)Version/4.0Chrome/114.0.5735.196MobileSafari/537.36#referer$https://live.suancaihu.eu.org/?p=ghs&t=1779284918",
        "编码": "UTF-8",
        "数组": "j:data||全部--j:data",
        "标题": "j:title||全部--j:name",
        "图片": "j:img||全部--https://live.suancaihu.eu.org/api/image/https%3A%2F%2Fo1pcmuetsk.hxddczl.com%2F7701%2Flive%2Fimages%2F1ddd4420addf26d3a3c5f9d3d9052015",
        "副标题": "j:platform||全部--j:code",
        "链接": "j:address||全部--https://live.suancaihu.eu.org/api/streamers/+j:code+?page={catePg}&pageSize=20",
        "二级目录": "全部|folder-0-0-H",
        "二级ID": "",
        "特殊分类链接": "全部$https://live.suancaihu.eu.org/api/{cateId}",
        "分类": "全部$platforms#卡哇依$streamers/kawayi#",
        "分类url": "https://live.suancaihu.eu.org/api/{cateId}?page={catePg}&pageSize=20;;z"
      }
    },
    {
      "key": "萝莉酒吧",
      "name": "撸铁🥥萝莉霎",
      "type": 3,
      "jar": "https://d.kstore.dev/download/12194/自用/BPQ.jar",
      "api": "csp_XBPQ",
      "ext": "http://150.158.52.248/tgyg/json/萝莉酒吧.json"
    },
    {
      "key": "😍V-HUB",
      "name": "撸铁🥥唐三藏",
      "type": 3,
      "jar": "https://d.kstore.dev/download/12194/自用/BPQ.jar",
      "api": "csp_XBPQ",
      "ext": {
        "请求头": "User-Agent$Mozilla/5.0(Linux;Android10;ELE-AL00Build/HUAWEIELE-AL00;wv)AppleWebKit/537.36(KHTML,likeGecko)Version/4.0Chrome/114.0.5735.196MobileSafari/537.36",
        "编码": "UTF-8",
        "二次截取": "&&[替换:\\[>>{data:\\[#\\]>>\\]}#AVOTC资源网——>>]",
        "数组": "j:data",
        "标题": "j:title",
        "副标题": "🌲+j:time",
        "图片": "j:img",
        "链接": "j:url",
        "线路数组": "quality-btn&&</button>",
        "线路标题": ">&&<",
        "跳转播放链接": "j:hls",
        "搜索模式": "1",
        "搜索url": "https://hsex.cfd/search.htm?search={wd}",
        "分类": "阿拉伯$Arab-159#成熟$Mature-38#出轨背叛$Cuckold-237#调教$Femdom-235#肛交$Anal-12#褐发$Brunette-25#黑人$Black_Woman-30#红发$Redhead-31#家庭乱搞$Fucked_Up_Family-81#金发$Blonde-20#巨屌$Big_Cock-34#巨乳$Big_Tits-23#巨臀$Big_Ass-24#口交$Blowjob-15#拉丁裔$Latina-16#辣妈$Milf-19#裂开$Gapes-167#美臀$Ass-14#女同$Lesbian-26#胖女$bbw-51#喷出$Squirting-56#拳交$Fisting-165#群交$Gangbang-69#少女$Teen-13#射颜$Cumshot-18#摄像头$Cam_Porn-58#双性恋$Bi_Sexual-62#丝袜$Stockings-28#涂油$Oiled-22#性感内衣$Lingerie-83#亚洲$Asian_Woman-32#业余$Amateur-65#异族$Interracial-27#印度$Indian-89#中出$Creampie-40#自慰$Solo_and_Masturbation-33#AI$AI-239#ASMR$ASMR-229#",
        "分类url": "https://newxvideos.pages.dev/api?play=class&page={catePg}&k=&c={cateId}"
      }
    },
    {
      "key": "猪八戒p",
      "name": "撸铁🥥猪八戒",
      "type": 3,
      "api": "csp_XBPQ",
      "jar": "https://d.kstore.dev/download/12194/自用/BPQ.jar",
      "ext": {
        "数组": "p:a",
        "链接": "p:->href",
        "图片": "p:img->src",
        "标题": "p:->title",
        "副标题": "🌲+p:span->text",
        "搜索模式": "1",
        "搜索url": "https://zbj5.lol/cn/home/web/index.php/vod/search/page/{pg}/wd/{wd}.html",
        "分类": "韩国美眉$20#骑兵有码$21#日韩主播$22#国产偷拍$23#欧美激情$24#步兵无码$25#金发幼齿$26#三级伦理$27#岛国中文$28#岛国无码$29#",
        "分类url": "https://zbj5.lol/cn/home/web/index.php/vod/type/id/{cateId}/page/{catePg}.html"
      }
    },
    {
      "key": "精工厂",
      "name": "撸铁🥥精工厂",
      "type": 3,
      "api": "csp_XBPQ",
      "ext": "https://d.kstore.dev/download/12194/FL/精工厂.json"
    },
    {
      "key": "窜天猴",
      "name": "撸铁🥥窜天猴",
      "type": 3,
      "api": "csp_XBPQ",
      "ext": "https://d.kstore.dev/download/12194/FL/窜天猴.json"
    },
    {
      "key": "色花堂",
      "name": "撸铁🥥色花堂",
      "type": 3,
      "api": "csp_XBPQ",
      "ext": "https://d.kstore.dev/download/12194/FL/色花堂1.json"
    },
    {
      "key": "七色谷",
      "name": "撸铁🥥七色谷",
      "type": 3,
      "api": "csp_XBPQ",
      "ext": "https://d.kstore.dev/download/12194/FL/七色谷.json"
    },
    {
      "key": "激动网",
      "name": "撸铁🥥激动网",
      "type": 3,
      "api": "csp_XBPQ",
      "ext": "https://d.kstore.dev/download/12194/FL/激动网.json"
    },
    {
      "key": "桃花浪",
      "name": "撸铁🥥桃花浪",
      "type": 3,
      "api": "csp_XBPQ",
      "ext": "https://d.kstore.dev/download/12194/FL/桃花浪.json"
    },
    {
      "key": "55视频",
      "name": "撸铁🥥55视频",
      "type": 3,
      "api": "csp_XBPQ",
      "ext": "https://d.kstore.dev/download/12194/FL/55视频.json"
    },
    {
      "key": "83视频",
      "name": "撸铁🥥83视频",
      "type": 3,
      "api": "csp_XBPQ",
      "ext": "https://d.kstore.dev/download/12194/FL/83视频.json"
    },
    {
      "key": "GDD视频",
      "name": "撸铁🥥GD视频",
      "type": 3,
      "api": "csp_XBPQ",
      "ext": "https://d.kstore.dev/download/12194/FL/GDD视频.json"
    },
    {
      "key": "18XXX",
      "name": "撸铁🥥18XXX",
      "type": 3,
      "api": "csp_XBPQ",
      "ext": "https://d.kstore.dev/download/12194/FL/18XXX.json"
    },
    {
      "key": "Free",
      "name": "撸铁🥥Free",
      "type": 3,
      "api": "csp_XBPQ",
      "ext": "https://d.kstore.dev/download/12194/FL/Free.json"
    },
    {
      "key": "一个纯粹的x站",
      "name": "撸铁🥥xx站",
      "type": 3,
      "api": "csp_XBPQ",
      "ext": "https://d.kstore.dev/download/12194/FL/一个纯粹的x站.json"
    },
    {
      "key": "高端外泄",
      "name": "撸铁🥥外泄",
      "type": 3,
      "api": "csp_XBPQ",
      "ext": "https://d.kstore.dev/download/12194/FL/高端外泄.json"
    },
    {
      "key": "成鸡思汉",
      "name": "撸铁🥥思汉",
      "type": 3,
      "api": "csp_XBPQ",
      "ext": "https://d.kstore.dev/download/12194/FL/成鸡思汉.json"
    },
    {
      "key": "野鸡🐔TV",
      "name": "撸铁🥥野鸡",
      "type": 3,
      "api": "csp_XBPQ",
      "ext": "https://d.kstore.dev/download/12194/FL/野鸡TV.json"
    },
    {
      "key": "自排偷拍",
      "name": "撸铁🥥偷拍",
      "type": 3,
      "api": "csp_XBPQ",
      "ext": "https://d.kstore.dev/download/12194/FL/自排偷拍.json"
    },
    {
      "key": "桃花",
      "name": "撸铁🥥桃花",
      "type": 3,
      "api": "csp_XBPQ",
      "ext": "https://d.kstore.dev/download/12194/FL/桃花.json"
    },
    {
      "key": "樱樱女子",
      "name": "撸铁🥥女子",
      "type": 3,
      "api": "csp_XBPQ",
      "ext": "https://d.kstore.dev/download/12194/FL/樱樱女子.json"
    },
    {
      "key": "美人吹箫",
      "name": "撸铁🥥吹箫",
      "type": 3,
      "api": "csp_XBPQ",
      "ext": "https://d.kstore.dev/download/12194/FL/美人吹箫.json"
    },
    {
      "key": "公子别走",
      "name": "公子🥥别走",
      "type": 3,
      "api": "csp_XBPQ",
      "ext": "https://d.kstore.dev/download/12194/FL/公子别走.json"
    },
    {
      "key": "撸铁汉",
      "name": "金陵🥥撸铁",
      "type": 3,
      "api": "csp_XBPQ",
      "ext": "https://d.kstore.dev/download/12194/FL/金陵撸铁汉.json"
    },
    {
      "key": "超级精品",
      "name": "超级🥥精品",
      "type": 3,
      "api": "csp_XBPQ",
      "ext": "https://d.kstore.dev/download/12194/FL/超级精品.json"
    },
    {
      "key": "淘精岁月",
      "name": "淘精🥥岁月",
      "type": 3,
      "api": "csp_XBPQ",
      "jar": "https://d.kstore.dev/download/12194/自用/vip.jar",
      "ext": "https://d.kstore.dev/download/12194/FL/淘精岁月.json"
    },
    {
      "key": "溏心次元",
      "name": "撸铁🥥溏心",
      "type": 3,
      "api": "csp_XBPQ",
      "jar": "https://d.kstore.dev/download/12194/自用/vip.jar",
      "ext": "https://d.kstore.dev/download/12194/FL/溏心次元.json"
    },
    {
      "key": "csp_XYQHiker_javffm",
      "name": "撸铁🥥FFM",
      "type": 3,
      "api": "csp_XYQHiker",
      "jar": "https://d.kstore.dev/download/12194/自用/vip.jar",
      "ext": "https://d.kstore.dev/download/12194/FL/javffm.json"
    },
    {
      "key": "csp_XYQHiker_日日撸",
      "name": "撸铁🥥日撸",
      "type": 3,
      "api": "csp_XYQHiker",
      "jar": "https://d.kstore.dev/download/12194/自用/vip.jar",
      "ext": "https://d.kstore.dev/download/12194/FL/日日撸.json"
    },
    {
      "key": "csp_XYQHiker_黄色仓库la",
      "name": "撸铁🥥黄仓",
      "type": 3,
      "api": "csp_XYQHiker",
      "jar": "https://d.kstore.dev/download/12194/自用/vip.jar",
      "ext": "https://d.kstore.dev/download/12194/FL/黄色仓库啦.json"
    },
    {
      "key": "csp_XYQHiker_鲨鱼av",
      "name": "撸铁🥥鲨鱼",
      "type": 3,
      "api": "csp_XYQHiker",
      "jar": "https://d.kstore.dev/download/12194/自用/vip.jar",
      "ext": "https://d.kstore.dev/download/12194/FL/鲨鱼av.json"
    },
    {
      "key": "影片库",
      "name": "撸铁🥥影片库",
      "type": 3,
      "api": "csp_XBPQ",
      "ext": {
        "站名": "影片库lugiao.top",
        "主页url": "https://you.lugiao12.top/",
        "分类": "国产片商$42#麻豆传媒$43#兔子先生$44#蜜桃传媒$45#精东影业$46#天美传媒$47#星空无限$48#果冻传媒$49#葫芦影业$50#杏吧传媒$51#扣扣传媒$53#SA国际传媒$54#起点传媒$55#中文字幕$56#精品素人$57#高清无码$58#日本有码$59#怀旧AV$60#VR专区$61#AV解说$62#SWAG$63#国产精品$64#网曝门事件$77#国产探花$65#JVID$66#绿帽淫妻$67#国产乱伦$68#美女主播$69#明星淫梦$70#香港三级$71#性世界$73#欧美专区$83#TS人妖$84#日本乱伦$86#精品动漫$74",
        "分类url": "https://you.lugiao12.top/27wt/index.php/vod/show/by/{by}/id/{cateId}/page/{catePg}.html"
      }
    },
    {
      "key": "游击队",
      "name": "撸铁🥥游击队",
      "type": 3,
      "api": "csp_XBPQ",
      "ext": {
        "分类url": "https://bledwh.qsyjd8.yachts/cn/home/web/index.php/vod/type/{area}/id/{cateId}/page/{catePg}/{year}.html",
        "分类": "最近更新$19#亚洲情色$20#制服师生$21#卡通动漫$22#三级伦理$23#强奸乱伦$24#偷拍自拍$25#中文字幕$26#欧美性爱$27#人妻熟女$28#无码专区$29#"
      }
    },
    {
      "key": "小姨子",
      "name": "撸铁🥥小姨子",
      "type": 3,
      "api": "csp_XBPQ",
      "ext": {
        "副标题": "芸✨专属",
        "播放数组": "play-list\"&&</div",
        "链接": "https://thchp.top/index.php/vod/play/id/+href=\"/index.php/vod/detail/id/&&.html\"+/sid/1/nid/1.html",
        "直接播放": "1",
        "分类url": "https://thchp.top/index.php/vod/type/id/{cateId}/page/{catePg}.html",
        "分类": "国产视频$1#日制服诱惑$6#中文字幕$2#网曝黑料$7#色国产主播$3#日本无码$8#激情动漫$4#伦理三级$5#国产传媒$13#抖阴视频$14#强奸伦理$15#欧美无码$9#韩国主播$16#少女萝莉$10#SM调教$11#网红头条$12"
      }
    },
    {
      "key": "榨汁",
      "name": "撸铁🥥榨汁姐",
      "type": 3,
      "api": "csp_XBPQ",
      "ext": {
        "主页url": "https://u1v2w3x4.zhazhijie66.buzz/",
        "数组": "/voddetail/&&</div></div>",
        "标题": "<a*>&&</a>",
        "副标题": "色色才是第一生产力",
        "链接": "/vodplay/+&&\"+-1-1.html",
        "直接播放": "1",
        "简介": "description\"content=\"&&\"",
        "分类url": "https://u1v2w3x4.zhazhijie66.buzz/vodtype/{cateId}/page/{catePg}.html",
        "分类": "麻豆视频$21#精东影业$27#天美传媒$23#糖心Vlog$37#性视界$39#杏吧原创$31#强奸乱伦$46#国产传媒$42#日本有码$43#明星换脸$50#国产主播$48#激情动漫$49#极品媚黑$58#网红头条$60#韩国主播$62#黑料吃瓜$171#禁漫天堂$173#乱伦专区$175",
        "搜索url": "https://u1v2w3x4.zhazhijie66.buzz/vodsearch/-------------.html?wd={wd}"
      }
    },
    {
      "key": "麻豆👊",
      "name": "撸铁🥥麻豆",
      "type": 3,
      "api": "csp_XBPQ",
      "ext": {
        "发布url": "www.njav.sbs",
        "搜索url": "http://gcmd.cc/index.php/vod/search/page/{pg}/wd/{wd}.html",
        "分类": "日本视频$1#麻豆视频$2#国产视频$3",
        "分类url": "http://gcmd.cc/index.php/vod/show/class/{class}/id/{cateId}/page/{catePg}.html",
        "直接播放": "1"
      }
    },
    {
      "key": "魔法少女2",
      "name": "撸铁🥥少女",
      "type": 3,
      "api": "csp_XBPQ",
      "ext": {
        "作者": "魔法少女",
        "站名": "",
        "请求头": "User-Agent$MOBILE_UA",
        "编码": "UTF-8",
        "分类url": "https://6180130.xyz/index.php/vod/type/id/{cateId}/page/{catePg}.html",
        "分类": "国产AV$37#探花AV$43#黑料吃瓜$24#网黄UP主$40#绿帽淫妻$49#国产传媒$44#福利姬$41#字幕$39#水果π$45#主播直播$42#欧美$38#FC2$66#性爱教学$46#三级$48#动漫$47",
        "数组": "thumbnail\"&&<li",
        "标题": "多吃枸杞啊",
        "副标题": "🍵",
        "图片": "data-original=\"&&\"",
        "链接": "?v=&&\\&",
        "嗅探词": ".m3u8",
        "直接播放": 1,
        "搜索url": "https://6180130.xyz/index.php/vod/type/id/{cateId}/page/{catePg}.html"
      }
    },
    {
      "key": "222cou",
      "name": "撸铁🥥cou",
      "type": 3,
      "api": "csp_XBPQ",
      "ext": {
        "主页url": "http://224cuo.com/",
        "直接播放": "1",
        "嗅探词": "index.m3u8#.mp4#m3u8#.m3u8#/tos/#.flv#video/tos",
        "跳转播放链接": "varplayUrl=\"&&\"",
        "图片": "data-original=\"&&\"",
        "标题": "title=\"&&\"",
        "链接": "href=\"&&\"",
        "分类url": "http://224cuo.com/{cateId}/list_{catePg}.html;;RC",
        "分类": "亚洲AV$yazhouav#自拍偷拍$zipaitoupai#欧美AV$oumeiav#3D动画$3ddonghua#熟女人妻$shunvrenqi#丝袜制服$siwazhifu#主播直播$zhubozhibo#SM另类$smlinglei#亚洲性爱$yazhouxingai#偷拍自拍$toupaizipai#成人卡通$chengrenkatong#欧美性爱$oumeixingai#制服丝袜$zhifusiwa#经典三级$sanjijingdian#乱伦熟女$luanlunshunv#另类变态$lingleibiantai"
      }
    },
    {
      "key": "花都",
      "name": "撸铁🥥花都",
      "type": 3,
      "api": "csp_XBPQ",
      "ext": {
        "站名": "花都影视",
        "主页url": "https://rb.huaduys.org",
        "数组": "w-thumbimg-shadow&&/a>",
        "图片": "data-original=\"&&\"",
        "标题": "title=\"&&\"",
        "副标题": "💞",
        "链接": "href=\"&&\"[替换:voddetail>>vodplay#.html>>-1-1.html]",
        "跳转播放链接": "varplayUrl='&&'",
        "直接播放": "1",
        "嗅探词": "index.m3u8",
        "分类": "有码$1#中字有码$6#骑兵有码$7#无码$2#中字无码$8#步兵无码$9#国产$3#糖心$13#国产传媒$11#国产精品$10#欧美$4#动漫$5#中字动漫$14#3D动漫$15",
        "分类url": "/vodshow/{cateId}-----{letter}---{catePg}---.html"
      }
    },
    {
      "key": "段老师",
      "name": "撸铁🥥段老",
      "type": 3,
      "api": "csp_XBPQ",
      "ext": {
        "请求头": "User-Agent$MOBILE_UA",
        "编码": "UTF-8",
        "主页url": "https://www.duanlaoshi.cc",
        "数组": "video-card\"&&</a",
        "标题": "title\">&&<",
        "图片": "src=\"&&\"",
        "副标题": "芸✨专属+</i>&&<",
        "链接": "href=\"&&\"",
        "简介": "【友情提醒：请不要相信视频中的广告，以免上当受骗！】+description\"content=\"&&\"",
        "线路标题": "段老师专线",
        "播放数组": "constvalidUrls&&;[替换:\\[\">>表接#\",\">>接表表接#\"\\]>>接表]",
        "播放列表": "表&&表",
        "播放标题": "接&&接",
        "播放链接": "接&&接",
        "分类url": "https://www.duanlaoshi.cc/{cateId}/index_{catePg}.html[https://www.duanlaoshi.cc/{cateId}/]",
        "分类二次截取": "id=\"navbarNav&&</ul>",
        "分类数组": "<a&&/a",
        "分类标题": ">&&<[不包含:首页#标签]",
        "分类ID": "data-nav=\"&&\""
      }
    },
    {
      "key": "九九逍遥",
      "name": "撸铁🥥逍遥",
      "type": 3,
      "api": "csp_XBPQ",
      "ext": {
        "请求头": "User-Agent$MOBILE_UA",
        "编码": "UTF-8",
        "主页url": "http://www.9y9r.com/so-show/36-----------.html",
        "数组": "lazyload\"&&</a",
        "标题": "title=\"&&\"",
        "图片": "data-original=\"&&\"",
        "副标题": "芸✨专属+text-right\">&&</",
        "链接": "href=\"&&\"",
        "简介": "【友情提醒：请不要相信视频中的广告，以免上当受骗！】",
        "跳转播放链接": "varplayer_*\"url\":\"&&\"",
        "分类url": "http://www.9y9r.com/so-show/36-{cateId}-{by}---------{year}.html",
        "分类": "大陆&香港&台湾&美国&法国&英国&日本&韩国&德国&泰国&印度&意大利&西班牙&加拿大&其他"
      }
    },
    {
      "key": "csp_香蕉视频",
      "name": "撸铁🥥香蕉",
      "type": 3,
      "api": "csp_XBPQ",
      "ext": {
        "主页url": "https://www.1av.shop/vodtype/25.html",
        "播放数组": "modplay-list&&</ul",
        "跳转播放链接": "varplayer_aaaa*url\":\"&&\"",
        "链接": "href=\"&&\"",
        "标题": "alt=\"&&\"",
        "直接播放": "1",
        "分类url": "https://www.1av.shop/vodtype/{cateId}-{catePg}.html;;z",
        "分类": "国产视频$1#欧美高清$18#日韩视频$17#熟女人妻$25#国产传媒$11#精品推荐$16#网曝私密$2#三级电影$21"
      }
    },
    {
      "key": "sehuatang",
      "name": "撸铁🥥花堂",
      "type": 3,
      "api": "csp_XBPQ",
      "ext": {
        "数组": "<divclass=\"img-boxcover-md\">&&</h6>",
        "图片": "data-original=\"&&\"",
        "标题": "<h6class=\"title\">&&</a>",
        "链接": "href=\"&&\"",
        "副标题": "芸✨-+<divclass=\"ribbon-top-left\">&&</span>",
        "线路数组": "<divclass=\"itemline\">&&</div>[排序:线路一>线路二>线路三]",
        "线路标题": ">&&</a>",
        "播放数组": "<divclass=\"itemline\">&&</div>",
        "影片类型": "<pclass=\"sub-title\"&&</p>",
        "简介": "<divclass=\"header-left\">&&</div>",
        "播放列表": "<a&&/a>",
        "播放标题": ">&&<",
        "播放链接": "href=\"&&\"",
        "分类": "国产精品$1#日韩亚洲$2#自拍偷拍$15#欧美激情$3#主播视频$16#中文字幕$4#日韩无码$11#动漫成人$14#推荐视频$5#同性人妖$6#欧美大片$7#原创国产$8#制服淫穴$9#换脸AI区$10#三级综艺$12#次元动漫$13",
        "分类url": "https://1gkka.com/typegaokk/{cateId}_{catePg}.html[https://1gkka.com/typegaokk/{cateId}.html",
        "搜索url": "https://1gkka.com/vodsearch/{wd}----------{pg}---.html"
      }
    },
    {
      "key": "csp_黑料福利社",
      "name": "撸铁🥥黑料",
      "type": 3,
      "api": "csp_XBPQ",
      "ext": {
        "发布地址": "https://www.51heiliaofulishe.com",
        "主页url": "https://www.51heiliaofulishe.com/label/sort999?ck=",
        "数组": "class=\"item-box\">&&</a",
        "图片": "src=\"&&\"",
        "副标题": "芸✨-+<!--<small>&&</small>-->",
        "简介": "description\"content=\"&&|全站免费",
        "链接": "https://www.51heiliaofulishe.com/v/+href=\"/voddetail/&&/\"+/",
        "搜索模式": "1",
        "搜索url": "https://www.51heiliaofulishe.com/s/page/{pg}/wd/{wd}/",
        "分类数组": "<a&&/a",
        "分类标题": ">&&<",
        "分类ID": "/t/&&/",
        "分类url": "https://www.51heiliaofulishe.com/t/{cateId}-{catePg}/;;z"
      }
    },
    {
      "key": "11影網",
      "name": "撸铁🥥112vv",
      "type": 3,
      "api": "csp_XBPQ",
      "ext": {
        "主页url": "https://www.112vv.me/vodtype/26.html",
        "播放数组": "modplay-list&&</ul",
        "跳转播放链接": "varplayer_aaaa*url\":\"&&\"",
        "链接": "href=\"&&\"",
        "标题": "alt=\"&&\"",
        "直接播放": "1",
        "分类url": "https://www.112vv.me/vodtype/{cateId}-{catePg}.html;;z",
        "分类": "国产视频$6#欧美高清$24#日韩视频$23#熟女人妻$32#国产传媒$12#亚洲专区$22#中文字幕$25#三级电影$26#高清名优$38#日本素人$37#少女萝莉$31#强奸乱伦$29#制服丝袜$30#童颜巨乳$28"
      }
    },
    {
      "key": "jap影網",
      "name": "撸铁🥥6av",
      "type": 3,
      "api": "csp_XBPQ",
      "ext": {
        "主页url": "https://www.1av.shop/vodtype/25.html",
        "播放数组": "modplay-list&&</ul",
        "跳转播放链接": "varplayer_aaaa*url\":\"&&\"",
        "链接": "href=\"&&\"",
        "标题": "alt=\"&&\"",
        "直接播放": "1",
        "分类url": "https://www.1av.shop/vodtype/{cateId}-{catePg}.html;;z",
        "分类": "国产视频$1#欧美高清$18#日韩视频$17#熟女人妻$25#国产传媒$11#精品推荐$16#网曝私密$2#三级电影$21"
      }
    },
    {
      "key": "西瓜影院_XBPQ",
      "name": "撸铁🥥西瓜",
      "type": 3,
      "api": "csp_XBPQ",
      "ext": {
        "简介": "&&",
        "副标题": "芸✨-+module-item-text\">&&",
        "线路数组": "data-parent=&&",
        "线路标题": "title=\"&&\"",
        "分类url": "https://www.uccomic.com/vodshow/{cateId}-{area}-{by}-{class}--{letter}---{catePg}---{year}/",
        "分类": "福利&主播自拍&国产精品&日本精品&中文字幕&欧美精品",
        "分类值": "49&50&51&53&54&55"
      }
    },
    {
      "key": "csp_乱伦群视频",
      "name": "撸铁🥥乱伦",
      "type": 3,
      "api": "csp_XBPQ",
      "ext": {
        "发布地址": "https://luanlunqun.cc/",
        "主页url": "https://web.llq4.xyz/llq",
        "数组": "stui-vodlist__thumblazyload&&</a",
        "图片": "data-original=\"&&\"",
        "标题": "title=\"&&\"",
        "副标题": "芸✨-+text-right\">&&</span>",
        "简介": "description\"content=\"&&在线",
        "链接": "href=\"&&\"",
        "跳转播放链接": "varplayer_*url\":\"&&\"",
        "搜索模式": "1",
        "搜索url": "https://web.llq4.xyz/llq/index.php/vod/search/page/{pg}/wd/{wd}.html",
        "分类二次截取": "<!--分类列表-->&&<!--end分类列表-->",
        "分类数组": "<a&&</a",
        "分类标题": ">&&</a[不包含:更多]",
        "分类ID": "/llq/index.php/vod/*/id/&&.html",
        "分类url": "https://web.llq4.xyz/llq/index.php/vod/type/id/{cateId}/page/{catePg}.html;;z"
      }
    },
    {
      "key": "truvaze",
      "name": "🌶┃无料┃成人®",
      "type": 3,
      "api": "csp_XBPQ",
      "jar": "https://d.kstore.dev/download/12194/自用/BPQ.jar",
      "ext": {
        "作者": "xy",
        "站名": "truvaze",
        "数组二次截取": "\"items\"*[&&]",
        "数组": "{&&}",
        "标题": "\"tweet_account\"*\"&&\"",
        "图片": "https://truvaze.com/_next/image?url=+\"thumbnail\"*\"&&\"+\\&w=640&q=75",
        "副标题": "🔞",
        "链接": "\"url\"*\"&&\"",
        "线路标题": "Truvaze",
        "搜索模式": "1",
        "请求头": "User-Agent$Mozilla/5.0(Linux;Android16;PJV110Build/BP2A.250605.015)AppleWebKit/537.36(KHTML,likeGecko)Version/4.0Chrome/134.0.6998.135MobileSafari/537.36",
        "特殊分类链接": "观看,每日$https://truvaze.com/api/media?range=&page={catePg}&per_page=50&category=&ids=&isAnimeOnly=0&sort={cateId}",
        "分类url": "https://truvaze.com/api/media?range={cateId}&page={catePg}&per_page=50&category=&ids=&isAnimeOnly=0&sort=favorite;;k0m0vz",
        "分类": "所有$all#每日$favorite#每周$weekly#每月$monthly#观看$pv"
      }
    },
    {
      "key": "采集G(辣椒)",
      "name": "撸铁🌶辣椒",
      "type": 0,
      "api": "http://api.11bat.com/api.php/provide/vod/at/xml",
      "searchable": 1,
      "recordable": 0,
      "style": {
        "type": "rect",
        "ratio": 1.33
      },
      "header": {
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
        "User-Agent": "Mozilla/5.0(WindowsNT10.0;Win64;x64)AppleWebKit/537.36(KHTML,likeGecko)Chrome/117.0.0.0Safari/537.36"
      }
    },
    {
      "key": "采集G(香蕉资源)",
      "name": "撸铁🥥香蕉",
      "type": 0,
      "api": "https://www.xiangjiaozyw.com/api.php/provide/vod/at/xml/",
      "searchable": 1,
      "quickSearch": 0
    },
    {
      "key": "采集G(杏吧资源)",
      "name": "撸铁🥥杏吧",
      "type": 0,
      "api": "https://xingba222.com/api.php/provide/vod/at/xml",
      "searchable": 1,
      "quickSearch": 0
    },
    {
      "key": "采集G(妖娥娥)",
      "name": "撸铁🥥妖娥",
      "type": 0,
      "api": "https://155api.com/api.php/provide/vod/at/xml",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 0
    },
    {
      "key": "采集G(乐播)",
      "name": "撸铁🥥乐播",
      "type": 0,
      "api": "https://lbapi9.com/api.php/provide/vod/at/xml/",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 0
    },
    {
      "key": "采集G(喇叭)",
      "name": "撸铁🥥喇叭",
      "type": 0,
      "style": {
        "type": "rect",
        "ratio": 1.485
      },
      "api": "http://lbapiby.com/api.php/provide/vod/at/xml",
      "searchable": 1
    },
    {
      "key": "采集G(红桃)",
      "name": "撸铁🥥红桃",
      "type": 1,
      "api": "https://apidanaizi.com/api.php/provide/vod/?ac=list",
      "searchable": 1,
      "changeable": 1
    },
    {
      "key": "采集F(越南)",
      "name": "撸铁🥥越南",
      "type": 1,
      "api": "https://vnzyz.com/api.php/provide/vod/?ac=list",
      "playurl": "http://www.vnzyz.com",
      "searchable": 1,
      "filterable": 1
    },
    {
      "key": "采集G(滴滴)",
      "name": "撸铁🥥滴滴",
      "type": 1,
      "api": "https://api.ddapi.cc/api.php/provide/vod/at/json",
      "searchable": 1,
      "quickSearch": 1
    },
    {
      "key": "采集G(色猫)",
      "name": "撸铁🥥色猫",
      "type": 1,
      "api": "https://caiji.semaozy.net/inc/apijson_vod.php",
      "searchable": 1,
      "filterable": 1
    },
    {
      "key": "采集G(森林)",
      "name": "撸铁🥥森林",
      "type": 1,
      "api": "https://beiyong.slapibf.com/api.php/provide/vod/",
      "categories": [
        "精品推荐",
        "国产色情",
        "主播直播",
        "亚洲无码",
        "亚洲有码",
        "中文字幕",
        "巨乳美乳",
        "人妻熟女",
        "强奸乱伦",
        "欧美精品",
        "萝莉少女",
        "伦理三级",
        "成人动漫",
        "自拍偷拍",
        "制服丝袜",
        "口交颜射",
        "日本精品",
        "Cosplay",
        "素人自拍",
        "台湾辣妹",
        "韩国御姐",
        "唯美港姐",
        "东南亚AV",
        "欺辱凌辱",
        "剧情介绍",
        "多人多P",
        "91探花",
        "网红流出",
        "野外露出",
        "古装扮演",
        "女优系列",
        "可爱学生",
        "风情旗袍",
        "兽耳系列",
        "瑜伽裤",
        "闷骚护士",
        "过膝袜",
        "网曝门",
        "传媒出品",
        "女同性恋",
        "男同性恋",
        "恋腿狂魔"
      ]
    },
    {
      "key": "jkunzy.com",
      "name": "撸铁🥥jkun(直连)",
      "type": 1,
      "api": "https://jkunzyapi.com/api.php/provide/vod/?ac=list",
      "searchable": 1,
      "filterable": 1
    },
    {
      "key": "laosebizy.com",
      "name": "撸铁🥥色逼(直连)",
      "type": 1,
      "api": "https://apilsbzy1.com/api.php/provide/vod/?ac=list",
      "searchable": 1,
      "filterable": 1
    },
    {
      "key": "采集B(玉兔)资源",
      "name": "撸铁🌲玉兔资源",
      "type": 1,
      "api": "https://apiyutu.com/api.php/provide/vod/",
      "playUrl": "",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "categories": [
        "精品推荐",
        "国产精品",
        "主播秀色",
        "日本有码",
        "日本无码",
        "中文字幕",
        "童颜巨乳",
        "性感人妻",
        "强奸乱伦",
        "欧美情色",
        "童真萝莉",
        "三级伦理",
        "卡通动漫",
        "丝袜OL",
        "口爆颜射",
        "自拍偷拍",
        "日本片商",
        "Cosplay",
        "素人自拍",
        "台湾色情",
        "韩国自拍",
        "性感港姐",
        "东南亚情色",
        "凌辱束缚",
        "剧情介绍",
        "多P3P",
        "91系列",
        "网红系列",
        "野外系列",
        "女仆系列",
        "学生中出",
        "性感旗袍",
        "兽耳作品",
        "瑜伽裤",
        "骚货护士",
        "及膝袜",
        "网曝系列",
        "麻豆传媒",
        "女同人妖",
        "恋腿癖"
      ]
    },
    {
      "key": "csp_xbpq_jkf",
      "name": "捷克论坛",
      "type": 3,
      "api": "csp_XBPQ",
      "searchable": 0,
      "quickSearch": 0,
      "filterable": 0,
      "ext": "https://gh-proxy.org/https://raw.githubusercontent.com/softttfc/sourcecollect/master/yinshiyuan18/tv/xbpq/jkf.json",
      "style": {
        "type": "rect",
        "ratio": 1.65
      }
    },
    {
      "key": "csp_xbpq_91情报局",
      "name": "91情报局[xbpq]",
      "type": 3,
      "api": "csp_XBPQ",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 0,
      "ext": "https://gh-proxy.org/https://raw.githubusercontent.com/softttfc/sourcecollect/master/yinshiyuan18/tv/xbpq/91情报局.json",
      "style": {
        "type": "rect",
        "ratio": 1.65
      }
    },
    {
      "key": "csp_xbpq_18porn",
      "name": "18porn[xbpq]",
      "type": 3,
      "api": "csp_XBPQ",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 0,
      "ext": "https://gh-proxy.org/https://raw.githubusercontent.com/softttfc/sourcecollect/master/yinshiyuan18/tv/xbpq/18porn.json",
      "style": {
        "type": "rect",
        "ratio": 1.65
      }
    },
    {
      "key": "csp_xbpq_啪啪啦",
      "name": "啪啪啦[xbpq]",
      "type": 3,
      "api": "csp_XBPQ",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 0,
      "ext": "https://gh-proxy.org/https://raw.githubusercontent.com/softttfc/sourcecollect/master/yinshiyuan18/tv/xbpq/啪啪啦.json",
      "style": {
        "type": "rect",
        "ratio": 1.65
      }
    },
    {
      "key": "csp_xbpq_91porn",
      "name": "91porn[xbpq]",
      "type": 3,
      "api": "csp_XBPQ",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 0,
      "ext": "https://gh-proxy.org/https://raw.githubusercontent.com/softttfc/sourcecollect/master/yinshiyuan18/tv/xbpq/91porn.json",
      "style": {
        "type": "rect",
        "ratio": 1.65
      }
    },
    {
      "key": "csp_xbpq_糖心vlog",
      "name": "糖心vlog[xbpq]",
      "type": 3,
      "api": "csp_XBPQ",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 0,
      "ext": "https://gh-proxy.org/https://raw.githubusercontent.com/softttfc/sourcecollect/master/yinshiyuan18/tv/xbpq/糖心vlog.json",
      "style": {
        "type": "rect",
        "ratio": 1.65
      }
    },
    {
      "key": "csp_xbpq_蜜桃视频",
      "name": "蜜桃视频[xbpq]",
      "type": 3,
      "api": "csp_XBPQ",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 0,
      "ext": "https://gh-proxy.org/https://raw.githubusercontent.com/softttfc/sourcecollect/master/yinshiyuan18/tv/xbpq/蜜桃视频.json",
      "style": {
        "type": "rect",
        "ratio": 1.65
      }
    },
    {
      "key": "csp_xbpq_91视频",
      "name": "91视频[xbpq]",
      "type": 3,
      "api": "csp_XBPQ",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 0,
      "ext": "https://gh-proxy.org/https://raw.githubusercontent.com/softttfc/sourcecollect/master/yinshiyuan18/tv/xbpq/91视频.json",
      "style": {
        "type": "rect",
        "ratio": 1.65
      }
    },
    {
      "key": "csp_xbpq_17吃瓜",
      "name": "17吃瓜[xbpq]",
      "type": 3,
      "api": "csp_XBPQ",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 0,
      "ext": "https://gh-proxy.org/https://raw.githubusercontent.com/softttfc/sourcecollect/master/yinshiyuan18/tv/xbpq/17吃瓜xbpq.json",
      "style": {
        "type": "rect",
        "ratio": 1.65
      }
    },
    {
      "key": "csp_xbpq_91自拍成人影院.json",
      "name": "91自拍成人影院[免翻]",
      "type": 3,
      "api": "csp_XBPQ",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 0,
      "ext": "https://gh-proxy.org/https://raw.githubusercontent.com/softttfc/sourcecollect/master/yinshiyuan18/tv/xbpq/91自拍成人影院.json",
      "style": {
        "type": "rect",
        "ratio": 1.65
      }
    },
    {
      "key": "csp_xbpq_HOTXXX中文二级.json",
      "name": "HOTXXX中文二级[免翻]",
      "type": 3,
      "api": "csp_XBPQ",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 0,
      "ext": "https://gh-proxy.org/https://raw.githubusercontent.com/softttfc/sourcecollect/master/yinshiyuan18/tv/xbpq/HOTXXX中文二级.json",
      "style": {
        "type": "rect",
        "ratio": 1.65
      }
    },
    {
      "key": "csp_xbpq_【公众号_半糖碎光】XSMJAV.json",
      "name": "【公众号_半糖碎光】XSMJAV.json[免翻]",
      "type": 3,
      "api": "csp_XBPQ",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 0,
      "ext": "https://gh-proxy.org/https://raw.githubusercontent.com/softttfc/sourcecollect/master/yinshiyuan18/tv/xbpq/【公众号_半糖碎光】XSMJAV.json",
      "style": {
        "type": "rect",
        "ratio": 1.65
      }
    },
    {
      "key": "csp_xbpq_kanav.json",
      "name": "kanav[xbpq]",
      "type": 3,
      "api": "csp_XBPQ",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 0,
      "ext": "https://gh-proxy.org/https://raw.githubusercontent.com/softttfc/sourcecollect/master/yinshiyuan18/tv/xbpq/kanav.json",
      "style": {
        "type": "rect",
        "ratio": 1.65
      }
    },
    {
      "key": "熊猫直播[播].py",
      "name": "熊猫直播1[直播][py]",
      "type": 3,
      "api": "https://gh-proxy.org/https://raw.githubusercontent.com/softttfc/sourcecollect/master/yinshiyuan18/tv/py/熊猫直播[播].py",
      "searchable": 0,
      "quickSearch": 0,
      "filterable": 0,
      "style": {
        "type": "rect",
        "ratio": 1.65
      }
    },
    {
      "key": "csp_xbpq_pornhub11",
      "name": "💯pornhub[xbpq]",
      "type": 3,
      "api": "csp_XBPQ",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "ext": "https://gh-proxy.org/https://raw.githubusercontent.com/softttfc/sourcecollect/master/yinshiyuan18/tv/xbpq/pornhub-xbpq.json",
      "style": {
        "type": "rect",
        "ratio": 1.65
      }
    },
    {
      "key": "csp_xbpq_xvideos11",
      "name": "💯xvideos[xbpq]",
      "type": 3,
      "api": "csp_XBPQ",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "ext": "https://gh-proxy.org/https://raw.githubusercontent.com/softttfc/sourcecollect/master/yinshiyuan18/tv/xbpq/xvideos-xbpq.json",
      "style": {
        "type": "rect",
        "ratio": 1.65
      }
    },
    {
      "key": "csp_xbpq_tktube12",
      "name": "💯Tktube[xbpq]",
      "type": 3,
      "api": "csp_XBPQ",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 0,
      "ext": "https://gh-proxy.org/https://raw.githubusercontent.com/softttfc/sourcecollect/master/yinshiyuan18/tv/xbpq/tktube-xbpq.json",
      "style": {
        "type": "rect",
        "ratio": 1.65
      }
    },
    {
      "key": "csp_xbpq_麻豆av",
      "name": "麻豆AV[xbpq][无图]",
      "type": 3,
      "api": "csp_XBPQ",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 0,
      "ext": "https://gh-proxy.org/https://raw.githubusercontent.com/softttfc/sourcecollect/master/yinshiyuan18/tv/xbpq/麻豆av.json",
      "style": {
        "type": "rect",
        "ratio": 1.65
      }
    },
    {
      "key": "csp_xbpq_18mh",
      "name": "禁漫天堂[xbpq][无图]",
      "type": 3,
      "api": "csp_XBPQ",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 0,
      "ext": "https://gh-proxy.org/https://raw.githubusercontent.com/softttfc/sourcecollect/master/yinshiyuan18/tv/xbpq/18mh.json",
      "style": {
        "type": "rect",
        "ratio": 1.65
      }
    },
    {
      "key": "csp_xbpq_禁片天堂jptt.tv",
      "name": "💯禁片天堂[xbpq]",
      "type": 3,
      "api": "csp_XBPQ",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 0,
      "ext": "https://gh-proxy.org/https://raw.githubusercontent.com/softttfc/sourcecollect/master/yinshiyuan18/tv/xbpq/禁片天堂.json",
      "style": {
        "type": "rect",
        "ratio": 1.65
      }
    },
    {
      "key": "csp_xbpq_91黑料网.json",
      "name": "91黑料网[xbpq]",
      "type": 3,
      "api": "csp_XBPQ",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 0,
      "ext": "https://gh-proxy.org/https://raw.githubusercontent.com/softttfc/sourcecollect/master/yinshiyuan18/tv/xbpq/91黑料网.json",
      "style": {
        "type": "rect",
        "ratio": 1.65
      }
    },
    {
      "key": "csp_xbpq_pornlulu1",
      "name": "pornlulu[xbpq]",
      "type": 3,
      "api": "csp_XBPQ",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 0,
      "ext": "https://gh-proxy.org/https://raw.githubusercontent.com/softttfc/sourcecollect/master/yinshiyuan18/tv/xbpq/pornlulu.json",
      "style": {
        "type": "rect",
        "ratio": 1.65
      }
    },
    {
      "key": "csp_xbpq_久久网",
      "name": "久久网[xbpq]",
      "type": 3,
      "api": "csp_XBPQ",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 0,
      "ext": "https://gh-proxy.org/https://raw.githubusercontent.com/softttfc/sourcecollect/master/yinshiyuan18/tv/xbpq/jiujiu.json",
      "style": {
        "type": "rect",
        "ratio": 1.65
      }
    },
    {
      "key": "csp_xbpq_av01.org",
      "name": "第一女优网[xbpq]",
      "type": 3,
      "api": "csp_XBPQ",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 0,
      "ext": "https://gh-proxy.org/https://raw.githubusercontent.com/softttfc/sourcecollect/master/yinshiyuan18/tv/xbpq/第一女优网.json",
      "style": {
        "type": "rect",
        "ratio": 1.65
      }
    },
    {
      "key": "csp_xbpq_第一色情网",
      "name": "第一色情网[xbpq]",
      "type": 3,
      "api": "csp_XBPQ",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 0,
      "ext": "https://gh-proxy.org/https://raw.githubusercontent.com/softttfc/sourcecollect/master/yinshiyuan18/tv/xbpq/第一色情网.json",
      "style": {
        "type": "rect",
        "ratio": 1.65
      }
    },
    {
      "key": "采集C(番外)资源",
      "name": "撸铁🥦橘猫资源",
      "type": 1,
      "api": "http://fhapi9.com/api.php/provide/vod/",
      "playUrl": "",
      "categories": [
        "群交淫乱",
        "偷拍自拍",
        "制服丝袜",
        "无码专区",
        "卡通动漫",
        "中文字幕",
        "欧美性爱",
        "巨乳美乳",
        "国产裸聊",
        "国产自拍",
        "国产盗摄",
        "伦理三级",
        "女同性恋",
        "少女萝莉",
        "人妖系列",
        "虚拟VR"
      ]
    },
    {
      "key": "采集D(奶香香)",
      "name": "撸铁🍀奶香资源",
      "type": 1,
      "api": "https://naixxzy.com/api.php/provide/vod/?ac=list",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "categories": [
        "国产自拍",
        "主播诱惑",
        "探花约炮",
        "偷拍偷窥",
        "网曝吃瓜",
        "抖阴短片",
        "传媒剧情",
        "日韩主播",
        "日韩无码",
        "中文字幕",
        "AV解说",
        "换脸明星",
        "强奸乱伦",
        "女优明星",
        "欧美激情",
        "重口激情",
        "三级伦理",
        "剧情动漫",
        "SM调教",
        "女同性恋",
        "VR视角"
      ]
    },
    {
      "key": "采集A(小地)资源",
      "name": "撸铁🌳草瘤资源",
      "type": 0,
      "api": "https://dadiapi.com/api.php",
      "playUrl": "",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "categories": [
        "日韩无码",
        "强奸乱伦",
        "欧美精品",
        "国产精品",
        "人妻系列",
        "中文字幕",
        "动漫精品",
        "伦理影片",
        "日韩精品",
        "制服诱惑",
        "自拍偷拍",
        "AV明星",
        "3P合辑",
        "巨乳系列",
        "颜射系列",
        "口交视频",
        "自慰系列",
        "SM重味",
        "教师学生",
        "大秀视频",
        "AV明星1"
      ]
    },
    {
      "key": "溏心次元",
      "name": "🔞溏心次元1",
      "type": 3,
      "api": "csp_XBPQ",
      "jar": "https://gh-proxy.org/https://raw.githubusercontent.com/rrzt/home/master/jar/XBPQ18.jar",
      "style": {
        "ratio": 1.7
      },
      "ext": {
        "数组": "<li&&</li>",
        "搜索url": "https://www.txcyeat.buzz/index.php/vodsearch/{wd}----------{pg}---.html",
        "副标题": "添加时间:&&</span>",
        "页面代理": "127.0.0.1:10072",
        "主页url": "https://www.txcyeat.buzz/index.php/label/sort.html",
        "分类二次截取": "<body>&&</body>[替换:/span>>/p#span>>classfont\"]",
        "分类数组": "<li&&</li>",
        "分类标题": "classfont\">&&</p>",
        "分类ID": "index.php/vodtype/&&.html",
        "分类url": "https://www.txcyeat.buzz/index.php/vodtype/{cateId}-{catePg}.html;;z"
      }
    },
    {
      "key": "今天gan少女",
      "name": "🔞今天gan少女",
      "type": 3,
      "api": "csp_XBPQ",
      "jar": "https://gh-proxy.org/https://raw.githubusercontent.com/guot55/yg/main/jar/hl.jar",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "ext": {
        "发布地址": "www.gblw1.buzz",
        "主页url": "https://www.gblw1.buzz",
        "首页": "快乐五区",
        "数组": "class=\"lazy&&</div></div>",
        "图片": "data-original=\"&&\"",
        "标题": "html\">&&</a",
        "简介": "description\"content=\"&&高清",
        "链接": "href=\"&&\"",
        "跳转播放链接": "urlDecode(varplayer_*url\":\"&&\")",
        "搜索模式": "1",
        "搜索url": "https://www.gblw1.buzz/index.php/vod/search/page/{pg}/wd/{wd}.html",
        "分类数组": "<a&&/a",
        "分类标题": ">&&<",
        "分类ID": "/index.php/vod/type/id/&&.html",
        "分类url": "https://www.gblw1.buzz/index.php/vod/type/id/{cateId}/page/{catePg}.html;;z"
      }
    },
    {
      "key": "drpy_js_色色",
      "name": "🔞涩涩直播",
      "type": 3,
      "playerType": 1,
      "api": "https://gh-proxy.org/https://github.com/666tv/69/blob/main/js/drpy2.min.js",
      "ext": "https://gh-proxy.org/https://github.com/666tv/69/blob/main/mov/js/ss直播.js"
    },
    {
      "key": "天堂岛",
      "name": "🔞天堂岛",
      "type": 3,
      "api": "csp_XBPQ",
      "jar": "https://gh-proxy.org/https://raw.githubusercontent.com/guot55/yg/main/jar/hl.jar",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "ext": {
        "主页url": "https://www.ttdao666.buzz",
        "数组": "<divclass=\"item&&</a",
        "图片": "data-original=\"&&\"",
        "标题": "title=\"&&\"",
        "副标题": "<em>&&</em",
        "简介": "description\"content=\"&&剧情",
        "链接": "https://www.ttdao666.buzz/vod/play/id/+href=\"/vod/detail/id/&&/\"+/sid/1/nid/1/",
        "跳转播放链接": "varplayer_*\"url\":\"&&\"",
        "搜索模式": "1",
        "搜索url": "https://www.ttdao666.buzz/vod/search/page/{pg}/wd/{wd}/",
        "分类数组": "<a&&/a",
        "分类标题": ">&&<",
        "分类ID": "/vod/type/id/&&/",
        "分类url": "https://www.ttdao666.buzz/vod/type/id/{cateId}/page/{catePg}/;;z"
      }
    },
    {
      "key": "🔞呱哥-小地",
      "name": "🔞呱哥-小地",
      "type": 0,
      "api": "https://dadiapi.com/api.php",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "jar": "https://gitee.com/rrzt188/home/raw/master/jar/GG18.jar"
    },
    {
      "key": "🔞呱哥-小黄",
      "name": "🔞呱哥-小黄",
      "type": 0,
      "api": "https://www.pgxdy.com/api/xml.php",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "jar": "https://gitee.com/rrzt188/home/raw/master/jar/GG18.jar"
    },
    {
      "key": "🔞呱哥-小香",
      "name": "🔞呱哥-小香",
      "type": 0,
      "api": "https://www.gdlsp.com/api/xml.php",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "jar": "https://gitee.com/rrzt188/home/raw/master/jar/GG18.jar"
    },
    {
      "key": "🔞呱哥-小五",
      "name": "🔞呱哥-小五",
      "type": 0,
      "api": "https://155api.com/api.php/provide/vod/at/xml",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "jar": "https://gitee.com/rrzt188/home/raw/master/jar/GG18.jar"
    },
    {
      "key": "🔞呱哥-小逼",
      "name": "🔞呱哥-小逼",
      "type": 0,
      "api": "https://apilsbzy9.com/api.php/provide/vod/at/xml",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "jar": "https://gitee.com/rrzt188/home/raw/master/jar/GG18.jar"
    },
    {
      "key": "森林专场",
      "name": "森林采集",
      "type": 1,
      "api": "https://slapibf.com/api.php/provide/vod/",
      "playUrl": "",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "categories": [
        "精品推荐",
        "国产色情",
        "主播直播",
        "亚洲无码",
        "亚洲有码",
        "中文字幕",
        "巨乳美乳",
        "人妻熟女",
        "强奸乱伦",
        "欧美精品",
        "萝莉少女",
        "伦理三级",
        "成人动漫",
        "自拍偷拍",
        "制服丝袜",
        "口交颜射",
        "日本精品",
        "Cosplay",
        "素人自拍",
        "台湾辣妹",
        "韩国御姐",
        "唯美港姐",
        "东南亚AV",
        "欺辱凌辱",
        "剧情介绍",
        "多人多P",
        "91探花",
        "网红流出",
        "野外露出",
        "古装扮演",
        "女优系列",
        "可爱学生",
        "风情旗袍",
        "兽耳系列",
        "瑜伽裤",
        "闷骚护士",
        "过膝袜",
        "网曝门",
        "传媒出品",
        "女同性恋",
        "男同性恋",
        "恋腿狂魔"
      ]
    },
    {
      "key": "富二代资源站A",
      "name": "富二代资源站A",
      "type": 0,
      "api": "http://f2dcj6.com/sapi?ac=list",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1
    },
    {
      "key": "csp_91黑料",
      "name": "91黑料",
      "type": 3,
      "api": "csp_XBPQ",
      "jar": "https://gitee.com/rrzt188/home/raw/master/jar/XBPQ240409.jar",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "ext": {
        "主页url": "https://kb17.oneoneno8cd345.xyz/one",
        "首页": "400",
        "请求头": "User-Agent$PC_UA",
        "数组": "<a&&</a>[不包含:91网曝黑料网#最近更新]",
        "二次截取": "<divclass=\"videoListBox\"&&el-paginationis-background",
        "标题": "title\">&&</p>",
        "副标题": "time\">&&</div>",
        "链接": "https://kb17.oneoneno8cd345.xyz/v/+href=\"/voddetail/&&/\"+/sid/1/nid/1/",
        "图片": "data-src=\"&&\"",
        "跳转播放链接": "urlDecode(varplayer_*url\":\"&&\")",
        "搜索url": "https://kb17.oneoneno8cd345.xyz/s/wd/{wd}/",
        "分类url": "https://kb17.oneoneno8cd345.xyz/t/{cateId}-{catePg}/;;z",
        "分类数组": "<a&&</a>",
        "分类标题": ">&&</a>",
        "分类ID": "/t/&&/"
      }
    },
    {
      "key": "色播",
      "name": "色播🔞",
      "type": 3,
      "api": "https://gitee.com/rrzt188/home/raw/master/js/sb.js",
      "jar": "https://gitee.com/rrzt188/home/raw/master/jar/pg240409.jar;md5;20951b7b8b4979ec1214839a2b2e36b8",
      "searchable": 1,
      "changeable": 0,
      "style": {
        "type": "list"
      }
    },
    {
      "key": "五五",
      "name": "💖五五",
      "type": 1,
      "style": {
        "type": "rect",
        "ratio": 1.6
      },
      "api": "https://155api.com/api.php/provide/vod/",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "changeable": 0,
      "categories": [
        "无码专区",
        "麻豆传媒",
        "制服诱惑",
        "三级伦理",
        "AI换脸",
        "中文字幕",
        "卡通动漫",
        "欧美系列",
        "美女主播",
        "国产自拍",
        "熟女人妻",
        "萝莉少女",
        "女同性爱",
        "多人群交",
        "美乳巨乳",
        "强奸乱伦",
        "抖音视频",
        "韩国主播",
        "网红头条",
        "网爆黑料",
        "欧美无码",
        "女优明星",
        "SM调教",
        "AV解说"
      ]
    },
    {
      "key": "精品",
      "name": "💖精品",
      "type": 1,
      "style": {
        "type": "rect",
        "ratio": 1.6
      },
      "api": "https://www.jingpinx.com/api.php/provide/vod/?ac=list",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "changeable": 0
    },
    {
      "key": "老色",
      "name": "💖老色",
      "type": 1,
      "style": {
        "type": "rect",
        "ratio": 1.6
      },
      "api": "https://apilsbzy1.com/api.php/provide/vod",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "changeable": 0
    },
    {
      "key": "采集D(爱爱仓库)",
      "name": "爱爱影视🔞",
      "type": 1,
      "api": "http://app.aays.site/api.php/provide/vod/",
      "playerType": 1,
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1
    },
    {
      "key": "桃花",
      "name": "🔞桃花",
      "type": 3,
      "api": "csp_Taohuazu",
      "searchable": 1,
      "quickSearch": 1,
      "changeable": 1,
      "filterable": 0,
      "ext": "http://thze.cc/",
      "timeout": 60
    },
    {
      "key": "最色",
      "name": "🔞最色",
      "type": 3,
      "api": "csp_Zuise",
      "searchable": 1,
      "quickSearch": 1,
      "changeable": 1,
      "filterable": 1,
      "ext": "null$$$null$$$1",
      "timeout": 60
    },
    {
      "key": "网飞",
      "name": "🔞网飞",
      "type": 3,
      "api": "csp_Netflav",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "changeable": 0,
      "timeout": 60
    },
    {
      "key": "十八",
      "name": "🔞十八",
      "type": 3,
      "api": "csp_Eighteen",
      "searchable": 1,
      "quickSearch": 1,
      "changeable": 1,
      "filterable": 0,
      "style": {
        "type": "rect",
        "ratio": 1.485
      },
      "timeout": 60
    },
    {
      "key": "开车",
      "name": "🔞开开",
      "type": 3,
      "api": "csp_JavBus",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "changeable": 0,
      "ext": "https://www.buscdn.art",
      "style": {
        "type": "rect",
        "ratio": 1.77
      },
      "timeout": 60
    },
    {
      "key": "车车",
      "name": "🔞车车",
      "type": 3,
      "api": "csp_JavDb",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "changeable": 0,
      "ext": "http://javdb365.com",
      "style": {
        "type": "rect",
        "ratio": 1.77
      },
      "timeout": 60
    },
    {
      "key": "时间",
      "name": "🔞时间",
      "type": 3,
      "api": "csp_AvTime",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 0,
      "changeable": 1,
      "timeout": 60
    },
    {
      "key": "狗熊",
      "name": "🔞狗熊",
      "type": 3,
      "api": "csp_Gxqvlj",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 0,
      "changeable": 1,
      "timeout": 60
    },
    {
      "key": "奥斯",
      "name": "💖奥斯",
      "type": 1,
      "style": {
        "type": "rect",
        "ratio": 1.6
      },
      "api": "https://aosikazy.com/api.php/provide/vod/?ac=list",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "changeable": 0
    },
    {
      "key": "ask",
      "name": "奥斯卡资源🔞",
      "type": 1,
      "api": "https://aosikazy.com/api.php/provide/vod/?ac=list",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "playurl": "json:https://aosikazyplayurl.com/?url="
    },
    {
      "key": "lyh",
      "name": "狼友会资源🔞",
      "type": 1,
      "api": "https://api.lyhapi.com/api.php/provide/vod/?ac=list",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "playurl": "",
      "categories": [
        "国产传媒",
        "网爆黑料",
        "按摩技师",
        "探花视频",
        "强奸乱伦",
        "出轨诱惑",
        "自拍偷拍",
        "熟女人妻",
        "口爆颜射",
        "中文字幕",
        "日本无码",
        "日本有码",
        "日本女佣",
        "模特明星",
        "学生护士",
        "岛国群交",
        "性感熟女",
        "极品网红",
        "白虎萝莉",
        "欧美视频",
        "果冻传媒",
        "麻豆传媒",
        "精东传媒",
        "乌托邦传媒",
        "天美传媒",
        "蜜桃传媒",
        "星空传媒",
        "起点传媒",
        "爱豆传媒",
        "69传媒",
        "精选日本",
        "网红直播",
        "动漫"
      ]
    },
    {
      "key": "jkzy",
      "name": "jkun资源🔞",
      "type": 1,
      "api": "https://jkunzyapi.com/api.php/provide/vod/",
      "playurl": "https://www.jkunjx.com/?url=",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 0
    },
    {
      "key": "tolong",
      "name": "橘猫资源🔞",
      "type": 1,
      "api": "https://to.to-long.com/api.php/provide/vod/?ac=list",
      "playUrl": "https://to.to-long.com/bo/?url=",
      "searchable": 1,
      "quickSearch": 1
    },
    {
      "key": "蛋蛋视频",
      "name": "蛋蛋视频",
      "type": 1,
      "api": "https://156.249.29.8/inc/apijson_vod.php",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1
    },
    {
      "key": "dd",
      "name": "滴滴🔞",
      "type": 1,
      "api": "https://api.ddapi.cc/api.php/provide/vod/at/json",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 0
    },
    {
      "key": "滴滴",
      "name": "💖滴滴",
      "type": 1,
      "api": "https://api.ddapi.cc/api.php/provide/vod",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "changeable": 1
    },
    {
      "key": "辣椒",
      "name": "💖辣椒",
      "type": 0,
      "style": {
        "type": "rect",
        "ratio": 1.6
      },
      "api": "http://api.11bat.com/api.php/provide/vod/at/xml",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1
    },
    {
      "key": "环亚",
      "name": "💖环亚",
      "type": 0,
      "style": {
        "type": "rect",
        "ratio": 1.6
      },
      "api": "http://wmcj8.com/inc/sapi.php",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "changeable": 0
    },
    {
      "key": "环亚资源站A",
      "name": "环亚资源站A",
      "type": 0,
      "api": "http://wmcj8.com/inc/sapi.php?ac=list",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1
    },
    {
      "key": "色猫1",
      "name": "💖猫猫1",
      "type": 0,
      "style": {
        "type": "rect",
        "ratio": 1.6
      },
      "api": "https://api.maozyapi.com/inc/api.php/provide/vod/at/xml/",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "changeable": 0
    },
    {
      "key": "色猫2",
      "name": "💖色猫2",
      "type": 1,
      "style": {
        "type": "rect",
        "ratio": 1.6
      },
      "api": "https://api.maozyapi.com/inc/apijson_vod.php",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1
    },
    {
      "key": "sm",
      "name": "💖色猫3",
      "type": 1,
      "api": "https://caiji.semaozy.net/inc/api.php",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 0
    },
    {
      "key": "色猫3",
      "name": "💖色猫4",
      "type": 1,
      "api": "https://caiji.semaozy.net/inc/apijson_vod.php",
      "quickSearch": 1,
      "searchable": 1,
      "filterable": 1
    },
    {
      "key": "色猫5",
      "name": "💖色猫5",
      "type": 1,
      "style": {
        "type": "rect",
        "ratio": 1.6
      },
      "api": "https://caiji.semaozy.net/inc/apijson_vod.php/",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "changeable": 0,
      "categories": [
        "国产自拍",
        "日本无码",
        "日本有码",
        "中文字幕",
        "欧美精品",
        "成人动漫",
        "日本素人",
        "高清名优",
        "三级伦理",
        "网红主播",
        "映画传媒",
        "人妻熟女",
        "口爆颜射",
        "萝莉少女",
        "SM调教",
        "美乳巨乳",
        "短视频",
        "制服诱惑",
        "女同性爱",
        "AI换脸",
        "多人群交",
        "翹臀美尻",
        "丝袜美腿",
        "精选独家",
        "貧乳小奶",
        "探花系列"
      ]
    },
    {
      "key": "天堂",
      "name": "💖天堂",
      "type": 0,
      "style": {
        "type": "rect",
        "ratio": 1.6
      },
      "api": "http://bttcj.com/inc/sapi.php",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "changeable": 0
    },
    {
      "key": "量子",
      "name": "💖量子",
      "type": 0,
      "style": {
        "type": "rect",
        "ratio": 1.6
      },
      "api": "https://cj.lziapi.com/api.php/provide/vod/at/xml/",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "changeable": 0,
      "categories": [
        "伦理片"
      ]
    },
    {
      "key": "非凡",
      "name": "💖非凡",
      "type": 0,
      "style": {
        "type": "rect",
        "ratio": 1.6
      },
      "api": "http://cj.ffzyapi.com/api.php/provide/vod/at/xml/",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "changeable": 0,
      "categories": [
        "伦理片"
      ]
    },
    {
      "key": "九一",
      "name": "💖九一",
      "type": 1,
      "style": {
        "type": "rect",
        "ratio": 1.6
      },
      "api": "http://91md.me/api.php/provide/vod/",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "changeable": 0
    },
    {
      "key": "老鸭",
      "name": "💖老鸭",
      "type": 1,
      "style": {
        "type": "rect",
        "ratio": 1.6
      },
      "api": "https://api.apilyzy.com/api.php/provide/vod/",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "changeable": 0
    },
    {
      "key": "LY",
      "name": "💖老鸭2",
      "type": 0,
      "api": "https://api.apilyzy.com/api.php/provide/vod/at/xml/",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1
    },
    {
      "key": "资源",
      "name": "💖资源1",
      "type": 1,
      "style": {
        "type": "rect",
        "ratio": 1.6
      },
      "api": "https://ckzy.me/api.php/provide/vod/",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "changeable": 0
    },
    {
      "key": "ck1",
      "name": "🎀CK资源2",
      "type": 0,
      "api": "https://ckzy.me/api.php/provide/vod/at/xml/",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 0,
      "jar": "https://raw.iqiq.io/rrzt/home-gitea-fuli18/main/jar/0820.jar"
    },
    {
      "key": "ck2",
      "name": "CK资源3",
      "type": 0,
      "api": "https://ckzy.me/api.php/provide/vod/?ac=list",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 0
    },
    {
      "key": "CK3",
      "name": "CK资源18",
      "type": 0,
      "api": "https://ckzy.me/api.php/provide/vod/at/xml/?ac=list",
      "playUrl": "",
      "categories": []
    },
    {
      "key": "南国",
      "name": "💖南国",
      "type": 1,
      "style": {
        "type": "rect",
        "ratio": 1.6
      },
      "api": "https://api.sexnguon.com/api.php/provide/vod/",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "changeable": 0
    },
    {
      "key": "易看",
      "name": "💖易看",
      "type": 1,
      "style": {
        "type": "rect",
        "ratio": 1.6
      },
      "api": "https://api.yikanapi.com/api.php/provide/vod/",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "changeable": 0
    },
    {
      "key": "葡萄",
      "name": "💖葡萄",
      "type": 1,
      "style": {
        "type": "rect",
        "ratio": 1.6
      },
      "api": "https://caiji.putaozyw.net/inc/apijson_vod.php",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "changeable": 0
    },
    {
      "key": "葡萄1",
      "name": "🐞🐞🐞葡萄18",
      "type": 1,
      "api": "https://api.putaozy.net/inc/apijson_vod.php",
      "searchable": 1,
      "quickSearch": 0,
      "filterable": 1
    },
    {
      "key": "森林",
      "name": "💖森林",
      "type": 1,
      "style": {
        "type": "rect",
        "ratio": 1.6
      },
      "api": "https://beiyong.slapibf.com/api.php/provide/vod/?ac=list",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "changeable": 0
    },
    {
      "key": "玉兔",
      "name": "💖玉兔",
      "type": 1,
      "style": {
        "type": "rect",
        "ratio": 1.6
      },
      "api": "https://apiyutu.com/api.php/provide/vod/",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "changeable": 0,
      "categories": [
        "精品推荐",
        "国产精品",
        "主播秀色",
        "日本有码",
        "日本无码",
        "中文字幕",
        "童颜巨乳",
        "性感人妻",
        "强奸乱伦",
        "欧美情色",
        "童真萝莉",
        "三级伦理",
        "卡通动漫",
        "丝袜OL",
        "口爆颜射",
        "自拍偷拍",
        "日本片商",
        "Cosplay",
        "素人自拍",
        "台湾色情",
        "韩国自拍",
        "性感港姐",
        "东南亚情色",
        "凌辱束缚",
        "剧情介绍",
        "多P3P",
        "91系列",
        "网红系列",
        "野外系列",
        "女仆系列",
        "学生中出",
        "性感旗袍",
        "兽耳作品",
        "瑜伽裤",
        "骚货护士",
        "及膝袜",
        "网曝系列",
        "麻豆传媒",
        "女同人妖",
        "恋腿癖"
      ]
    },
    {
      "key": "玉兔资源",
      "name": "玉兔资源",
      "type": 1,
      "api": "https://apiyutu.com/api.php/provide/vod/?ac=list",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 0
    },
    {
      "key": "森林",
      "name": "💖森林",
      "type": 1,
      "style": {
        "type": "rect",
        "ratio": 1.6
      },
      "api": "https://slapibf.com/api.php/provide/vod/",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "changeable": 0,
      "categories": [
        "精品推荐",
        "国产色情",
        "主播直播",
        "亚洲无码",
        "亚洲有码",
        "中文字幕",
        "巨乳美乳",
        "人妻熟女",
        "强奸乱伦",
        "欧美精品",
        "萝莉少女",
        "伦理三级",
        "成人动漫",
        "自拍偷拍",
        "制服丝袜",
        "口交颜射",
        "日本精品",
        "Cosplay",
        "素人自拍",
        "台湾辣妹",
        "韩国御姐",
        "唯美港姐",
        "东南亚AV",
        "欺辱凌辱",
        "剧情介绍",
        "多人多P",
        "91探花",
        "网红流出",
        "野外露出",
        "古装扮演",
        "女优系列",
        "可爱学生",
        "风情旗袍",
        "兽耳系列",
        "瑜伽裤",
        "闷骚护士",
        "过膝袜",
        "网曝门",
        "传媒出品",
        "女同性恋",
        "男同性恋",
        "恋腿狂魔"
      ]
    },
    {
      "key": "久久",
      "name": "💖久久热",
      "type": 1,
      "style": {
        "type": "rect",
        "ratio": 1.6
      },
      "api": "https://99reapi.com/api.php/provide/vod/at/json/",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "changeable": 0
    },
    {
      "key": "黄瓜",
      "name": "💖黄瓜",
      "type": 1,
      "style": {
        "type": "rect",
        "ratio": 1.6
      },
      "api": "https://www.avre06.com/api.php/provide/vod",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "changeable": 0
    },
    {
      "key": "看看",
      "name": "💖看看",
      "type": 1,
      "style": {
        "type": "rect",
        "ratio": 1.6
      },
      "api": "https://kkzy.me/api.php/provide/vod",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "changeable": 0
    },
    {
      "key": "丝袜",
      "name": "💖丝袜",
      "type": 1,
      "style": {
        "type": "rect",
        "ratio": 1.6
      },
      "api": "https://www.siwazyw.tv/api.php/provide/vod",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "changeable": 0
    },
    {
      "key": "甜蜜",
      "name": "💖甜蜜",
      "type": 1,
      "style": {
        "type": "rect",
        "ratio": 1.6
      },
      "api": "https://timizy10.cc/api.php/provide/vod/?ac=list",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "changeable": 0
    },
    {
      "key": "玩偶",
      "name": "玩偶",
      "type": 3,
      "api": "csp_Doll",
      "jar": "https://gitee.com/rrzt188/home/raw/master/jar/pg240409.jar;md5;20951b7b8b4979ec1214839a2b2e36b8",
      "searchable": 1,
      "recordable": 0,
      "style": {
        "type": "rect",
        "ratio": 1.309
      }
    },
    {
      "key": "玩偶2",
      "name": "💔玩偶(翻)",
      "type": 3,
      "api": "csp_Doll",
      "searchable": 1,
      "quickSearch": 1,
      "changeable": 1,
      "recordable": 0,
      "style": {
        "type": "rect",
        "ratio": 1.309
      },
      "ext": "$$$socks5://127.0.0.1:10072|socks5://127.0.0.1:10073$$$null$$$1"
    },
    {
      "key": "MissAV",
      "name": "💔MissAV(翻)",
      "type": 3,
      "api": "csp_Miss",
      "searchable": 1,
      "quickSearch": 1,
      "changeable": 1,
      "filterable": 0,
      "style": {
        "type": "rect",
        "ratio": 1.78
      },
      "timeout": 60
    },
    {
      "key": "Jable",
      "name": "💔Jable(翻)",
      "type": 3,
      "api": "csp_Jable",
      "searchable": 1,
      "quickSearch": 1,
      "changeable": 1,
      "filterable": 0,
      "style": {
        "type": "rect",
        "ratio": 1.77
      },
      "timeout": 60
    },
    {
      "key": "Cable",
      "name": "💔CableAV(翻)",
      "type": 3,
      "api": "csp_Cable",
      "searchable": 1,
      "quickSearch": 1,
      "changeable": 1,
      "filterable": 0,
      "timeout": 60
    },
    {
      "key": "八八八",
      "name": "💔八八八(翻)",
      "type": 3,
      "api": "csp_Top888",
      "searchable": 1,
      "quickSearch": 1,
      "changeable": 1,
      "recordable": 0,
      "style": {
        "type": "rect",
        "ratio": 1.309
      },
      "timeout": 60
    },
    {
      "key": "色花堂",
      "name": "💔色花堂(翻)",
      "type": 3,
      "api": "csp_SeHuaTang",
      "searchable": 1,
      "quickSearch": 1,
      "changeable": 1,
      "filterable": 0,
      "timeout": 60,
      "ext": "null$$$proxy",
      "style": {
        "type": "rect",
        "ratio": 1.5
      }
    },
    {
      "key": "Xojav",
      "name": "💔XOJav(翻)",
      "type": 3,
      "api": "csp_Xojav",
      "searchable": 1,
      "quickSearch": 1,
      "changeable": 1,
      "filterable": 0,
      "timeout": 60,
      "ext": "null$$$proxy",
      "style": {
        "type": "rect",
        "ratio": 1.5
      }
    },
    {
      "key": "91md",
      "name": "🐞🔞91麻豆1",
      "type": 1,
      "api": "https://91md.me/api.php/provide/vod/from/mdm3u8/",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 0
    },
    {
      "key": "🔞91麻豆",
      "name": "🐞🔞91麻豆2",
      "type": 1,
      "api": "https://91md.me/api.php/provide/vod/",
      "searchable": 0,
      "quickSearch": 0
    },
    {
      "key": "JL",
      "name": "佳丽1",
      "type": 0,
      "api": "https://jializyzapi.com/api.php/provide/vod/at/xml/",
      "playUrl": "json:http://127.0.0.1:10079/parse/?thread=0&proxy=proxy&url=",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 0
    },
    {
      "key": "jializyzapi.com",
      "name": "佳丽2",
      "type": 1,
      "api": "http://www.jializyzapi.com/api.php/provide/vod/",
      "playUrl": "json:http://127.0.0.1:10079/parse/?thread=0&proxy=proxy&url=",
      "quickSearch": 1,
      "searchable": 1,
      "filterable": 1
    },
    {
      "key": "🔞秀色资源",
      "name": "🔞秀色资源",
      "type": 1,
      "api": "https://api.xiuseapi.com/api.php/provide/vod/",
      "searchable": 0,
      "quickSearch": 0
    },
    {
      "key": "sw",
      "name": "🐞🐞🐞🐞🐞🔞丝袜资源1",
      "type": 0,
      "api": "https://siwazyw.cc/api.php/provide/vod/at/xml/",
      "playUrl": "json:http://127.0.0.1:10079/parse/?thread=0&proxy=proxy&url=",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 0
    },
    {
      "key": "🔞丝袜资源",
      "name": "🐞🐞🐞🐞🐞🔞丝袜资源2",
      "type": 1,
      "api": "https://siwazyw.cc/api.php/provide/vod/",
      "playUrl": "json:http://127.0.0.1:10079/parse/?thread=0&proxy=proxy&url=",
      "searchable": 0,
      "quickSearch": 0
    },
    {
      "key": "🔞酷豆2",
      "name": "🐞🔞酷豆2",
      "type": 1,
      "api": "https://api.kdapi.info/api.php/provide/vod/",
      "searchable": 0,
      "quickSearch": 0
    },
    {
      "key": "kd",
      "name": "🎀酷豆1",
      "type": 0,
      "api": "https://api.kdapi.info/api.php/provide/vod/at/xml/",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 0,
      "jar": "https://raw.iqiq.io/rrzt/home-gitea-fuli18/main/jar/0820.jar"
    },
    {
      "key": "🔞精工厂资源",
      "name": "🐞🐞🔞精工厂3",
      "type": 0,
      "api": "https://jgczyapi.com/home/cjapi/kld2/mc10/vod/xml",
      "searchable": 0,
      "quickSearch": 0
    },
    {
      "key": "精工厂",
      "name": "🐞精工厂2",
      "type": 0,
      "api": "https://jgczyapi.com/home/cjapi/kld2/mc/vod/xml",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1
    },
    {
      "key": "精工厂1",
      "name": "🐞精工厂1",
      "type": 0,
      "api": "https://jgczyapi.com/home/cjapi/kld2/mc/vod/xml?ac=list&pg=1&ps=20&wd=&cid=0&h=0&ids=",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1
    },
    {
      "key": "yk",
      "name": "影库资源3",
      "type": 1,
      "api": "https://api.ykapi.net/api.php/provide/vod/from/ykm3u8/",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 0
    },
    {
      "key": "🔞影库资源",
      "name": "🔞影库资源2",
      "type": 1,
      "api": "https://api.ykapi.net/api.php/provide/vod/",
      "searchable": 0,
      "quickSearch": 0
    },
    {
      "key": "影库资源-伦理",
      "name": "影库资源1",
      "type": 1,
      "api": "https://api.ykapi.net/api.php/provide/vod/?ac=list",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1
    },
    {
      "key": "diand",
      "name": "🐞🐞🔞点点娱乐1",
      "type": 0,
      "api": "https://xx55zyapi.com/home/cjapi/ascf/mc/vod/xml",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 0
    },
    {
      "key": "🔞点点娱乐",
      "name": "🐞🐞🔞点点娱乐2",
      "type": 0,
      "api": "https://xx55zyapi.com/home/cjapi/ascf/mc10/vod/xml",
      "searchable": 0,
      "quickSearch": 0
    },
    {
      "key": "afasu",
      "name": "小湿妹资源(已修复)",
      "type": 0,
      "api": "https://www.afasu.com/api/xml.php",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1
    },
    {
      "key": "huakui",
      "name": "3️⃣1️⃣",
      "type": 1,
      "api": "https://caiji.huakuiapi.com/inc/apijson_vod.php",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1
    },
    {
      "key": "sbzy",
      "name": "3️⃣2️⃣",
      "type": 0,
      "api": "http://www.shabizy.com:777/inc/sea",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1
    },
    {
      "key": "xjiejie",
      "name": "3️⃣3️⃣",
      "type": 0,
      "api": "https://xjjzyapi.com/home/cjapi/askl/mc10/vod/xml",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1
    },
    {
      "key": "tianal",
      "name": "3️⃣4️⃣",
      "type": 0,
      "api": "http://www.987caiji.com/api/max.php",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1
    },
    {
      "key": "99zy",
      "name": "3️⃣5️⃣",
      "type": 1,
      "api": "http://99zy.pw/api.php/provide/vod/",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1
    },
    {
      "key": "kudou",
      "name": "3️⃣6️⃣",
      "type": 1,
      "api": "https://kudouzy.com/api.php/provide/vod/",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1
    },
    {
      "key": "kulunli",
      "name": "3️⃣7️⃣",
      "type": 1,
      "api": "https://api.kudian70.com/api.php/provide/vod/",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1
    },
    {
      "key": "aiboz",
      "name": "3️⃣8️⃣",
      "type": 1,
      "api": "https://cj.apiabzy.com/api.php/provide/vod/",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1
    },
    {
      "key": "a688zy",
      "name": "3️⃣9️⃣",
      "type": 1,
      "api": "http://m.7777688.com/inc/apijson.php",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1
    },
    {
      "key": "sesez",
      "name": "4️⃣0️⃣",
      "type": 0,
      "api": "http://secj8.com/inc/sapi.php?ac=videolist",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1
    },
    {
      "key": "99zyyy",
      "name": "4️⃣1️⃣",
      "type": 0,
      "api": "http://99zywcj.com/inc/sapi.php?ac=videolist",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1
    },
    {
      "key": "langc",
      "name": "4️⃣3️⃣",
      "type": 1,
      "api": "http://langchaozy11.com/api.php/provide/vod/",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1
    },
    {
      "key": "f2d",
      "name": "4️⃣4️⃣",
      "type": 0,
      "api": "http://f2dcj6.com/sapi?ac=videolist",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1
    },
    {
      "key": "4000",
      "name": "4️⃣6️⃣",
      "type": 1,
      "api": "http://www.4000zy.com/api.php/provide/vod/",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1
    },
    {
      "key": "smt",
      "name": "4️⃣7️⃣",
      "type": 1,
      "api": "http://51smt4.xyz/api.php/provide/vod/",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1
    },
    {
      "key": "523",
      "name": "4️⃣8️⃣",
      "type": 1,
      "api": "https://caiji.523zyw.com/inc/apijson_vod.php",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1
    },
    {
      "key": "mgzy",
      "name": "4️⃣9️⃣",
      "type": 1,
      "api": "https://mgzyz1.com/api.php/provide/vod/",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1
    },
    {
      "key": "010",
      "name": "5️⃣0️⃣",
      "type": 0,
      "api": "http://www.010aizy.com/API/macs.php",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1
    },
    {
      "key": "523专场",
      "name": "523采集",
      "type": 1,
      "api": "https://523zyw.me/inc/apijson_vod.php",
      "playUrl": "",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "categories": [
        "国产精品",
        "主播精选",
        "微拍福利",
        "日韩有码",
        "日韩无码",
        "欧美风情",
        "伦理综艺",
        "VR影院",
        "成人动漫",
        "VIP视频",
        "伦理三级片"
      ]
    },
    {
      "key": "yaya",
      "name": "雅雅",
      "type": 3,
      "api": "csp_XYQHiker",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 0,
      "ext": "https://raw.iqiq.io/rrzt/home-gitea-fuli18/main/json/yaya.json",
      "jar": "https://raw.iqiq.io/rrzt/home-gitea-fuli18/main/jar/fan.jar;md5;65cfb7372116b05de2fa2041aeb16252"
    },
    {
      "key": "secj8.com",
      "name": "成人07",
      "type": 0,
      "api": "http://secj8.com/inc/sapi.php?ac=videolist",
      "searchable": 1
    },
    {
      "key": "madouse.la",
      "name": "成人17",
      "type": 1,
      "api": "http://madouse.la/api.php/provide/vod/",
      "searchable": 1
    },
    {
      "key": "xjjzyapi.com",
      "name": "🐞🐞🐞🐞成人18",
      "type": 0,
      "api": "http://xjjzyapi.com/home/cjapi/askl/mc10/vod/xml",
      "searchable": 1
    },
    {
      "key": "888dav.com",
      "name": "成人26",
      "type": 1,
      "api": "https://www.888dav.com/api.php/provide/vod/",
      "searchable": 1
    },
    {
      "key": "mgzyz1.com",
      "name": "成人28",
      "type": 1,
      "api": "https://mgzyz1.com/api.php/provide/vod/",
      "searchable": 1
    },
    {
      "key": "caiji.naichaapi.com",
      "name": "成人61",
      "type": 1,
      "api": "https://caiji.naichaapi.com/inc/apijson_vod.php",
      "searchable": 1
    },
    {
      "key": "madouse.la",
      "name": "成人01",
      "type": 1,
      "api": "http://madouse.la/api.php/provide/vod/",
      "quickSearch": 1,
      "searchable": 1,
      "filterable": 1
    },
    {
      "key": "51smt4.xyz",
      "name": "成人02",
      "type": 1,
      "api": "http://51smt4.xyz/api.php/provide/vod/",
      "quickSearch": 1,
      "searchable": 1,
      "filterable": 1
    },
    {
      "key": "cjmygzy.com",
      "name": "成人05",
      "type": 0,
      "api": "http://cjmygzy.com/inc/sapi.php?ac=videolist",
      "quickSearch": 1,
      "searchable": 1,
      "filterable": 1
    },
    {
      "key": "jcspcj8.com",
      "name": "成人06",
      "type": 0,
      "api": "http://jcspcj8.com/api?ac=videolist",
      "quickSearch": 1,
      "searchable": 1,
      "filterable": 1
    },
    {
      "key": "secj8.com",
      "name": "成人08",
      "type": 0,
      "api": "http://secj8.com/inc/sapi.php?ac=videolist",
      "quickSearch": 1,
      "searchable": 1,
      "filterable": 1
    },
    {
      "key": "api.kudian70.com",
      "name": "成人10",
      "type": 1,
      "api": "http://api.kudian70.com/api.php/provide/vod/",
      "quickSearch": 1,
      "searchable": 1,
      "filterable": 1
    },
    {
      "key": "apilj.com",
      "name": "成人11",
      "type": 1,
      "api": "http://apilj.com/api.php/provide/vod/at/json/",
      "quickSearch": 1,
      "searchable": 1,
      "filterable": 1
    },
    {
      "key": "zmcj88.com",
      "name": "成人12",
      "type": 0,
      "api": "http://zmcj88.com/sapi?ac=videolist",
      "quickSearch": 1,
      "searchable": 1,
      "filterable": 1
    },
    {
      "key": "api.putaozy.net",
      "name": "成人13",
      "type": 1,
      "api": "http://api.putaozy.net/inc/apijson_vod.php",
      "quickSearch": 1,
      "searchable": 1,
      "filterable": 1
    },
    {
      "key": "mygzycj.com",
      "name": "成人14",
      "type": 0,
      "api": "http://mygzycj.com/api.php?ac=list",
      "quickSearch": 1,
      "searchable": 1,
      "filterable": 1
    },
    {
      "key": "llzxcj.com",
      "name": "成人15",
      "type": 0,
      "api": "http://llzxcj.com/inc/sck.php?ac=videolist",
      "quickSearch": 1,
      "searchable": 1,
      "filterable": 1
    },
    {
      "key": "99zywcj.com",
      "name": "成人16",
      "type": 0,
      "api": "http://99zywcj.com/inc/sapi.php?ac=videolist",
      "quickSearch": 1,
      "searchable": 1,
      "filterable": 1
    },
    {
      "key": "f2dcj6.com",
      "name": "成人18",
      "type": 0,
      "api": "http://f2dcj6.com/sapi?ac=videolist",
      "quickSearch": 1,
      "searchable": 1,
      "filterable": 1
    },
    {
      "key": "sdszyapi.com",
      "name": "成人20",
      "type": 0,
      "api": "http://sdszyapi.com/home/cjapi/asbb/mc10/vod/xml",
      "quickSearch": 1,
      "searchable": 1,
      "filterable": 1
    },
    {
      "key": "010aizy.com",
      "name": "成人21",
      "type": 0,
      "api": "http://www.010aizy.com/API/macs.php",
      "quickSearch": 1,
      "searchable": 1,
      "filterable": 1
    },
    {
      "key": "api.kdapi.info",
      "name": "成人23",
      "type": 1,
      "api": "http://api.kdapi.info/api.php/provide/vod/",
      "quickSearch": 1,
      "searchable": 1,
      "filterable": 1
    },
    {
      "key": "xjjzyapi.com",
      "name": "成人24",
      "type": 0,
      "api": "http://xjjzyapi.com/home/cjapi/askl/mc10/vod/xml",
      "quickSearch": 1,
      "searchable": 1,
      "filterable": 1
    },
    {
      "key": "99zy.pw",
      "name": "成人25",
      "type": 1,
      "api": "http://99zy.pw/api.php/provide/vod/",
      "quickSearch": 1,
      "searchable": 1,
      "filterable": 1
    },
    {
      "key": "caiji25.com",
      "name": "成人26",
      "type": 0,
      "api": "http://www.caiji25.com/home/cjapi/p0as/mc10/vod/xml",
      "quickSearch": 1,
      "searchable": 1,
      "filterable": 1
    },
    {
      "key": "caiji21.com",
      "name": "成人27",
      "type": 0,
      "api": "http://www.caiji21.com/home/cjapi/klkl/mc10/vod/xml",
      "quickSearch": 1,
      "searchable": 1,
      "filterable": 1
    },
    {
      "key": "caiji26.com",
      "name": "成人28",
      "type": 0,
      "api": "http://caiji26.com/home/cjapi/p0g8/mc10/vod/xml",
      "quickSearch": 1,
      "searchable": 1,
      "filterable": 1
    },
    {
      "key": "caiji24.com",
      "name": "成人29",
      "type": 0,
      "api": "http://www.caiji24.com/home/cjapi/p0d2/mc10/vod/xml",
      "quickSearch": 1,
      "searchable": 1,
      "filterable": 1
    },
    {
      "key": "leyuzyapi.com",
      "name": "成人31",
      "type": 1,
      "api": "https://www.leyuzyapi.com/inc/apijson_vod.php",
      "quickSearch": 1,
      "searchable": 1,
      "filterable": 1
    },
    {
      "key": "888dav.com",
      "name": "成人33",
      "type": 1,
      "api": "https://www.888dav.com/api.php/provide/vod/",
      "quickSearch": 1,
      "searchable": 1,
      "filterable": 1
    },
    {
      "key": "987caiji.com",
      "name": "成人34",
      "type": 0,
      "api": "http://www.987caiji.com/api/max.php",
      "quickSearch": 1,
      "searchable": 1,
      "filterable": 1
    },
    {
      "key": "mgzyz1.com",
      "name": "成人35",
      "type": 1,
      "api": "https://mgzyz1.com/api.php/provide/vod/",
      "quickSearch": 1,
      "searchable": 1,
      "filterable": 1
    },
    {
      "key": "mgav1.cc",
      "name": "成人37",
      "type": 0,
      "api": "https://www.mgav1.cc/api.php/provide/vod/at/xml",
      "quickSearch": 1,
      "searchable": 1,
      "filterable": 1
    },
    {
      "key": "caiji07.com",
      "name": "成人39",
      "type": 0,
      "api": "https://www.caiji07.com/home/cjapi/cfcf/mc10/vod/xml",
      "quickSearch": 1,
      "searchable": 1,
      "filterable": 1
    },
    {
      "key": "caiji02.com",
      "name": "成人41",
      "type": 0,
      "api": "https://www.caiji02.com/home/cjapi/cfas/mc10/vod/xml",
      "quickSearch": 1,
      "searchable": 1,
      "filterable": 1
    },
    {
      "key": "caiji.huakuiapi.com",
      "name": "成人42",
      "type": 1,
      "api": "https://caiji.huakuiapi.com/inc/apijson_vod.php",
      "quickSearch": 1,
      "searchable": 1,
      "filterable": 1
    },
    {
      "key": "caiji01.com",
      "name": "成人43",
      "type": 0,
      "api": "https://www.caiji01.com/home/cjapi/cfd2/mc10/vod/xml",
      "quickSearch": 1,
      "searchable": 1,
      "filterable": 1
    },
    {
      "key": "caiji08.com",
      "name": "成人45",
      "type": 0,
      "api": "https://www.caiji08.com/home/cjapi/cfkl/mc10/vod/xml",
      "quickSearch": 1,
      "searchable": 1,
      "filterable": 1
    },
    {
      "key": "caiji09.com",
      "name": "成人48",
      "type": 0,
      "api": "https://www.caiji09.com/home/cjapi/cfp0/mc10/vod/xml",
      "quickSearch": 1,
      "searchable": 1,
      "filterable": 1
    },
    {
      "key": "dmmapi.com",
      "name": "成人49",
      "type": 0,
      "api": "https://www.dmmapi.com/home/cjapi/asd2c7/mc10/vod/xml",
      "quickSearch": 1,
      "searchable": 1,
      "filterable": 1
    },
    {
      "key": "caiji.caomeiapi.com",
      "name": "成人52",
      "type": 1,
      "api": "https://caiji.caomeiapi.com/inc/apijson_vod.php",
      "quickSearch": 1,
      "searchable": 1,
      "filterable": 1
    },
    {
      "key": "caiji.naichaapi.com",
      "name": "成人53",
      "type": 1,
      "api": "https://caiji.naichaapi.com/inc/apijson_vod.php",
      "quickSearch": 1,
      "searchable": 1,
      "filterable": 1
    },
    {
      "key": "caiji05.com",
      "name": "成人54",
      "type": 0,
      "api": "https://www.caiji05.com/home/cjapi/cfda/mc10/vod/xml",
      "quickSearch": 1,
      "searchable": 1,
      "filterable": 1
    },
    {
      "key": "caiji10.com",
      "name": "成人56",
      "type": 0,
      "api": "https://www.caiji10.com/home/cjapi/cfs6/mc10/vod/xml",
      "quickSearch": 1,
      "searchable": 1,
      "filterable": 1
    },
    {
      "key": "caiji03.com",
      "name": "成人57",
      "type": 0,
      "api": "https://www.caiji03.com/home/cjapi/cfg8/mc10/vod/xml",
      "quickSearch": 1,
      "searchable": 1,
      "filterable": 1
    },
    {
      "key": "kudouzy.com",
      "name": "成人58",
      "type": 1,
      "api": "https://kudouzy.com/api.php/provide/vod/",
      "quickSearch": 1,
      "searchable": 1,
      "filterable": 1
    },
    {
      "key": "caiji.523zyw.com",
      "name": "成人60",
      "type": 1,
      "api": "https://caiji.523zyw.com/inc/apijson_vod.php",
      "quickSearch": 1,
      "searchable": 1,
      "filterable": 1
    },
    {
      "key": "caiji04.com",
      "name": "成人61",
      "type": 0,
      "api": "https://www.caiji04.com/home/cjapi/cfc7/mc10/vod/xml",
      "quickSearch": 1,
      "searchable": 1,
      "filterable": 1
    },
    {
      "key": "52zyapi.com",
      "name": "成人62",
      "type": 0,
      "api": "https://52zyapi.com/home/cjapi/asda/mc10/vod/xml",
      "quickSearch": 1,
      "searchable": 1,
      "filterable": 1
    },
    {
      "key": "caiji22.com",
      "name": "成人63",
      "type": 0,
      "api": "https://www.caiji22.com/home/cjapi/klp0/mc10/vod/xml",
      "quickSearch": 1,
      "searchable": 1,
      "filterable": 1
    },
    {
      "key": "caiji23.com",
      "name": "成人67",
      "type": 0,
      "api": "https://www.caiji23.com/home/cjapi/kls6/mc10/vod/xml",
      "quickSearch": 1,
      "searchable": 1,
      "filterable": 1
    },
    {
      "key": "cj.apiabzy.com",
      "name": "成人72",
      "type": 1,
      "api": "http://cj.apiabzy.com/api.php/provide/vod/",
      "quickSearch": 1,
      "searchable": 1,
      "filterable": 1
    },
    {
      "key": "csp_xBPQ_香蕉视频",
      "name": "🐞🐞🐞🐞香蕉视频",
      "type": 3,
      "api": "csp_xBPQ",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "ext": "https://raw.iqiq.io/rrzt/home-gitea-fuli18/main/json/香蕉视频.json"
    },
    {
      "key": "奶茶资源",
      "name": "奶茶资源",
      "type": 1,
      "api": "https://caiji.naichaapi.com/inc/apijson_vod.php",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1
    },
    {
      "key": "色色资源",
      "name": "色色资源",
      "type": 0,
      "api": "http://secj8.com/inc/sapi.php?ac=videolist",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1
    },
    {
      "key": "酷伦理",
      "name": "酷伦理-伦理",
      "type": 1,
      "api": "https://api.kudian70.com/api.php/provide/vod/",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1
    },
    {
      "key": "csp_GitCafe",
      "name": "🐞小纸条",
      "type": 3,
      "api": "csp_GitCafe",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1
    },
    {
      "key": "csp_AliPanSou",
      "name": "🐞云喵搜📵",
      "type": 3,
      "api": "csp_AliPanSou",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1
    },
    {
      "key": "csp_xBPQ_天天综合",
      "name": "天天综合",
      "type": 3,
      "api": "csp_xBPQ",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "ext": "https://raw.iqiq.io/rrzt/home-gitea-fuli18/main/MEOWXB/18/天天综合.json"
    },
    {
      "key": "csp_xBPQ_天天直播",
      "name": "天天直播",
      "type": 3,
      "api": "csp_xBPQ",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "ext": "https://raw.iqiq.io/rrzt/home-gitea-fuli18/main/MEOWXB/18/天天直播.json"
    },
    {
      "key": "csp_xBPQ_新香蕉久久热",
      "name": "新香蕉久久热",
      "type": 3,
      "api": "csp_xBPQ",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "ext": "https://raw.iqiq.io/rrzt/home-gitea-fuli18/main/MEOWXB/18/新香蕉久久热.json"
    },
    {
      "key": "csp_xBPQ_新香蕉废柴网",
      "name": "新香蕉废柴网",
      "type": 3,
      "api": "csp_xBPQ",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "ext": "https://raw.iqiq.io/rrzt/home-gitea-fuli18/main/MEOWXB/18/新香蕉废柴网.json"
    },
    {
      "key": "csp_xBPQ_新香蕉国产传媒",
      "name": "新香蕉国产传媒",
      "type": 3,
      "api": "csp_xBPQ",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "ext": "https://raw.iqiq.io/rrzt/home-gitea-fuli18/main/MEOWXB/18/新香蕉国产传媒.json"
    },
    {
      "key": "csp_xBPQ_新香蕉超清资源",
      "name": "新香蕉超清资源",
      "type": 3,
      "api": "csp_xBPQ",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "ext": "https://raw.iqiq.io/rrzt/home-gitea-fuli18/main/MEOWXB/18/新香蕉超清资源.json"
    },
    {
      "key": "csp_xBPQ_新香蕉麻豆女优",
      "name": "新香蕉麻豆女优",
      "type": 3,
      "api": "csp_xBPQ",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "ext": "https://raw.iqiq.io/rrzt/home-gitea-fuli18/main/MEOWXB/18/新香蕉麻豆女优.json"
    },
    {
      "key": "csp_xBPQ_新香蕉实时直播",
      "name": "新香蕉实时直播",
      "type": 3,
      "api": "csp_xBPQ",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "ext": "https://raw.iqiq.io/rrzt/home-gitea-fuli18/main/MEOWXB/18/新香蕉实时直播.json"
    },
    {
      "key": "csp_xBPQ_新香蕉AV解说",
      "name": "新香蕉AV解说",
      "type": 3,
      "api": "csp_xBPQ",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "ext": "https://raw.iqiq.io/rrzt/home-gitea-fuli18/main/MEOWXB/18/新香蕉AV解说.json"
    },
    {
      "key": "csp_xBPQ_聚优直播",
      "name": "聚优直播",
      "type": 3,
      "api": "csp_xBPQ",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "ext": "https://raw.iqiq.io/rrzt/home-gitea-fuli18/main/MEOWXB/18/聚优直播.json"
    },
    {
      "key": "csp_xBPQ_实时直播",
      "name": "实时直播",
      "type": 3,
      "api": "csp_xBPQ",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "ext": "https://raw.iqiq.io/rrzt/home-gitea-fuli18/main/MEOWXB/18/实时直播.json"
    },
    {
      "key": "csp_xBPQ_叫床吧",
      "name": "叫床吧️",
      "type": 3,
      "api": "csp_xBPQ",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "ext": "https://raw.iqiq.io/rrzt/home-gitea-fuli18/main/MEOWXB/18/叫床吧.json"
    },
    {
      "key": "csp_xBPQ_banan",
      "name": "banan",
      "type": 3,
      "api": "csp_xBPQ",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "ext": "https://raw.iqiq.io/rrzt/home-gitea-fuli18/main/MEOWXB/18/banan.json"
    },
    {
      "key": "csp_xBPQ_西瓜影视",
      "name": "西瓜影视",
      "type": 3,
      "api": "csp_xBPQ",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "ext": "https://raw.iqiq.io/rrzt/home-gitea-fuli18/main/MEOWXB/18/西瓜影视.json"
    },
    {
      "key": "csp_xBPQ-爱看影院",
      "name": "爱看影院️",
      "type": 3,
      "api": "csp_xBPQ",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "ext": "https://raw.iqiq.io/rrzt/home-gitea-fuli18/main/MEOWXB/18/爱看影院.json"
    },
    {
      "key": "csp_xBPQ-四虎影院",
      "name": "四虎影院️",
      "type": 3,
      "api": "csp_xBPQ",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "ext": "https://raw.iqiq.io/rrzt/home-gitea-fuli18/main/MEOWXB/18/四虎影院.json"
    },
    {
      "key": "csp_xBPQ_GAOAA",
      "name": "GAOAA",
      "type": 3,
      "api": "csp_xBPQ",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "ext": "https://raw.iqiq.io/rrzt/home-gitea-fuli18/main/MEOWXB/18/GAOAA.json"
    },
    {
      "key": "csp_xBPQ_AVideo",
      "name": "AVideo",
      "type": 3,
      "api": "csp_xBPQ",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "ext": "https://raw.iqiq.io/rrzt/home-gitea-fuli18/main/MEOWXB/18/AVideo.json"
    },
    {
      "key": "csp_黄仓库",
      "name": "黄仓库[SP]",
      "api": "csp_Hsck",
      "type": 3,
      "filterable": 1,
      "quickSearch": 1,
      "searchable": 1,
      "ext": "https://www.javsee.men/",
      "jar": "https://gitee.com/rrzt188/home/raw/master/jar/zy.jar"
    },
    {
      "key": "csp_xBPQ_性欲轮回[分类]",
      "name": "性欲轮回[分类]",
      "type": 3,
      "api": "csp_xBPQ",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "ext": "https://raw.iqiq.io/rrzt/home-gitea-fuli18/main/MEOWXB/18/性欲轮回[分类].json"
    },
    {
      "key": "csp_xBPQ_右手影院",
      "name": "右手影院",
      "type": 3,
      "api": "csp_xBPQ",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "ext": "https://raw.iqiq.io/rrzt/home-gitea-fuli18/main/MEOWXB/18/右手影院.json"
    },
    {
      "key": "drpy_js_猫了个咪",
      "name": "猫了个咪[DRPY18]",
      "type": 3,
      "api": "https://raw.iqiq.io/rrzt/home-gitea-fuli18/main/18/js/lib/drpy.min.js",
      "ext": "https://raw.iqiq.io/rrzt/home-gitea-fuli18/main/18/js/js/猫了个咪.js"
    },
    {
      "key": "drpy_js_吸瓜",
      "name": "吸瓜[DRPY18]",
      "type": 3,
      "api": "https://raw.iqiq.io/rrzt/home-gitea-fuli18/main/18/js/lib/drpy.min.js",
      "ext": "https://raw.iqiq.io/rrzt/home-gitea-fuli18/main/18/js/js/吸瓜.js"
    },
    {
      "key": "drpy_js_黄瓜TV",
      "name": "黄瓜TV[DRPY18]",
      "type": 3,
      "api": "https://raw.iqiq.io/rrzt/home-gitea-fuli18/main/18/js/lib/drpy.min.js",
      "ext": "https://raw.iqiq.io/rrzt/home-gitea-fuli18/main/18/js/js/黄瓜TV.js"
    },
    {
      "key": "drpy_js_banan",
      "name": "banan[DRPY18]",
      "type": 3,
      "api": "https://raw.iqiq.io/rrzt/home-gitea-fuli18/main/18/js/lib/drpy.min.js",
      "ext": "https://raw.iqiq.io/rrzt/home-gitea-fuli18/main/18/js/js/banan.js"
    },
    {
      "key": "csp_xBPQ_掏爱撸",
      "name": "掏爱撸",
      "type": 3,
      "api": "csp_xBPQ",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "ext": "https://raw.iqiq.io/rrzt/home-gitea-fuli18/main/MEOWXB/18/掏爱撸.json"
    },
    {
      "key": "csp_XYQHiker_18AV",
      "name": "18AV(XYQH)",
      "type": 3,
      "api": "csp_XYQHiker",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "ext": "https://raw.iqiq.io/rrzt/home-gitea-fuli18/main/MEOWXB/18/18av2.json"
    },
    {
      "key": "dr_Missav",
      "name": "Missav(道长)",
      "type": 1,
      "api": "https://raw.iqiq.io/rrzt/home-gitea-fuli18/main/18/js/lib/drpy.min.js",
      "ext": "https://raw.iqiq.io/rrzt/home-gitea-fuli18/main/18/js/js/18av.js",
      "searchable": 2,
      "quickSearch": 1,
      "filterable": 1
    },
    {
      "key": "dr_养端",
      "name": "养端(道长)",
      "type": 1,
      "api": "https://raw.iqiq.io/rrzt/home-gitea-fuli18/main/18/js/lib/drpy.min.js",
      "ext": "https://raw.iqiq.io/rrzt/home-gitea-fuli18/main/18/js/js/养端.js",
      "searchable": 2,
      "quickSearch": 1,
      "filterable": 1
    },
    {
      "key": "dr_朱古力",
      "name": "朱古力(道长)",
      "type": 1,
      "api": "https://raw.iqiq.io/rrzt/home-gitea-fuli18/main/18/js/lib/drpy.min.js",
      "ext": "https://raw.iqiq.io/rrzt/home-gitea-fuli18/main/18/js/js/朱古力.js",
      "searchable": 2,
      "quickSearch": 1,
      "filterable": 1
    },
    {
      "key": "dr_玩偶姐姐",
      "name": "玩偶姐姐(道长)",
      "type": 1,
      "api": "https://drpy.cai512.repl.co/vod?rule=吸瓜&ext=txt/js/18/吸瓜.js",
      "ext": "https://raw.iqiq.io/rrzt/home-gitea-fuli18/main/18/js/js/玩偶姐姐.js",
      "searchable": 2,
      "quickSearch": 1,
      "filterable": 1
    },
    {
      "key": "csp_biubiu_麻豆传媒",
      "name": "🐛麻豆传媒",
      "type": 3,
      "api": "csp_XBiubiu",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "ext": "https://raw.iqiq.io/rrzt/home-gitea-fuli18/main/18/麻豆传媒.json"
    },
    {
      "key": "csp_xbb_Gaoaa",
      "name": "🍐大秀福利",
      "type": 3,
      "api": "csp_XBiubiu",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 0,
      "ext": "https://raw.iqiq.io/rrzt/home/master/MEOWXB/18/gaoaa"
    },
    {
      "key": "csp_xbb_linyun",
      "name": "凌云",
      "type": 3,
      "api": "csp_XBiubiu",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "ext": "https://raw.iqiq.io/rrzt/home-gitea-fuli18/main/linyunyingshi.json"
    },
    {
      "key": "csp_xbb_md",
      "name": "麻豆18(XP)",
      "type": 3,
      "api": "csp_XBiubiu",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "ext": "https://raw.iqiq.io/rrzt/home-gitea-fuli18/main/国产传媒.json"
    },
    {
      "key": "csp_Alist2",
      "name": "🐞Alist云盘(SP)",
      "type": 3,
      "api": "csp_Alist",
      "searchable": 0,
      "quickSearch": 0,
      "filterable": 0,
      "ext": "https://raw.iqiq.io/rrzt/home/master/MEOWXB/alist.json",
      "jar": "https://raw.iqiq.io/rrzt/home/master/ext/Alist.jpg"
    },
    {
      "key": "csp_Alist",
      "name": "🗂Alist合集",
      "type": 3,
      "api": "csp_Alist",
      "searchable": 1,
      "quickSearch": 0,
      "filterable": 0,
      "ext": "https://raw.iqiq.io/rrzt/home/master/MEOWXB/alist.json"
    },
    {
      "key": "csp_biubiu_爱看影院",
      "name": "爱看影院(XB)",
      "type": 3,
      "api": "csp_XBiubiu",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "ext": "https://raw.iqiq.io/rrzt/home/master/MEOWXB/18/爱看影院.json"
    },
    {
      "key": "kulunli",
      "name": "🎀酷伦理",
      "type": 1,
      "api": "https://api.kudian70.com/api.php/provide/vod/",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "jar": "https://raw.iqiq.io/rrzt/home-gitea-fuli18/main/jar/0820.jar"
    },
    {
      "key": "dr_Missav",
      "name": "Missav(道长)",
      "type": 1,
      "api": "https://drpy.cai512.repl.co/vod?rule=Missav&ext=txt/js/18/Missav.js",
      "searchable": 2,
      "quickSearch": 1,
      "filterable": 1
    },
    {
      "key": "dr_养端",
      "name": "养端(道长)",
      "type": 1,
      "api": "https://drpy.cai512.repl.co/vod?rule=养端&ext=txt/js/18/养端.js",
      "searchable": 2,
      "quickSearch": 1,
      "filterable": 1
    },
    {
      "key": "dr_吸瓜",
      "name": "吸瓜(道长)",
      "type": 1,
      "api": "https://drpy.cai512.repl.co/vod?rule=吸瓜&ext=txt/js/18/吸瓜.js",
      "searchable": 2,
      "quickSearch": 1,
      "filterable": 1
    },
    {
      "key": "dr_朱古力",
      "name": "朱古力(道长)",
      "type": 1,
      "api": "https://drpy.cai512.repl.co/vod?rule=朱古力&ext=txt/js/18/朱古力.js",
      "searchable": 2,
      "quickSearch": 1,
      "filterable": 1
    },
    {
      "key": "dr_玩偶姐姐",
      "name": "玩偶姐姐(道长)",
      "type": 1,
      "api": "https://drpy.cai512.repl.co/vod?rule=玩偶姐姐&ext=txt/js/18/玩偶姐姐.js",
      "searchable": 2,
      "quickSearch": 1,
      "filterable": 1
    },
    {
      "key": "奶插",
      "name": "🐞🐞🐞🐞奶插",
      "type": 1,
      "api": "https://caiji.naichaapi.com/inc/apijson_vod.php",
      "playUrl": "https://jiexi.naichaapi.com/?url=",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1
    },
    {
      "key": "新浪资源",
      "name": "新浪资源(18)",
      "type": 1,
      "api": "http://api.xinlangapi.com/xinlangapi.php/provide/vod/",
      "searchable": 1,
      "quickSearch": 1
    },
    {
      "key": "鱼乐资源",
      "name": "鱼乐资源(18)",
      "type": 1,
      "api": "https://api.ylzy1.com/api.php/provide/vod/",
      "searchable": 1,
      "quickSearch": 1
    },
    {
      "key": "南国影源",
      "name": "南国影源(18)",
      "type": 1,
      "api": "http://api.nguonphim.tv/api.php/provide/vod/",
      "searchable": 1,
      "quickSearch": 1
    },
    {
      "key": "樱花资源",
      "name": "樱花资源(18)",
      "type": 1,
      "api": "https://m3u8.apiyhzy.com/api.php/provide/vod/",
      "searchable": 1,
      "quickSearch": 1
    },
    {
      "key": "🔞乐鱼资源",
      "name": "🐞🐞🔞乐鱼资源",
      "type": 1,
      "api": "https://www.leyuzyapi.com/inc/apijson_vod.php",
      "searchable": 0,
      "quickSearch": 0
    },
    {
      "key": "🔞草莓资源",
      "name": "🐞🐞🐞🔞草莓资源",
      "type": 1,
      "api": "https://caiji.caomeiapi.com/inc/apijson_vod.php",
      "searchable": 0,
      "quickSearch": 0
    },
    {
      "key": "🔞花魁资源",
      "name": "🐞🐞🔞花魁资源",
      "type": 1,
      "api": "https://caiji.huakuiapi.com/inc/apijson_vod.php",
      "searchable": 0,
      "quickSearch": 0
    },
    {
      "key": "🔞酷豆资源",
      "name": "🐞🔞酷豆资源",
      "type": 1,
      "api": "https://kudouzy.com/api.php/provide/vod/",
      "searchable": 0,
      "quickSearch": 0
    },
    {
      "key": "🔞酷伦理",
      "name": "🔞酷伦理",
      "type": 1,
      "api": "https://api.kudian70.com/api.php/provide/vod/",
      "searchable": 0,
      "quickSearch": 0
    },
    {
      "key": "🔞爱播资源",
      "name": "🐞🔞爱播资源",
      "type": 1,
      "api": "https://cj.apiabzy.com/api.php/provide/vod/",
      "searchable": 0,
      "quickSearch": 0
    },
    {
      "key": "🔞523资源",
      "name": "🔞523资源",
      "type": 1,
      "api": "https://caiji.523zyw.com/inc/apijson_vod.php",
      "searchable": 0,
      "quickSearch": 0
    },
    {
      "key": "花色资源",
      "name": "花色资源",
      "type": 1,
      "api": "https://api.huasezy.xyz/api.php/provide/vod/?ac=list",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 0
    },
    {
      "key": "森林资源",
      "name": "森林资源",
      "type": 1,
      "api": "https://slapibf.com/api.php/provide/vod/?ac=list",
      "playUrl": "https://sljxsl.com/?url=",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 0
    },
    {
      "key": "鸡霸资源",
      "name": "鸡霸资源",
      "type": 1,
      "api": "https://api.jibaapi.cc/api.php/provide/vod/?ac=list",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 0
    },
    {
      "key": "mgzyz1",
      "name": "水果|芒果",
      "type": 1,
      "api": "https://mgzyz1.com/api.php/provide/vod/?ac=list",
      "playUrl": "https://mgm3u8-player.com/player/DPm3u8.php?url=",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "jar": "https://raw.iqiq.io/rrzt/home-gitea-fuli18/main/jar/Yoursmile.jar"
    },
    {
      "key": "51smt4",
      "name": "水果|樱桃",
      "type": 1,
      "api": "http://51smt4.xyz/api.php/provide/vod/",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "jar": "https://raw.iqiq.io/rrzt/home-gitea-fuli18/main/jar/Yoursmile.jar"
    },
    {
      "key": "玉蝴蝶资源",
      "name": "玉蝴蝶资源",
      "type": 1,
      "api": "https://jindiezy.com/api.php/provide/vod/?ac=list",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 0
    },
    {
      "key": "花色资源",
      "name": "花色资源",
      "type": 1,
      "api": "https://api.huasezy.xyz/api.php/provide/vod/?ac=list",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 0
    },
    {
      "key": "色猫资源",
      "name": "色猫资源",
      "type": 1,
      "api": "https://caiji.semaozy.net/inc/apijson_vod.php",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 0
    },
    {
      "key": "皇冠资源",
      "name": "皇冠资源",
      "type": 0,
      "api": "https://www.partnersky-horoskop.com/api.php/provide/vod/at/xml",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1
    },
    {
      "key": "森林资源",
      "name": "森林资源",
      "type": 0,
      "api": "https://slapibf.com/api.php/provide/vod/",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 0
    },
    {
      "key": "ap441i156dlyE",
      "name": "水果|草莓",
      "type": 0,
      "api": "https://caiji.caomeiapi.com/inc/api.php",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "jar": "https://raw.iqiq.io/rrzt/home-gitea-fuli18/main/jar/Yoursmile.jar"
    },
    {
      "key": "bttcj",
      "name": "🐞🐞水果|柚子",
      "type": 0,
      "api": "https://bttcj.com/inc/sapi.php",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "jar": "https://raw.iqiq.io/rrzt/home-gitea-fuli18/main/jar/Yoursmile.jar"
    },
    {
      "key": "乐鱼1",
      "name": "🐞🐞乐鱼1",
      "type": 0,
      "api": "https://www.leyuzyapi.com/inc/seacmsapi.php",
      "playUrl": "",
      "categories": []
    },
    {
      "key": "色色资源",
      "name": "色色资源18x",
      "type": 0,
      "api": "http://secj8.com/inc/sapi.php?ac=videolist",
      "playUrl": "",
      "categories": []
    },
    {
      "key": "玖玖资源",
      "name": "🐞🐞玖玖资源18x",
      "type": 0,
      "api": "http://99zywcj.com/inc/sapi.php?ac=videolist",
      "playUrl": "",
      "categories": []
    },
    {
      "key": "(18+)天堂福利",
      "name": "(18+)天堂福利",
      "type": 0,
      "api": "https://bttcj.com/inc/sapi.php",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 0
    },
    {
      "key": "1🔞523资源",
      "name": "1🔞523资源",
      "type": 0,
      "api": "https://caiji.523zyw.com/inc/api.php",
      "searchable": 0,
      "quickSearch": 0
    },
    {
      "key": "🔞芒果资源",
      "name": "🐞🐞🐞🐞🔞芒果资源",
      "type": 0,
      "api": "https://mgzyz1.com/api.php/provide/vod/at/xml/",
      "searchable": 0,
      "quickSearch": 0
    },
    {
      "key": "🔞色屌丝资源",
      "name": "🔞色屌丝资源",
      "type": 0,
      "api": "http://sdszyapi.com/home/cjapi/asbb/mc10/vod/xml",
      "searchable": 0,
      "quickSearch": 0
    },
    {
      "key": "🔞小姐姐资源",
      "name": "🐞🔞小姐姐资源",
      "type": 0,
      "api": "https://xjjzyapi.com/home/cjapi/askl/mc10/vod/xml",
      "searchable": 0,
      "quickSearch": 0
    },
    {
      "key": "🔞52AVAV",
      "name": "🐞🔞52AVAV",
      "type": 0,
      "api": "https://52zyapi.com/home/cjapi/asda/mc10/vod/xml",
      "searchable": 0,
      "quickSearch": 0
    },
    {
      "key": "🔞我要啪啪",
      "name": "🐞🔞我要啪啪",
      "type": 0,
      "api": "http://www.caiji21.com/home/cjapi/klkl/mc10/vod/xml",
      "searchable": 0,
      "quickSearch": 0
    },
    {
      "key": "🔞咪咪资源",
      "name": "🐞🔞咪咪资源",
      "type": 0,
      "api": "http://www.caiji25.com/home/cjapi/p0as/mc10/vod/xml",
      "searchable": 0,
      "quickSearch": 0
    },
    {
      "key": "🔞大MM资源",
      "name": "🐞🔞大MM资源",
      "type": 0,
      "api": "https://www.dmmapi.com/home/cjapi/asd2c7/mc10/vod/xml",
      "searchable": 0,
      "quickSearch": 0
    },
    {
      "key": "🔞黄瓜TV资源",
      "name": "🔞黄瓜TV资源",
      "type": 0,
      "api": "https://www.caiji10.com/home/cjapi/cfs6/mc10/vod/xml",
      "searchable": 0,
      "quickSearch": 0
    },
    {
      "key": "大妹资源",
      "name": "🔞🐞大妹资源",
      "type": 0,
      "api": "https://www.dmmapi.com/home/cjapi/asd2c7/mc/vod/xml",
      "playUrl": "",
      "searchable": 0,
      "quickSearch": 0
    },
    {
      "key": "芒果资源",
      "name": "🐞🐞🔞芒果资源",
      "type": 0,
      "api": "https://www.mgzyz1.com/api.php/provide/vod/at/xml/",
      "playUrl": "",
      "searchable": 0,
      "quickSearch": 0
    },
    {
      "key": "1024资源",
      "name": "🔞1024资源",
      "type": 0,
      "api": "https://www.1024nf.com/api.php/provide/vod/at/xml",
      "playUrl": "",
      "searchable": 0,
      "quickSearch": 0
    },
    {
      "key": "小姐姐",
      "name": "🐞🔞小姐姐",
      "type": 0,
      "api": "https://xjjzyapi.com/home/cjapi/askl/mc/vod/xml",
      "playUrl": "",
      "searchable": 0,
      "quickSearch": 0
    },
    {
      "key": "乐鱼",
      "name": "🔞🐞乐鱼",
      "type": 0,
      "api": "https://www.leyuzyapi.com/inc/seacmsapi.php",
      "playUrl": "https://player.leyuzy.net/?url="
    },
    {
      "key": "木子看剧",
      "name": "🐝木子看剧(官)",
      "type": 1,
      "api": "https://mzkj.maccms.cf/api.php/provide/vod/",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1
    },
    {
      "key": "drpy_js_7喜影院",
      "name": "影视|7喜影院[js]",
      "type": 3,
      "api": "https://gitee.com/lhacpt623/tvbox/raw/master/lib/drpy2.min.js",
      "ext": "https://gitee.com/lhacpt623/tvbox/raw/master/js/7喜影院.js"
    },
    {
      "key": "drpy_js_Alist",
      "name": "网盘|Alist[js]",
      "type": 3,
      "api": "https://gitee.com/lhacpt623/tvbox/raw/master/lib/alist.min.js",
      "ext": "https://gitee.com/lhacpt623/tvbox/raw/master/js/alist.json"
    },
    {
      "key": "南瓜影视",
      "name": "南瓜影视",
      "type": 1,
      "api": "http://www.cqxblaw.com//api.php/provide/vod/",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 0
    },
    {
      "key": "csp_biubiu_YYDS影院",
      "name": "🐛1YYDS影院",
      "type": 3,
      "api": "csp_XBiubiu",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "ext": "https://gitee.com/rrzt188/home/raw/master/mao/sub/biubiu/YYDS影院.json"
    },
    {
      "key": "csp_xbb_YYDS影院",
      "name": "🍀YYDS影院",
      "type": 3,
      "api": "csp_XBiubiu",
      "searchable": 1,
      "quickSearch": 1,
      "filterable": 1,
      "ext": "https://gitee.com/rrzt188/home/raw/master/MEOWXB/YYDS影院.json"
    }
  ],
  "parses": [
    {
      "name": "解析聚合",
      "type": 3,
      "url": "Demo"
    },
    {
      "name": "Json并发",
      "type": 2,
      "url": "Parallel"
    },
    {
      "name": "Json轮询",
      "type": 2,
      "url": "Sequence"
    },
    {
      "name": "线路NX-1",
      "type": 1,
      "url": "https://play.fuqizhishi.com/maotv/API.php?appkey=QQ172598364&url="
    },
    {
      "name": "293",
      "type": 1,
      "url": "http://110.42.2.115:880/analysis/json/?uid=2100&my=fgjnoqstLMRUZ03489&url=",
      "ext": {
        "flag": [
          "qq",
          "qiyi",
          "mgtv",
          "youku",
          "letv",
          "sohu",
          "xigua",
          "1905"
        ],
        "header": {
          "User-Agent": "Dart/2.14 (dart:io)"
        }
      }
    },
    {
      "name": "QQYI",
      "type": 0,
      "url": "http://home.jundie.top:666/jiexi.php?url=",
      "ext": {
        "flag": [
          "qq",
          "腾讯",
          "qiyi",
          "爱奇艺",
          "奇艺",
          "youku",
          "优酷",
          "mgtv",
          "芒果",
          "搜狐",
          "sohu",
          "letv",
          "乐视",
          "bilibili",
          "哔哩哔哩",
          "哔哩",
          "xigua",
          "西瓜",
          "1905",
          "ltnb",
          "renrenmi",
          "rx",
          "rongxing"
        ]
      }
    },
    {
      "name": "fuqi",
      "type": 1,
      "url": "https://play.fuqizhishi.com/maotv/API.php?appkey=QQ172598364&url=",
      "ext": {
        "flag": [
          "qq",
          "腾讯",
          "qiyi",
          "爱奇艺",
          "奇艺",
          "youku",
          "优酷",
          "mgtv",
          "芒果",
          "搜狐",
          "sohu",
          "letv",
          "乐视",
          "bilibili",
          "哔哩哔哩",
          "哔哩",
          "xigua",
          "西瓜",
          "1905",
          "ltnb",
          "renrenmi",
          "rx",
          "rongxing"
        ]
      }
    },
    {
      "name": "测试1",
      "type": 0,
      "url": "https://svip.renrenmi.cc:2222/api/?key=ogGC18CjsACNo60r3E&url=",
      "ext": {
        "flag": [
          "youku",
          "优酷",
          "mgtv",
          "芒果",
          "qq",
          "腾讯",
          "qiyi",
          "爱奇艺",
          "qq",
          "奇艺"
        ],
        "header": {
          "User-Agent": "Dart/2.14 (dart:io)"
        }
      }
    },
    {
      "name": "测试2",
      "type": 0,
      "url": "https://www.m3u8.tv.cdn.8old.cn/jx.php?url=",
      "ext": {
        "flag": [
          "qq",
          "腾讯",
          "qiyi",
          "爱奇艺",
          "奇艺",
          "youku",
          "优酷",
          "mgtv",
          "芒果",
          "搜狐",
          "sohu",
          "letv",
          "乐视",
          "bilibili",
          "哔哩哔哩",
          "哔哩",
          "xigua",
          "西瓜",
          "1905",
          "ltnb",
          "renrenmi",
          "rx",
          "rongxing"
        ]
      }
    },
    {
      "name": "测试3",
      "type": 0,
      "url": "https://play.fuqizhishi.com/maotv/API.php?appkey=xiongdimenbieguaiwodingbuzhulegailekey07201538&url=",
      "ext": {
        "flag": [
          "qq",
          "腾讯",
          "qiyi",
          "爱奇艺",
          "奇艺",
          "youku",
          "优酷",
          "mgtv",
          "芒果",
          "搜狐",
          "sohu",
          "letv",
          "乐视",
          "bilibili",
          "哔哩哔哩",
          "哔哩",
          "xigua",
          "西瓜",
          "1905",
          "ltnb",
          "renrenmi",
          "rx",
          "rongxing"
        ]
      }
    },
    {
      "name": "测试4",
      "type": 0,
      "url": "https://play.fuqizhishi.com/maotv/API.php?appkey=QQ172598364&url=",
      "ext": {
        "flag": [
          "qq",
          "腾讯",
          "qiyi",
          "爱奇艺",
          "奇艺",
          "youku",
          "优酷",
          "mgtv",
          "芒果",
          "搜狐",
          "sohu",
          "letv",
          "乐视",
          "bilibili",
          "哔哩哔哩",
          "哔哩",
          "xigua",
          "西瓜",
          "1905",
          "ltnb",
          "renrenmi",
          "rx",
          "rongxing"
        ],
        "header": {
          "User-Agent": "Dalvik/2.1.0"
        }
      }
    },
    {
      "name": "测试5",
      "type": 1,
      "url": "https://www.hfyrw.com/json.php?url=",
      "ext": {
        "flag": [
          "qq",
          "腾讯",
          "qiyi",
          "爱奇艺",
          "奇艺",
          "youku",
          "优酷",
          "mgtv",
          "芒果",
          "搜狐",
          "sohu",
          "letv",
          "乐视",
          "bilibili",
          "哔哩哔哩",
          "哔哩",
          "xigua",
          "西瓜",
          "1905",
          "ltnb",
          "renrenmi",
          "rx",
          "rongxing"
        ]
      }
    },
    {
      "name": "测试6",
      "type": 0,
      "url": "https://player.movie09.com/dplayer/?url=",
      "ext": {
        "flag": [
          "qq",
          "腾讯",
          "qiyi",
          "爱奇艺",
          "奇艺",
          "youku",
          "优酷",
          "mgtv",
          "芒果",
          "搜狐",
          "sohu",
          "letv",
          "乐视",
          "bilibili",
          "哔哩哔哩",
          "哔哩",
          "xigua",
          "西瓜",
          "1905",
          "ltnb",
          "renrenmi",
          "rx",
          "rongxing"
        ]
      }
    },
    {
      "name": "测试7",
      "type": 0,
      "url": "https://jhpc.021huaying.com/api.php?url="
    },
    {
      "name": "测试8",
      "type": 0,
      "url": "http://124.222.68.182/jiexi/4kJX.php/?url=",
      "ext": {
        "flag": [
          "qq",
          "腾讯",
          "qiyi",
          "爱奇艺",
          "奇艺",
          "youku",
          "优酷",
          "sohu",
          "搜狐",
          "letv",
          "乐视",
          "mgtv",
          "芒果",
          "CL4K",
          "renrenmi",
          "ltnb",
          "bilibili",
          "1905",
          "xigua"
        ]
      }
    },
    {
      "name": "线路5",
      "type": 1,
      "url": "https://jx.hfyrw.com/mao.go?url="
    },
    {
      "name": "线路6",
      "type": 0,
      "url": "http://jiexi.mmhkj.xyz/home/api?type=ys&uid=4187535&key=enpstuBEJKLNPUXZ19&url="
    },
    {
      "name": "线路7",
      "type": 0,
      "url": "https://app.okmedcos.com/4k/?url="
    },
    {
      "name": "线路8",
      "type": 0,
      "url": "https://app.okmedcos.com/4k/?url=",
      "ext": {
        "flag": [
          "CL4K",
          "qq",
          "腾讯",
          "pptv",
          "PPTV"
        ]
      }
    },
    {
      "name": "线路9",
      "type": 0,
      "url": "https://jie.1z1.cc/api/?key=HdMmTMfyf1uTOQUL0b&url="
    },
    {
      "name": "1717云-1",
      "type": 0,
      "url": "https://www.1717yun.com/jx/ty.php?url=",
      "ext": {
        "flag": [
          "qq",
          "腾讯",
          "qiyi",
          "爱奇艺",
          "奇艺",
          "youku",
          "优酷",
          "mgtv",
          "芒果",
          "搜狐",
          "sohu",
          "letv",
          "乐视",
          "bilibili",
          "哔哩哔哩",
          "哔哩",
          "xigua",
          "西瓜",
          "1905",
          "ltnb",
          "renrenmi",
          "rx",
          "rongxing"
        ]
      }
    },
    {
      "name": "在线视频",
      "type": 0,
      "url": "https://www.aotemanjx.com/?url=",
      "ext": {
        "flag": [
          "qq",
          "腾讯",
          "qiyi",
          "爱奇艺",
          "奇艺",
          "youku",
          "优酷",
          "mgtv",
          "芒果",
          "搜狐",
          "sohu",
          "letv",
          "乐视",
          "bilibili",
          "哔哩哔哩",
          "哔哩",
          "xigua",
          "西瓜",
          "1905",
          "ltnb",
          "renrenmi",
          "rx",
          "rongxing"
        ]
      }
    },
    {
      "name": "综合线路解析",
      "type": 0,
      "url": "https://laisoyiba.com/mov/s/?sv=3&url=",
      "ext": {
        "flag": [
          "qq",
          "腾讯",
          "qiyi",
          "爱奇艺",
          "奇艺",
          "youku",
          "优酷",
          "mgtv",
          "芒果",
          "搜狐",
          "sohu",
          "letv",
          "乐视",
          "bilibili",
          "哔哩哔哩",
          "哔哩",
          "xigua",
          "西瓜",
          "1905",
          "ltnb",
          "renrenmi",
          "rx",
          "rongxing"
        ]
      }
    },
    {
      "name": "高速接口",
      "url": "https://jsap.attakids.com/?url=",
      "ext": {
        "flag": [
          "qq",
          "腾讯",
          "qiyi",
          "爱奇艺",
          "奇艺",
          "youku",
          "优酷",
          "mgtv",
          "芒果",
          "搜狐",
          "sohu",
          "letv",
          "乐视",
          "bilibili",
          "哔哩哔哩",
          "哔哩",
          "xigua",
          "西瓜",
          "1905",
          "ltnb",
          "renrenmi",
          "rx",
          "rongxing"
        ]
      }
    },
    {
      "name": "OK解析",
      "type": 0,
      "url": "https://okjx.cc/?url=",
      "ext": {
        "flag": [
          "qq",
          "腾讯",
          "qiyi",
          "爱奇艺",
          "奇艺",
          "youku",
          "优酷",
          "mgtv",
          "芒果",
          "搜狐",
          "sohu",
          "letv",
          "乐视",
          "bilibili",
          "哔哩哔哩",
          "哔哩",
          "xigua",
          "西瓜",
          "1905",
          "ltnb",
          "renrenmi",
          "rx",
          "rongxing"
        ]
      }
    },
    {
      "name": "OK解析2",
      "type": 0,
      "url": "https://api.okjx.cc:3389/jx.php?url=",
      "ext": {
        "flag": [
          "qq",
          "腾讯",
          "qiyi",
          "爱奇艺",
          "奇艺",
          "youku",
          "优酷",
          "mgtv",
          "芒果",
          "搜狐",
          "sohu",
          "letv",
          "乐视",
          "bilibili",
          "哔哩哔哩",
          "哔哩",
          "xigua",
          "西瓜",
          "1905",
          "ltnb",
          "renrenmi",
          "rx",
          "rongxing"
        ]
      }
    },
    {
      "name": "PPJ解析",
      "type": 0,
      "url": "https://jx.ppjbk.cn/?url=",
      "ext": {
        "flag": [
          "qq",
          "腾讯",
          "qiyi",
          "爱奇艺",
          "奇艺",
          "youku",
          "优酷",
          "mgtv",
          "芒果",
          "搜狐",
          "sohu",
          "letv",
          "乐视",
          "bilibili",
          "哔哩哔哩",
          "哔哩",
          "xigua",
          "西瓜",
          "1905",
          "ltnb",
          "renrenmi",
          "rx",
          "rongxing"
        ]
      }
    },
    {
      "name": "PPJ弹幕解析2",
      "type": 0,
      "url": "https://bf.ppjbk.cn/bf/?url=",
      "ext": {
        "flag": [
          "qq",
          "腾讯",
          "qiyi",
          "爱奇艺",
          "奇艺",
          "youku",
          "优酷",
          "mgtv",
          "芒果",
          "搜狐",
          "sohu",
          "letv",
          "乐视",
          "bilibili",
          "哔哩哔哩",
          "哔哩",
          "xigua",
          "西瓜",
          "1905",
          "ltnb",
          "renrenmi",
          "rx",
          "rongxing"
        ]
      }
    },
    {
      "name": "m2090.",
      "type": 0,
      "url": "https://m2090.com/?url=",
      "ext": {
        "flag": [
          "qq",
          "腾讯",
          "qiyi",
          "爱奇艺",
          "奇艺",
          "youku",
          "优酷",
          "mgtv",
          "芒果",
          "搜狐",
          "sohu",
          "letv",
          "乐视",
          "bilibili",
          "哔哩哔哩",
          "哔哩",
          "xigua",
          "西瓜",
          "1905",
          "ltnb",
          "renrenmi",
          "rx",
          "rongxing"
        ]
      }
    },
    {
      "name": "云端",
      "type": 0,
      "url": "https://sb.5gseo.net/?url=",
      "ext": {
        "flag": [
          "qq",
          "腾讯",
          "qiyi",
          "爱奇艺",
          "奇艺",
          "youku",
          "优酷",
          "mgtv",
          "芒果",
          "搜狐",
          "sohu",
          "letv",
          "乐视",
          "bilibili",
          "哔哩哔哩",
          "哔哩",
          "xigua",
          "西瓜",
          "1905",
          "ltnb",
          "renrenmi",
          "rx",
          "rongxing"
        ]
      }
    },
    {
      "name": "playerjy/B站",
      "type": 0,
      "url": "https://jx.playerjy.com/?url=",
      "ext": {
        "flag": [
          "qq",
          "腾讯",
          "qiyi",
          "爱奇艺",
          "奇艺",
          "youku",
          "优酷",
          "mgtv",
          "芒果",
          "搜狐",
          "sohu",
          "letv",
          "乐视",
          "bilibili",
          "哔哩哔哩",
          "哔哩",
          "xigua",
          "西瓜",
          "1905",
          "ltnb",
          "renrenmi",
          "rx",
          "rongxing"
        ]
      }
    },
    {
      "name": "云析",
      "type": 0,
      "url": "https://jx.yparse.com/index.php?url=",
      "ext": {
        "flag": [
          "qq",
          "腾讯",
          "qiyi",
          "爱奇艺",
          "奇艺",
          "youku",
          "优酷",
          "mgtv",
          "芒果",
          "搜狐",
          "sohu",
          "letv",
          "乐视",
          "bilibili",
          "哔哩哔哩",
          "哔哩",
          "xigua",
          "西瓜",
          "1905",
          "ltnb",
          "renrenmi",
          "rx",
          "rongxing"
        ]
      }
    },
    {
      "name": "无名",
      "type": 0,
      "url": "https://www.administratorw.com/video.php?url=",
      "ext": {
        "flag": [
          "qq",
          "腾讯",
          "qiyi",
          "爱奇艺",
          "奇艺",
          "youku",
          "优酷",
          "mgtv",
          "芒果",
          "搜狐",
          "sohu",
          "letv",
          "乐视",
          "bilibili",
          "哔哩哔哩",
          "哔哩",
          "xigua",
          "西瓜",
          "1905",
          "ltnb",
          "renrenmi",
          "rx",
          "rongxing"
        ]
      }
    },
    {
      "name": "解92",
      "type": 0,
      "url": "http://47.100.138.210:92/?url=",
      "ext": {
        "flag": [
          "qq",
          "腾讯",
          "qiyi",
          "爱奇艺",
          "奇艺",
          "youku",
          "优酷",
          "mgtv",
          "芒果",
          "搜狐",
          "sohu",
          "letv",
          "乐视",
          "bilibili",
          "哔哩哔哩",
          "哔哩",
          "xigua",
          "西瓜",
          "1905",
          "ltnb",
          "renrenmi",
          "rx",
          "rongxing"
        ]
      }
    },
    {
      "name": "解94",
      "type": 0,
      "url": "https://jx.iztyy.com/svip/?url=",
      "ext": {
        "flag": [
          "qiyi",
          "qq",
          "letv",
          "sohu",
          "youku",
          "mgtv",
          "bilibili",
          "wasu",
          "xigua",
          "1905",
          "ltnb",
          "renrenmi",
          "rx",
          "rongxing"
        ]
      }
    },
    {
      "name": "解101",
      "type": 0,
      "url": "https://player.maqq.cn/?url=",
      "ext": {
        "flag": [
          "qq",
          "腾讯",
          "qiyi",
          "爱奇艺",
          "奇艺",
          "youku",
          "优酷",
          "mgtv",
          "芒果",
          "搜狐",
          "sohu",
          "letv",
          "乐视",
          "bilibili",
          "哔哩哔哩",
          "哔哩",
          "xigua",
          "西瓜",
          "1905",
          "ltnb",
          "renrenmi",
          "rx",
          "rongxing"
        ]
      }
    },
    {
      "name": "leduo",
      "type": 1,
      "url": "https://api.ldjx.cc/wp-api/getvodurl.php?token=1001&vid=",
      "ext": {
        "flag": [
          "leduo",
          "qiyi",
          "qq",
          "letv",
          "sohu",
          "youku",
          "mgtv",
          "bilibili",
          "wasu",
          "xigua",
          "1905",
          "ltnb",
          "renrenmi",
          "rx",
          "rongxing"
        ]
      }
    },
    {
      "name": "LTRX",
      "type": 1,
      "url": "https://svip.spchat.top/api/?type=ys&key=bKemW41JnxmQb4l67h&url=",
      "ext": {
        "flag": [
          "renrenmi",
          "qq",
          "腾讯",
          "youku",
          "优酷",
          "mgtv",
          "芒果",
          "xigua",
          "西瓜",
          "rrm3u8",
          "leduo",
          "qiyi",
          "qq",
          "letv",
          "sohu",
          "bilibili",
          "wasu",
          "xigua",
          "1905",
          "ltnb",
          "renrenmi",
          "rx",
          "rongxing"
        ]
      }
    },
    {
      "name": "zui",
      "type": 0,
      "url": "https://jx.zui.cm/?url=",
      "ext": {
        "flag": [
          "renrenmi",
          "qq",
          "腾讯",
          "youku",
          "优酷",
          "mgtv",
          "芒果",
          "xigua",
          "西瓜",
          "rrm3u8",
          "leduo",
          "qiyi",
          "qq",
          "letv",
          "sohu",
          "bilibili",
          "wasu",
          "xigua",
          "1905",
          "ltnb",
          "renrenmi",
          "rx",
          "rongxing"
        ]
      }
    },
    {
      "name": "高速接口1",
      "type": 0,
      "url": "https://jsap.attakids.com/?url=",
      "ext": {
        "flag": [
          "qq",
          "腾讯",
          "qiyi",
          "爱奇艺",
          "奇艺",
          "youku",
          "优酷",
          "mgtv",
          "芒果",
          "搜狐",
          "sohu",
          "letv",
          "乐视",
          "bilibili",
          "哔哩哔哩",
          "哔哩",
          "xigua",
          "西瓜",
          "1905",
          "ltnb",
          "renrenmi",
          "rx",
          "rongxing"
        ]
      }
    },
    {
      "name": "云解析-2",
      "type": 0,
      "url": "https://jx.ergan.top/?url=",
      "ext": {
        "flag": [
          "qq",
          "腾讯",
          "qiyi",
          "爱奇艺",
          "奇艺",
          "youku",
          "优酷",
          "mgtv",
          "芒果",
          "搜狐",
          "sohu",
          "letv",
          "乐视",
          "bilibili",
          "哔哩哔哩",
          "哔哩",
          "xigua",
          "西瓜",
          "1905",
          "ltnb",
          "renrenmi",
          "rx",
          "rongxing"
        ]
      }
    },
    {
      "name": "主解析7",
      "type": 0,
      "url": "https://json.hfyrw.com/mao.go?url=",
      "ext": {
        "flag": [
          "qq",
          "腾讯",
          "qiyi",
          "爱奇艺",
          "奇艺",
          "youku",
          "优酷",
          "mgtv",
          "芒果",
          "搜狐",
          "sohu",
          "letv",
          "乐视",
          "bilibili",
          "哔哩哔哩",
          "哔哩",
          "xigua",
          "西瓜",
          "1905",
          "ltnb",
          "renrenmi",
          "rx",
          "rongxing"
        ]
      }
    },
    {
      "name": "0523",
      "type": 0,
      "url": "https://go.yh0523.cn/y.cy?url=",
      "ext": {
        "flag": [
          "qq",
          "腾讯",
          "qiyi",
          "爱奇艺",
          "奇艺",
          "youku",
          "优酷",
          "mgtv",
          "芒果",
          "搜狐",
          "sohu",
          "letv",
          "乐视",
          "bilibili",
          "哔哩哔哩",
          "哔哩",
          "xigua",
          "西瓜",
          "1905",
          "ltnb",
          "renrenmi",
          "rx",
          "rongxing"
        ]
      }
    },
    {
      "name": "冰豆",
      "type": 0,
      "url": "https://api.qianqi.net/vip/?url=",
      "ext": {
        "flag": [
          "qq",
          "腾讯",
          "qiyi",
          "爱奇艺",
          "奇艺",
          "youku",
          "优酷",
          "mgtv",
          "芒果",
          "搜狐",
          "sohu",
          "letv",
          "乐视",
          "bilibili",
          "哔哩哔哩",
          "哔哩",
          "xigua",
          "西瓜",
          "1905",
          "ltnb",
          "renrenmi",
          "rx",
          "rongxing"
        ]
      }
    },
    {
      "name": "线路m9",
      "type": 0,
      "url": "https://api.m3u8.tv:5678/home/api?type=ys&uid=1931000&key=gktuvyzABEORSYZ135&url="
    },
    {
      "name": "线路NX",
      "type": 0,
      "url": "https://vip.nxflv.com/home/api?uid=701203&key=bltuyCEFKLTX013679&url="
    },
    {
      "name": "web1",
      "type": 0,
      "url": "https://www.nxflv.com/?url=",
      "ext": {
        "flag": [
          "youku",
          "优酷",
          "mgtv",
          "芒果",
          "qq",
          "腾讯",
          "qiyi",
          "爱奇艺",
          "qq",
          "奇艺",
          "sohu",
          "letv"
        ]
      }
    },
    {
      "name": "Pro",
      "type": 0,
      "url": "http://api.vip123kan.vip/?url=",
      "ext": {
        "flag": [
          "youku",
          "优酷",
          "mgtv",
          "芒果",
          "qq",
          "腾讯",
          "qiyi",
          "爱奇艺",
          "qq",
          "奇艺"
        ]
      }
    },
    {
      "name": "parwix1",
      "type": 1,
      "url": "https://jx.bozrc.com:4433/player/?url=",
      "ext": {
        "flag": [
          "qq",
          "腾讯",
          "qiyi",
          "爱奇艺",
          "奇艺",
          "youku",
          "优酷",
          "mgtv",
          "芒果",
          "letv",
          "乐视",
          "pptv",
          "PPTV",
          "sohu",
          "bilibili",
          "哔哩哔哩",
          "哔哩"
        ]
      }
    },
    {
      "name": "1717云(全)",
      "type": 0,
      "url": "https://www.1717yun.com/jiexi/?url=",
      "ext": {
        "flag": [
          "qiyi",
          "qq",
          "letv",
          "sohu",
          "youku",
          "mgtv",
          "bilibili",
          "wasu",
          "xigua",
          "1905"
        ]
      }
    },
    {
      "name": "8090G(爱优腾乐搜)",
      "type": 0,
      "url": "https://www.8090g.cn/jiexi/?url=",
      "ext": {
        "flag": [
          "qiyi",
          "qq",
          "letv",
          "sohu",
          "youku",
          "mgtv",
          "bilibili",
          "wasu",
          "xigua",
          "1905"
        ]
      }
    },
    {
      "name": "虾米(爱优腾芒搜）",
      "type": 0,
      "url": "https://nbjx.vip/?url="
    },
    {
      "name": "人人迷(爱优腾搜）",
      "type": 0,
      "url": "https://jx.renrenmi.cc/?url="
    },
    {
      "name": "parwix3",
      "type": 1,
      "url": "https://api.parwix.com:4433/analysis/json/?uid=1735&my=cejkmnuvyBEFINR056&url="
    },
    {
      "name": "纯净/B站",
      "type": 0,
      "url": "https://z1.m1907.cn/?jx="
    },
    {
      "name": "夜幕",
      "type": 0,
      "url": "https://www.yemu.xyz/?url="
    },
    {
      "name": "乐多资源",
      "url": "https://api.leduotv.com/wp-api/ifr.php?isDp=1&vid=",
      "ext": {
        "flag": [
          "renrenmi",
          "qq",
          "腾讯",
          "youku",
          "优酷",
          "mgtv",
          "芒果",
          "xigua",
          "西瓜",
          "rrm3u8",
          "leduo",
          "qiyi",
          "qq",
          "letv",
          "sohu",
          "bilibili",
          "wasu",
          "xigua",
          "1905",
          "ltnb",
          "renrenmi",
          "rx",
          "rongxing"
        ]
      }
    },
    {
      "name": "虾米",
      "type": 0,
      "url": "https://jx.xmflv.com/?url="
    },
    {
      "name": "爱豆",
      "url": "https://jx.aidouer.net/?url=",
      "ext": {
        "flag": [
          "renrenmi",
          "qq",
          "腾讯",
          "youku",
          "优酷",
          "mgtv",
          "芒果",
          "xigua",
          "西瓜",
          "rrm3u8",
          "leduo",
          "qiyi",
          "qq",
          "letv",
          "sohu",
          "bilibili",
          "wasu",
          "xigua",
          "1905",
          "ltnb",
          "renrenmi",
          "rx",
          "rongxing"
        ]
      }
    },
    {
      "name": "M3U8.TV",
      "type": 0,
      "url": "https://jx.m3u8.tv/jiexi/?url="
    },
    {
      "name": "人人迷",
      "url": "https://jx.blbo.cc:4433/?url="
    },
    {
      "name": "全民",
      "type": 0,
      "url": "https://jx.quanmingjiexi.com/?url="
    },
    {
      "name": "全民2",
      "type": 0,
      "url": "https://chaxun.truechat365.com/?url="
    },
    {
      "name": "PPJ蓝光解析",
      "type": 0,
      "url": "https://bf.ppjbk.cn/?url="
    },
    {
      "name": "云解析",
      "type": 0,
      "url": "https://jx.ppflv.com/?url="
    },
    {
      "name": "天翼解析",
      "type": 0,
      "url": "https://www.qianyicp.com/vip/vip_g.php?url="
    },
    {
      "name": "百域",
      "type": 0,
      "url": "https://jx.618g.com/?url="
    },
    {
      "name": "大幕",
      "type": 0,
      "url": "https://jx.52damu.com/dmjx/jiexi.php?url="
    },
    {
      "name": "RDHK",
      "type": 1,
      "url": "https://jx.rdhk.net/?v=",
      "ext": {
        "flag": [
          "qiyi",
          "qq",
          "letv",
          "sohu",
          "youku",
          "mgtv",
          "bilibili",
          "wasu",
          "xigua",
          "1905"
        ]
      }
    },
    {
      "name": "淘电影",
      "type": 0,
      "url": "https://jx.vodjx.top/vip/?url="
    },
    {
      "name": "维多",
      "type": 0,
      "url": "https://jx.ivito.cn/?url=",
      "ext": {
        "flag": [
          "qiyi",
          "qq",
          "letv",
          "sohu",
          "youku",
          "mgtv",
          "bilibili",
          "wasu",
          "xigua",
          "1905"
        ]
      }
    },
    {
      "name": "七哥",
      "type": 0,
      "url": "https://jx.mmkv.cn/tv.php?url="
    },
    {
      "name": "冰豆",
      "type": 0,
      "url": "https://api.qianqi.net/vip/?url="
    },
    {
      "name": "迪奥",
      "type": 0,
      "url": "https://123.1dior.cn/?url="
    },
    {
      "name": "CK",
      "type": 0,
      "url": "https://www.ckplayer.vip/jiexi/?url="
    },
    {
      "name": "游艺",
      "type": 1,
      "url": "https://api.u1o.net/?url=",
      "ext": {
        "flag": [
          "qiyi",
          "qq",
          "letv",
          "sohu",
          "youku",
          "mgtv",
          "bilibili",
          "wasu",
          "xigua",
          "1905"
        ]
      }
    },
    {
      "name": "LE",
      "type": 0,
      "url": "https://lecurl.cn/?url="
    },
    {
      "name": "ckmov",
      "type": 0,
      "url": "https://www.ckmov.vip/api.php?url="
    },
    {
      "name": "ccyjjd",
      "type": 0,
      "url": "https://ckmov.ccyjjd.com/ckmov/?url="
    },
    {
      "name": "诺诺",
      "type": 1,
      "url": "https://www.ckmov.com/?url=",
      "ext": {
        "flag": [
          "qiyi",
          "qq",
          "letv",
          "sohu",
          "youku",
          "mgtv",
          "bilibili",
          "wasu",
          "xigua",
          "1905"
        ]
      }
    },
    {
      "name": "H8",
      "type": 0,
      "url": "https://www.h8jx.com/jiexi.php?url="
    },
    {
      "name": "BL",
      "type": 0,
      "url": "https://vip.bljiex.com/?v=",
      "ext": {
        "flag": [
          "qiyi",
          "qq",
          "letv",
          "sohu",
          "youku",
          "mgtv",
          "bilibili",
          "wasu",
          "xigua",
          "1905"
        ]
      }
    },
    {
      "name": "解析la",
      "type": 0,
      "url": "https://api.jiexi.la/?url="
    },
    {
      "name": "MUTV",
      "type": 0,
      "url": "https://jiexi.janan.net/jiexi/?url="
    },
    {
      "name": "MAO",
      "type": 0,
      "url": "https://www.mtosz.com/m3u8.php?url="
    },
    {
      "name": "老板",
      "type": 0,
      "url": "https://vip.laobandq.com/jiexi.php?url="
    },
    {
      "name": "盘古",
      "type": 0,
      "url": "https://www.pangujiexi.cc/jiexi.php?url="
    },
    {
      "name": "盖世",
      "type": 0,
      "url": "https://www.gai4.com/?url=",
      "ext": {
        "flag": [
          "qiyi",
          "qq",
          "letv",
          "sohu",
          "youku",
          "mgtv",
          "bilibili",
          "wasu",
          "xigua",
          "1905"
        ]
      }
    },
    {
      "name": "小蒋",
      "type": 0,
      "url": "https://www.kpezp.cn/jlexi.php?url="
    },
    {
      "name": "YiTV",
      "type": 0,
      "url": "https://jiexi.us/?url="
    },
    {
      "name": "星空",
      "type": 0,
      "url": "http://60jx.com/?url="
    },
    {
      "name": "17云",
      "type": 0,
      "url": "https://www.1717yun.com/jx/ty.php?url="
    },
    {
      "name": "4K",
      "type": 0,
      "url": "https://jx.4kdv.com/?url="
    },
    {
      "name": "8090",
      "type": 0,
      "url": "https://www.8090g.cn/?url="
    },
    {
      "name": "江湖",
      "type": 0,
      "url": "https://api.jhdyw.vip/?url="
    },
    {
      "name": "PM",
      "type": 0,
      "url": "https://www.playm3u8.cn/jiexi.php?url="
    },
    {
      "name": "奇米",
      "type": 0,
      "url": "https://qimihe.com/?url="
    },
    {
      "name": "思云",
      "type": 0,
      "url": "https://jx.ap2p.cn/?url=",
      "ext": {
        "flag": [
          "qiyi",
          "qq",
          "letv",
          "sohu",
          "youku",
          "mgtv",
          "bilibili",
          "wasu",
          "xigua",
          "1905"
        ]
      }
    },
    {
      "name": "听乐",
      "type": 0,
      "url": "https://jx.dj6u.com/?url="
    },
    {
      "name": "aijx",
      "type": 0,
      "url": "https://jiexi.t7g.cn/?url=",
      "ext": {
        "flag": [
          "qiyi",
          "qq",
          "letv",
          "sohu",
          "youku",
          "mgtv",
          "bilibili",
          "wasu",
          "xigua",
          "1905"
        ]
      }
    },
    {
      "name": "52",
      "type": 0,
      "url": "https://vip.52jiexi.top/?url=",
      "ext": {
        "flag": [
          "qiyi",
          "qq",
          "letv",
          "sohu",
          "youku",
          "mgtv",
          "bilibili",
          "wasu",
          "xigua",
          "1905"
        ]
      }
    },
    {
      "name": "黑米",
      "type": 0,
      "url": "https://www.myxin.top/jx/api/?url="
    },
    {
      "name": "豪华啦",
      "type": 0,
      "url": "https://api.lhh.la/vip/?url="
    },
    {
      "name": "凉城",
      "type": 0,
      "url": "https://jx.mw0.cc/?url="
    },
    {
      "name": "33t",
      "type": 0,
      "url": "https://www.33tn.cn/?url="
    },
    {
      "name": "黑云",
      "type": 0,
      "url": "https://jiexi.380k.com/?url="
    },
    {
      "name": "九八",
      "type": 0,
      "url": "https://jx.youyitv.com/?url="
    },
    {
      "name": "解02",
      "type": 0,
      "url": "https://json.5lp.net/json.php?url=",
      "ext": {
        "flag": [
          "qiyi",
          "qq",
          "letv",
          "sohu",
          "youku",
          "mgtv",
          "bilibili",
          "wasu",
          "xigua",
          "1905",
          "ltnb",
          "renrenmi",
          "rx",
          "rongxing"
        ]
      }
    },
    {
      "name": "解06",
      "type": 1,
      "url": "https://json.hfyrw.com/mao.go?url=",
      "ext": {
        "flag": [
          "qiyi",
          "qq",
          "letv",
          "sohu",
          "youku",
          "mgtv",
          "bilibili",
          "wasu",
          "xigua",
          "1905",
          "ltnb",
          "renrenmi",
          "rx",
          "rongxing"
        ]
      }
    },
    {
      "name": "解24",
      "type": 0,
      "url": "https://sbsb.i8k.cc/?url=",
      "ext": {
        "flag": [
          "qiyi",
          "qq",
          "letv",
          "sohu",
          "youku",
          "mgtv",
          "bilibili",
          "wasu",
          "xigua",
          "1905",
          "ltnb",
          "renrenmi",
          "rx",
          "rongxing"
        ]
      }
    },
    {
      "name": "解27",
      "type": 0,
      "url": "http://jx.ledu8.cn/home/api?type=hezi&uid=936182&key=dgjklpqrsxyHKTU125&url=",
      "ext": {
        "flag": [
          "qiyi",
          "qq",
          "letv",
          "sohu",
          "youku",
          "mgtv",
          "bilibili",
          "wasu",
          "xigua",
          "1905",
          "ltnb",
          "renrenmi",
          "rx",
          "rongxing"
        ]
      }
    },
    {
      "name": "解29",
      "type": 0,
      "url": "http://47.100.138.210:91/home/api?type=ys&uid=11006964&key=acegkswyCFGOPSZ368&url="
    },
    {
      "name": "解31",
      "type": 0,
      "url": "https://svip.spchat.top/api/?type=ys&key=NNGwNHHKzh6ASqN1MK&url="
    },
    {
      "name": "解32",
      "type": 0,
      "url": "https://vip.kpjx.cc/api/?key=3sKKYzWSxLmX1hnsMs&url="
    },
    {
      "name": "解38",
      "type": 0,
      "url": "https://jx.zhanlangbu.com/json.php/?url="
    },
    {
      "name": "解41",
      "type": 0,
      "url": "https://jx.kujiexi.net/m3u8.php?url="
    },
    {
      "name": "解42",
      "type": 0,
      "url": "http://jx.ykyunbo.com/m3u8.php?url="
    },
    {
      "name": "解43",
      "type": 0,
      "url": "https://player.aibozyplayer.com/m3u8/?url="
    },
    {
      "name": "解44",
      "type": 0,
      "url": "https://player.sewozyplayer.com/m3u8/?url="
    },
    {
      "name": "解45",
      "type": 0,
      "url": "https://help.siwazywcdn2.com:5278/m3u8.php?url="
    },
    {
      "name": "解46",
      "type": 0,
      "url": "https://player.leyuzy.net/?url="
    },
    {
      "name": "解47",
      "type": 0,
      "url": "https://api.xiusebf.com/m3u8/?url="
    },
    {
      "name": "解49",
      "type": 0,
      "url": "https://player.77lehuo.com/aliplayer/?url="
    },
    {
      "name": "解51",
      "type": 0,
      "url": "http://www.ikukk.com/?url="
    },
    {
      "name": "解58",
      "type": 0,
      "url": "https://9kjx.com/?url="
    },
    {
      "name": "解59",
      "type": 0,
      "url": "https://dp.fqplayer.com/dplayer/?url="
    },
    {
      "name": "解61",
      "type": 0,
      "url": "https://api.iztyy.com/jiexi/?url="
    },
    {
      "name": "解62",
      "type": 0,
      "url": "https://www.91jxs.com/jiexi/?url=",
      "ext": {
        "flag": [
          "qiyi",
          "qq",
          "letv",
          "sohu",
          "youku",
          "mgtv",
          "bilibili",
          "wasu",
          "xigua",
          "1905",
          "ltnb",
          "renrenmi",
          "rx",
          "rongxing"
        ]
      }
    },
    {
      "name": "解63",
      "type": 0,
      "url": "http://vip.26db.cn/c/?url="
    },
    {
      "name": "解64",
      "type": 0,
      "url": "http://vip.26db.cn/f/?url="
    },
    {
      "name": "解65",
      "type": 0,
      "url": "http://vip.26db.cn/a/?url="
    },
    {
      "name": "解67",
      "type": 0,
      "url": "http://jx.xdiaosi.com/?url=",
      "ext": {
        "flag": [
          "qiyi",
          "qq",
          "letv",
          "sohu",
          "youku",
          "mgtv",
          "bilibili",
          "wasu",
          "xigua",
          "1905",
          "ltnb",
          "renrenmi",
          "rx",
          "rongxing"
        ]
      }
    },
    {
      "name": "解76",
      "type": 0,
      "url": "http://14.17.115.200:520/json.php?id=6e5LaYyU5JLs9aRawyGKwPkH7ZFr701z&url=",
      "ext": {
        "flag": [
          "qiyi",
          "qq",
          "letv",
          "sohu",
          "youku",
          "mgtv",
          "bilibili",
          "wasu",
          "xigua",
          "1905",
          "ltnb",
          "renrenmi",
          "rx",
          "rongxing"
        ]
      }
    },
    {
      "name": "解84",
      "type": 0,
      "url": "https://svip.bljiex.cc/?v="
    },
    {
      "name": "解85",
      "type": 0,
      "url": "https://www.1717yun.com/api/?url="
    },
    {
      "name": "解95",
      "type": 0,
      "url": "https://660e.com/?url=",
      "ext": {
        "flag": [
          "qiyi",
          "qq",
          "letv",
          "sohu",
          "youku",
          "mgtv",
          "bilibili",
          "wasu",
          "xigua",
          "1905",
          "ltnb",
          "renrenmi",
          "rx",
          "rongxing"
        ]
      }
    },
    {
      "name": "解100",
      "type": 1,
      "url": "https://z1.m1907.cn/?jx="
    },
    {
      "name": "解121",
      "type": 0,
      "url": "https://json.pangujiexi.com:12345/json.php?url=",
      "ext": {
        "flag": [
          "qq",
          "腾讯",
          "qiyi",
          "爱奇艺",
          "奇艺",
          "youku",
          "优酷",
          "mgtv",
          "芒果"
        ]
      }
    },
    {
      "name": "解122",
      "type": 0,
      "url": "https://www.pangujiexi.com/pangu/?url="
    },
    {
      "name": "播放呀",
      "type": 0,
      "url": "https://jx.vk95.com/xx/?url="
    },
    {
      "name": "想看资源",
      "type": 0,
      "url": "https://lyw28.com/m3u8/?url="
    },
    {
      "name": "bilibili",
      "type": 0,
      "url": "https://vip.23at.cn/home/api?type=ys&uid=4883852&key=adfimsvxzDKNOVX389&url=",
      "ext": {
        "flag": [
          "bilibili"
        ]
      }
    },
    {
      "name": "duoduozy2",
      "type": 0,
      "url": "https://a.dxzj88.com/jxjx/dd.php?url=",
      "ext": {
        "flag": [
          "duoduozy"
        ]
      }
    },
    {
      "name": "renrenmi2",
      "type": 1,
      "url": "https://a.dxzj88.com/jxrrm/jiami.php?url=",
      "ext": {
        "flag": [
          "rrm3u8",
          "leduo",
          "qiyi",
          "qq",
          "letv",
          "sohu",
          "youku",
          "mgtv",
          "bilibili",
          "wasu",
          "xigua",
          "1905",
          "ltnb",
          "renrenmi",
          "rx",
          "rongxing"
        ]
      }
    },
    {
      "name": "renrenmi3",
      "type": 1,
      "url": "https://sz.dxzj88.com/jxrjrm/jiaomi.php?url=",
      "ext": {
        "flag": [
          "rrm3u8",
          "leduo",
          "qiyi",
          "qq",
          "letv",
          "sohu",
          "youku",
          "mgtv",
          "bilibili",
          "wasu",
          "xigua",
          "1905",
          "ltnb",
          "renrenmi",
          "rx",
          "rongxing"
        ]
      }
    },
    {
      "name": "2",
      "type": 0,
      "url": "https://jx.mczdyw.com/xg.php?url=",
      "ext": {
        "flag": [
          "mgtv",
          "芒果"
        ]
      }
    },
    {
      "name": "3",
      "type": 0,
      "url": "https://www.aiaine.com/api/?key=kVqmG5dAQ5dZTcECw8&url=",
      "ext": {
        "flag": [
          "youku",
          "优酷",
          "mgtv",
          "芒果",
          "qq",
          "腾讯",
          "qiyi",
          "爱奇艺",
          "qq",
          "奇艺"
        ]
      }
    },
    {
      "name": "4",
      "type": 0,
      "url": "https://svip.rongxingvr.top/api/?key=niBgMGXVdCQhsmeEBK&url=",
      "ext": {
        "flag": [
          "youku",
          "优酷",
          "mgtv",
          "芒果",
          "qq",
          "腾讯",
          "qiyi",
          "爱奇艺",
          "qq",
          "奇艺"
        ]
      }
    },
    {
      "name": "8",
      "type": 0,
      "url": "https://app.iminna.com/jx/?url=",
      "ext": {
        "flag": [
          "youku",
          "优酷",
          "mgtv",
          "芒果",
          "qq",
          "腾讯",
          "qiyi",
          "爱奇艺",
          "qq",
          "奇艺"
        ]
      }
    },
    {
      "name": "初心影视1",
      "type": 1,
      "url": "http://jhpc.manduhu.com/j1217.php?url=",
      "ext": {
        "flag": [
          "youku",
          "rrm3u8",
          "leduo",
          "qiyi",
          "qq",
          "letv",
          "sohu",
          "youku",
          "mgtv",
          "bilibili",
          "wasu",
          "xigua",
          "1905",
          "ltnb",
          "renrenmi",
          "rx",
          "rongxing",
          "优酷",
          "qq",
          "腾讯",
          "mgtv",
          "芒果"
        ]
      }
    },
    {
      "name": "飓风影院2",
      "type": 0,
      "url": "https://vvip.funsline.cn/api/?key=3xWfEoDf4V9p9Y20CR&url=",
      "ext": {
        "flag": [
          "ziqie",
          "youku",
          "优酷",
          "qiyi",
          "爱奇艺",
          "奇艺",
          "mgtv",
          "芒果",
          "qq",
          "腾讯"
        ]
      }
    },
    {
      "name": "我爱电影网",
      "type": 0,
      "url": "https://jhpc.manduhu.com/j1217.php?url=",
      "ext": {
        "flag": [
          "qiyi",
          "爱奇艺",
          "奇艺",
          "mgtv",
          "芒果",
          "youku",
          "优酷",
          "pptv",
          "PPTV"
        ]
      }
    },
    {
      "name": "欢雨",
      "type": 0,
      "url": "http://www.youhuifuligou.com/json/?id=7&url=",
      "ext": {
        "flag": [
          "qq",
          "腾讯",
          "qiyi",
          "爱奇艺",
          "奇艺",
          "youku",
          "优酷",
          "letv",
          "乐视",
          "xigua",
          "西瓜"
        ]
      }
    },
    {
      "name": "hfyrw",
      "type": 0,
      "url": "https://json.hfyrw.com/mao.go?url=",
      "ext": {
        "flag": [
          "ltnb",
          "renrenmi"
        ]
      }
    },
    {
      "name": "aiaine02",
      "type": 0,
      "url": "https://vip.aiaine.com/api/?key=8FN8gNAySnvJiMllxZ&url=",
      "ext": {
        "flag": [
          "ltnb",
          "renrenmi",
          "xfyun",
          "miaoparty",
          "miaoparty2",
          "miaoparty3",
          "longteng",
          "xueren"
        ]
      }
    },
    {
      "name": "RongXingVR",
      "type": 0,
      "url": "https://vip.rongxingvr.top/api/?key=JJEZkZIhzkA4cUtBfR&url=",
      "ext": {
        "flag": [
          "renrenmi",
          "rx",
          "rongxing",
          "mgtv",
          "芒果",
          "bilibili",
          "哔哩哔哩",
          "哔哩"
        ]
      }
    },
    {
      "name": "jx165",
      "type": 0,
      "url": "https://ltjx.kuaixiao.vip/home/api?type=ys&uid=506916&key=dlmpwBHIKLMPQRVW23&url=",
      "ext": {
        "flag": [
          "ltnb"
        ]
      }
    },
    {
      "name": "J13",
      "type": 0,
      "url": "https://languangyingshiziyuan.1080zy.top/longtengzy.php/?url=",
      "ext": {
        "flag": [
          "ltnb"
        ]
      }
    },
    {
      "name": "xfyun云",
      "type": 0,
      "url": "https://vip.xfyun.one/home/api?type=ys&uid=2581923&key=ceijpquvBMOSUVXZ23&url=",
      "ext": {
        "flag": [
          "xfyun"
        ]
      }
    },
    {
      "name": "Wuduzy",
      "type": 0,
      "url": "https://aa.xkys.tv/json.php?url=",
      "ext": {
        "flag": [
          "wuduzy"
        ]
      }
    },
    {
      "name": "喵派对资源2",
      "type": 0,
      "url": "https://svip.iremind.me/api/?key=A5Db8HF8c8FSIOR6R1&url=",
      "ext": {
        "flag": [
          "renrenmi",
          "qq",
          "腾讯",
          "qiyi",
          "爱奇艺",
          "奇艺",
          "youku",
          "优酷",
          "mgtv",
          "芒果",
          "bilibili",
          "哔哩哔哩",
          "哔哩",
          "sohu"
        ]
      }
    },
    {
      "name": "leduotv",
      "type": 0,
      "url": "https://api.leduotv.com/wp-api/getvodurl.php?vid=",
      "ext": {
        "flag": [
          "leduo"
        ]
      }
    },
    {
      "name": "OJBK",
      "type": 0,
      "url": "https://jmwl.qd234.cn/v/?v=",
      "ext": {
        "flag": [
          "ltnb",
          "renrenmi",
          "rx",
          "xfyun",
          "muxm3u8",
          "xigua",
          "xueren",
          "qq",
          "腾讯",
          "qiyi",
          "爱奇艺",
          "奇艺",
          "youku",
          "优酷",
          "mgtv",
          "芒果",
          "bilibili",
          "哔哩哔哩",
          "哔哩",
          "pptv",
          "PPTV",
          "sohu",
          "letv"
        ]
      }
    },
    {
      "name": "xuerenweb",
      "type": 0,
      "url": "https://s.2tu.uk/?url=",
      "ext": {
        "flag": [
          "xueren"
        ]
      }
    },
    {
      "name": "xuerenweb2",
      "type": 0,
      "url": "https://xrm3u8.qd234.cn/?url=",
      "ext": {
        "flag": [
          "xueren"
        ]
      }
    },
    {
      "name": "miao",
      "type": 0,
      "url": "https://jx.58g8.com/1/?url=",
      "ext": {
        "flag": [
          "miaoparty"
        ]
      }
    },
    {
      "name": "万能解析",
      "type": 0,
      "url": "https://vip.legendwhb.cn/m3u8.php?url=",
      "ext": {
        "flag": [
          "ltnb",
          "renrenmi",
          "qq",
          "腾讯",
          "qiyi",
          "爱奇艺",
          "奇艺",
          "youku",
          "优酷",
          "mgtv",
          "芒果",
          "bilibili",
          "哔哩哔哩",
          "哔哩"
        ]
      }
    },
    {
      "name": "CL4K01",
      "type": 0,
      "url": "https://ys.ling00.cn/CL4K/?url=",
      "ext": {
        "flag": [
          "CL4K",
          "qq",
          "腾讯"
        ]
      }
    },
    {
      "name": "Parwix解析",
      "type": 0,
      "url": "https://vip.parwix.com:4433/player/?url="
    },
    {
      "name": "Json.M3u8",
      "url": "https://json.m3u8.tv:7788/json.php?url=",
      "type": 0
    },
    {
      "name": "迪奥",
      "type": 0,
      "url": "https://123.1dior.cn/?url="
    },
    {
      "name": "B站解析2",
      "type": 0,
      "url": "https://www.cuan.la/m3u8.php?url="
    },
    {
      "name": "盘古",
      "type": 0,
      "url": "https://www.pangujiexi.cc/jiexi.php?url="
    },
    {
      "name": "H8",
      "type": 0,
      "url": "https://www.h8jx.com/jiexi.php?url="
    },
    {
      "name": "解析la",
      "type": 0,
      "url": "https://api.jiexi.la/?url="
    },
    {
      "name": "MUTV",
      "type": 0,
      "url": "https://jiexi.janan.net/jiexi/?url="
    },
    {
      "name": "主解析1",
      "type": 0,
      "url": "http://47.100.138.210:91/home/api?type=ys&uid=7593435&key=ehortuyAHMNQTWX457&url="
    },
    {
      "name": "主解析2",
      "type": 0,
      "url": "https://jf.1080p.icu:3377/home/api?type=ys&uid=139706&key=cgjlntwxzAEMQTUVWX&url="
    },
    {
      "name": "主解析5",
      "type": 0,
      "url": "https://api.m3u8.tv:5678/home/api?type=ys&uid=998036&key=afhlnuvzDJLMOX3689&url="
    },
    {
      "name": "主解析9",
      "type": 0,
      "url": "https://xt.gbxy.net.cn/api/?key=7gAmfK5typSVsg2Qnr&url="
    },
    {
      "name": "电影牛",
      "type": 0,
      "url": "https://www.dianyingn.com/jiexi/?url="
    },
    {
      "name": "红牛",
      "type": 0,
      "url": "https://www.tutukiki.com/m3u8/?url="
    },
    {
      "name": "鲲鹏解析",
      "type": 0,
      "url": "https://vip.kpjx.cc/api/?key=uBxORRlUHQ49L4Cs3r="
    },
    {
      "name": "星辰解析",
      "type": 0,
      "url": "https://svip.spchat.top/api/?key=SAl7tLs3Zzu5alSNtz&url="
    },
    {
      "name": "景云解析",
      "type": 0,
      "url": "http://jx.ledu8.cn/api/?key=P8QSgO61p1MpHV2ALn&url="
    }
  ],
  "flags": [
    "youku",
    "qq",
    "iqiyi",
    "qiyi",
    "letv",
    "sohu",
    "tudou",
    "pptv",
    "mgtv",
    "wasu",
    "bilibili"
  ],
  "ijk": [
    {
      "group": "软解码",
      "options": [
        {
          "category": 4,
          "name": "opensles",
          "value": "0"
        },
        {
          "category": 4,
          "name": "overlay-format",
          "value": "842225234"
        },
        {
          "category": 4,
          "name": "framedrop",
          "value": "1"
        },
        {
          "category": 4,
          "name": "soundtouch",
          "value": "1"
        },
        {
          "category": 4,
          "name": "start-on-prepared",
          "value": "1"
        },
        {
          "category": 1,
          "name": "http-detect-range-support",
          "value": "0"
        },
        {
          "category": 1,
          "name": "fflags",
          "value": "fastseek"
        },
        {
          "category": 2,
          "name": "skip_loop_filter",
          "value": "48"
        },
        {
          "category": 4,
          "name": "reconnect",
          "value": "1"
        },
        {
          "category": 4,
          "name": "max-buffer-size",
          "value": "5242880"
        },
        {
          "category": 4,
          "name": "enable-accurate-seek",
          "value": "0"
        },
        {
          "category": 4,
          "name": "mediacodec",
          "value": "0"
        },
        {
          "category": 4,
          "name": "mediacodec-auto-rotate",
          "value": "0"
        },
        {
          "category": 4,
          "name": "mediacodec-handle-resolution-change",
          "value": "0"
        },
        {
          "category": 4,
          "name": "mediacodec-hevc",
          "value": "0"
        }
      ]
    },
    {
      "group": "硬解码",
      "options": [
        {
          "category": 4,
          "name": "opensles",
          "value": "0"
        },
        {
          "category": 4,
          "name": "overlay-format",
          "value": "842225234"
        },
        {
          "category": 4,
          "name": "framedrop",
          "value": "1"
        },
        {
          "category": 4,
          "name": "soundtouch",
          "value": "1"
        },
        {
          "category": 4,
          "name": "start-on-prepared",
          "value": "1"
        },
        {
          "category": 1,
          "name": "http-detect-range-support",
          "value": "0"
        },
        {
          "category": 1,
          "name": "fflags",
          "value": "fastseek"
        },
        {
          "category": 2,
          "name": "skip_loop_filter",
          "value": "48"
        },
        {
          "category": 4,
          "name": "reconnect",
          "value": "1"
        },
        {
          "category": 4,
          "name": "max-buffer-size",
          "value": "5242880"
        },
        {
          "category": 4,
          "name": "enable-accurate-seek",
          "value": "0"
        },
        {
          "category": 4,
          "name": "mediacodec",
          "value": "1"
        },
        {
          "category": 4,
          "name": "mediacodec-auto-rotate",
          "value": "1"
        },
        {
          "category": 4,
          "name": "mediacodec-handle-resolution-change",
          "value": "1"
        },
        {
          "category": 4,
          "name": "mediacodec-hevc",
          "value": "1"
        }
      ]
    }
  ],
  "ads": [
    "mimg.0c1q0l.cn",
    "www.googletagmanager.com",
    "www.google-analytics.com",
    "mc.usihnbcq.cn",
    "mg.g1mm3d.cn",
    "mscs.svaeuzh.cn",
    "cnzz.hhttm.top",
    "tp.vinuxhome.com",
    "cnzz.mmstat.com",
    "www.baihuillq.com",
    "s23.cnzz.com",
    "z3.cnzz.com",
    "c.cnzz.com",
    "stj.v1vo.top",
    "z12.cnzz.com",
    "img.mosflower.cn",
    "tips.gamevvip.com",
    "ehwe.yhdtns.com",
    "xdn.cqqc3.com",
    "www.jixunkyy.cn",
    "sp.chemacid.cn",
    "hm.baidu.com",
    "s9.cnzz.com",
    "z6.cnzz.com",
    "um.cavuc.com",
    "mav.mavuz.com",
    "wofwk.aoidf3.com",
    "z5.cnzz.com",
    "xc.hubeijieshikj.cn",
    "tj.tianwenhu.com",
    "xg.gars57.cn",
    "k.jinxiuzhilv.com",
    "cdn.bootcss.com",
    "ppl.xunzhuo123.com",
    "xomk.jiangjunmh.top",
    "img.xunzhuo123.com",
    "z1.cnzz.com",
    "s13.cnzz.com",
    "xg.huataisangao.cn",
    "z7.cnzz.com",
    "xg.huataisangao.cn",
    "z2.cnzz.com",
    "s96.cnzz.com",
    "q11.cnzz.com",
    "thy.dacedsfa.cn",
    "xg.whsbpw.cn",
    "s19.cnzz.com",
    "z8.cnzz.com",
    "s4.cnzz.com",
    "f5w.as12df.top",
    "ae01.alicdn.com",
    "www.92424.cn",
    "k.wudejia.com",
    "vivovip.mmszxc.top",
    "qiu.xixiqiu.com",
    "cdnjs.hnfenxun.com",
    "cms.qdwght.com"
  ]
}
