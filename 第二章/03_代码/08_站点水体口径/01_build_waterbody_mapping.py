# -*- coding: utf-8 -*-
"""Build an auditable, provisional site-to-waterbody crosswalk for the 155 sites.

This is a names/coordinates/public-record reconciliation, not an official
waterbody-ID lookup. The input table has no waterbody code. All assignments are
candidate groups and must be checked against the data provider's station roster
and waterbody definitions before formal re-analysis.

Run from the repository root:
    python 第二章/03_代码/08_站点水体口径/01_build_waterbody_mapping.py
"""
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / "第二章" / "02_数据" / "分析结果" / "sample_sites.csv"
RAW = ROOT / "原始数据" / "Lakedata.csv"
OUT = ROOT / "第二章" / "02_数据" / "站点水体口径"

# Multi-site candidate groups. Each group is linked to public/official
# environmental-monitoring summaries where the original station name alone is
# not enough to identify the receiving waterbody. These records are secondary
# evidence for name reconciliation, not a substitute for an official ID table.
MULTI = {
    "巢湖": {
        "sites": ["西半湖湖心", "新河入湖区", "湖滨", "忠庙", "兆河入湖区", "东半湖湖心", "黄麓"],
        "confidence": "高", "basis": "同湖多点位",
        "note": "东/西半湖、忠庙及入湖口等7个监测点位；按同一巢湖湖体归并。",
    },
    "黄龙滩水库": {
        "sites": ["黄龙1", "黄龙2"], "confidence": "高", "basis": "同根站点名",
        "note": "黄龙1/黄龙2为同一站点根名的两个监测点；按黄龙滩水库归并。",
    },
    "丹江口水库": {
        "sites": ["何家湾", "丹江口水库坝上中", "江北大桥", "五龙泉", "宋岗", "陶岔"],
        "confidence": "高", "basis": "同水库库区多点位",
        "note": "跨湖北/河南两省6个站点，含库区、坝上、渠首陶岔等丹江口水库点位。",
    },
    "漳河水库": {
        "sites": ["漳河水库库心", "渠首闸"], "confidence": "高", "basis": "公开监测资料对应",
        "note": "荆门漳河新区月报将渠首闸列在漳河水库下；同库两站。",
    },
    "洪湖": {
        "sites": ["杨柴湖", "排水闸", "洪湖湖心B"], "confidence": "高", "basis": "公开监测资料对应",
        "note": "湖北省地表水月报把杨柴湖、排水闸列为荆州洪湖点位；洪湖湖心B同湖。",
    },
    "斧头湖": {
        "sites": ["咸宁湖心", "江夏湖心"], "confidence": "高", "basis": "公开监测资料对应",
        "note": "湖北省地表水月报分别把两站点列为咸宁市/武汉市斧头湖湖心。",
    },
    "梁子湖": {
        "sites": ["西梁子湖湖南", "西梁子湖湖北", "东梁子湖湖心", "梁子湖出湖口"],
        "confidence": "高", "basis": "同湖多点位",
        "note": "东、西梁子湖与出湖口4站归梁子湖；牛山湖在武汉公报中单独列湖，未并入。",
    },
    "太湖": {
        "sites": ["兰山嘴", "大浦口", "大雷山", "竺山湖心", "椒山", "平台山", "十四号灯标",
                  "拖山", "梅梁湖心", "西山西", "乌龟山南", "沙渚南", "五里湖心", "泽山",
                  "漫山", "锡东水厂", "胥湖心"],
        "confidence": "高", "basis": "同湖多点位（含内湾）",
        "note": "17个站为太湖及梅梁湖、竺山湖、五里湖等太湖内湾/湖心监测点位。",
    },
    "骆马湖": {
        "sites": ["骆马湖乡", "三场"], "confidence": "高", "basis": "公开监测资料对应",
        "note": "宿迁市水生态环境资料将骆马湖乡、三场并列为骆马湖国考2站。",
    },
    "洪泽湖": {
        "sites": ["临淮乡", "龙集镇北", "成河乡中", "老山乡", "蒋坝镇", "高良涧镇"],
        "confidence": "高", "basis": "同湖多点位",
        "note": "淮安/宿迁湖区6个沿岸或湖区监测点，均围绕洪泽湖；洪金不属于洪泽湖。",
    },
    "南四湖": {
        "sites": ["前白口", "南阳", "二级坝", "大捐", "岛东"],
        "confidence": "中", "basis": "连通湖群系统归并",
        "note": "5站点位于南阳湖—独山湖—昭阳湖—微山湖连通湖群；按南四湖一个系统合并。若官方按子湖分别编码，应拆为4个水体。",
    },
    "洞庭湖": {
        "sites": ["蒋家嘴", "南嘴", "小河嘴", "万子湖", "横岭湖", "虞公庙", "扁山", "岳阳楼", "洞庭湖出口"],
        "confidence": "高", "basis": "同湖多点位",
        "note": "东/南洞庭湖、横岭湖及出口9个监测点；大通湖按独立湖单列，东江湖另列。",
    },
    "东江湖": {
        "sites": ["头山", "白廊"], "confidence": "高", "basis": "公开监测资料对应",
        "note": "资兴市地表水公告明确列“东江湖头山、白廊”两个东江湖点位。",
    },
    "鄱阳湖": {
        "sites": ["蚌湖", "吴城", "星子", "老爷庙", "蛤蟆石", "都昌", "鄱阳湖出口",
                  "南矶山", "梅溪咀", "余干", "康山", "莲湖", "白沙洲", "南湖村"],
        "confidence": "中", "basis": "同湖多点位（含过渡断面）",
        "note": "13个站为鄱阳湖主湖/湖区点位；南湖村按南昌月报属于鄱阳湖南昌湖区，但地处抚河入湖口、青岚湖入口，若按独立湖盆应单列待核。",
    },
    "高州水库": {
        "sites": ["良德水库", "石骨水库"], "confidence": "中", "basis": "同一水库枢纽组合并",
        "note": "良德、石骨是高州水库的两座组成水库，之间有水道连通；按一个水库系统合并。若官方按独立库盆编码，应拆为2个水体。",
    },
    "滇池": {
        "sites": ["海口西", "滇池南", "草海中心", "断桥", "白鱼口", "观音山西", "灰湾中",
                  "观音山中", "罗家营", "观音山东"],
        "confidence": "高", "basis": "同湖多点位",
        "note": "草海、观音山、白鱼口、海口等10个滇池湖区/湖心站点；不是10个独立水体。",
    },
    "千岛湖": {
        "sites": ["小金山", "三潭岛", "千岛湖大坝前"], "confidence": "高", "basis": "同湖多点位",
        "note": "千岛湖（新安江水库）3个湖上/坝前站点。",
    },
    "东平湖": {
        "sites": ["东平湖湖北", "东平湖湖南"], "confidence": "高", "basis": "同湖多点位",
        "note": "东平湖南、北两个监测点按一个东平湖归并。",
    },
}

# For a one-site candidate, alias maps only where a public environmental
# monitoring table/report was used to recover the waterbody. Otherwise the
# candidate is simply the station name with obvious lake/reservoir suffixes
# removed, and is flagged as a single-site candidate (not "confirmed waterbody").
ALIAS_SINGLE = {
    "靠近大坝": ("董铺水库", "E01"),
    "南山": ("小浪底水库", "E02"),
    "北湖中心": ("东钱湖", "E03"),
    "三道": ("莲花水库（莲花湖）", "E04"),
    "龙鼻头": ("湖南镇水库", "E05"),
    "饮用水源地取水口": ("南湾水库", "E06"),
    "鲁班岛": ("鲁班水库", "E07"),
    "渠首": ("鹤地水库", "E08"),
    "洪金": ("白马湖", "E09"),
    "花鱼洞": ("红枫湖", "E10"),
    "贵铝泵房": ("百花湖", "E10"),
}

SINGLE_NAME = {
    "三门峡水库": "三门峡水库", "云蒙湖湖心": "云蒙湖", "仙女湖湖心岛": "仙女湖",
    "南漪湖东湖湖心": "南漪湖", "大广坝水库库心": "大广坝水库", "大通湖": "大通湖",
    "太平湖湖心": "太平湖", "密云水库": "密云水库", "富水水库": "富水水库",
    "山美水库库心": "山美水库", "峡山水库库中": "峡山水库", "崂山水库中心": "崂山水库",
    "异龙湖中": "异龙湖", "抚仙湖心": "抚仙湖", "新丰江水库": "新丰江水库",
    "星云湖心": "星云湖", "昭平台水库": "昭平台水库", "杞麓湖心": "杞麓湖",
    "松涛水库南丰库心": "松涛水库", "柘林湖坝上": "柘林湖", "武昌湖": "武昌湖",
    "沙湖": "沙湖", "泸沽湖湖心": "泸沽湖", "洱海湖心": "洱海", "牛山湖湖心": "牛山湖",
    "玉滩水库": "玉滩水库", "瓦埠湖": "瓦埠湖", "白莲河水库坝上": "白莲河水库",
    "白龟山水库": "白龟山水库", "程海湖中": "程海", "红崖山水库": "红崖山水库",
    "花亭湖坝前": "花亭湖", "菜子湖": "菜子湖", "西湖湖心": "西湖", "解放村水库": "解放村水库",
    "邛海湖心": "邛海", "里石门水库": "里石门水库", "铜山源水库": "铜山源水库",
    "长潭水库坝口": "长潭水库", "阳宗海中": "阳宗海", "阳澄湖心": "阳澄湖",
    "隔河岩水库坝上": "隔河岩水库", "高邮湖湖心区": "高邮湖", "鲇鱼山水库大坝北": "鲇鱼山水库",
    "黄湖": "黄湖", "龙感湖湖心(皖)": "龙感湖",
}

EVIDENCE = [
    ("E01", "董铺水库靠近大坝断面；大房郢水库库心为另一水库",
     "合肥市庐阳区：守护群众“大水缸”",
     "https://www.ahhfly.gov.cn/ywdt/bmdt/11410233.html",
     "靠近大坝 → 董铺水库；不是大房郢水库"),
    ("E02", "济源示范区水环境质量月报：小浪底水库—南山",
     "济源示范区水环境质量月报",
     "http://hbj.jiyuan.gov.cn/hjzl/hjzlyb/P020261105321156448732.pdf",
     "南山 → 小浪底水库"),
    ("E03", "东钱湖北湖中心国控断面",
     "中国环境报：浙江宁波东钱湖水质报告",
     "http://www.ctnews.com.cn/paper/content/202401/09/content_85852.html",
     "北湖中心 → 东钱湖"),
    ("E04", "牡丹江市环境质量公报：三道断面（莲花湖）",
     "牡丹江市2024年7月环境质量公报",
     "http://www.mdj.gov.cn/mdjsrmzf/c100040/202408/c03_968369.shtml",
     "三道 → 莲花水库（莲花湖）"),
    ("E05", "库内龙鼻头国控断面属于湖南镇水库",
     "浙江生态环境：省级美丽河湖优秀案例 湖南镇水库",
     "https://www.toutiao.com/article/7449939828310802994/",
     "龙鼻头 → 湖南镇水库（乌溪江水库）"),
    ("E06", "南湾水库饮用水源地取水口国考断面",
     "生态环境部：河南省信阳市南湾水库美丽河湖案例",
     "https://www.mee.gov.cn/home/ztbd/2023/mlhh2/yxal3/ha/202510/t20251024_1130686.shtml",
     "饮用水源地取水口 → 南湾水库"),
    ("E07", "绵阳市地表水月报：鲁班水库—鲁班岛",
     "绵阳市生态环境局2026年1月水质月报",
     "https://sthjj.my.gov.cn/myssthjj/c100986/202602/ece7037c00f6412b8d4c2505a71a1e78.shtml",
     "鲁班岛 → 鲁班水库"),
    ("E08", "九洲江—鹤地水库：渠首国控断面",
     "湛江市生态环境质量年报简报",
     "https://www.zhanjiang.gov.cn/sthjj/attachment/0/292/292820/2252489.pdf",
     "渠首 → 鹤地水库"),
    ("E09", "淮安市人大视察：白马湖洪金断面",
     "淮安市人大常委会视察报道",
     "http://rd.huaian.gov.cn/jdgz/content/17512992/1753319320857l5proBnj.html",
     "洪金 → 白马湖；不应并入洪泽湖"),
    ("E10", "贵阳市地表水监测表：花鱼洞—红枫湖，贵铝泵房—百花湖",
     "贵阳市生态环境局2026年2月地表水监测结果",
     "https://sthjj.guiyang.gov.cn/hjzk_500528/zyhlszlb/202603/t20260312_89651966.html",
     "花鱼洞 → 红枫湖；贵铝泵房 → 百花湖；两站分属不同水库"),
    ("E11", "湖北省地表水月报：咸宁湖心/江夏湖心—斧头湖；杨柴湖/排水闸—洪湖",
     "湖北省生态环境厅2024年12月地表水月报",
     "http://sthjt.hubei.gov.cn/fbjd/xxgkml/gysyjs/sthj/hjzl/dbsh/202501/t20250116_5504873.shtml",
     "两对站点分别归斧头湖、洪湖"),
    ("E12", "资兴市公告：东江湖头山、白廊",
     "资兴市地表水环境质量情况（2026年1—6月）",
     "http://www.zixing.gov.cn/basiclevel_zxs/121/134/content_66423.html",
     "头山、白廊 → 东江湖"),
    ("E13", "良德水库与石骨水库连接组成高州水库",
     "中国科学院广州地化所公开论文：高州水库研究",
     "http://ir.gig.ac.cn/bitstream/344008/16709/1/z11136.pdf",
     "两座组成水库按高州水库系统合并（替代口径可拆2）"),
    ("E14", "骆马湖乡、三场两站点均为骆马湖国考断面",
     "宿迁市生态环境局：湖泊考核目标附件",
     "http://sthj.suqian.gov.cn/attachment/upload/file/20250718/1752826071056065042.pdf",
     "骆马湖乡、三场 → 骆马湖"),
    ("E15", "洪金断面位于白马湖（非洪泽湖）",
     "淮安市人大现场视察报道（与E09同一事项）",
     "http://rd.huaian.gov.cn/jdgz/content/17512992/1753319320857l5proBnj.html",
     "用于排除“洪金属洪泽湖”的误并"),
    ("E16", "汉江中下游/湖北月报：牛山湖与梁子湖分列",
     "武汉市2024年生态环境状况公报",
     "https://hbj.wuhan.gov.cn/fbjd_19/xxgkml/zwgk/hjjc/hjzkgb/202506/t20250605_2591163.html",
     "牛山湖不并入梁子湖；按武汉公报独立湖体单列"),
    ("E17", "南昌月报将南湖村、青岚湖列为鄱阳湖南昌湖区4个点位",
     "南昌市生态环境局2026年3月地表水报告",
     "https://sthjj.nc.gov.cn/ncgbj/gktjsj/202604/e6ee744f76c34c44a081417acf7c166e.shtml",
     "南湖村归入鄱阳湖候选组；但为入湖口过渡断面，单列或换组需水体ID"),
]

ALIAS_CONF = {
    "靠近大坝": "中", "南山": "中", "北湖中心": "中", "三道": "中", "龙鼻头": "中",
    "饮用水源地取水口": "中", "鲁班岛": "中", "渠首": "中", "洪金": "中",
    "花鱼洞": "中", "贵铝泵房": "中",
}


def build():
    sites = pd.read_csv(SRC, encoding="utf-8-sig")
    assert len(sites) == 155 and sites["Site"].is_unique
    raw = pd.read_csv(RAW, encoding="gb18030", usecols=["Site", "Longitude", "Latitude", "Province", "Basin"])
    raw_unique = raw.drop_duplicates(["Site", "Longitude", "Latitude", "Province", "Basin"])
    # use the same coordinates/province/basin as the approved sample list
    df = sites.copy()
    rid = {}
    for name, info in MULTI.items():
        for site in info["sites"]:
            assert site not in rid, site
            rid[site] = (name, info["confidence"], info["basis"], info["note"])
    rest = [s for s in sites["Site"] if s not in rid]
    assert len(rest) == 57, len(rest)
    for site in rest:
        if site in ALIAS_SINGLE:
            nm, eid = ALIAS_SINGLE[site]
            ev = next(x for x in EVIDENCE if x[0] == eid)
            rid[site] = (nm, ALIAS_CONF[site], "公开监测资料对应", ev[4])
        else:
            nm = SINGLE_NAME.get(site, site)
            rid[site] = (nm, "高", "单站—站名去尾缀", "仅凭站名与坐标；按一个独立水体候选，待原始水体ID确认。")
    # Any remaining earlier aliases: ensure all explicitly covered.
    assert set(rid) == set(sites["Site"])
    # Group metadata and stable internal candidate IDs, sorted by province and name.
    meta_rows = []
    grouped = {}
    for site, (name, conf, basis, note) in rid.items():
        grouped.setdefault(name, []).append(site)
    tbl = df.merge(pd.DataFrame([(s, v[0], v[1], v[2], v[3]) for s, v in rid.items()],
                                columns=["Site", "候选水体名称", "置信度", "依据类型", "复核备注"]),
                   on="Site", how="left")
    assert tbl[["候选水体名称", "置信度"]].notna().all().all()
    for name, g in tbl.groupby("候选水体名称", sort=False):
        g = g.sort_values("Site")
        # candidate ID by province/name sorted deterministically below
        meta_rows.append({"候选水体名称": name, "入选站数": len(g),
                          "入选站列表": "、".join(g["Site"]),
                          "省": "、".join(sorted(set(g["Province"].dropna()))),
                          "流域": "、".join(sorted(set(g["Basin"].dropna()))),
                          "是否多站": "是" if len(g) > 1 else "否",
                          "置信度": g["置信度"].iloc[0], "依据类型": g["依据类型"].iloc[0],
                          "复核备注": g["复核备注"].iloc[0]})
    wb = pd.DataFrame(meta_rows).sort_values(["省", "候选水体名称"]).reset_index(drop=True)
    wb.insert(0, "候选水体ID", [f"CWB{i:02d}" for i in range(1, len(wb) + 1)])
    mp = wb.set_index("候选水体名称")["候选水体ID"].to_dict()
    tbl.insert(1, "候选水体ID", tbl["候选水体名称"].map(mp))
    tbl["同水体入选站数"] = tbl.groupby("候选水体ID")["Site"].transform("size")
    tbl = tbl[["候选水体ID", "候选水体名称", "Site", "Province", "Basin", "Longitude", "Latitude",
               "同水体入选站数", "置信度", "依据类型", "复核备注"]]
    tbl = tbl.rename(columns={"Site": "监测站点原名"})

    assert tbl["监测站点原名"].nunique() == 155
    assert tbl["候选水体ID"].nunique() == 75
    assert wb.loc[wb["入选站数"] > 1, "入选站数"].sum() == 98
    assert (wb["入选站数"] > 1).sum() == 18
    assert (wb["入选站数"] == 1).sum() == 57

    # province summary: use sites' Province; candidate counts can overlap across
    # provinces because 丹江口水库 is a cross-province group.
    prov = (tbl.groupby("Province").agg(入选站点数=("监测站点原名", "nunique"),
                                        候选水体数=("候选水体ID", "nunique"))
            .reset_index().sort_values("入选站点数", ascending=False))
    basin = (tbl.groupby("Basin").agg(入选站点数=("监测站点原名", "nunique"),
                                      候选水体数=("候选水体ID", "nunique"))
             .reset_index().sort_values("入选站点数", ascending=False))
    # contribution to site counts of multi-site waterbodies
    top = wb[wb["入选站数"] > 1].sort_values(["入选站数", "候选水体名称"], ascending=[False, True]).reset_index(drop=True)
    ev = pd.DataFrame(EVIDENCE, columns=["证据编号", "核查结论", "资料标题", "URL", "对照用途"])
    summary = pd.DataFrame([
        ("输入", "原始汇编", "26,490条记录、372个站名、2016-01—2023-12"),
        ("原筛选", "保留155站", "原规则：2016-01、2023-12四项均有实测；各指标原始缺失不超过12月"),
        ("点位数", "155", "原样保留，未合并/删除任何入选站点"),
        ("候选水体数", str(len(wb)), "同一命名湖库/同一连通水利系统；为内部待核数，不是官方水体ID统计"),
        ("多站水体", "18个，覆盖98站", "多站点水体再拆分为子湖/子库会改变计数"),
        ("单站水体候选", "57个，覆盖57站", "仅凭站名/坐标暂列，仍待官方水体ID和边界确认"),
        ("可直接用于论文的表述", "155个监测点位", "在缺原始水体ID前，不写155个独立湖泊；候选约75个水体仅供核对"),
        ("主要拆分敏感项", "南四湖、高州水库、南湖村/鄱阳湖、牛山湖/梁子湖",
         "若拆南四湖4子湖、拆高州2库、拆南湖村为独立，候选数可增加到79以上；若并牛山湖回梁子湖则减1。"),
    ], columns=["项目", "结果", "说明"])
    return tbl, wb, prov, basin, top, ev, summary


def write_outputs(tbl, wb, prov, basin, top, ev, summary):
    OUT.mkdir(parents=True, exist_ok=True)
    tbl.to_csv(OUT / "155站_候选水体归属.csv", index=False, encoding="utf-8-sig")
    wb.to_csv(OUT / "候选水体汇总.csv", index=False, encoding="utf-8-sig")
    top.to_csv(OUT / "多站水体清单.csv", index=False, encoding="utf-8-sig")
    ev.to_csv(OUT / "外部对照证据.csv", index=False, encoding="utf-8-sig")
    prov.to_csv(OUT / "按省对照_站点数_vs_候选水体数.csv", index=False, encoding="utf-8-sig")
    basin.to_csv(OUT / "按流域对照_站点数_vs_候选水体数.csv", index=False, encoding="utf-8-sig")
    with pd.ExcelWriter(OUT / "155站水体口径核实.xlsx", engine="openpyxl") as xw:
        summary.to_excel(xw, sheet_name="01_口径结论", index=False)
        tbl.to_excel(xw, sheet_name="02_155站归属", index=False)
        wb.to_excel(xw, sheet_name="03_候选水体汇总", index=False)
        top.to_excel(xw, sheet_name="04_多站水体", index=False)
        prov.to_excel(xw, sheet_name="05_按省对照", index=False)
        basin.to_excel(xw, sheet_name="06_按流域对照", index=False)
        ev.to_excel(xw, sheet_name="07_外部对照证据", index=False)
        book = xw.book
        from openpyxl.styles import Font, PatternFill, Alignment
        for ws in book.worksheets:
            for cell in ws[1]:
                cell.font = Font(bold=True, color="FFFFFF")
                cell.fill = PatternFill("solid", fgColor="2A6F97")
                cell.alignment = Alignment(wrap_text=True, vertical="center")
            ws.freeze_panes = "A2"
            ws.auto_filter.ref = ws.dimensions
            for col in ws.columns:
                letter = col[0].column_letter
                vals = [len(str(c.value)) for c in col if c.value is not None]
                ws.column_dimensions[letter].width = min(max(vals + [8]) + 2, 70) if letter in ("I", "K") or ws.title == "01_口径结论" else min(max(vals + [8]) + 2, 38)
            for row in ws.iter_rows(min_row=2):
                for c in row:
                    c.alignment = Alignment(wrap_text=True, vertical="top")
    print("selected sites", len(tbl), "candidate waterbodies", len(wb), "groups", len(top))
    print("multi sites", int((wb["入选站数"] > 1).sum()), int(wb.loc[wb["入选站数"] > 1, "入选站数"].sum()))
    print("single sites", int((wb["入选站数"] == 1).sum()))
    print("province sum candidate", prov["候选水体数"].sum(), "actual", len(wb))


if __name__ == "__main__":
    write_outputs(*build())
