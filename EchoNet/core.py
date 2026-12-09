from random import Random
import networkx
import pandas
def jiaJieDian(tu,jieDianJi):
    tu.add_nodes_from(jieDianJi)
def jiaBian(tu,bianJi):
    tu.add_edges_from(bianJi)
def moNiTu():
    tu=networkx.DiGraph()
    suiJiQi=Random(14)
    for qiDian in (1,9,17):
        zu=[]
        for bianHao in range(qiDian,qiDian+8):
            zu.append(f"N{bianHao:03}")
        jiaJieDian(tu,zu)
        for xuHao, laiYuan in enumerate(zu):
            tu.add_edge(laiYuan, zu[(xuHao+1)%len(zu)])
            qiTa=zu.copy()
            qiTa.remove(laiYuan)
            for muBiao in suiJiQi.sample(qiTa,2):
                tu.add_edge(laiYuan, muBiao)
    jiaBian(tu,[("N003", "N009"), ("N016", "N017"), ("N020", "N002")])
    return tu
def wuXiangTu(tu):
    jieGuo=networkx.Graph()
    jiaJieDian(jieGuo,sorted(tu))
    bianJi=set()
    for diYi, diEr in tu.edges():
        bianJi.add(tuple(sorted((diYi,diEr))))
    jiaBian(jieGuo,sorted(bianJi))
    return jieGuo
def suanZhiBiao(tu):
    if not tu:
        return pandas.DataFrame()
    wuXiang=wuXiangTu(tu)
    if wuXiang.number_of_edges():
        sheQunJi=networkx.community.louvain_communities(wuXiang,seed=36,weight=None)
    else:
        sheQunJi=[{jieDian} for jieDian in wuXiang]
    sheQunJi.sort(key=lambda zu: (-len(zu), min(zu)))
    jiShuZhi=len(tu)-1
    zhongXinDu={}
    for jieDian, duShu in tu.degree():
        if jiShuZhi==0:
            zhongXinDu[jieDian]=1
        else:
            zhongXinDu[jieDian]=duShu/jiShuZhi
    fenZu={}
    for bianHao, chengYuan in enumerate(sheQunJi, 1):
        for jieDian in chengYuan:
            fenZu[jieDian]=bianHao
    geLie={
        "度中心性": zhongXinDu,
        "中介中心性": networkx.betweenness_centrality(tu),
        "接近中心性": networkx.closeness_centrality(tu),
        "PageRank": networkx.pagerank(tu, max_iter=1000),
        "聚集系数": networkx.clustering(tu),
        "社群": fenZu,
    }
    if tu.is_directed():
        geLie["入度"]=dict(tu.in_degree())
        geLie["出度"]=dict(tu.out_degree())
    else:
        geLie["度数"]=dict(tu.degree())
    shuJuBiao=pandas.DataFrame(geLie).sort_index().rename_axis("节点")
    shuJuBiao.attrs["modularity"]=(networkx.community.modularity(wuXiang, sheQunJi, weight=None)
                                 if wuXiang.number_of_edges() else None)
    return shuJuBiao
def moNiChuanBo(tu, qiDianJi, menKan, shangXian):
    yiCaiNa=set(qiDianJi)
    geLun=[sorted(yiCaiNa)]
    for lun in range(shangXian):
        xinRen=[]
        for ren in tu:
            if ren in yiCaiNa:
                continue
            haoYou=tu[ren]
            haoYouShu=len(haoYou)
            if haoYouShu==0:
                continue
            caiNaShu=0
            for pengYou in haoYou:
                if pengYou in yiCaiNa:
                    caiNaShu+=1
            if caiNaShu*100>=menKan*haoYouShu:
                xinRen.append(ren)
        if not xinRen:
            break
        geLun.append(sorted(xinRen))
        yiCaiNa.update(xinRen)
    return geLun
def suanQuXian(geLun, zongRenShu):
    geHang=[]
    zongShu=0
    for geDian in geLun:
        zongShu+=len(geDian)
        geHang.append((len(geDian), zongShu, 100*zongShu/zongRenShu))
    return pandas.DataFrame(geHang, columns=["本轮新增", "累计人数", "覆盖率 (%)"]).rename_axis("轮次")
def zuiDuanLu(tu, laiYuan, muBiao):
    duiLie=[laiYuan]
    suoYin=0
    qianQu={laiYuan: None}
    while suoYin<len(duiLie):
        jieDian=duiLie[suoYin]
        suoYin+=1
        if jieDian==muBiao:
            luJing=[]
            while jieDian is not None:
                luJing.append(jieDian)
                jieDian=qianQu[jieDian]
            return luJing[::-1]
        for linJu in tu[jieDian]:
            if linJu not in qianQu:
                qianQu[linJu]=jieDian
                duiLie.append(linJu)
    return []
def shiLiTu(bianJi, youXiang=False):
    if youXiang:
        return networkx.DiGraph(bianJi)
    return networkx.Graph(bianJi)
def lianTongFenZu(tu):
    return sorted(networkx.weakly_connected_components(tu), key=lambda zu: (-len(zu), min(zu)))
