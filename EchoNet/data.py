from io import BytesIO as ziJieLiu
from hashlib import sha256 as suanZhaiYao
from unicodedata import normalize as biaoZhunHua
import networkx
import pandas
from pathlib import Path as wenJianLuJing
import sys as xiTong
xiTong.path.append(str(wenJianLuJing(__file__).parent/"support"/"packages"))
from openpyxl import load_workbook as daKaiBiaoCe
def duBiaoCe(shuJu):
    return daKaiBiaoCe(ziJieLiu(shuJu), read_only=True, data_only=True)
def duBiao(shuJu, biaoMing, biaoTouHang):
    biaoCe=duBiaoCe(shuJu)
    try:
        gongZuoBiao=biaoCe[biaoMing]
        geHang=gongZuoBiao.iter_rows(min_row=biaoTouHang)
        biaoQianJi=next(geHang, ())
        geLie=[f"{xuHao + 1} \u00b7 {danYuanGe.value or ''}" for xuHao, danYuanGe in enumerate(biaoQianJi)]
        biao=[]
        for hang in geHang:
            yiHang=[]
            for ge in hang:
                if ge.value is None:
                    yiHang.append("")
                else:
                    yiHang.append(str(ge.value))
            biao.append(yiHang)
        return pandas.DataFrame(biao, columns=geLie)
    finally:
        biaoCe.close()
def zhengLi(zhi):
    return "".join(biaoZhunHua("NFKC", str(zhi)).split())
def chaYiZi(diYi, diEr):
    if len(diYi)<3 or len(diYi)!=len(diEr):
        return False
    chaYiShu=0
    for xuHao in range(len(diYi)):
        if diYi[xuHao]!=diEr[xuHao]:
            chaYiShu+=1
            if chaYiShu>1:
                return False
    return chaYiShu==1
def duMingDan(shuJuBiao, mingCheng, biaoTouHang):
    xueShengJi=[]
    for suoYin, hang in shuJuBiao.fillna("").iterrows():
        if not any(str(hangZhi).strip() for hangZhi in hang):
            continue
        xueShengJi.append({"节点": f"N{len(xueShengJi)+1:03}", "原始姓名": str(hang[mingCheng]),
                      "名单行": suoYin+biaoTouHang+1})
    jiShu={}
    for tongXue in xueShengJi:
        jian=zhengLi(tongXue["原始姓名"])
        jiShu[jian]=jiShu.get(jian,0)+1
    for tongXue in xueShengJi:
        jian=zhengLi(tongXue["原始姓名"])
        if not jian:
            zhuangTai="缺少姓名"
        elif jiShu[jian]>1:
            zhuangTai="姓名重复"
        else:
            zhuangTai="有效"
        tongXue["名单状态"]=zhuangTai
    return xueShengJi
def piPeiGuanXi(shuJuBiao, laiYuan, haoYouLie, xueShengJi, biaoTouHang, biaoMing, chuLiJieGuo):
    bieMingBiao={}
    bianHaoBiao={}
    tu=networkx.DiGraph()
    for xueSheng in xueShengJi:
        jieDian=xueSheng["节点"]
        bianHaoBiao[jieDian]=xueSheng
        if xueSheng["名单状态"]=="有效":
            tu.add_node(jieDian, canonical_name=biaoZhunHua("NFKC", xueSheng["原始姓名"]).strip(), roster_row=xueSheng["名单行"])
        bieMing=zhengLi(xueSheng["原始姓名"])
        if bieMing:
            if bieMing not in bieMingBiao:
                bieMingBiao[bieMing]=set()
            bieMingBiao[bieMing].add(jieDian)
    geHang=[]
    for suoYin, hang in shuJuBiao.fillna("").iterrows():
        laiYuanJi=bieMingBiao.get(zhengLi(hang[laiYuan]), set())
        qiDianHao=None
        if len(laiYuanJi)==1:
            qiDianHao=list(laiYuanJi)[0]
        for lieMing in haoYouLie:
            yuanZhi=str(hang[lieMing])
            ciTiao=zhengLi(yuanZhi)
            jian=(suoYin+biaoTouHang+1, lieMing)
            mingZhong=sorted(bieMingBiao.get(ciTiao, ()))
            caiCe={}
            zhongDianHao=None
            if not ciTiao:
                fangShi="空白"
            elif len(mingZhong)==1 and mingZhong[0] in tu:
                zhongDianHao=mingZhong[0]
                fangShi="完全匹配" if yuanZhi==bianHaoBiao[zhongDianHao]["原始姓名"] else "标准化匹配"
            else:
                for jieDian in tu:
                    mingCheng=zhengLi(bianHaoBiao[jieDian]["原始姓名"])
                    if jieDian in mingZhong:
                        caiCe[jieDian]="标识有多个对应学生"
                    elif mingCheng.startswith(ciTiao):
                        caiCe[jieDian]="前缀匹配"
                    elif ciTiao in mingCheng:
                        caiCe[jieDian]="子串匹配"
                    elif chaYiZi(ciTiao, mingCheng):
                        caiCe[jieDian]="同长度，仅一字不同"
                fangShi="待确认" if caiCe else "未匹配"
            jueDing, muBiao=chuLiJieGuo.get(jian, ("", None))
            if jueDing=="确认匹配" and muBiao in tu:
                zhongDianHao=muBiao
            elif jueDing:
                zhongDianHao=None
            zhuangTai=jueDing or fangShi
            if ciTiao and qiDianHao not in tu:
                zhuangTai="提名者待核对"
            elif zhongDianHao and qiDianHao==zhongDianHao:
                zhuangTai="自我关系"
            elif zhongDianHao and tu.has_edge(qiDianHao,zhongDianHao):
                zhuangTai="重复关系"
            elif zhongDianHao and qiDianHao in tu:
                tu.add_edge(qiDianHao,zhongDianHao)
                zhuangTai="有效"
            geHang.append(dict(工作表=biaoMing, 行=jian[0], 列=lieMing, 提名者原文=hang[laiYuan], 起点=qiDianHao,
                             原始填写=yuanZhi, 标准化=ciTiao, 匹配方式=fangShi, 候选=caiCe,
                             终点=zhongDianHao, 审核决定=jueDing, 处理状态=zhuangTai))
    piPeiBiao=pandas.DataFrame(geHang)
    return tu, piPeiBiao
def shiHaoYouLie(zhi):
    ciTiao=zhengLi(zhi).lower()
    if ciTiao in ("1","2","3","4","5"):
        return True
    for ci in ("好友","朋友","friend"):
        if ci in ciTiao:
            return True
    return False
def zhaoLie(geLie, guanJianCi, moRen):
    for lie in geLie:
        if lie:
            for ci in guanJianCi:
                if ci in lie:
                    return lie
    return moRen
def shiBieBiaoTou(shuJu):
    biaoCe=duBiaoCe(shuJu)
    try:
        biaoMing=biaoCe.sheetnames[0]
        geHang=biaoCe[biaoMing].iter_rows(max_row=3, values_only=True)
        for bianHao, hang in enumerate(geHang, 1):
            biaoQianJi=[zhengLi(zhi or "") for zhi in hang]
            if "姓名" in biaoQianJi:
                for biaoQian in biaoQianJi:
                    if shiHaoYouLie(biaoQian):
                        return biaoMing, bianHao
        return biaoMing, 1
    finally:
        biaoCe.close()
def heDui(shuJu, geBiao, biaoMing, biaoTouHang, shuJuBiao, laiYuan, haoYouLie, xianShi, wenJianMing, ziDuan):
    import streamlit as yeMianKu
    from views import lieBiaoQian, zhiBiaoLan
    yeMianKu.subheader("姓名匹配与关系校验", anchor=False)
    mingDanYe=ziDuan.selectbox("标准名单工作表", geBiao, index=geBiao.index(biaoMing))
    mingDanHang=biaoTouHang
    mingDanBiao=shuJuBiao
    if mingDanYe!=biaoMing:
        mingDanHang=ziDuan.number_input("名单表头行",1,100,1)
        mingDanBiao=duBiao(shuJu,mingDanYe,mingDanHang)
    lieBiao=list(mingDanBiao.columns)
    moRenMingLie=zhaoLie(lieBiao, ("姓名",), laiYuan if laiYuan in lieBiao else lieBiao[0])
    mingCheng=ziDuan.selectbox("标准姓名列", lieBiao,
                            index=lieBiao.index(moRenMingLie), format_func=lieBiaoQian)
    xueShengJi=duMingDan(mingDanBiao,mingCheng,mingDanHang)
    heDuiJian=suanZhaiYao(shuJu+repr((biaoMing,biaoTouHang,laiYuan,haoYouLie,mingDanYe,mingDanHang,mingCheng)).encode()).hexdigest()
    tu, piPeiBiao=piPeiGuanXi(shuJuBiao,laiYuan,haoYouLie,xueShengJi,biaoTouHang,biaoMing,{})
    if piPeiBiao.empty or not xueShengJi:
        yeMianKu.warning("请检查学生名单和关系表。")
        return
    biaoQianJi={xueSheng["节点"]: f'{xueSheng["原始姓名"]}（{xueSheng["节点"]}，名单第 {xueSheng["名单行"]} 行）' for xueSheng in xueShengJi}
    daiHeDui={}
    tiMingShu=0
    laiYuanBuMing=False
    for tiaoMu in piPeiBiao.to_dict("records"):
        if tiaoMu["标准化"]:
            tiMingShu+=1
        zhuangTai=tiaoMu["处理状态"]
        if zhuangTai=="提名者待核对":
            laiYuanBuMing=True
        if zhuangTai in ("待确认","未匹配","暂不处理") and tiaoMu["标准化"]:
            jian=(tiaoMu["行"],tiaoMu["列"])
            daiHeDui[jian]=tiaoMu
    tongJi={
        "原始提名": tiMingShu,
        "需要核对": len(daiHeDui),
        "最终节点": len(tu),
        "有效关系": tu.number_of_edges(),
    }
    zhiBiaoLan(tongJi.items())
    yiChangMingDan=[xueSheng for xueSheng in xueShengJi if xueSheng["名单状态"]!="有效"]
    if yiChangMingDan:
        yeMianKu.warning("名单中有缺失或重复的姓名，请核对下表。")
        xianShi(pandas.DataFrame(yiChangMingDan),cangXuHao=True)
    xiuGai={}
    if daiHeDui:
        geHang=[]
        mingDan={biaoQianJi[jieDian]: jieDian for jieDian in tu}
        for tiaoMu in daiHeDui.values():
            houXuan=tiaoMu["候选"]
            tiShiJi=[f"{biaoQianJi[jieDian]}（{yuanYin}）" for jieDian, yuanYin in houXuan.items()]
            moRen=None
            if tiaoMu["处理状态"]=="待确认" and len(houXuan)==1:
                moRen=biaoQianJi[next(iter(houXuan))]
            geHang.append({"填写人": tiaoMu["提名者原文"], "原填写": tiaoMu["原始填写"],
                         "候选及原因": "；".join(tiShiJi) or "无候选", "匹配到": moRen})
        with yeMianKu.expander(f"需要核对的提名（{len(geHang)} 条）", expanded=False):
            yiGaiBiao=yeMianKu.data_editor(pandas.DataFrame(geHang), hide_index=True, width="stretch",
                disabled=["填写人", "原填写", "候选及原因"],
                column_config={"匹配到": yeMianKu.column_config.SelectboxColumn(
                    options=[*mingDan, "无法匹配", "标记无效", "暂不处理"],
                    help="可搜索名单，也可留空跳过。")},
                key="matches"+heDuiJian)
        for xiangJian, xuanZe in zip(daiHeDui, yiGaiBiao["匹配到"]):
            if xuanZe in mingDan:
                xiuGai[xiangJian]=("确认匹配", mingDan[xuanZe])
            elif pandas.notna(xuanZe) and xuanZe and xuanZe!=daiHeDui[xiangJian]["处理状态"]:
                xiuGai[xiangJian]=(xuanZe, None)
    if laiYuanBuMing:
        yeMianKu.warning("部分提名者无法唯一对应名单。请核对填写人姓名。")
    moNi=ziDuan.checkbox("模拟工作簿",value=wenJianMing=="demo_simulated.xlsx")
    def yingYongTu():
        zuiZhongTu,zhanWei=piPeiGuanXi(shuJuBiao,laiYuan,haoYouLie,xueShengJi,biaoTouHang,biaoMing,xiuGai)
        yeMianKu.session_state.course_graph=zuiZhongTu
        yeMianKu.session_state.uploaded_source="已上传的模拟数据" if moNi else "已上传的课程数据"
        yeMianKu.session_state.upload_key=suanZhaiYao((heDuiJian+repr(sorted(zuiZhongTu.edges))).encode()).hexdigest()
        yeMianKu.session_state.pop("current_run",None)
        yeMianKu.session_state.dataset_choice="已上传数据"
        yeMianKu.session_state.navigation="网络探索"
    yeMianKu.button(f"应用 {len(xiuGai)} 条核对结果并打开网络图" if xiuGai else "使用已确认的关系并打开网络图", type="primary", disabled=bool(yiChangMingDan or not tu),
              on_click=yingYongTu)
    shuoMingJi=[]
    for houXuan in piPeiBiao["候选"]:
        tiShiJi=[]
        for jieDian,yuanYin in houXuan.items():
            tiShiJi.append(f"{biaoQianJi[jieDian]} {yuanYin}")
        shuoMingJi.append("；".join(tiShiJi))
    piPeiBiao["候选"]=shuoMingJi
    piPeiBiao["列"]=piPeiBiao["列"].map(lieBiaoQian)
    with yeMianKu.expander("原始填写与清洗结果（含姓名）"):
        xianShi(piPeiBiao,cangXuHao=True)
