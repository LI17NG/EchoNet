from base64 import b64encode as ziJieBianMa
from functools import lru_cache as huanCun
from hashlib import sha256 as suanZhaiYao
from html import escape as zhuanYi
import json as shuJuWenBen
from math import ceil as xiangShangQuZheng, tanh as shuangQuZhengQie
from statistics import median as zhongWeiShu
from pathlib import Path as wenJianLuJing
import networkx
import streamlit as yeMianKu
from core import suanZhiBiao, wuXiangTu
ziYuanMuLu=wenJianLuJing(__file__).parent/"support"/"assets"
zhuSeBiao={
    "ink": "#F4F3EE", "binding": "#DCE5F6", "paper": "#091831",
    "sheet": "#102343", "line": "#344B6B", "muted": "#B3C1D9",
    "gold": "#F4C65B", "ochre": "#E1AF50", "blue": "#97AEFF",
    "tint": "#213958", "quiet": "#788AA7",
}
sheQunSe=[zhuSeBiao["blue"], "#68C9E5", "#BAA6F5", "#8DDBBC", "#E8A6BD", "#D1BC88"]
def seBanYangShi():
    yangShiMa=":root{"
    for mingCheng,yanSe in zhuSeBiao.items():
        yangShiMa+=f"--{mingCheng}:{yanSe};"
    return yangShiMa+"}"
@huanCun(maxsize=1)
def ziTiYangShi():
    ziTiMuLu=ziYuanMuLu/"vendor"/"inter"
    yangShiJi=[]
    for ziZhong in (400, 600):
        yangShiMa=(ziTiMuLu/f"latin-{ziZhong}.css").read_text(encoding="utf-8")
        for houZhui in ("woff2","woff"):
            wenJianMing=f"inter-latin-{ziZhong}-normal.{houZhui}"
            neiRong=ziJieBianMa((ziTiMuLu/"files"/wenJianMing).read_bytes()).decode("ascii")
            yangShiMa=yangShiMa.replace(f"./files/{wenJianMing}",f"data:font/{houZhui};base64,{neiRong}")
        yangShiJi.append(yangShiMa)
    return "\n".join(yangShiJi)
def yeMianYangShi():
    seBan=ziYuanMuLu/"vendor"/"radix-colors"/"slate.css"
    buJu=ziYuanMuLu/"workbench.css"
    return "\n".join([seBan.read_text("utf-8"), seBanYangShi(), ziTiYangShi(), buJu.read_text("utf-8")])
def shuJuJiMing(laiYuan):
    return laiYuan.replace("上传 \u00b7 ", "已上传的")
def lieBiaoQian(lie):
    bianHao, fenGeFu, biaoTi=lie.partition(" \u00b7 ")
    if fenGeFu and bianHao.isdigit():
        return f"第 {bianHao} 列　{biaoTi}".rstrip()
    return lie
def yeTou(biaoTi,*yeXinXi, duShuJi=None):
    ziDuan=[("当前数据集", "模拟好友数据" if yeXinXi[0]=="模拟数据" else shuJuJiMing(yeXinXi[0]))]
    if len(yeXinXi)>1:
        if yeXinXi[1]=="有向提名":
            ziDuan.append(("箭头方向", "提名者 → 被提名者"))
        else:
            ziDuan.append(("工作内容", yeXinXi[1]))
    biaoQianJi=biaoQianGe(ziDuan)
    wenBen=f'<div><h1>{zhuanYi(biaoTi)}</h1><dl class="header-fields">{biaoQianJi}</dl></div>'
    if duShuJi is None:
        yeMianKu.html(f'<header class="book-head">{wenBen}</header>')
        return
    zuiDi, zuiGao=min(duShuJi), max(duShuJi)
    buChang=max(1, (zuiGao-zuiDi+12)//12)
    jiShu=[0]*((zuiGao-zuiDi)//buChang+1)
    for duShu in duShuJi:
        jiShu[(duShu-zuiDi)//buChang]+=1
    fengZhi=max(jiShu)
    zhuTiao=[]
    for suoYin, shuLiang in enumerate(jiShu):
        qiDian=zuiDi+buChang*suoYin
        zhongDian=min(zuiGao, qiDian+buChang-1)
        quJian=str(qiDian) if qiDian==zhongDian else f"{qiDian}–{zhongDian}"
        zhuTiao.append(f'<span class="{"peak" if shuLiang == fengZhi else ""}" '
                    f'title="度数 {quJian}，{shuLiang} 个节点" style="height:{100*shuLiang/fengZhi:.2f}%"></span>')
    zhuTu=(f'<figure class="degree-figure"><figcaption>节点度数分布 <small>峰值 {fengZhi} 个节点</small></figcaption>'
              f'<div class="degree-bars">{"".join(zhuTiao)}</div>'
              f'<div class="degree-axis"><span>度数 {zuiDi}</span><span>{zuiGao}</span></div></figure>')
    yeMianKu.html(f'<header class="book-cover">{wenBen}{zhuTu}</header>')
def biaoQianGe(geXiang):
    geZi=[]
    for biaoQian,zhi in geXiang:
        geZi.append(f"<div><dt>{zhuanYi(biaoQian)}</dt><dd>{zhuanYi(str(zhi))}</dd></div>")
    return "".join(geZi)
def zhiBiaoLan(geXiang):
    yeMianKu.html(f'<dl class="metric-strip">{biaoQianGe(geXiang)}</dl>')
def kongTiShi(biaoTi, tiShi):
    yeMianKu.html('<div class="empty-state"><i aria-hidden="true" class="empty-sheet"></i>'
            f'<div><h3>{zhuanYi(biaoTi)}</h3><p>{zhuanYi(tiShi)}</p></div></div>')
def huaPaiMing(shuLie,*, xiaoShuWei=4):
    yiPaiXu=shuLie.sort_values(ascending=False, kind="stable").head(15)
    if yiPaiXu.empty:
        return
    fengZhi=yiPaiXu.max()
    geHang=[]
    for jian, zhi in yiPaiXu.items():
        kuanDu=100*zhi/fengZhi if fengZhi else 0
        mingCheng=zhuanYi(str(jian))
        geHang.append(f'<li class="{"lead" if zhi == fengZhi else ""}"><span>{mingCheng}</span>'
                    f'<span class="track" aria-hidden="true"><i style="width:{kuanDu:.3f}%"></i></span>'
                    f'<span class="value">{zhi:.{xiaoShuWei}f}</span></li>')
    yeMianKu.html(f'<ol class="rank-list" aria-label="{zhuanYi(str(shuLie.name))}，按值从高到低">{"".join(geHang)}</ol>')
def huaLunCi(shuJuBiao, zongZhouMing,*, fuGai=False):
    geZuoBiao=shuJuBiao.rename_axis("轮次").reset_index().melt(id_vars="轮次", var_name="曲线", value_name=zongZhouMing)
    zongZhouFanWei={"zero": True}
    if fuGai:
        zhouShangXian=max(10, min(100, 10*xiangShangQuZheng(geZuoBiao[zongZhouMing].max()/10)))
        zongZhouFanWei={"domain": [0, zhouShangXian], "nice": False}
    shuLie=list(shuJuBiao.columns)
    peiSe=sheQunSe if fuGai else [zhuSeBiao["blue"], zhuSeBiao["ochre"]]
    yeMianKu.vega_lite_chart(geZuoBiao, {
        "height": 208,
        "background": "transparent",
        "mark": {"type": "line", "interpolate": "step-after", "point": {"filled": True, "size": 40}},
        "encoding": {
            "x": {"field": "轮次", "type": "quantitative", "title": "传播轮次",
                  "axis": {"tickMinStep": 1}, "scale": {"domainMin": 0}},
            "y": {"field": zongZhouMing, "type": "quantitative", "scale": zongZhouFanWei},
            "color": {"field": "曲线", "type": "nominal", "scale": {"domain": shuLie, "range": peiSe},
                      "legend": {"orient": "top", "title": None}},
            "strokeDash": {"field": "曲线", "type": "nominal", "legend": None},
            "tooltip": [{"field": "曲线"}, {"field": "轮次", "type": "quantitative", "format": "d"},
                        {"field": zongZhouMing, "type": "quantitative", "format": ".1f" if fuGai else "d"}],
        },
        "config": {"view": {"stroke": None}, "axis": {"domain": False, "gridColor": zhuSeBiao["line"],
                   "labelColor": zhuSeBiao["muted"], "titleColor": zhuSeBiao["muted"], "titleFontWeight": "normal"},
                   "legend": {"labelColor": zhuSeBiao["ink"]}},
    }, width="stretch", theme=None)
def tuBiaoShi(tu):
    bianMa=shuJuWenBen.dumps([tu.is_directed(), sorted(tu.nodes), sorted(tu.edges)]).encode()
    return suanZhaiYao(bianMa).hexdigest()
@yeMianKu.cache_data(show_spinner=False, hash_funcs={networkx.Graph: tuBiaoShi, networkx.DiGraph: tuBiaoShi})
def duZhiBiao(tu):
    return suanZhiBiao(tu)
@yeMianKu.cache_data(show_spinner=False, max_entries=16, hash_funcs={networkx.Graph: tuBiaoShi,networkx.DiGraph: tuBiaoShi})
def suanBuJu(tu):
    wangLuo=wuXiangTu(tu)
    geZuoBiao=networkx.spring_layout(wangLuo, seed=36, iterations=180, weight=None)
    if len(geZuoBiao)>4:
        for zhou in (0,1):
            geZhi=[zuoBiao[zhou] for zuoBiao in geZuoBiao.values()]
            zhongXin=zhongWeiShu(geZhi)
            juLiJi=[abs(zhi-zhongXin) for zhi in geZhi]
            fenSanDu=max(zhongWeiShu(juLiJi), .001)
            for dianWei in geZuoBiao.values():
                dianWei[zhou]=shuangQuZhengQie((dianWei[zhou]-zhongXin)/(3*fenSanDu))
    return geZuoBiao
def jieDianMing(tu, jieDianHao):
    shuXing=tu.nodes[jieDianHao]
    return shuXing.get("canonical_name") or shuXing.get("display_name") or str(jieDianHao)
def huaWangLuo(tu, zhiBiaoBiao, geLun=None, yiXuan=None, dingWeiTu=None,
                 biaoTi="关系网络", fenLei=None):
    buJuYuanTu=dingWeiTu if dingWeiTu is not None else tu
    if fenLei:
        weiZhi=networkx.bipartite_layout(tu, [dianHao for dianHao in tu if fenLei[dianHao]=="用户"])
    else:
        weiZhi=suanBuJu(buJuYuanTu)
    bianJie=[]
    for zhou in (0,1):
        geZhi=[zuoBiao[zhou] for zuoBiao in weiZhi.values()]
        bianJie.append((min(geZhi,default=0),max(geZhi,default=0)))
    def suanZuoBiao(jieDian, zhou):
        qiDian, zhongDian=bianJie[zhou]
        if zhongDian<=qiDian:
            return 0
        biLi=(float(weiZhi[jieDian][zhou])-qiDian)/(zhongDian-qiDian)
        return 2*biLi-1
    zhongDian=set()
    for lie in ("入度","中介中心性"):
        if lie in zhiBiaoBiao:
            fen=zhiBiaoBiao[lie]
            if fen.nunique()>1:
                zhongDian.update(fen[fen==fen.max()].index)
    geLie=zhiBiaoBiao.to_dict("index")
    geDian=[]
    for jieDian in tu:
        geDian.append({"id": jieDian, "label": jieDianMing(tu, jieDian), "x": suanZuoBiao(jieDian, 0), "y": suanZuoBiao(jieDian, 1),
             "important": jieDian in zhongDian, "degree": tu.degree(jieDian), "group": int(geLie[jieDian]["社群"]),
             "kind": fenLei[jieDian] if fenLei else None})
    seBan=[]
    if len(zhiBiaoBiao):
        for xuHao in range(int(zhiBiaoBiao["社群"].max())):
            if xuHao<len(sheQunSe):
                seBan.append(sheQunSe[xuHao])
            else:
                seBan.append(f"hsl({(xuHao*137.508)%360:.2f},55%,72%)")
    shuJu={
        "nodes": geDian,
        "edges": list(tu.edges),
        "directed": tu.is_directed(),
        "rounds": geLun or [],
        "selected": yiXuan,
        "title": biaoTi,
        "bipartite": bool(fenLei),
        "colors": zhuSeBiao,
        "palette": seBan,
        "modularity": zhiBiaoBiao.attrs.get("modularity"),
    }
    wangYe=(wenJianLuJing(__file__).parent/"support"/"network.html").read_text(encoding="utf-8-sig")
    wangYe=wangYe.replace("BOOK_COLORS_PLACEHOLDER", seBanYangShi())
    yeMianKu.iframe(wangYe.replace("GRAPH_PAYLOAD", shuJuWenBen.dumps(shuJu).replace("<", "\\u003c")), height="content")
