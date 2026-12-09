from contextlib import closing as ziDongGuanBi
import json as shuJuWenBen
import sqlite3 as shuJuKu
from data import duBiao, duBiaoCe, heDui, shiBieBiaoTou, shiHaoYouLie, zhaoLie
from hashlib import sha256 as suanZhaiYao
from html import escape as zhuanYi
from pathlib import Path as wenJianLuJing
from random import Random
import pandas
import streamlit as yeMianKu
from core import zuiDuanLu, moNiChuanBo, suanQuXian, moNiTu, lianTongFenZu, shiLiTu
from views import jieDianMing, lieBiaoQian, kongTiShi, duZhiBiao, tuBiaoShi, zhiBiaoLan, huaWangLuo, yeTou, huaPaiMing, huaLunCi
from views import yeMianYangShi
def shiYanJiLu(shuJuJi, yiXiang=None):
    luJing=wenJianLuJing(__file__).parent/"support"/"experiments.sqlite3"
    with ziDongGuanBi(shuJuKu.connect(luJing)) as lianJie, lianJie:
        lianJie.execute(
            "CREATE TABLE IF NOT EXISTS experiments "
            "(id INTEGER PRIMARY KEY, dataset TEXT, payload TEXT)"
        )
        if yiXiang is not None:
            lianJie.execute("INSERT INTO experiments(dataset,payload) VALUES (?,?)",
                               (shuJuJi, shuJuWenBen.dumps(yiXiang, ensure_ascii=False)))
        geHang=lianJie.execute(
            "SELECT id,payload FROM experiments WHERE dataset=? ORDER BY id DESC", (shuJuJi,)
        )
        shiYanJi=[]
        for jiLuHao,jiLuWenBen in geHang:
            shiYanJi.append((jiLuHao,shuJuWenBen.loads(jiLuWenBen)))
        return shiYanJi
yeMianKu.set_page_config(page_title="EchoNet 关系网络分析", layout="wide")
yeMianKu.html("<style>"+yeMianYangShi()+"</style>")
yeMingBiao=["项目总览", "数据管理", "网络探索", "网络结构分析",
         "信息传播实验", "互联网场景实验", "实验报告"]
def zhongWenMing(zhi):
    return str(zhi).replace("PageRank", "链接重要度")
def xianShiBiao(shuJu,*, cangXuHao=False):
    shuJuBiao=shuJu.to_frame() if isinstance(shuJu, pandas.Series) else shuJu
    if not cangXuHao:
        shuJuBiao=shuJuBiao.reset_index()
    biaoQianJi={}
    for lie in shuJuBiao.columns:
        biaoQianJi[lie]=zhongWenMing(lie)
    biaoQianJi["index"]="序号"
    shuJuBiao=shuJuBiao.rename(columns=biaoQianJi)
    if shuJuBiao.empty:
        yeMianKu.write("暂无记录")
        return
    geShiBiao={"覆盖率 (%)": "{:.2f}".format, "传播概率": "{:.0%}".format}
    geShiBiao={jian: geShi for jian, geShi in geShiBiao.items()
               if jian in shuJuBiao and pandas.api.types.is_numeric_dtype(shuJuBiao[jian])}
    yeMianKu.html(shuJuBiao.to_html(index=False, border=0, classes="node-metrics", escape=True,
                              na_rep="—", formatters=geShiBiao, float_format="{:.4f}".format))
def tiaoZhuan(yeMing):
    yeMianKu.session_state["navigation"]=yeMing
def shuJuYe():
    yeTou("数据管理", "课程关系表", "本地导入")
    shangChuan=yeMianKu.file_uploader("上传或更换工作簿",type=["xlsx"],max_upload_size=12,key="upload_0")
    yeMianKu.html((wenJianLuJing(__file__).parent/"support"/"assets")/"upload_zh.html", unsafe_allow_javascript=True)
    shangChuanJi=yeMianKu.session_state.setdefault("session_workbooks", {})
    if shangChuan is not None:
        neiRong=shangChuan.getvalue()
        wenJianJian=suanZhaiYao(neiRong).hexdigest()
        if (wenJianJian, shangChuan.name)!=yeMianKu.session_state.get("last_workbook_upload"):
            shangChuanJi[wenJianJian]=(shangChuan.name, neiRong)
            yeMianKu.session_state["session_workbook_pick"]=wenJianJian
            yeMianKu.session_state["last_workbook_upload"]=(wenJianJian, shangChuan.name)
    if not shangChuanJi:
        return
    jianLie=list(reversed(shangChuanJi))
    dangQian=jianLie.index(yeMianKu.session_state["session_workbook_pick"])
    jian=yeMianKu.selectbox("本次上传记录",jianLie,format_func=lambda xiangJian: shangChuanJi[xiangJian][0],index=dangQian)
    yeMianKu.session_state["session_workbook_pick"]=jian
    wenJianMing,shuJu=shangChuanJi[jian]
    biaoCe=duBiaoCe(shuJu)
    geBiao=biaoCe.sheetnames
    biaoCe.close()
    moRenBiao,moRenHang=shiBieBiaoTou(shuJu)
    ziDuan=yeMianKu.expander("调整自动识别的行列")
    biaoMing=ziDuan.selectbox("工作表",geBiao,index=geBiao.index(moRenBiao),key=jian+"sheet")
    biaoTouHang=ziDuan.number_input("表头所在行",1,100,moRenHang,key=jian+biaoMing+"header")
    biao=duBiao(shuJu,biaoMing,biaoTouHang)
    lieBiao=list(biao.columns)
    moRenLie=zhaoLie(lieBiao, ("姓名",), lieBiao[0])
    laiYuan=ziDuan.selectbox("填写人列",lieBiao,index=lieBiao.index(moRenLie),format_func=lieBiaoQian,key=jian+biaoMing+str(biaoTouHang)+"respondent")
    keXuanLie=[mouLie for mouLie in lieBiao if mouLie!=laiYuan]
    yuXuanLie=[mouLie for mouLie in keXuanLie if shiHaoYouLie(mouLie.split(" \u00b7 ",1)[-1])][:5]
    haoYouLie=ziDuan.multiselect("好友列",keXuanLie,default=yuXuanLie,max_selections=5,format_func=lieBiaoQian,key=jian+biaoMing+str(biaoTouHang)+laiYuan+"friends")
    heDui(shuJu,geBiao,biaoMing,biaoTouHang,biao,laiYuan,haoYouLie,xianShiBiao,wenJianMing,ziDuan)
def changJingYe():
    yeMianKu.html('<header class="book-head scenario-head"><h1>互联网场景实验</h1>'
            '<span>模拟数据</span></header>')
    changJing=yeMianKu.segmented_control(
        "选择模拟案例", ["网页重要性排名", "商品推荐"], default="网页重要性排名",
        required=True, label_visibility="collapsed",
    )
    if changJing=="网页重要性排名":
        tu=shiLiTu([("P1", "P2"), ("P1", "P3"), ("P2", "P3"),
                          ("P3", "P4"), ("P4", "P3"), ("P5", "P3"), ("P5", "P1")], youXiang=True)
        fenZu=pandas.DataFrame({"社群": 1}, index=list(tu))
        huaWangLuo(tu, fenZu, biaoTi="网页链接网络")
        yeMianKu.subheader("网页重要性示例", anchor=False)
        yeMianKu.table({"网页": ["P3", "P4", "P1", "P2", "P5"], "模拟排名": [1, 2, 3, 4, 5]})
    else:
        tu=shiLiTu([("U1", "I1"), ("U1", "I2"), ("U2", "I1"), ("U2", "I3"),
                        ("U3", "I2"), ("U3", "I3"), ("U3", "I4")])
        fenLei={}
        zuHaoBiao=[]
        for jieDian in tu:
            if jieDian.startswith("U"):
                fenLei[jieDian]="用户"
                zuHaoBiao.append(1)
            else:
                fenLei[jieDian]="商品"
                zuHaoBiao.append(2)
        fenZu=pandas.DataFrame({"社群":zuHaoBiao},index=list(tu))
        huaWangLuo(tu, fenZu, yiXuan="U1", biaoTi="用户与商品的交互", fenLei=fenLei)
        yeMianKu.subheader("商品推荐示例", anchor=False)
        yeMianKu.table({"商品": ["I3", "I4"], "模拟排名": [1, 2]})
yeMianKu.sidebar.html('<div class="book-signature"><span class="book-spine" aria-hidden="true">E</span>'
                '<div><strong>EchoNet</strong><small>关系网络实验室</small></div></div>')
yeMian=yeMianKu.sidebar.radio("工作区", yeMingBiao, key="navigation", width="stretch")
yeMianKu.sidebar.divider()
duLiYe=yeMian in ("数据管理", "互联网场景实验")
suoXuanShuJu=yeMianKu.sidebar.radio("分析数据集", ["模拟数据", "已上传数据"], key="dataset_choice",
                             horizontal=True, disabled=duLiYe)
leiBie=(suoXuanShuJu if suoXuanShuJu=="模拟数据"
        else yeMianKu.session_state.get("uploaded_source", suoXuanShuJu))
if yeMian=="数据管理":
    shuJuYe()
    yeMianKu.stop()
if yeMian=="互联网场景实验":
    changJingYe()
    yeMianKu.stop()
tu=moNiTu() if leiBie=="模拟数据" else yeMianKu.session_state.get("course_graph")
if tu is None:
    yeTou(yeMian, suoXuanShuJu)
    kongTiShi("还没有载入课程关系表", "进入数据管理，选好姓名列和好友列，再载入清洗后的课程网络。")
    yeMianKu.button("前往数据管理", on_click=tiaoZhuan, args=("数据管理",), type="primary")
    yeMianKu.stop()
kouJing="有向提名"
mingDan={jieDian: jieDianMing(tu, jieDian) for jieDian in tu}
xingMingJiShu={}
for mingCheng in mingDan.values():
    xingMingJiShu[mingCheng]=xingMingJiShu.get(mingCheng, 0)+1
def xuanXiangMing(jieDian):
    if jieDian not in mingDan:
        return zhongWenMing(jieDian)
    mingCheng=mingDan[jieDian]
    if xingMingJiShu[mingCheng]>1:
        hang=tu.nodes[jieDian].get("roster_row")
        return f"{mingCheng}（名单第 {hang} 行）" if hang else f"{mingCheng}（{jieDian}）"
    return mingCheng
jiaZaiKuang=yeMianKu.empty()
jiaZaiKuang.html('<div class="score-loading" role="status" aria-label="正在计算网络指标"><span></span><span></span><span></span></div>')
try:
    zhiBiaoBiao=duZhiBiao(tu)
finally:
    jiaZaiKuang.empty()
shuJuHao=(tuBiaoShi(tu) if suoXuanShuJu=="模拟数据"
              else yeMianKu.session_state["upload_key"])
jiLuLaiYuan={"已上传的课程数据": "上传 \u00b7 课程匿名数据",
                 "已上传的模拟数据": "上传 \u00b7 模拟数据"}.get(leiBie, leiBie)
shuJuJian=f"{jiLuLaiYuan}:{shuJuHao}"
lianTongZu=lianTongFenZu(tu)
jieDianShu=len(tu)
zuiDuoBian=jieDianShu*(jieDianShu-1)
miDu=tu.number_of_edges()/zuiDuoBian if zuiDuoBian else 0
if yeMian=="项目总览":
    yeTou("关系网络总览", leiBie, kouJing,
                duShuJi=[duShu for zhanWei, duShu in tu.degree()])
    zhiBiaoLan([("节点数", len(tu)), ("关系数", tu.number_of_edges()),
                  ("网络密度", f"{miDu:.2%}"), ("弱连通分量", len(lianTongZu))])
    huaWangLuo(tu, zhiBiaoBiao, biaoTi="全网关系图")
if yeMian=="网络探索":
    yeTou(yeMian, leiBie, kouJing)
    zuoLan, youLan=yeMianKu.columns([1, 2])
    fenZu=zuoLan.multiselect("按社群筛选", sorted(set(zhiBiaoBiao["社群"])), placeholder="全部社群",
                              format_func=lambda zu: f"社群 {zu}")
    xianShiTu=tu.subgraph([jieDian for jieDian in tu if not fenZu or zhiBiaoBiao.loc[jieDian, "社群"] in fenZu])
    yiXuan=youLan.selectbox("搜索节点或高亮关键节点",
                               ["全部", "度中心性最高", "中介中心性最高", "PageRank最高",*sorted(xianShiTu.nodes)], format_func=xuanXiangMing)
    if yiXuan.endswith("最高"):
        yiXuan=zhiBiaoBiao.loc[list(xianShiTu.nodes), yiXuan[:-2]].idxmax()
    huaWangLuo(xianShiTu, zhiBiaoBiao, yiXuan=None if yiXuan=="全部" else yiXuan,
                 dingWeiTu=tu, biaoTi=f"筛选结果（{len(xianShiTu)} / {len(tu)} 个节点）" if fenZu else "关系网络")
    if yiXuan!="全部":
        yeMianKu.subheader(f"{mingDan[yiXuan]} 的全网指标", anchor=False)
        xianShiBiao(zhiBiaoBiao.loc[[yiXuan]].rename(index=mingDan))
if yeMian=="网络结构分析":
    yeTou(yeMian, leiBie, kouJing)
    jieDuLan, tuLan=yeMianKu.columns([1, 1.7], gap="medium")
    with jieDuLan.container(key="reading_card"):
        zhiBiao=yeMianKu.selectbox("节点指标", list(zhiBiaoBiao.columns), index=list(zhiBiaoBiao.columns).index("入度"), format_func=zhongWenMing)
        paiXuBiao=zhiBiaoBiao.sort_values(zhiBiao, ascending=zhiBiao=="社群", kind="stable")
        if zhiBiao=="社群":
            zhaiYaoZhi=f'{zhiBiaoBiao["社群"].nunique()} 个社群'
            zhaiYaoWen="按各组包含的节点数比较"
        else:
            diYi=paiXuBiao[zhiBiao].iloc[0]
            bingLieShu=int((paiXuBiao[zhiBiao]==diYi).sum())
            zhaiYaoZhi=mingDan[paiXuBiao.index[0]]
            zhaiYaoWen=f'最高值 {diYi:.4f}'+(f'，{bingLieShu} 个节点并列' if bingLieShu>1 else '')
        yeMianKu.html(f'<div class="reading-stat"><strong>{zhuanYi(zhaiYaoZhi)}</strong>'
                f'<span>{zhuanYi(zhaiYaoWen)}</span></div>')
    with tuLan:
        if zhiBiao=="社群":
            jiShu=zhiBiaoBiao["社群"].value_counts(sort=False).rename(index=lambda zu: f"社群 {zu}")
            yeMianKu.subheader(f"规模最大的 {min(15, len(jiShu))} 个社群", anchor=False)
            huaPaiMing(jiShu.rename("节点数"), xiaoShuWei=0)
        else:
            yeMianKu.subheader(f"节点排名（前 {min(15, len(paiXuBiao))} 名）", anchor=False)
            huaPaiMing(paiXuBiao[zhiBiao].rename(index=xuanXiangMing).rename(zhongWenMing(zhiBiao)),
                    xiaoShuWei=0 if pandas.api.types.is_integer_dtype(paiXuBiao[zhiBiao]) else 4)
    with yeMianKu.expander("**全部节点指标**", expanded=True):
        xianShiBiao(paiXuBiao.rename(index=mingDan))
    with yeMianKu.expander("连通分量与最短路径"):
        fenLiangBiao=pandas.DataFrame({"分量": range(1, len(lianTongZu)+1),
                              "节点数": list(map(len, lianTongZu))})
        xianShiBiao(fenLiangBiao, cangXuHao=True)
        zuoLan, youLan=yeMianKu.columns(2)
        laiYuan=zuoLan.selectbox("路径起点", sorted(tu), format_func=xuanXiangMing)
        muBiao=youLan.selectbox("路径终点", sorted(tu), index=len(tu)-1, format_func=xuanXiangMing)
        luJing=zuiDuanLu(tu, laiYuan, muBiao)
        if luJing:
            yeMianKu.write(f"经过 {len(luJing) - 1} 条边："+" → ".join(mingDan[jieDian] for jieDian in luJing))
        else:
            yeMianKu.info("当前网络口径下，两节点之间不存在该方向的路径。")
if yeMian=="信息传播实验":
    yeTou(yeMian, leiBie, kouJing)
    ceLueJi=["手动选择", "度中心性", "中介中心性", "PageRank", "随机节点"]
    shangCi=yeMianKu.session_state.get("current_run")
    yiYunXing=shangCi is not None and shangCi[:2]==(shuJuJian, kouJing)
    sheZhi=yeMianKu.expander("实验参数", expanded=not yiYunXing)
    with sheZhi:
        zuoLan, youLan=yeMianKu.columns([1, 1.6])
        ceLue=zuoLan.selectbox("起点策略", ceLueJi, format_func=zhongWenMing)
        shouDong=ceLue=="手动选择"
        qiDianJi=[]
        if shouDong:
            xuanXiang=sorted(tu)
            qiDianJi=youLan.multiselect("手动选择初始节点", xuanXiang, default=xuanXiang[:1],
                                      format_func=xuanXiangMing, placeholder="选择同学")
        gaiLvLan, lunCiLan, zhongZiLan=yeMianKu.columns([1.2, 1, 1])
        menKan=gaiLvLan.slider("好友采纳门槛（%）", 1, 100, 50, help="自己提名的好友中，已采纳比例达到门槛，就在下一轮采纳。")
        shangXian=lunCiLan.number_input("最大传播轮数", 1, 150, 12)
        zhongZi=zhongZiLan.number_input("随机起点种子", 0, 2147483647, 36) if ceLue=="随机节点" else None
        yiTiJiao=yeMianKu.button("计算传播实验", type="primary", disabled=shouDong and not qiDianJi)
    if yiTiJiao:
        if ceLue=="随机节点":
            qiDianJi=Random(zhongZi).sample(sorted(tu), 1)
        elif ceLue!="手动选择":
            qiDianJi=[zhiBiaoBiao[ceLue].idxmax()]
        yeMianKu.session_state.pop("current_run", None)
        if qiDianJi:
            yeMianKu.session_state["current_run"]=(shuJuJian, kouJing, {
                "strategy": ceLue, "mode": kouJing, "threshold": menKan, "limit": shangXian, "seed": zhongZi,
                "edges": tu.number_of_edges(), "density": miDu,
                "size": len(tu), "rounds": moNiChuanBo(tu, qiDianJi, menKan, shangXian),
            })
            yeMianKu.rerun()
        else:
            yeMianKu.warning("请选择至少一个初始节点。")
    dangQian=yeMianKu.session_state.get("current_run")
    if dangQian and dangQian[:2]==(shuJuJian, kouJing):
        jieGuo=dangQian[2]
        shuJuBiao=suanQuXian(jieGuo["rounds"], len(tu))
        zhiBiaoLan([("初始节点", len(jieGuo["rounds"][0])), ("传播轮数", len(shuJuBiao)-1),
                      ("最终覆盖人数", int(shuJuBiao["累计人数"].iloc[-1])),
                      ("最终覆盖率", f'{shuJuBiao["覆盖率 (%)"].iloc[-1]:.1f}%')])
        with yeMianKu.container(horizontal=True, gap="small", vertical_alignment="center"):
            baoCun=yeMianKu.button("保存此次实验", type="primary", width="content")
        if baoCun:
            shiYanJiLu(shuJuJian, jieGuo)
            yeMianKu.success("已保存，可在「实验报告」中比较。")
        huaWangLuo(tu, zhiBiaoBiao, geLun=jieGuo["rounds"], biaoTi="逐轮传播回放")
        yeMianKu.subheader("新增与累计接收人数", anchor=False)
        huaLunCi(shuJuBiao[["累计人数", "本轮新增"]], "人数")
        with yeMianKu.expander("逐轮数据"):
            xianShiBiao(shuJuBiao)
    else:
        huaWangLuo(tu, zhiBiaoBiao, biaoTi="待实验网络")
if yeMian=="实验报告":
    yeTou(yeMian, leiBie, "实验档案")
    suoYouShiYan={}
    for xuHao,shiYan in shiYanJiLu(shuJuJian):
        if shiYan.get("mode")==kouJing:
            suoYouShiYan[xuHao]=shiYan
    if not suoYouShiYan:
        with yeMianKu.container(key="report_card"):
            kongTiShi("该数据集还没有实验记录", "完成一次传播实验并点击「保存此次实验」，即可在这里查看曲线和生成报告。")
            yeMianKu.button("前往信息传播实验", on_click=tiaoZhuan, args=("信息传播实验",), type="primary")
        yeMianKu.stop()
    yiXuan=yeMianKu.multiselect(
        "选择要比较的实验", list(suoYouShiYan), default=list(suoYouShiYan)[:4], placeholder="选择实验记录",
        format_func=lambda xuHao: f"实验 {xuHao}：{zhongWenMing(suoYouShiYan[xuHao]['strategy'])}")
    if not yiXuan:
        kongTiShi("尚未选择实验", "从上方选择一条或多条记录，查看覆盖率和实验参数。")
        yeMianKu.stop()
    geHang=[]
    quXianJi={}
    for xuHao in yiXuan:
        yiXiang=suoYouShiYan[xuHao]
        geLun=yiXiang["rounds"]
        biao=suanQuXian(geLun,yiXiang["size"])
        fuGaiRenShu=int(biao["累计人数"].iloc[-1])
        quXianJi[f"实验 #{xuHao}"]=biao["覆盖率 (%)"]
        qiDianMing=[mingDan.get(jieDian,jieDian) for jieDian in geLun[0]]
        geHang.append({"实验": xuHao, "策略": zhongWenMing(yiXiang["strategy"]), "网络口径": yiXiang["mode"], **({"采纳门槛": str(yiXiang["threshold"])+"%"} if "threshold" in yiXiang else {"传播概率": yiXiang["p"]}),
         "网络边数": yiXiang.get("edges"), "网络密度": yiXiang.get("density"),
         "最大轮数": yiXiang["limit"], "随机种子": yiXiang["seed"], "起点": "、".join(qiDianMing),
         "覆盖人数": fuGaiRenShu,
         "覆盖率 (%)": round(100*fuGaiRenShu/yiXiang["size"],2)})
    duiBiBiao=pandas.DataFrame(geHang)
    fuGaiQuXian=pandas.DataFrame(quXianJi).ffill()
    with yeMianKu.container(key="report_card"):
        yeMianKu.subheader("累计覆盖率", anchor=False)
        huaLunCi(fuGaiQuXian, "覆盖率（%）", fuGai=True)
        if fuGaiQuXian.T.duplicated().any():
            yeMianKu.info("部分实验的覆盖率曲线重合，可在下表对照。")
    yeMianKu.subheader("实验结果对照", anchor=False)
    jianBiao=duiBiBiao[["实验", "策略", "起点", "覆盖人数", "覆盖率 (%)"]]
    xianShiBiao(jianBiao, cangXuHao=True)
    with yeMianKu.expander("查看全部实验参数"):
        xianShiBiao(duiBiBiao, cangXuHao=True)
