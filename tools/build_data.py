#!/usr/bin/env python3
"""Generate data/*.json and js/data.js (embedded fallback) from one source.
Run: python3 tools/build_data.py
"""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent

config = {
  "version": "5.0.1", "initialMoney": 10000, "livingExpense": 5500,
  "apPerTurn": 5, "healthMax": 100, "healthInitial": 100, "healthDecayPerTurn": 2, "semesterFee": 15000, "lowHealthThreshold": 30, "lowHealthCheckPenalty": -10, "scoreMax": 1000, "statMin": 0, "statMax": 100,
  "initialStatRange": [28, 58], "graduationCredits": 128,
  "holidayFactor": {"winter": 1.0, "summer": 2.0},
  "_note": "假期倍率為初版建議值：寒假以 1 個月、暑假以 2 個月結算生活費與基本支出，可在此調整。"
}
locations = ["臺北市","新北市","桃園市","臺中市","臺南市","高雄市","基隆市","新竹市","嘉義市","新竹縣","苗栗縣","彰化縣","南投縣","雲林縣","嘉義縣","屏東縣","宜蘭縣","花蓮縣","臺東縣","澎湖縣","金門縣","連江縣"]
# 一般大學抽籤池：使用者 2026-12-30 提供名單，公立 32 所＋私立 33 所＝65 所，全部放入。
# style/bonus 為虛構遊戲風格加成，非現實排名；city 為主要校區所在縣市（地區事件用）。
unis_raw = [
 # 公立一般大學 32 所
 ("國立政治大學","臺北市","人文社科",{"CHA":3},"公立"),("國立清華大學","新竹市","研究型",{"INT":3},"公立"),
 ("國立臺灣大學","臺北市","研究型",{"INT":3},"公立"),("國立臺灣師範大學","臺北市","教育人文",{"EMO":3},"公立"),
 ("國立成功大學","臺南市","綜合研究",{"INT":2,"WIL":1},"公立"),("國立中興大學","臺中市","綜合型",{"VIT":2,"EMO":1},"公立"),
 ("國立陽明交通大學","新竹市","理工跨域",{"INT":2,"WIL":2},"公立"),("國立中央大學","桃園市","理工研究",{"INT":2,"LUK":1},"公立"),
 ("國立中山大學","高雄市","海洋跨域",{"APP":2,"CHA":1},"公立"),("國立臺灣海洋大學","基隆市","海洋實踐",{"VIT":2,"WIL":1},"公立"),
 ("國立中正大學","嘉義縣","綜合型",{"EMO":2,"WIL":1},"公立"),("國立高雄師範大學","高雄市","教育人文",{"EMO":3},"公立"),
 ("國立彰化師範大學","彰化縣","教育人文",{"EMO":2,"WIL":1},"公立"),("國立臺北大學","新北市","法商人文",{"CHA":2,"INT":1},"公立"),
 ("國立嘉義大學","嘉義市","農學綜合",{"VIT":2,"EMO":1},"公立"),("國立高雄大學","高雄市","綜合跨域",{"CHA":2,"LUK":1},"公立"),
 ("國立東華大學","花蓮縣","自然跨域",{"EMO":3},"公立"),("國立暨南國際大學","南投縣","國際跨域",{"CHA":2,"LUK":1},"公立"),
 ("國立臺北藝術大學","臺北市","藝術創作",{"APP":3},"公立"),("國立臺灣藝術大學","新北市","藝術創作",{"APP":3},"公立"),
 ("國立臺東大學","臺東縣","自然人文",{"EMO":2,"VIT":1},"公立"),("國立宜蘭大學","宜蘭縣","在地實踐",{"VIT":2,"WIL":1},"公立"),
 ("國立聯合大學","苗栗縣","理工在地",{"WIL":2,"VIT":1},"公立"),("國立臺南藝術大學","臺南市","藝術創作",{"APP":3},"公立"),
 ("國立臺南大學","臺南市","教育人文",{"EMO":2,"CHA":1},"公立"),("國立臺北教育大學","臺北市","教育人文",{"EMO":3},"公立"),
 ("國立臺中教育大學","臺中市","教育人文",{"EMO":2,"CHA":1},"公立"),("國立體育大學","桃園市","運動競技",{"VIT":3},"公立"),
 ("國立金門大學","金門縣","離島實踐",{"WIL":3},"公立"),("國立臺灣體育運動大學","臺中市","運動競技",{"VIT":3},"公立"),
 ("國立屏東大學","屏東縣","在地綜合",{"VIT":2,"EMO":1},"公立"),("臺北市立大學","臺北市","教育市政",{"EMO":2,"CHA":1},"公立"),
 # 私立一般大學 33 所
 ("東海大學","臺中市","博雅教育",{"EMO":2,"APP":1},"私立"),("輔仁大學","新北市","綜合人文",{"CHA":2,"EMO":1},"私立"),
 ("東吳大學","臺北市","人文商管",{"CHA":3},"私立"),("中原大學","桃園市","全人教育",{"WIL":2,"EMO":1},"私立"),
 ("淡江大學","新北市","國際跨域",{"CHA":2,"APP":1},"私立"),("中國文化大學","臺北市","綜合人文",{"CHA":2,"APP":1},"私立"),
 ("逢甲大學","臺中市","創新實踐",{"WIL":2,"LUK":1},"私立"),("靜宜大學","臺中市","人文關懷",{"EMO":3},"私立"),
 ("長庚大學","桃園市","醫學健康",{"VIT":2,"INT":1},"私立"),("元智大學","桃園市","資訊跨域",{"INT":2,"CHA":1},"私立"),
 ("中華大學","新竹市","創新實踐",{"WIL":2,"LUK":1},"私立"),("大葉大學","彰化縣","產學實踐",{"WIL":2,"VIT":1},"私立"),
 ("華梵大學","新北市","人文覺照",{"EMO":3},"私立"),("義守大學","高雄市","國際實踐",{"APP":2,"CHA":1},"私立"),
 ("世新大學","臺北市","傳播創意",{"APP":3},"私立"),("銘傳大學","臺北市","國際商管",{"CHA":2,"APP":1},"私立"),
 ("實踐大學","臺北市","設計創意",{"APP":3},"私立"),("高雄醫學大學","高雄市","醫學健康",{"INT":2,"VIT":1},"私立"),
 ("南華大學","嘉義縣","生命教育",{"EMO":3},"私立"),("真理大學","新北市","人文觀光",{"CHA":2,"EMO":1},"私立"),
 ("大同大學","臺北市","設計工程",{"INT":2,"APP":1},"私立"),("慈濟大學","花蓮縣","醫學人文",{"EMO":2,"VIT":1},"私立"),
 ("臺北醫學大學","臺北市","醫學健康",{"INT":2,"VIT":1},"私立"),("中山醫學大學","臺中市","醫學健康",{"INT":2,"EMO":1},"私立"),
 ("長榮大學","臺南市","永續實踐",{"EMO":2,"WIL":1},"私立"),("中國醫藥大學","臺中市","醫學健康",{"INT":2,"EMO":1},"私立"),
 ("亞洲大學","臺中市","健康跨域",{"CHA":2,"APP":1},"私立"),("開南大學","桃園市","商管觀光",{"CHA":2,"LUK":1},"私立"),
 ("佛光大學","宜蘭縣","人文雲水",{"EMO":3},"私立"),("康寧大學","臺南市","健康照護",{"EMO":2,"VIT":1},"私立"),
 ("馬偕醫學大學","新北市","醫學健康",{"EMO":2,"VIT":1},"私立"),("中信金融管理學院","臺南市","金融商管",{"CHA":2,"INT":1},"私立"),
 ("法鼓文理學院","新北市","人文禪修",{"EMO":3},"私立"),
]
universities = [{"name":n,"city":c,"style":s,"bonus":b,"sector":sec} for n,c,s,b,sec in unis_raw]

# 學校屬性傾向：初始能力依學校類型抽取（台清交成智力高、一般私立社交高、體育體能高、宗教情緒高）
PROFILES = {
 "頂尖研究型": {"INT":[68,84],"CHA":[38,58],"VIT":[35,55],"WIL":[55,72],"APP":[35,55],"LUK":[35,60],"EMO":[35,55]},
 "強勢國立": {"INT":[58,74],"CHA":[42,62],"VIT":[38,58],"WIL":[48,66],"APP":[38,58],"LUK":[38,62],"EMO":[40,60]},
 "一般國立": {"INT":[48,64],"CHA":[45,65],"VIT":[42,62],"WIL":[45,64],"APP":[40,60],"LUK":[40,64],"EMO":[45,65]},
 "教育類": {"INT":[50,66],"CHA":[52,70],"VIT":[40,60],"WIL":[48,66],"APP":[42,62],"LUK":[40,62],"EMO":[60,78]},
 "藝術類": {"INT":[42,60],"CHA":[48,68],"VIT":[35,55],"WIL":[42,62],"APP":[66,84],"LUK":[42,66],"EMO":[54,74]},
 "體育類": {"INT":[34,52],"CHA":[48,68],"VIT":[70,88],"WIL":[55,74],"APP":[45,66],"LUK":[40,64],"EMO":[42,62]},
 "醫學類": {"INT":[56,72],"CHA":[42,60],"VIT":[50,68],"WIL":[52,70],"APP":[38,56],"LUK":[38,60],"EMO":[50,68]},
 "私立強勢": {"INT":[52,68],"CHA":[52,70],"VIT":[40,60],"WIL":[46,64],"APP":[46,66],"LUK":[42,66],"EMO":[44,64]},
 "一般私立": {"INT":[38,55],"CHA":[56,74],"VIT":[40,62],"WIL":[38,58],"APP":[48,70],"LUK":[45,70],"EMO":[44,66]},
 "宗教人文": {"INT":[42,60],"CHA":[50,68],"VIT":[38,58],"WIL":[48,68],"APP":[40,60],"LUK":[42,66],"EMO":[64,82]},
}
PROFILE_OF = {}
for _p, _names in {
 "頂尖研究型": "國立臺灣大學 國立清華大學 國立陽明交通大學 國立成功大學",
 "強勢國立": "國立政治大學 國立臺灣師範大學 國立中央大學 國立中興大學 國立中山大學 國立中正大學 國立臺北大學 國立臺灣海洋大學 國立高雄師範大學 國立彰化師範大學 國立嘉義大學 國立高雄大學 國立東華大學 國立暨南國際大學",
 "一般國立": "國立宜蘭大學 國立聯合大學 國立臺東大學 國立金門大學 國立屏東大學",
 "教育類": "國立臺南大學 國立臺北教育大學 國立臺中教育大學 臺北市立大學",
 "藝術類": "國立臺北藝術大學 國立臺灣藝術大學 國立臺南藝術大學 世新大學 實踐大學",
 "體育類": "國立體育大學 國立臺灣體育運動大學",
 "醫學類": "長庚大學 高雄醫學大學 臺北醫學大學 中國醫藥大學 中山醫學大學 馬偕醫學大學 康寧大學",
 "私立強勢": "東吳大學 淡江大學 中原大學 逢甲大學 元智大學 銘傳大學",
 "宗教人文": "輔仁大學 東海大學 靜宜大學 南華大學 佛光大學 法鼓文理學院 華梵大學 真理大學 長榮大學 慈濟大學",
 "一般私立": "中國文化大學 大葉大學 義守大學 中華大學 開南大學 亞洲大學 大同大學 中信金融管理學院",
}.items():
    for _n in _names.split(): PROFILE_OF[_n] = _p
for _u in universities:
    _u["profile"] = PROFILE_OF[_u["name"]]
    _u["statRanges"] = PROFILES[_u["profile"]]
departments = ["資訊工程學系","企業管理學系","心理學系","外國語文學系","傳播學系","設計學系","經濟學系","法律學系","電機工程學系","生物科學系","社會學系","財務金融學系","建築學系","教育學系","觀光學系","資料科學學系"]
personalities = [
 {"name":"好奇探索者","desc":"對新事物充滿興趣，喜歡嘗試。","bonus":{"INT":3,"LUK":2}},
 {"name":"社交達人","desc":"很容易和人打成一片。","bonus":{"CHA":4,"APP":2}},
 {"name":"自律規劃者","desc":"習慣把行程排得井井有條。","bonus":{"WIL":4,"INT":1}},
 {"name":"運動健將","desc":"精力充沛，閒不下來。","bonus":{"VIT":4,"CHA":1}},
 {"name":"溫柔傾聽者","desc":"善於理解他人的感受。","bonus":{"EMO":4,"CHA":2}},
 {"name":"舞台型人格","desc":"喜歡被看見，表現欲強。","bonus":{"APP":4,"CHA":1}},
 {"name":"幸運兒","desc":"總能在小地方遇到好事。","bonus":{"LUK":5}},
 {"name":"沉穩思考者","desc":"遇事先想清楚再行動。","bonus":{"INT":2,"EMO":3}},
 {"name":"自由靈魂","desc":"不喜歡被規則綁住。","bonus":{"APP":2,"LUK":2,"WIL":-2}},
 {"name":"暖心照顧者","desc":"習慣照顧身邊的人。","bonus":{"EMO":3,"VIT":2}},
]
families = [
 {"name":"家境優渥","allowance":7000,"desc":"資金較充裕，可較容易負擔活動與生活選擇。"},
 {"name":"穩定富足","allowance":5500,"desc":"有穩定家庭支援。"},
 {"name":"一般家庭","allowance":4000,"desc":"中等生活費，仍需規劃支出。"},
 {"name":"經濟較吃緊","allowance":3000,"desc":"可能需要透過打工補足部分開銷。"},
 {"name":"家庭支援有限","allowance":2000,"desc":"家庭資助較少，需更重視資金管理與收入來源。"},
]
jobs = [
 {"id":"campus","name":"校內工讀","ap":2,"income":4000,"score":14,"health":-5,"desc":"時間固定、工作輕鬆，只少量耗體力。"},
 {"id":"convenience","name":"便利商店","ap":3,"income":6500,"score":18,"health":0,"desc":"排班時間長、很吃 AP，但工作輕鬆，不扣健康。"},
 {"id":"restaurant","name":"餐飲服務","ap":2,"income":6500,"score":18,"health":-16,"desc":"時間較短，但久站忙碌很耗體力，會扣健康（練出 VIT+1）。","stat":{"VIT":1}},
 {"id":"tutor","name":"家教","ap":2,"income":8000,"score":20,"health":-4,"desc":"收入最高、耗腦力，少量扣健康。需要 INT ≥ 55。","require":{"INT":55}},
 {"id":"event_staff","name":"活動工讀","ap":1,"income":3000,"score":10,"health":-7,"desc":"短期活動、時間短，但當天跑來跑去會累。"},
]
names = ["林小宇","陳思涵","王承恩","張雅婷","李子豪","劉佳穎","黃柏翰","吳欣怡","蔡明哲","鄭羽彤","謝宗翰","許庭瑄","郭建宏","洪詩涵","曾俊傑","廖心怡","賴冠廷","徐若瑄","周子瑜","蘇柏宇"]

def C(label, effects=None, money=0, ap=0, check=None, fail=None, flag=None, desc=""):
    d={"label":label,"desc":desc,"money":money,"ap":ap,"effects":effects or {}}
    if check: d["check"]=check
    if fail is not None: d["failEffects"]=fail
    if flag: d["flag"]=flag
    return d
def E(id,title,icon,desc,choices,months=None,years=None,type="random",once=False,weight=10,requires=None,minScore=None,cities=None,regions=None,profiles=None,cat=None):
    d={"id":id,"title":title,"icon":icon,"desc":desc,"type":type,"once":once,"weight":weight,"choices":choices}
    if months: d["months"]=months
    if years: d["years"]=years
    if requires: d["requiresFlag"]=requires
    if minScore: d["minScore"]=minScore
    if cities: d["cities"]=cities
    if regions: d["regions"]=regions
    if profiles: d["profiles"]=profiles
    if cat: d["cat"]=cat
    return d
def chk(stat,diff="普通"): return {"stat":stat,"difficulty":diff}

events=[]
# 固定/季節（依月份）
events += [
 E("orientation","新生訓練","🎒","開學第一週，你走進陌生的校園。學長姐熱情招呼，同學們還在互相打量。",[
   C("主動認識同學",{"scores":{"人際":25},"rel":{"友情":25},"stats":{"CHA":1}},ap=1,flag="met_classmates"),
   C("先熟悉校園環境",{"scores":{"學業":15,"健康":10},"stats":{"WIL":1}},ap=1),
   C("低調觀察就好",{"scores":{"健康":8},"stats":{"EMO":1}})],months=[9],years=[1],type="fixed",once=True),
 E("camp","迎新宿營","🏕️","系上迎新宿營開始報名，兩天一夜，報名費 NT$3,000。",[
   C("參加宿營",{"scores":{"人際":30,"社團":10},"rel":{"友情":30},"stats":{"CHA":2}},money=-3000,ap=2,flag="camp_friend"),
   C("不參加，省錢休息",{"scores":{"健康":12}})],months=[9],years=[1],type="seasonal",once=True),
 E("club_fair","社團博覽會","🎪","操場上滿是社團攤位，音樂、舞蹈、桌遊、攝影……你被熱情的學長姐包圍。",[
   C("加入一個社團",{"scores":{"社團":30,"人際":15},"rel":{"友情":15},"stats":{"CHA":1}},money=-500,ap=1,flag="in_club"),
   C("先逛逛再決定",{"scores":{"人際":10},"rel":{"友情":10}},ap=1)],months=[9,10],type="seasonal"),
 E("midterm1","期中考週","📚","期中考逼近，圖書館一位難求。你的準備程度將接受考驗。",[
   C("認真衝刺複習",{"scores":{"學業":40},"stats":{"INT":1}},ap=2,check=chk("INT"),fail={"scores":{"學業":12,"健康":-5}}),
   C("佛系應考",{"scores":{"學業":10,"健康":8}},check=chk("LUK","困難"),fail={"scores":{"學業":2}})],months=[11,4],type="fixed"),
 E("final1","期末考與報告地獄","🔥","期末考、報告、專題同時來襲，咖啡成了你的最佳朋友。",[
   C("排好計畫逐一擊破",{"scores":{"學業":45},"stats":{"WIL":1}},ap=2,check=chk("WIL"),fail={"scores":{"學業":15,"健康":-8}}),
   C("熬夜硬撐",{"scores":{"學業":30,"健康":-15}},ap=2,check=chk("VIT","困難"),fail={"scores":{"學業":8,"健康":-20}}),
   C("接受不完美，先休息",{"scores":{"學業":12,"健康":15},"stats":{"EMO":1}})],months=[1,6],type="fixed"),
 E("christmas","聖誕舞會與交換禮物","🎄","系上辦聖誕舞會，還有交換禮物活動。禮物預算約 NT$500。",[
   C("盛裝參加",{"scores":{"人際":30},"rel":{"友情":25},"stats":{"APP":1}},money=-800,ap=1,check=chk("APP","簡單"),fail={"scores":{"人際":12},"rel":{"友情":10}}),
   C("只參加交換禮物",{"scores":{"人際":18},"rel":{"友情":18}},money=-500,ap=1),
   C("在家追劇休息",{"scores":{"健康":15}})],months=[12],type="seasonal"),
 E("course_select","選課大戰","🖥️","選課系統開放，熱門通識課秒殺。你盯著螢幕，手心冒汗。",[
   C("搶熱門好課",{"scores":{"學業":25}},check=chk("LUK"),fail={"scores":{"學業":8}}),
   C("選冷門但有興趣的課",{"scores":{"學業":20},"stats":{"INT":1}},ap=1),
   C("跟朋友選同一堂",{"scores":{"學業":12,"人際":15},"rel":{"友情":15}},ap=1)],months=[2,9],type="seasonal"),
 E("winter_break","寒假怎麼過？","🧧","寒假到了。回家、打工、旅行，還是好好休息？",[
   C("返鄉陪家人",{"scores":{"人際":25,"健康":10},"rel":{"家人":35}},money=-1500,ap=1),
   C("短期打工存錢",{"scores":{"職場力":30}},money=8000,ap=3),
   C("和朋友去旅行",{"scores":{"人際":25,"健康":12},"rel":{"友情":25}},money=-6000,ap=2),
   C("在家充電休息",{"scores":{"健康":25},"stats":{"EMO":2}},ap=1)],months=["winter"],type="fixed"),
 E("summer_break","漫長暑假","☀️","兩個月的暑假，是拉開差距的好時機，也可能是徹底放空的季節。",[
   C("實習／打工累積經驗",{"scores":{"職場力":45}},money=16000,ap=3,flag="summer_work"),
   C("學習新技能／考證照",{"scores":{"職場力":35,"學業":20},"stats":{"INT":1}},money=-3000,ap=2,check=chk("WIL"),fail={"scores":{"職場力":12}}),
   C("社團營隊服務",{"scores":{"社團":40,"人際":20},"rel":{"友情":20}},ap=2),
   C("旅行與休息",{"scores":{"健康":30,"人際":15},"rel":{"友情":15}},money=-10000,ap=2)],months=["summer"],type="fixed"),
 E("graduation_trip","畢業旅行籌備","✈️","班上開始籌備畢業旅行，預算不低，但這是最後的共同回憶。",[
   C("參加畢旅",{"scores":{"人際":40},"rel":{"友情":40}},money=-12000,ap=2,flag="grad_trip"),
   C("只參加國內小旅行",{"scores":{"人際":22},"rel":{"友情":22}},money=-4000,ap=1),
   C("不參加，專心畢業專題",{"scores":{"學業":25,"職場力":15}},ap=2)],months=[3,4,5],years=[4],type="seasonal",once=True),
 E("job_hunt","求職季來臨","💼","校園徵才博覽會人山人海。履歷、面試、研究所，你要走哪條路？",[
   C("積極投履歷面試",{"scores":{"職場力":45}},ap=2,check=chk("CHA"),fail={"scores":{"職場力":15}}),
   C("準備研究所考試",{"scores":{"學業":40}},money=-5000,ap=2,check=chk("INT","困難"),fail={"scores":{"學業":15}}),
   C("先完成畢業專題再說",{"scores":{"學業":25,"職場力":20}},ap=2)],months=[3,4,5],years=[4],type="fixed"),
 E("thesis","畢業專題發表","🎓","畢業專題發表日，評審老師坐在台下。你深吸一口氣走上台。",[
   C("自信完整呈現",{"scores":{"學業":50,"職場力":30},"stats":{"APP":1}},ap=2,check=chk("WIL"),fail={"scores":{"學業":20,"職場力":10}}),
   C("照稿念完就好",{"scores":{"學業":25,"職場力":12}},ap=1)],months=[5,6],years=[4],type="fixed",once=True),
]
# 年級特色
events += [
 E("roommate","室友生活磨合","🛏️","室友的作息和你不太一樣，深夜還在打電動聊天。",[
   C("好好溝通訂公約",{"scores":{"人際":22},"rel":{"友情":20},"stats":{"EMO":1}},ap=1,check=chk("CHA","簡單"),fail={"scores":{"人際":5}}),
   C("戴耳塞忍耐",{"scores":{"健康":-5},"stats":{"EMO":1}}),
   C("邀室友一起吃宵夜化解",{"scores":{"人際":25},"rel":{"友情":25}},money=-400,ap=1)],months=[9,10,11],years=[1]),
 E("club_leader","社團幹部邀請","👑","社團學長姐希望你接下幹部職位，責任不小，但能學到很多。",[
   C("接下幹部",{"scores":{"社團":50,"人際":20},"rel":{"友情":15},"stats":{"CHA":1}},ap=2,flag="club_leader"),
   C("婉拒，專心課業",{"scores":{"學業":20}},ap=1)],months=[5,6,9],years=[2,3],type="conditional",once=True,requires="in_club"),
 E("internship","企業實習機會","🏢","一家公司開放暑期實習名額，競爭激烈，需要通過面試。",[
   C("投遞並面試",{"scores":{"職場力":55,"人際":15}},money=20000,ap=3,check=chk("CHA","困難"),fail={"scores":{"職場力":15}}),
   C("覺得還沒準備好",{"scores":{"學業":15}},ap=1)],months=[4,5],years=[3],type="conditional",once=True),
 E("competition","專業競賽","🏆","校外競賽開放報名，獎金豐厚，但需要組隊投入大量時間。",[
   C("組隊參賽",{"scores":{"職場力":45,"學業":20,"人際":15},"rel":{"友情":15}},ap=3,check=chk("INT","困難"),fail={"scores":{"職場力":15,"學業":10}}),
   C("觀摩學習就好",{"scores":{"職場力":12}},ap=1)],months=[3,4,10,11],years=[2,3,4],type="conditional"),
 E("certificate","證照考試","📜","相關證照考試報名中，報名費 NT$2,000，通過對履歷很有幫助。",[
   C("報名並準備",{"scores":{"職場力":40}},money=-2000,ap=2,check=chk("INT"),fail={"scores":{"職場力":10}}),
   C("之後再說",{"scores":{"健康":8}})],months=[2,3,9,10],years=[2,3,4]),
 E("portfolio","作品集整理","🎨","你發現過去的作品散落各處，是時候整理成作品集了。",[
   C("認真整理作品集",{"scores":{"職場力":35},"stats":{"APP":1}},ap=2),
   C("先擱著",{"scores":{"健康":8}})],months=[5,6,11,12],years=[3,4]),
]
# 連續事件（旗標）
events += [
 E("camp_reunion","宿營朋友聚餐","🍲","迎新宿營認識的朋友約你聚餐，聊聊開學以來的生活。",[
   C("赴約聚餐",{"scores":{"人際":28},"rel":{"友情":28}},money=-600,ap=1),
   C("改天再約",{"scores":{"學業":10}},ap=1)],type="conditional",requires="camp_friend"),
 E("classmate_help","同學求助","🆘","認識的同學課業跟不上，問你能不能幫忙複習。",[
   C("花時間教他",{"scores":{"人際":25,"學業":15},"rel":{"友情":25}},ap=1),
   C("分享筆記就好",{"scores":{"人際":12},"rel":{"友情":12}})],type="conditional",requires="met_classmates"),
 E("leader_event","社團成果展主辦","🎭","身為幹部，你要主辦社團成果展，預算與人力都吃緊。",[
   C("全力籌辦",{"scores":{"社團":55,"人際":20},"stats":{"WIL":1}},ap=3,check=chk("CHA"),fail={"scores":{"社團":20,"健康":-10}}),
   C("縮小規模穩穩辦",{"scores":{"社團":30}},ap=2)],months=[5,12],type="conditional",requires="club_leader"),
 E("work_referral","朋友介紹工作","🤝","朋友介紹一個不錯的打工機會給你，時薪比一般高。",[
   C("接下工作",{"scores":{"職場力":30}},money=9000,ap=2),
   C("婉謝朋友好意",{"scores":{"人際":8},"rel":{"友情":8}})],type="conditional",requires="summer_work"),
]
# 通用隨機事件
generic = [
 ("group_project","分組報告風波","👥","分組報告有人失聯，截止日就在眼前。",[
   C("扛起進度並協調",{"scores":{"學業":30,"人際":15},"stats":{"CHA":1}},ap=2,check=chk("CHA"),fail={"scores":{"學業":12,"健康":-8}}),
   C("只做自己份內的事",{"scores":{"學業":15}})]),
 ("friend_invite","朋友邀約","🎉","朋友約你週末去唱歌聚會，預估花費 NT$800。",[
   C("一起去玩",{"scores":{"人際":25,"健康":8},"rel":{"友情":25}},money=-800,ap=1),
   C("婉拒，在家休息",{"scores":{"健康":15}})]),
 ("sick","身體不舒服","🤒","你感冒了，頭昏腦脹，課程和活動都受影響。",[
   C("看醫生好好休息",{"scores":{"健康":20}},money=-500,ap=1),
   C("硬撐照常上課",{"scores":{"學業":10,"健康":-15}},check=chk("VIT","困難"),fail={"scores":{"健康":-25}})]),
 ("scholarship","獎學金申請","💰","學校公告獎學金申請，你的條件似乎符合。",[
   C("準備資料申請",{"scores":{"學業":20}},money=10000,ap=1,check=chk("LUK"),fail={"scores":{"學業":8}}),
   C("懶得申請",{"scores":{"健康":5}})]),
 ("parttime_offer","打工機會出現","🧾","校門口貼出徵人公告，時間彈性。",[
   C("應徵短期打工",{"scores":{"職場力":25}},money=6000,ap=2),
   C("專心學業",{"scores":{"學業":15}},ap=1)]),
 ("exercise_challenge","運動挑戰","🏃","同學揪你參加校園路跑／球類比賽。",[
   C("報名參加",{"scores":{"健康":30,"人際":15},"rel":{"友情":12},"stats":{"VIT":1}},money=-300,ap=1,check=chk("VIT","簡單"),fail={"scores":{"健康":12}}),
   C("當啦啦隊",{"scores":{"人際":12},"rel":{"友情":12}},ap=1)]),
 ("family_call","家人來電","📞","家人打電話關心你的生活，問你錢夠不夠用。",[
   C("好好聊聊近況",{"scores":{"人際":20},"rel":{"家人":30},"stats":{"EMO":1}},ap=1),
   C("簡單報平安",{"scores":{"人際":8},"rel":{"家人":12}})]),
 ("love_interest","心動的相遇","💗","你在活動中認識一個很聊得來的人，心跳有點快。這不是必修，順其自然就好。",[
   C("主動多聊聊",{"scores":{"人際":28},"rel":{"愛情":28},"stats":{"APP":1}},ap=1,check=chk("CHA","簡單"),fail={"scores":{"人際":10},"rel":{"友情":10}}),
   C("當朋友相處就好",{"scores":{"人際":18},"rel":{"友情":18}},ap=1),
   C("專注自己的生活",{"scores":{"學業":12,"健康":8}},ap=1)]),
 ("unexpected_expense","意外支出","💸","手機螢幕摔裂／機車需要維修，一筆意外支出跑不掉。",[
   C("花錢修好",{"scores":{"健康":5}},money=-3500),
   C("將就著用",{"scores":{"健康":-5},"stats":{"WIL":1}})]),
 ("lucky_day","幸運小確幸","🍀","你抽中活動獎品／撿到遺失物送回失主得到感謝。",[
   C("開心接受好運",{"scores":{"人際":12},"rel":{"友情":8}},money=1000,check=chk("LUK","簡單"),fail={"scores":{"人際":5}})]),
 ("study_group","讀書會邀請","📖","同學組了讀書會，邀你一起準備考試。",[
   C("加入讀書會",{"scores":{"學業":28,"人際":15},"rel":{"友情":15}},ap=1),
   C("自己讀比較有效率",{"scores":{"學業":20}},ap=1,check=chk("WIL","簡單"),fail={"scores":{"學業":8}})]),
 ("club_activity","社團活動日","🎸","社團舉辦活動，需要人手也很好玩。",[
   C("積極參與",{"scores":{"社團":28,"人際":12},"rel":{"友情":12}},ap=1),
   C("這次先pass",{"scores":{"健康":10}})]),
 ("stress","壓力山大","😮‍💨","事情一件接一件，你覺得有點喘不過氣。",[
   C("運動／散步紓壓",{"scores":{"健康":25},"stats":{"EMO":1}},ap=1),
   C("找朋友聊聊",{"scores":{"人際":18,"健康":12},"rel":{"友情":18}},ap=1),
   C("硬撐過去",{"scores":{"學業":12,"健康":-12}},check=chk("EMO","困難"),fail={"scores":{"健康":-20}})]),
 ("lecture","名人講座","🎤","學校邀請業界名人演講，座位有限。",[
   C("提早排隊入場",{"scores":{"職場力":22,"學業":10}},ap=1),
   C("看線上直播就好",{"scores":{"職場力":10}})]),
 ("volunteer","志工服務","❤️","社區志工活動招募中，需要半天時間。",[
   C("參加志工",{"scores":{"人際":22,"社團":15},"rel":{"友情":12},"stats":{"EMO":1}},ap=1),
   C("捐款代替",{"scores":{"人際":8}},money=-500)]),
 ("online_course","線上課程特價","💻","你有興趣的線上課程正在特價，NT$1,200。",[
   C("買來學習",{"scores":{"職場力":28,"學業":12},"stats":{"INT":1}},money=-1200,ap=1),
   C("先收藏以後再說",{"scores":{"健康":5}})]),
 ("birthday","朋友生日","🎂","好朋友生日，大家約好一起慶祝並分攤禮物。",[
   C("參加慶生",{"scores":{"人際":26},"rel":{"友情":26}},money=-700,ap=1),
   C("傳訊息祝福",{"scores":{"人際":10},"rel":{"友情":10}})]),
 ("night_market","夜市之夜","🍢","室友揪逛夜市，美食的誘惑難以抵擋。",[
   C("一起去吃吃喝喝",{"scores":{"人際":20,"健康":5},"rel":{"友情":20}},money=-500,ap=1),
   C("在家煮簡單晚餐",{"scores":{"健康":12}},money=-150)]),
 ("professor","教授的肯定","👨‍🏫","教授在課堂上稱讚你的報告，並邀請你參與研究計畫。",[
   C("接受邀請",{"scores":{"學業":35,"職場力":20}},ap=2,check=chk("INT","簡單"),fail={"scores":{"學業":15}}),
   C("婉拒，時間不夠",{"scores":{"學業":12}})]),
 ("intern_info","實習資訊分享會","🏢","學長姐分享實習經驗，乾貨滿滿。",[
   C("認真做筆記",{"scores":{"職場力":24}},ap=1),
   C("拿簡報就好",{"scores":{"職場力":8}})]),
]
for gid,title,icon,desc,choices in generic:
    events.append(E(gid,title,icon,desc,choices))
# 月份特色補充
events += [
 E("halloween","萬聖節派對","🎃","社團辦萬聖節變裝派對，要不要精心打扮？",[
   C("認真變裝參加",{"scores":{"人際":26,"社團":15},"rel":{"友情":20},"stats":{"APP":1}},money=-600,ap=1),
   C("簡單參加",{"scores":{"人際":15},"rel":{"友情":15}},ap=1)],months=[10]),
 E("sports_day","校慶運動會","🏅","校慶運動會，班上需要選手與啦啦隊。",[
   C("下場比賽",{"scores":{"健康":28,"人際":15},"rel":{"友情":12}},ap=1,check=chk("VIT"),fail={"scores":{"健康":12,"人際":10}}),
   C("啦啦隊加油",{"scores":{"人際":16},"rel":{"友情":16}},ap=1)],months=[11,12]),
 E("new_year","跨年夜","🎆","跨年夜，朋友約去看煙火，隔天還有期末考。",[
   C("去跨年",{"scores":{"人際":25,"健康":-5},"rel":{"友情":25}},money=-500,ap=1),
   C("在家複習跨年",{"scores":{"學業":22}},ap=1)],months=[12,1]),
 E("valentine","情人節氛圍","🌹","校園裡都是情人節氛圍。單身或有伴，都可以好好過這一天。",[
   C("和朋友聚餐慶祝友情",{"scores":{"人際":22},"rel":{"友情":22}},money=-600,ap=1),
   C("買禮物給重要的人",{"scores":{"人際":22},"rel":{"家人":15}},money=-800,ap=1),
   C("平常心過日子",{"scores":{"健康":12,"學業":10}},ap=1)],months=[2]),
 E("spring_trip","春遊踏青","🌸","春天到了，朋友揪去郊外踏青野餐。",[
   C("一起春遊",{"scores":{"人際":22,"健康":18},"rel":{"友情":22}},money=-800,ap=1),
   C("留在學校讀書",{"scores":{"學業":18}},ap=1)],months=[3,4]),
 E("club_show","社團成果展","🎭","社團成果展登場，是展現一年努力的時刻。",[
   C("上台演出／展示",{"scores":{"社團":40,"人際":15},"stats":{"APP":1}},ap=2,check=chk("APP"),fail={"scores":{"社團":18}}),
   C("幕後支援",{"scores":{"社團":25,"人際":10}},ap=1),
   C("當觀眾欣賞",{"scores":{"社團":10,"人際":10},"rel":{"友情":10}},ap=1)],months=[5,6]),
 E("senior_sendoff","送舊晚會","🎉","學長姐即將畢業，系上辦送舊晚會。",[
   C("參加送舊",{"scores":{"人際":24,"社團":12},"rel":{"友情":20}},money=-500,ap=1),
   C("寫卡片祝福",{"scores":{"人際":12},"rel":{"友情":12}})],months=[5,6],years=[1,2,3]),
 E("summer_camp","社團暑期營隊","⛺","社團要辦給高中生的暑期營隊，招募隊輔。",[
   C("擔任隊輔",{"scores":{"社團":40,"人際":20},"rel":{"友情":15},"stats":{"CHA":1}},ap=2),
   C("暑假另有安排",{"scores":{"健康":12}})],months=["summer"],years=[2,3]),
 E("winter_camp_job","寒假營隊工讀","🧤","寒假營隊徵隊輔，有薪水也能累積經驗。",[
   C("接下隊輔工作",{"scores":{"職場力":28,"社團":15}},money=7000,ap=2),
   C("回家過年",{"scores":{"人際":20,"健康":10},"rel":{"家人":30}},money=-1000,ap=1)],months=["winter"]),
]
endings = [
 {"id":"academic","title":"學業菁英","score":"學業","threshold":600},
 {"id":"social","title":"人際高手","score":"人際","threshold":600},
 {"id":"career","title":"職場實踐者","score":"職場力","threshold":600},
 {"id":"club","title":"社團傳奇","score":"社團","threshold":600},
 {"id":"allround","title":"全方位發展","allThreshold":450},
 {"id":"free","title":"自由自在的大學生","fallback":True},
]

# ===== V2 新增：地區特色事件（依大學所在地）=====
# cities 以大學所在縣市比對；regions：北部/中部/南部/東部/離島
def R(id,title,icon,desc,choices,cities=None,regions=None,months=None,once=False,flag=None):
    return E(id,title,icon,desc,choices,months=months,type="regional",once=once,weight=14,cities=cities,regions=regions)
events += [
 # 台北
 R("taipei_mrt","台北捷運通勤人生","🚇","尖峰時刻的捷運站人潮洶湧，你被擠在車廂門邊，書包差點被夾住。",[
   C("提早出門避開尖峰",{"scores":{"學業":14},"health":4},ap=1),
   C("硬擠也要準時到校",{"scores":{"學業":18},"health":-8},check=chk("VIT"),fail={"scores":{"學業":6},"health":-14}),
   C("改搭公車慢慢晃",{"scores":{"人際":8},"health":2},money=-100)],cities=["臺北市","新北市"]),
 R("taipei_nightlife","西門町／信義區夜生活","🌃","同學揪去西門町逛街唱歌，台北的夜晚才正要開始，但明天有早八。",[
   C("玩到盡興再回家",{"scores":{"人際":30},"rel":{"友情":28},"health":-12},money=-1200,ap=1),
   C("小逛一下就撤退",{"scores":{"人際":16},"rel":{"友情":16},"health":-3},money=-500,ap=1),
   C("回家睡覺保早八",{"scores":{"學業":14},"health":8},ap=1)],cities=["臺北市","新北市"]),
 R("taipei_rent","台北房租壓力","🏠","房東通知下學期房租調漲，台北的租金讓你的錢包瑟瑟發抖。",[
   C("找室友分租省錢",{"scores":{"人際":18},"rel":{"友情":15}},money=-2000,ap=1,flag="roommate_share"),
   C("搬到更遠但便宜的地方",{"health":-6},money=-1000,ap=1),
   C("咬牙續租原處",{},money=-5000)],cities=["臺北市","新北市"],once=True),
 R("taipei_exhibition","華山／松菸展覽","🖼️","華山文創園區有熱門展覽，學生票有優惠，排隊人潮很長。",[
   C("排隊看展找靈感",{"scores":{"社團":20,"職場力":14},"stats":{"APP":1}},money=-350,ap=1),
   C("在園區草地野餐",{"scores":{"人際":16},"rel":{"友情":16},"health":6},money=-300,ap=1)],cities=["臺北市","新北市"]),
 # 桃園/新竹
 R("taoyuan_airport","桃園機場志工／實習","✈️","機場招募學生志工與實習生，能接觸國際旅客，履歷很加分。",[
   C("應徵機場實習",{"scores":{"職場力":38,"人際":12}},ap=2,check=chk("CHA","困難"),fail={"scores":{"職場力":12}}),
   C("去機場看飛機放空",{"health":10,"scores":{"人際":8}},money=-400,ap=1)],cities=["桃園市"]),
 R("hsinchu_science","竹科參訪與實習","🔬","新竹科學園區企業開放學生參訪，工程師學長姐分享工作日常。",[
   C("認真參訪投實習",{"scores":{"職場力":40,"學業":14}},ap=2,check=chk("INT"),fail={"scores":{"職場力":14}}),
   C("只去吃園區美食",{"scores":{"人際":12},"rel":{"友情":12},"health":4},money=-400,ap=1)],cities=["新竹市"]),
 R("hsinchu_wind","新竹的風","💨","新竹的風大到傘都開花，你的報告紙差點被吹走。",[
   C("死命護住報告",{"scores":{"學業":16},"health":-4},check=chk("VIT","簡單"),fail={"scores":{"學業":4},"health":-8}),
   C("躲進咖啡廳重印",{"scores":{"學業":10}},money=-250,ap=1)],cities=["新竹市"]),
 # 台中
 R("taichung_nightmarket","逢甲夜市大作戰","🍗","逢甲夜市人擠人，雞排、珍奶、大腸包小腸，每攤都在誘惑你。",[
   C("從頭吃到尾",{"scores":{"人際":24},"rel":{"友情":22},"health":-6},money=-700,ap=1),
   C("只買招牌雞排",{"scores":{"人際":14},"rel":{"友情":14},"health":2},money=-250,ap=1)],cities=["臺中市"]),
 R("taichung_park","台中公園與綠園道","🌳","週末的勤美綠園道有市集與街頭藝人，草地上滿是野餐的人。",[
   C("逛市集支持手作",{"scores":{"社團":18,"人際":12},"health":6},money=-600,ap=1),
   C("在草地讀書曬太陽",{"scores":{"學業":16},"health":8},ap=1)],cities=["臺中市"]),
 R("taichung_weather","台中的好天氣誘惑","☀️","台中天氣好得不像話，教室窗外的藍天一直勾引你翹課出遊。",[
   C("忍住乖乖上課",{"scores":{"學業":20},"stats":{"WIL":1}},ap=1,check=chk("WIL"),fail={"scores":{"學業":6},"health":6}),
   C("翹課去高美濕地",{"scores":{"人際":20},"rel":{"友情":20},"health":10},money=-600,ap=1)],cities=["臺中市"]),
 # 台南
 R("tainan_food","台南美食馬拉松","🍜","牛肉湯、鱔魚意麵、碗粿、蝦捲……台南同學列了一張必吃清單，說沒吃完不算來過台南。",[
   C("跟著清單吃爆",{"scores":{"人際":30},"rel":{"友情":28},"health":-8},money=-900,ap=1),
   C("挑三家經典慢慢吃",{"scores":{"人際":18},"rel":{"友情":18},"health":4},money=-450,ap=1),
   C("自己煮省錢",{"health":6},money=-150)],cities=["臺南市"]),
 R("tainan_history","府城古蹟巡禮","🏯","赤崁樓、安平古堡、孔廟……台南的歷史就在巷弄裡，系上辦了古蹟導覽。",[
   C("參加導覽做筆記",{"scores":{"學業":22,"社團":14},"health":4},money=-200,ap=1),
   C("騎車亂逛老巷拍照",{"scores":{"人際":16},"rel":{"友情":14},"stats":{"APP":1}},money=-300,ap=1)],cities=["臺南市"]),
 R("tainan_sweet","台南的甜","🧋","台南飲料的甜度讓外地同學震驚，連空氣好像都是甜的。",[
   C("入境隨俗全糖去冰",{"scores":{"人際":14},"rel":{"友情":14},"health":-5},money=-200),
   C("堅持無糖健康派",{"health":8,"scores":{"人際":6}},money=-200)],cities=["臺南市"]),
 R("tainan_temple","廟會與遶境","🎇","台南廟會遶境鑼鼓喧天，鞭炮聲震耳，整條街都是人。",[
   C("跟著隊伍體驗文化",{"scores":{"社團":22,"人際":16},"health":-6},ap=1),
   C("在路邊吃辦桌小吃",{"scores":{"人際":16},"rel":{"友情":16},"health":2},money=-400,ap=1)],cities=["臺南市"],months=[3,4,5,9,10]),
 # 高雄
 R("kaohsiung_harbor","高雄港與駁二","⚓","駁二藝術特區有市集和展覽，港邊夕陽美得讓人不想回宿舍。",[
   C("逛駁二看展覽",{"scores":{"社團":20,"人際":14},"health":6},money=-400,ap=1),
   C("港邊騎單車看夕陽",{"scores":{"人際":16},"rel":{"友情":16},"health":10},money=-200,ap=1)],cities=["高雄市"]),
 R("kaohsiung_heat","高雄的太陽","🥵","高雄的太陽毫不留情，走到教室已經滿身大汗。",[
   C("做好防曬補水",{"health":6,"scores":{"學業":10}},money=-200),
   C("硬撐不喝水",{"scores":{"學業":14},"health":-14},check=chk("VIT","困難"),fail={"health":-22})],cities=["高雄市"],months=[5,6,9]),
 R("kaohsiung_concert","世運主場館演唱會","🎤","喜歡的歌手在高雄開唱，門票不便宜，但機會難得。",[
   C("買票衝演唱會",{"scores":{"人際":28},"rel":{"友情":24},"health":-8},money=-2800,ap=1),
   C("在場外聽漏音",{"scores":{"人際":14},"rel":{"友情":14}},money=-300,ap=1),
   C("省錢不去",{"scores":{"學業":12},"health":6},ap=1)],cities=["高雄市"]),
 # 東部/離島/其他
 R("east_nature","東部的山海日常","🌊","學校旁邊就是山和海，同學揪去溪邊／海邊放空，星空美到不真實。",[
   C("去海邊看星星",{"scores":{"人際":22},"rel":{"友情":22},"health":12},money=-300,ap=1),
   C("爬步道鍛鍊體力",{"health":14,"scores":{"社團":10},"stats":{"VIT":1}},ap=1,check=chk("VIT","簡單"),fail={"health":4})],regions=["東部"]),
 R("east_transport","東部交通大考驗","🚆","回家要搭好幾個小時的火車，連假車票一票難求。",[
   C("提早搶票返鄉",{"scores":{"人際":14},"rel":{"家人":28},"health":-6},money=-1200,ap=1,check=chk("LUK"),fail={"rel":{"家人":10},"health":-10}),
   C("留在學校過節",{"scores":{"學業":16,"社團":12},"health":6},ap=1)],regions=["東部"],months=[1,2,9,12]),
 R("island_life","離島生活適應","🏝️","離島物資靠船運，颱風天船班停駛，泡麵成了戰略物資。",[
   C("提前囤好物資",{"health":8,"scores":{"人際":10}},money=-800,ap=1),
   C("跟室友分食共度難關",{"scores":{"人際":22},"rel":{"友情":22},"health":-4},ap=1)],regions=["離島"]),
 R("central_temple","中部媽祖遶境","🙏","大甲媽祖遶境隊伍經過，信徒與學生擠滿街道，鑽轎腳的人排成長龍。",[
   C("跟著走一段體驗",{"scores":{"社團":20,"人際":16},"health":-10},ap=1,check=chk("VIT"),fail={"health":-18,"scores":{"社團":10}}),
   C("在路邊發水當志工",{"scores":{"社團":24,"人際":14},"health":-4},ap=1)],regions=["中部"],months=[3,4]),
 R("south_fruit","南部水果季","🥭","芒果、荔枝、鳳梨盛產季，路邊攤便宜又甜，室友買了一大箱回來。",[
   C("大吃特吃",{"scores":{"人際":16},"rel":{"友情":16},"health":6},money=-350),
   C("寄一箱回家給家人",{"scores":{"人際":12},"rel":{"家人":24}},money=-800,ap=1)],regions=["南部"],months=[5,6]),
 R("north_rain","北部的雨季","🌧️","北部連下兩週雨，衣服曬不乾，鞋子全濕，心情也跟著發霉。",[
   C("買除濕機／烘衣",{"health":8},money=-1500),
   C("硬撐潮濕日常",{"health":-12,"scores":{"學業":8}},check=chk("EMO"),fail={"health":-18})],regions=["北部"],months=[11,12,1,2]),
 R("chiayi_turkey","嘉義火雞肉飯之爭","🍚","嘉義同學堅持火雞肉飯是全台最強，還要帶你去吃他的口袋名單。",[
   C("跟著吃遍名店",{"scores":{"人際":22},"rel":{"友情":22},"health":-4},money=-500,ap=1),
   C("去阿里山看日出",{"scores":{"人際":18},"rel":{"友情":18},"health":8},money=-900,ap=1)],cities=["嘉義縣","嘉義市"]),
 R("nantou_lake","日月潭單車環湖","🚴","同學揪騎日月潭環湖步道，全程三十公里，風景絕美但腿會抗議。",[
   C("挑戰環湖全程",{"health":12,"scores":{"人際":20},"rel":{"友情":20}},money=-600,ap=2,check=chk("VIT","困難"),fail={"health":-12,"scores":{"人際":12}}),
   C("搭船遊湖輕鬆玩",{"scores":{"人際":16},"rel":{"友情":16},"health":8},money=-700,ap=1)],cities=["南投縣"]),
 R("yilan_hotspring","礁溪溫泉放鬆","♨️","課業壓力大，同學揪去礁溪泡溫泉，順便吃溫泉蛋。",[
   C("泡湯徹底放鬆",{"health":16,"scores":{"人際":14},"rel":{"友情":14}},money=-700,ap=1),
   C("在宿舍泡腳就好",{"health":7},ap=1)],cities=["宜蘭縣"]),
 R("kinmen_history","金門戰地史蹟","🪖","金門的坑道與碉堡訴說著歷史，學校辦了戰地文化參訪。",[
   C("參加參訪深入了解",{"scores":{"學業":20,"社團":12}},ap=1),
   C("去海邊看廈門夜景",{"scores":{"人際":16},"rel":{"友情":16},"health":8},money=-300,ap=1)],cities=["金門縣"]),
]

events += [
 R("keelung_port","基隆港都日常","⚓","基隆港邊漁船進出，廟口夜市人聲鼎沸，但雨說下就下。",[
   C("逛廟口夜市吃美食",{"scores":{"人際":20},"rel":{"友情":20},"health":-3},money=-600,ap=1),
   C("去海科館／潮境公園",{"scores":{"學業":16,"人際":10},"health":6},money=-400,ap=1)],cities=["基隆市"]),
 R("keelung_rain","雨港的冬天","☔","基隆冬天幾乎天天下雨，衣服永遠曬不乾，機車座墊永遠是濕的。",[
   C("投資雨具與除濕",{"health":8},money=-1600),
   C("硬撐潮濕日常",{"health":-12,"scores":{"學業":8}},check=chk("EMO"),fail={"health":-18})],cities=["基隆市"],months=[11,12,1,2]),
 R("changhua_food","彰化小吃巡禮","🍡","彰化同學帶你吃肉圓、爌肉飯，還要去八卦山看大佛。",[
   C("跟著吃遍名店",{"scores":{"人際":22},"rel":{"友情":22},"health":-4},money=-500,ap=1),
   C("爬八卦山步道",{"health":12,"scores":{"人際":14},"rel":{"友情":14}},ap=1)],cities=["彰化縣"]),
 R("changhua_train","扇形車庫與鹿港","🚂","假日同學揪去扇形車庫看火車頭，再去鹿港老街吃牛舌餅。",[
   C("參加小旅行",{"scores":{"人際":20,"學業":8},"rel":{"友情":20},"health":4},money=-800,ap=1),
   C("留在宿舍讀書",{"scores":{"學業":16},"health":-3},ap=1)],cities=["彰化縣"]),
 R("miaoli_hakka","苗栗客家風情","🌾","苗栗的客家菜與擂茶很有特色，勝興車站假日人潮滿滿。",[
   C("體驗客家文化",{"scores":{"人際":20,"學業":10},"rel":{"友情":18}},money=-600,ap=1),
   C("去大湖採草莓",{"scores":{"人際":18},"rel":{"友情":18},"health":6},money=-700,ap=1)],cities=["苗栗縣"]),
 R("miaoli_commute","苗栗的交通考驗","🚌","學校離市區有段距離，公車班次少，沒機車寸步難行。",[
   C("買二手機車代步",{"scores":{"職場力":8},"health":-4},money=-18000,ap=1),
   C("靠公車與同學接送",{"scores":{"人際":12},"rel":{"友情":12},"health":-8},money=-500,ap=1)],cities=["苗栗縣"]),
 R("pingtung_kenting","墾丁與國境之南","🏖️","屏東同學揪去墾丁看海、吃海產，順便去勝利星村逛逛。",[
   C("跟著去墾丁玩",{"scores":{"人際":24},"rel":{"友情":24},"health":8},money=-1500,ap=2),
   C("市區小旅行就好",{"scores":{"人際":16},"rel":{"友情":16},"health":6},money=-500,ap=1)],cities=["屏東縣"]),
 R("pingtung_heat","屏東的太陽","🥵","屏東的夏天熱到懷疑人生，騎車五分鐘就全身汗。",[
   C("躲圖書館吹冷氣讀書",{"scores":{"學業":18},"health":2},ap=1),
   C("硬撐戶外活動",{"scores":{"社團":18},"health":-14},ap=1,check=chk("VIT"),fail={"health":-22})],cities=["屏東縣"],months=[5,6,9,10]),
 R("chiayi_city_night","文化路夜市","🌃","嘉義市文化路夜市是學生的深夜食堂，噴水雞肉飯大排長龍。",[
   C("逛夜市吃美食",{"scores":{"人際":20},"rel":{"友情":20},"health":-3},money=-500,ap=1),
   C("去檜意森活村散步",{"scores":{"人際":14},"rel":{"友情":14},"health":8},money=-300,ap=1)],cities=["嘉義市"]),
]
# ===== V2 新增：多段劇情連續鏈（前置旗標解鎖後續）=====
def CH(id,title,icon,desc,choices,requires=None,once=True,months=None,years=None):
    return E(id,title,icon,desc,choices,months=months,years=years,type="conditional",once=once,weight=16,requires=requires)
events += [
 # 鏈1：室友友情
 CH("chain_roommate1","室友的深夜談心","🌙","某天深夜，室友突然聊起他對未來的迷惘，你們聊到凌晨三點。",[
   C("認真傾聽陪他聊",{"scores":{"人際":26},"rel":{"友情":30},"health":-6},flag="roommate_close"),
   C("太睏了先睡",{"health":8} )],requires="roommate_share"),
 CH("chain_roommate2","室友生病了","🤒","跟你交心的室友重感冒躺在床上，沒人照顧。",[
   C("買藥煮粥照顧他",{"scores":{"人際":30},"rel":{"友情":34},"health":-5},money=-600,ap=1,flag="roommate_grateful"),
   C("幫他叫外送就好",{"scores":{"人際":14},"rel":{"友情":16}},money=-350)],requires="roommate_close"),
 CH("chain_roommate3","室友的報恩","🎁","室友康復後說要請你吃大餐，還介紹了一個不錯的打工機會給你。",[
   C("接受好意去打工",{"scores":{"職場力":28,"人際":16},"rel":{"友情":20}},money=7000,ap=2),
   C("只吃大餐聊聊天",{"scores":{"人際":24},"rel":{"友情":26},"health":6},ap=1)],requires="roommate_grateful"),
 # 鏈2：教授研究
 CH("chain_prof1","教授的研究助理邀請","🔬","教授注意到你的表現，邀請你加入研究團隊，但會占用很多時間。",[
   C("接受加入研究",{"scores":{"學業":30,"職場力":20},"health":-6},ap=2,flag="research_team"),
   C("婉拒專心課業",{"scores":{"學業":16}},ap=1)],years=[2,3]),
 CH("chain_prof2","研究遇到瓶頸","🧩","研究數據怎麼跑都不對，團隊氣氛低迷，教授看著你。",[
   C("熬夜找問題癥結",{"scores":{"學業":36,"職場力":20},"health":-14},ap=2,check=chk("INT","困難"),fail={"scores":{"學業":12},"health":-18},flag="research_breakthrough"),
   C("建議團隊換個方向",{"scores":{"學業":20,"人際":14}},ap=1,check=chk("CHA"),fail={"scores":{"學業":8}})],requires="research_team"),
 CH("chain_prof3","研究成果發表","🏆","你們的研究被研討會接受了！教授要你代表團隊上台報告。",[
   C("上台發表成果",{"scores":{"學業":45,"職場力":35},"stats":{"APP":1}},money=5000,ap=2,check=chk("WIL"),fail={"scores":{"學業":20,"職場力":15}}),
   C("讓學長姐上台",{"scores":{"學業":22,"職場力":16}},ap=1)],requires="research_breakthrough"),
 # 鏈3：打工店長賞識
 CH("chain_job1","店長注意到你","🧾","打工的店長說你做事可靠，想讓你多排幾個班，時薪也調高。",[
   C("接下更多班表",{"scores":{"職場力":26},"health":-10},money=9000,ap=2,flag="boss_trust"),
   C("維持原班表顧課業",{"scores":{"學業":16,"職場力":10}},ap=1)]),
 CH("chain_job2","店裡出包了","😱","尖峰時刻同事臨時請假、客人排到門口，店長打電話求你支援。",[
   C("衝去救火",{"scores":{"職場力":32,"人際":12},"health":-12},money=4000,ap=2,flag="boss_hero"),
   C("真的沒辦法婉拒",{"health":8,"scores":{"學業":10}},ap=1)],requires="boss_trust"),
 CH("chain_job3","店長的推薦信","✉️","店長主動說要幫你寫推薦信，還介紹你去總公司實習面試。",[
   C("去總公司面試",{"scores":{"職場力":48}},ap=2,check=chk("CHA"),fail={"scores":{"職場力":18}}),
   C("先完成學業再說",{"scores":{"學業":20,"職場力":14}},ap=1)],requires="boss_hero"),
 # 鏈4：社團傳承
 CH("chain_club1","學弟妹的崇拜","🌱","社團學弟妹說你是他們的榜樣，什麼事都來問你。",[
   C("耐心帶學弟妹",{"scores":{"社團":30,"人際":18},"rel":{"友情":16},"health":-4},ap=1,flag="club_mentor"),
   C("保持距離專心自己",{"scores":{"社團":12}},ap=1)],requires="in_club",years=[3,4]),
 CH("chain_club2","社團危機","⚠️","社團經費被砍、幹部鬧不合，學弟妹跑來求你出面處理。",[
   C("出面協調挽救社團",{"scores":{"社團":42,"人際":20},"health":-10},ap=2,check=chk("CHA","困難"),fail={"scores":{"社團":16},"health":-14},flag="club_saved"),
   C("給建議但不介入",{"scores":{"社團":16,"人際":10}},ap=1)],requires="club_mentor"),
 CH("chain_club3","社團傳奇之夜","🌟","社團成果展上，學弟妹特別感謝你，說沒有你就沒有今天的社團。",[
   C("上台接受感謝",{"scores":{"社團":50,"人際":24},"stats":{"APP":1},"health":6},ap=1),
   C("低調在台下鼓掌",{"scores":{"社團":28,"人際":16},"health":8},ap=1)],requires="club_saved"),
 # 鏈5：專題夥伴
 CH("chain_project1","專題夥伴的野心","🚀","專題夥伴提議把作品做大，拿去參加校外競賽兼創業比賽。",[
   C("一起拚一把",{"scores":{"職場力":30,"學業":18},"health":-8},ap=2,flag="project_ambition"),
   C("穩穩做完就好",{"scores":{"學業":20}},ap=1)],years=[3,4]),
 CH("chain_project2","夥伴想放棄了","💔","專題卡關，夥伴說他想退出，團隊只剩你一個人撐。",[
   C("說服他一起撐下去",{"scores":{"人際":26,"職場力":22},"rel":{"友情":24},"health":-8},ap=1,check=chk("CHA","困難"),fail={"scores":{"職場力":10},"health":-12},flag="project_together"),
   C("一個人把專題做完",{"scores":{"學業":28,"職場力":20},"health":-16},ap=2)],requires="project_ambition"),
 CH("chain_project3","競賽決賽日","🥇","你們的專題進了決賽，評審與投資人都在台下。",[
   C("全力簡報爭取優勝",{"scores":{"職場力":55,"學業":25},"health":-6},money=15000,ap=2,check=chk("APP","困難"),fail={"scores":{"職場力":22}}),
   C("享受過程平常心",{"scores":{"職場力":30,"人際":16},"rel":{"友情":18},"health":4},ap=1)],requires="project_together"),
 # 鏈6：健康警訊（HP 系統劇情）
 CH("chain_health1","身體發出警訊","⚠️","最近常頭暈、心悸，健康檢查報告有幾項紅字。醫生說要調整作息。",[
   C("認真調整作息運動",{"health":18,"scores":{"學業":-5}},money=-1000,ap=1,flag="health_care"),
   C("覺得年輕沒關係",{"health":-16,"scores":{"學業":12}},ap=1)]),
 CH("chain_health2","作息調整的成果","💪","堅持調整作息一段時間後，你精神變好，讀書效率也提高了。",[
   C("繼續保持好習慣",{"health":14,"scores":{"學業":20},"stats":{"VIT":1}},ap=1),
   C("鬆懈回到熬夜生活",{"health":-12,"scores":{"人際":14},"rel":{"友情":14}},ap=1)],requires="health_care"),
 # 鏈7：感情/友情延續（非必修）
 CH("chain_love1","那個聊得來的人","💌","之前認識的那個人主動約你週末去看展／看電影。",[
   C("答應赴約",{"scores":{"人際":28},"rel":{"愛情":28},"health":4},money=-800,ap=1,flag="dating"),
   C("約一群朋友一起去",{"scores":{"人際":24},"rel":{"友情":26}},money=-600,ap=1),
   C("婉拒專心課業",{"scores":{"學業":16},"health":4},ap=1)]),
 CH("chain_love2","關係的考驗","🌧️","期中考與活動撞期，你們因為陪伴時間太少起了小爭執。",[
   C("好好溝通互相體諒",{"scores":{"人際":30},"rel":{"愛情":30},"stats":{"EMO":1}},ap=1,check=chk("EMO"),fail={"scores":{"人際":10},"health":-8},flag="love_strong"),
   C("冷戰不理對方",{"health":-10,"scores":{"學業":12}},ap=1)],requires="dating"),
 CH("chain_love3","畢業前的約定","🌸","畢業將近，你們聊起未來，約定不管在哪都要保持聯繫。",[
   C("珍惜這段關係",{"scores":{"人際":36},"rel":{"愛情":34},"health":8},money=-1000,ap=1),
   C("把重心放回職涯",{"scores":{"職場力":24,"人際":12}},ap=1)],requires="love_strong",years=[4]),
 # 鏈8：創業小生意
 CH("chain_biz1","校園小生意點子","💡","你發現同學常為宵夜／代購煩惱，腦中浮現一個小生意點子。",[
   C("投入小額資金試水溫",{"scores":{"職場力":26}},money=-3000,ap=2,check=chk("LUK"),fail={"scores":{"職場力":10},"health":-6},flag="side_business"),
   C("想想就好不冒險",{"health":6,"scores":{"學業":10}},ap=1)]),
 CH("chain_biz2","小生意爆紅","📈","你的小生意在校園社群爆紅，訂單多到忙不過來，課業開始受影響。",[
   C("擴大經營拚收入",{"scores":{"職場力":40,"學業":-12},"health":-14},money=18000,ap=3,flag="business_growth"),
   C("限量接單顧課業",{"scores":{"職場力":24,"學業":10},"health":-4},money=8000,ap=1)],requires="side_business"),
 CH("chain_biz3","有人想投資你","🤝","一位校友看好你的小生意，想投資並邀你畢業後一起創業。",[
   C("認真談合作條件",{"scores":{"職場力":50}},money=20000,ap=2,check=chk("CHA","困難"),fail={"scores":{"職場力":20}}),
   C("婉拒，先完成學業",{"scores":{"學業":24,"職場力":16}},ap=1)],requires="business_growth"),
]
# ===== V2 新增：高難度生活事件 =====
events += [
 E("all_nighter","連續熬夜週","🦉","報告、考試、活動全擠在同一週，你已經三天沒睡好。",[
   C("繼續硬撐完成所有事",{"scores":{"學業":34,"社團":16},"health":-24},ap=2,check=chk("VIT","非常困難"),fail={"scores":{"學業":10},"health":-34}),
   C("放棄一部分保健康",{"scores":{"學業":16},"health":10},ap=1),
   C("向老師申請延期",{"scores":{"學業":20},"health":4},ap=1,check=chk("CHA"),fail={"scores":{"學業":6},"health":-8})]),
 E("money_crisis","月底吃土危機","🍞","月底了，錢包只剩幾百塊，離生活費入帳還有好幾天。",[
   C("吃泡麵配白飯撐過去",{"health":-14},money=-300),
   C("向朋友借錢周轉",{"scores":{"人際":-8},"rel":{"友情":-6}},money=3000),
   C("接臨時工讀救急",{"scores":{"職場力":20},"health":-10},money=4500,ap=2)]),
 E("flu_outbreak","流感大流行","😷","班上大半同學中流感，你也開始喉嚨痛發燒。",[
   C("請假看醫生休息",{"health":12},money=-800,ap=1),
   C("戴口罩硬去上課考試",{"scores":{"學業":20},"health":-26},check=chk("VIT","困難"),fail={"scores":{"學業":4},"health":-36})],months=[11,12,1,2]),
 E("scooter_accident","機車小擦撞","🛵","騎車去學校途中與人擦撞，人沒大礙但車要修，還嚇出一身冷汗。",[
   C("花錢修車檢查身體",{"health":-8},money=-4500,ap=1),
   C("車將就騎、人硬撐",{"health":-18,"scores":{"學業":8}},check=chk("LUK","困難"),fail={"health":-30})]),
 E("exam_hell","魔王教授的考試","👹","這門課的教授以當人聞名，考古題完全沒用，全班哀號。",[
   C("組讀書會拚命準備",{"scores":{"學業":38,"人際":12},"rel":{"友情":12},"health":-12},ap=2,check=chk("INT","非常困難"),fail={"scores":{"學業":10},"health":-16}),
   C("賭運氣裸考",{"health":6},check=chk("LUK","特殊挑戰"),fail={"scores":{"學業":-10},"health":-6})],months=[11,1,4,6]),
 E("rent_deposit","租屋押金與搬家","📦","新學年要搬宿舍／租屋，押金、搬家費一次噴掉一大筆。",[
   C("自己搬省錢",{"health":-16},money=-6000,ap=2),
   C("找搬家公司與朋友幫忙",{"scores":{"人際":16},"rel":{"友情":16},"health":-6},money=-10000,ap=1)],months=[9,2],once=False),
 E("phone_broken","手機徹底壞了","📱","手機摔到無法開機，照片、報告檔案都在裡面，維修費驚人。",[
   C("花錢維修救資料",{"scores":{"學業":10},"health":-4},money=-6500,ap=1),
   C("買二手手機將就",{"health":-6},money=-3500,ap=1),
   C("沒手機過一陣子",{"scores":{"人際":-10},"health":8},ap=1)]),
 E("parttime_burnout","打工過勞警報","🔥","連續排班讓你上課都在打瞌睡，老師已經點名警告。",[
   C("減少班表顧學業健康",{"scores":{"學業":18},"health":12},ap=1),
   C("繼續拚收入",{"scores":{"職場力":24,"學業":-14},"health":-20},money=9000,ap=2)]),
]

for _ev in events:
    if _ev["id"] in ("scholarship",): _ev["once"] = True
# ===== V3 新增：嚴重負面／危機事件 =====
def CR(id,title,icon,desc,choices,requires=None,months=None,years=None,once=False):
    return E(id,title,icon,desc,choices,months=months,years=years,type="crisis",once=once,weight=12,requires=requires)
events += [
 CR("crisis_family_ill","家人住院了","🏥","家裡來電：家人突然住院需要手術，你心慌意亂，課也聽不進去。",[
   C("請假回家陪伴照顧",{"scores":{"學業":-18,"人際":10},"rel":{"家人":30},"health":-14},money=-6000,ap=2),
   C("匯錢回去、留在學校",{"scores":{"學業":-6},"rel":{"家人":14},"health":-8},money=-10000,ap=1),
   C("硬撐照常上課考試",{"scores":{"學業":8},"rel":{"家人":-16},"health":-18},ap=1,check=chk("EMO","困難"),fail={"scores":{"學業":-14},"health":-24})]),
 CR("crisis_family_money","家裡經濟出狀況","📉","家人工作出問題，這學期生活費可能要大幅減少，你得自己想辦法。",[
   C("增加打工補收入",{"scores":{"職場力":20,"學業":-10},"health":-14},money=6000,ap=2,flag="family_hardship"),
   C("申請學校急難救助",{"scores":{"學業":-4},"health":-6},money=5000,ap=1,check=chk("CHA"),fail={"health":-12},flag="family_hardship"),
   C("縮衣節食硬撐",{"health":-16,"scores":{"人際":-8}},ap=1,flag="family_hardship")],once=True),
 CR("crisis_car_accident","嚴重車禍","🚑","你騎車被違規車輛撞上，骨折送醫，醫生說至少要休養一個月。",[
   C("住院治療好好休養",{"scores":{"學業":-24,"社團":-12},"health":-30},money=-12000,ap=2),
   C("不住院、帶傷上課",{"scores":{"學業":-12},"health":-38},money=-5000,ap=1,check=chk("VIT","非常困難"),fail={"health":-48,"scores":{"學業":-24}})]),
 CR("crisis_diagnosis","健康檢查紅字警告","🩺","健檢發現需要追蹤治療的問題，醫生嚴肅地說不能再熬夜了。",[
   C("乖乖治療調整作息",{"health":-10,"scores":{"學業":-8}},money=-6000,ap=1,flag="health_care"),
   C("拖著不處理繼續拚",{"scores":{"學業":14,"職場力":10},"health":-30},ap=1,check=chk("LUK","困難"),fail={"health":-42})]),
 CR("crisis_appendix","急性盲腸炎","🚨","半夜腹痛到送急診，醫生說要立刻開刀住院。",[
   C("開刀住院休養",{"scores":{"學業":-20},"health":-26},money=-9000,ap=2),
   C("先打止痛針撐過考試",{"scores":{"學業":6},"health":-40},money=-3000,ap=1,check=chk("VIT","非常困難"),fail={"health":-52,"scores":{"學業":-20}})],months=[10,11,3,4,5]),
 CR("crisis_mental","情緒崩潰邊緣","🌧️","長期壓力累積，你開始失眠、哭泣，什麼事都不想做。",[
   C("去諮商中心求助",{"health":10,"scores":{"學業":-10},"stats":{"EMO":1}},ap=1,flag="counseling"),
   C("找朋友傾訴陪伴",{"scores":{"人際":16},"rel":{"友情":20},"health":2},ap=1),
   C("一個人硬撐下去",{"health":-28,"scores":{"學業":-12}},check=chk("EMO","非常困難"),fail={"health":-40,"scores":{"學業":-24}})]),
 CR("crisis_fail_course","必修被當了","📕","成績公布：必修科目不及格，明年要重修，畢業學分岌岌可危。",[
   C("暑修補救學分",{"scores":{"學業":10},"health":-12},money=-8000,ap=2),
   C("下學期重修拚回來",{"scores":{"學業":-6},"health":-6},ap=1,flag="retake"),
   C("放棄這門課另想辦法",{"scores":{"學業":-20},"health":-8},ap=1)],months=[1,2,6,7] if False else [1,2,6]),
 CR("crisis_prof_conflict","和教授吵起來了","😡","你在課堂上質疑教授的評分，教授臉色鐵青，全班鴉雀無聲。",[
   C("課後道歉溝通",{"scores":{"學業":-8,"人際":8},"health":-8},ap=1,check=chk("CHA","困難"),fail={"scores":{"學業":-22},"health":-14}),
   C("堅持自己沒錯申訴",{"scores":{"學業":-16},"health":-12},ap=2,check=chk("WIL","非常困難"),fail={"scores":{"學業":-30},"health":-18}),
   C("低調忍耐到期末",{"scores":{"學業":-10},"health":-16},ap=1)]),
 CR("crisis_plagiarism","報告被質疑抄襲","⚖️","教授說你的報告與他人高度相似，要求你提出說明，否則零分處分。",[
   C("整理證據自證清白",{"scores":{"學業":-6},"health":-14},ap=2,check=chk("INT","困難"),fail={"scores":{"學業":-34},"health":-18}),
   C("認錯重寫一份",{"scores":{"學業":-18},"health":-10},ap=2)]),
 CR("crisis_group_betray","組員集體擺爛","💣","分組報告截止前一天，組員全部失聯，你一個人要扛整份報告。",[
   C("熬夜一個人做完",{"scores":{"學業":12,"人際":-14},"rel":{"友情":-16},"health":-26},ap=2,check=chk("WIL","困難"),fail={"scores":{"學業":-16},"health":-34}),
   C("向教授反映實情",{"scores":{"學業":-10,"人際":-10},"health":-8},ap=1,check=chk("CHA"),fail={"scores":{"學業":-24},"health":-12}),
   C("交出未完成版本",{"scores":{"學業":-26},"health":-4},ap=1)],months=[11,12,1,4,5,6]),
 CR("crisis_fired","打工被開除了","🧾","店長說人力縮編，你的班表被取消了，收入突然斷掉。",[
   C("立刻找新打工",{"scores":{"職場力":8,"學業":-8},"health":-12},ap=2,check=chk("CHA","困難"),fail={"health":-18}),
   C("先專心課業再說",{"scores":{"學業":14},"health":-4},ap=1),
   C("跟店長爭取留下",{"scores":{"職場力":-8},"health":-10},ap=1,check=chk("CHA","非常困難"),fail={"scores":{"職場力":-18},"health":-14})]),
 CR("crisis_unpaid","店家倒閉欠薪","🏚️","打工的店突然倒閉，老闆跑路，你一個月的薪水拿不回來了。",[
   C("跑勞工局申訴追討",{"scores":{"職場力":12},"health":-12},money=3000,ap=2,check=chk("WIL","困難"),fail={"health":-16}),
   C("自認倒楣找新工作",{"scores":{"職場力":6},"health":-10},ap=1)]),
 CR("crisis_work_injury","打工受傷","🩹","打工時燙傷／扭傷，店長只說休息一下就好，你痛得冒冷汗。",[
   C("就醫並要求職災處理",{"health":-16,"scores":{"職場力":-6}},money=-2000,ap=1),
   C("忍痛繼續上班",{"health":-30,"scores":{"職場力":10}},money=3000,ap=1,check=chk("VIT","困難"),fail={"health":-44})]),
 CR("crisis_breakup","分手了","💔","對方說想專心準備考試／覺得不適合，提出了分手。你整個人空掉了。",[
   C("好好告別、找朋友陪",{"scores":{"人際":8},"rel":{"愛情":-30,"友情":18},"health":-16},ap=1),
   C("拚命挽回",{"rel":{"愛情":-20},"health":-24,"scores":{"學業":-14}},ap=2,check=chk("CHA","非常困難"),fail={"health":-32,"scores":{"學業":-22}}),
   C("用忙碌麻痺自己",{"scores":{"學業":12,"職場力":12},"rel":{"愛情":-30},"health":-20},ap=2)],requires="dating",once=True),
 CR("crisis_friend_fight","和好朋友大吵一架","⚡","因為一句玩笑話，你和最好的朋友翻臉，群組氣氛降到冰點。",[
   C("主動道歉和好",{"scores":{"人際":10},"rel":{"友情":6},"health":-8},ap=1,check=chk("EMO","困難"),fail={"scores":{"人際":-18},"rel":{"友情":-24},"health":-14}),
   C("冷戰到底不低頭",{"scores":{"人際":-22},"rel":{"友情":-30},"health":-14},ap=1),
   C("請共同朋友調解",{"scores":{"人際":4},"rel":{"友情":-4},"health":-6},money=-600,ap=1)]),
 CR("crisis_roommate_war","室友翻臉","🚪","室友受不了你的作息／你受不了他的習慣，宿舍戰爭爆發。",[
   C("談判訂新公約",{"scores":{"人際":8},"rel":{"友情":2},"health":-8},ap=1,check=chk("CHA","困難"),fail={"scores":{"人際":-16},"health":-16}),
   C("申請換宿舍搬走",{"health":-12,"scores":{"人際":-8}},money=-5000,ap=2),
   C("忍到學期結束",{"health":-20,"scores":{"學業":-8}},ap=1)]),
 CR("crisis_scam","被詐騙了","🎣","你接到假冒客服的電話／點了釣魚連結，帳戶的錢被轉走了。",[
   C("報警並凍結帳戶",{"health":-12},money=-6000,ap=2,check=chk("LUK","困難"),fail={"health":-16}),
   C("自認倒楣不敢說",{"health":-18},money=-12000)]),
 CR("crisis_theft","錢包手機被偷","👛","在圖書館／夜市，錢包和手機不翼而飛，證件全要重辦。",[
   C("報警補辦證件買二手手機",{"health":-10},money=-7000,ap=2),
   C("先借同學手機撐著",{"scores":{"人際":-6},"health":-14},money=-2000,ap=1)]),
 CR("crisis_typhoon","颱風淹水災情","🌀","颱風帶來豪雨，宿舍／租屋處淹水，書本電腦全泡湯。",[
   C("搶救物品清理善後",{"health":-18,"scores":{"學業":-10}},money=-6000,ap=2),
   C("先撤到朋友家避難",{"scores":{"人際":10},"rel":{"友情":14},"health":-10},money=-3000,ap=1)],months=[7,8,9] if False else [9,10]),
 CR("crisis_intern_reject","實習全數落榜","📭","投了十幾家實習，全部收到感謝函，自信心大受打擊。",[
   C("檢討履歷再接再厲",{"scores":{"職場力":12},"health":-12},ap=2,check=chk("WIL","困難"),fail={"scores":{"職場力":-10},"health":-18}),
   C("改走專題／證照路線",{"scores":{"職場力":8,"學業":10},"health":-6},money=-3000,ap=1),
   C("放棄實習躺平",{"health":-10,"scores":{"職場力":-16}},ap=1)],years=[3,4],months=[4,5,6]),
]

# ===== V4 新增：多元事件擴充（日常/學業/社團/職涯/健康/人際/季節）=====
def V4(id,title,icon,desc,choices,months=None,years=None,type="random",once=False):
    return E(id,title,icon,desc,choices,months=months,years=years,type=type,once=once,weight=11)
events += [
 # --- 學業日常 ---
 V4("v4_library_seat","圖書館占位大戰","📚","期末考前圖書館一位難求，有人用書包占位三小時不見人影。",[
   C("早起排隊搶位",{"scores":{"學業":22},"health":-6},ap=1),
   C("在宿舍讀書",{"scores":{"學業":12},"health":-3},ap=1),
   C("去咖啡廳讀書",{"scores":{"學業":16},"health":2},money=-350,ap=1)],months=[1,6,12]),
 V4("v4_course_crash","選課系統大當機","💻","選課開放瞬間系統崩潰，你想選的熱門課眼看就要被搶光。",[
   C("瘋狂重新整理搶課",{"scores":{"學業":18},"health":-8},check=chk("LUK","困難"),fail={"scores":{"學業":-10},"health":-12}),
   C("選冷門但有興趣的課",{"scores":{"學業":12,"社團":6}},ap=1),
   C("寫信求教授加簽",{"scores":{"學業":14},"health":-4},ap=1,check=chk("CHA"),fail={"health":-8})],months=[2,9]),
 V4("v4_exchange","交換學生說明會","✈️","國際處辦交換學生說明會，去國外一學期的夢想好像觸手可及，但費用不低。",[
   C("認真準備申請",{"scores":{"學業":20,"人際":10},"health":-8},money=-3000,ap=2,check=chk("INT","困難"),fail={"scores":{"學業":-8},"health":-12}),
   C("先存錢明年再說",{"scores":{"職場力":10}},ap=1),
   C("放棄，專心國內課業",{"scores":{"學業":12},"health":2},ap=1)],years=[2,3]),
 V4("v4_double_major","雙主修的誘惑","🎓","你對另一個領域很有興趣，雙主修／輔系申請截止在即，但課業量會暴增。",[
   C("申請雙主修拚了",{"scores":{"學業":26},"health":-16},ap=2,check=chk("WIL","困難"),fail={"scores":{"學業":-14},"health":-20}),
   C("修輔系就好",{"scores":{"學業":16},"health":-8},ap=1),
   C("專心本科就好",{"scores":{"學業":10},"health":4},ap=1)],years=[2,3]),
 V4("v4_research_assistant","教授招研究助理","🔬","教授在課堂上招募研究助理，有薪水又能累積經驗，但要占用很多時間。",[
   C("主動爭取面試",{"scores":{"學業":22,"職場力":16},"health":-10},money=4000,ap=2,check=chk("INT"),fail={"health":-12}),
   C("推薦同學去",{"scores":{"人際":14},"rel":{"友情":16}},ap=1),
   C("婉拒專心課業",{"scores":{"學業":10},"health":2},ap=1)],years=[2,3,4]),
 V4("v4_report_rejected","報告題目被退件","📝","你花兩週想的報告題目被教授退回，說方向完全錯誤，要重想。",[
   C("熬夜重想新題目",{"scores":{"學業":18},"health":-16},ap=2,check=chk("INT","困難"),fail={"scores":{"學業":-16},"health":-20}),
   C("找學長姐請教",{"scores":{"學業":14,"人際":10},"rel":{"友情":10},"health":-6},money=-400,ap=1),
   C("隨便交差了事",{"scores":{"學業":-18},"health":2},ap=1)]),
 V4("v4_old_exams","考古題流傳中","🗂️","學長姐的考古題在群組瘋傳，據說今年題目很像，但教授警告過不要依賴。",[
   C("只當複習參考",{"scores":{"學業":16},"health":-6},ap=1),
   C("只背考古題賭一把",{"scores":{"學業":24},"health":-4},ap=1,check=chk("LUK","困難"),fail={"scores":{"學業":-24},"health":-10}),
   C("自己整理筆記",{"scores":{"學業":18},"health":-10},ap=2)],months=[1,6,12]),
 V4("v4_online_homework","忘記交線上作業","⏰","你突然想起線上作業昨晚截止，系統已經關閉了。",[
   C("寫信向助教求情",{"scores":{"學業":6},"health":-6},ap=1,check=chk("CHA","困難"),fail={"scores":{"學業":-16},"health":-10}),
   C("接受零分記取教訓",{"scores":{"學業":-14},"health":-4}),
   C("熬夜補做其他加分作業",{"scores":{"學業":10},"health":-16},ap=2)]),
 V4("v4_lecture","大師演講入場券","🎤","知名學者來校演講，名額有限，要抽籤才能入場。",[
   C("參加抽籤碰運氣",{"scores":{"學業":20},"health":-2},ap=1,check=chk("LUK"),fail={"health":-6}),
   C("看線上直播",{"scores":{"學業":12},"health":2},ap=1),
   C("把時間拿去打工",{"scores":{"職場力":12},"health":-6},money=2500,ap=1)]),
 V4("v4_group_present","簡報抽籤誰上台","🎲","小組報告要抽籤決定上台的人，全組都在祈禱不要抽到自己。",[
   C("自願上台報告",{"scores":{"學業":18,"人際":12},"health":-8},ap=1,check=chk("CHA"),fail={"scores":{"學業":-10},"health":-14}),
   C("做簡報不上台",{"scores":{"學業":14},"health":-6},ap=1),
   C("躲起來裝沒事",{"scores":{"人際":-14},"rel":{"友情":-14},"health":2})]),
 # --- 生活日常與金錢 ---
 V4("v4_laundry","宿舍洗衣機排隊","🧺","宿舍洗衣機只有三台，排隊排到天荒地老，衣服已經堆成山。",[
   C("半夜去洗衣服",{"health":-10},money=-200,ap=1),
   C("去自助洗衣店",{"health":-2},money=-600,ap=1),
   C("再穿一次應該還好",{"scores":{"人際":-8},"health":-6})]),
 V4("v4_subscription","忘記取消的訂閱","💳","信用卡帳單出現一筆訂閱費，你早就沒在用了，卻忘了取消好幾個月。",[
   C("立刻取消並記取教訓",{"health":-4},money=-1200),
   C("打客服爭取退款",{"health":-8},ap=1,check=chk("CHA","困難"),fail={"health":-12}),
   C("繼續訂閱算了",{"scores":{"社團":8},"health":2},money=-1200)]),
 V4("v4_used_books","二手書買賣","📖","學期末二手書市集，學長姐的教科書半價出售，還附筆記。",[
   C("買二手書省錢",{"scores":{"學業":10}},money=-800,ap=1),
   C("賣掉自己的舊書",{"health":-2},money=1500,ap=1),
   C("買新書比較安心",{"scores":{"學業":12}},money=-2500)]),
 V4("v4_friend_borrow","朋友開口借錢","💸","朋友說月底周轉不靈，想跟你借五千元，下個月還。",[
   C("借他並約定還款日",{"scores":{"人際":16},"rel":{"友情":18},"health":-4},money=-5000),
   C("婉拒但請他吃飯",{"scores":{"人際":8},"rel":{"友情":6}},money=-500),
   C("直接拒絕",{"scores":{"人際":-12},"rel":{"友情":-16},"health":-2})]),
 V4("v4_lost_id","學生證不見了","🪪","學生證不知掉在哪，進圖書館、搭車優惠全受影響，補辦要錢又要等。",[
   C("立刻補辦",{"health":-6},money=-500,ap=1),
   C("先找找看再說",{"health":-10},ap=1,check=chk("LUK"),fail={"health":-14}),
   C("借同學的證件混進去",{"scores":{"人際":-6},"health":-4},check=chk("LUK","困難"),fail={"scores":{"人際":-14},"health":-10})]),
 V4("v4_phone_crack","手機螢幕裂了","📱","手機摔到地上，螢幕蜘蛛網狀裂開，觸控還勉強能用。",[
   C("送修換螢幕",{"health":-4},money=-4500,ap=1),
   C("貼保護貼撐著用",{"health":-8},money=-500),
   C("換新手機分期",{"scores":{"人際":8},"health":2},money=-9000,ap=1)]),
 V4("v4_rent_bill","水電費暴增","🧾","租屋處水電費這個月暴增三倍，房東說是你們用太多，室友互相指責。",[
   C("查電表據理力爭",{"scores":{"人際":6},"health":-8},ap=1,check=chk("INT"),fail={"health":-12}),
   C("認賠分攤費用",{"scores":{"人際":-6},"health":-6},money=-2500),
   C("開始嚴格省電",{"health":-10},money=-800,ap=1)]),
 V4("v4_canteen_price","學餐漲價了","🍱","學餐全面漲價十元，學生哀鴻遍野，便當越來越吃不起了。",[
   C("改自己煮省錢",{"health":6,"scores":{"人際":8}},money=-1000,ap=1),
   C("照吃不誤",{"health":2},money=-1500),
   C("少吃一餐省錢",{"health":-16},ap=1)]),
 V4("v4_package","包裹寄錯地址","📦","網購包裹寄到舊宿舍，管理員說要自己去領，來回要一小時。",[
   C("跑一趟去領",{"health":-8},ap=1),
   C("請同學順路幫忙",{"scores":{"人際":10},"rel":{"友情":12},"health":-2},money=-300),
   C("放棄包裹退款",{"health":-6},money=800)]),
 V4("v4_scooter_gas","機車沒油了","🛵","騎到一半機車沒油，推車到加油站要走二十分鐘，還要趕上課。",[
   C("推車去加油",{"health":-14,"scores":{"學業":-6}},money=-300,ap=1),
   C("請朋友來救援",{"scores":{"人際":12},"rel":{"友情":14},"health":-4},money=-400),
   C("叫道路救援",{"health":-6},money=-1200,ap=1)]),
 # --- 社團與社交 ---
 V4("v4_club_fair","社團博覽會","🎪","社團博覽會熱鬧非凡，每個攤位都在搶新生，你被拉去體驗了好幾個社團。",[
   C("加入有興趣的社團",{"scores":{"社團":24,"人際":14},"rel":{"友情":14},"health":-6},money=-800,ap=1,flag="in_club"),
   C("逛逛就好不加入",{"scores":{"人際":10},"health":2},ap=1),
   C("幫忙擺攤招募",{"scores":{"社團":18,"人際":12},"health":-10},ap=2)],months=[9,10]),
 V4("v4_singing_contest","校園歌唱比賽","🎤","系上歌唱比賽開放報名，冠軍有獎金，但要在全校面前唱歌。",[
   C("報名參賽拚獎金",{"scores":{"社團":22,"人際":16},"health":-8},money=2000,ap=2,check=chk("APP","困難"),fail={"scores":{"人際":-10},"health":-14}),
   C("去當觀眾加油",{"scores":{"人際":14},"rel":{"友情":14},"health":4},ap=1),
   C("在家練歌自娛",{"scores":{"社團":10},"health":6},ap=1)]),
 V4("v4_boardgame","桌遊之夜","🎲","同學揪桌遊之夜，說好玩到午夜，隔天還有早八的課。",[
   C("玩到午夜盡興",{"scores":{"人際":24},"rel":{"友情":24},"health":-14},money=-400,ap=1),
   C("玩兩局就先走",{"scores":{"人際":14},"rel":{"友情":14},"health":-4},money=-400,ap=1),
   C("婉拒早點睡",{"health":10,"scores":{"學業":6}},ap=1)]),
 V4("v4_volunteer","志工服務機會","🤝","學校招募偏鄉課輔志工，假日要去山上陪小朋友讀書。",[
   C("報名參加志工",{"scores":{"社團":22,"人際":16},"health":-10},ap=2),
   C("捐款代替出席",{"scores":{"人際":8}},money=-1000),
   C("假日要打工沒辦法",{"scores":{"職場力":12},"health":-8},money=3000,ap=1)]),
 V4("v4_sports_day","校慶運動會接力","🏃","班上大隊接力缺人，班代拜託你上場，你已經一年沒運動了。",[
   C("上場拚了",{"scores":{"社團":20,"人際":18},"health":-12},ap=1,check=chk("VIT"),fail={"health":-24,"scores":{"人際":-6}}),
   C("當啦啦隊加油",{"scores":{"人際":16},"rel":{"友情":16},"health":2},ap=1),
   C("裝病躲掉",{"scores":{"人際":-12},"rel":{"友情":-12},"health":4})],months=[11,12,4,5]),
 V4("v4_esports","電競比賽組隊","🎮","校園電競比賽獎金豐厚，同學找你組隊，你的技術還算不錯。",[
   C("組隊參賽練到半夜",{"scores":{"社團":18,"人際":16},"health":-16},money=3000,ap=2,check=chk("LUK","困難"),fail={"health":-20}),
   C("當替補輕鬆玩",{"scores":{"人際":14},"rel":{"友情":14},"health":-6},ap=1),
   C("專心課業不參加",{"scores":{"學業":12},"health":2},ap=1)]),
 V4("v4_photo_trip","攝影社外拍","📷","攝影社揪去老街外拍，學長姐會教構圖，但要早起集合。",[
   C("早起參加外拍",{"scores":{"社團":20,"人際":14},"health":-8},money=-600,ap=1),
   C("睡飽再自己去拍",{"scores":{"社團":12},"health":6},money=-400,ap=1),
   C("借相機給同學",{"scores":{"人際":12},"rel":{"友情":14}},ap=1)]),
 V4("v4_student_election","系學會選舉","🗳️","系學會會長選舉，候選人拜託你幫忙拉票，還暗示未來有好處。",[
   C("幫忙拉票站台",{"scores":{"社團":20,"人際":16},"health":-10},ap=2),
   C("保持中立只投票",{"scores":{"人際":6},"health":2},ap=1),
   C("自己出來參選",{"scores":{"社團":28,"人際":18},"health":-18},ap=2,check=chk("CHA","困難"),fail={"scores":{"人際":-14},"health":-20})],years=[2,3]),
 # --- 職涯 ---
 V4("v4_company_visit","企業參訪","🏢","學校辦知名企業參訪，名額有限，能近距離了解產業現場。",[
   C("報名參加參訪",{"scores":{"職場力":22,"學業":8},"health":-6},ap=1),
   C("把機會讓給同學",{"scores":{"人際":12},"rel":{"友情":14}},ap=1),
   C("那天去打工賺錢",{"scores":{"職場力":10},"health":-8},money=3000,ap=1)],years=[2,3,4]),
 V4("v4_resume_clinic","履歷健檢","📄","職涯中心辦履歷健檢，顧問說你的履歷太空洞，需要補強經歷。",[
   C("認真修改履歷",{"scores":{"職場力":20},"health":-6},ap=1),
   C("報名證照課程補強",{"scores":{"職場力":24,"學業":10},"health":-12},money=-4000,ap=2),
   C("船到橋頭自然直",{"health":6,"scores":{"職場力":-8}},ap=1)],years=[3,4]),
 V4("v4_mock_interview","模擬面試","👔","學長姐回校辦模擬面試，據說問題很犀利，但回饋很實用。",[
   C("參加模擬面試",{"scores":{"職場力":24},"health":-10},ap=1,check=chk("CHA"),fail={"scores":{"職場力":-8},"health":-14}),
   C("在旁觀摩學習",{"scores":{"職場力":14},"health":-2},ap=1),
   C("太可怕了先躲開",{"health":4,"scores":{"職場力":-6}},ap=1)],years=[3,4]),
 V4("v4_startup_contest","創業競賽邀約","🚀","同學想組隊參加創業競賽，點子聽起來不錯，但要投入大量時間。",[
   C("加入團隊拚獎金",{"scores":{"職場力":26,"社團":14},"health":-18},money=5000,ap=2,check=chk("WIL","困難"),fail={"health":-22}),
   C("當顧問出點子",{"scores":{"職場力":14,"人際":10},"health":-6},ap=1),
   C("婉拒專心課業",{"scores":{"學業":12},"health":2},ap=1)],years=[2,3,4]),
 V4("v4_certificate","證照考試報名","🏅","相關證照考試開放報名，報名費不便宜，準備也要花時間，但對求職有幫助。",[
   C("報名並認真準備",{"scores":{"職場力":26,"學業":12},"health":-14},money=-3500,ap=2,check=chk("INT"),fail={"scores":{"職場力":-10},"health":-18}),
   C("買書自學不考試",{"scores":{"職場力":12,"學業":8},"health":-6},money=-800,ap=1),
   C("以後再說",{"health":6},ap=1)],years=[2,3,4]),
 V4("v4_tutor_parent","家教家長加要求","👨‍👩‍👧","家教學生家長希望你增加上課次數，還要保證成績進步，薪水只加一點。",[
   C("接受加課賺更多",{"scores":{"職場力":16},"health":-16},money=6000,ap=2),
   C("婉拒維持原時數",{"scores":{"職場力":8},"health":-4},money=3000,ap=1),
   C("辭掉家教專心課業",{"scores":{"學業":16},"health":6},ap=1)]),
 # --- 健康與生活 ---
 V4("v4_toothache","牙痛來襲","🦷","半夜牙痛到睡不著，診所要預約，急診又貴。",[
   C("去看牙醫治療",{"health":-8},money=-2500,ap=1),
   C("吃止痛藥撐著",{"health":-18},money=-300,check=chk("VIT"),fail={"health":-28}),
   C("回老家看熟識牙醫",{"health":-6,"scores":{"人際":6},"rel":{"家人":10}},money=-1200,ap=1)]),
 V4("v4_insomnia","失眠的一週","🌙","連續幾天睡不好，白天上課一直打瞌睡，咖啡越喝越多。",[
   C("調整作息運動助眠",{"health":12,"scores":{"學業":6}},ap=1),
   C("靠咖啡硬撐",{"scores":{"學業":10},"health":-16},money=-800,ap=1),
   C("去看身心科諮詢",{"health":14},money=-1500,ap=1)]),
 V4("v4_allergy","換季過敏大爆發","🤧","換季過敏讓你噴嚏打不停，眼睛癢到不行，衛生紙用掉一整包。",[
   C("看醫生拿藥",{"health":-6},money=-800,ap=1),
   C("買空氣清淨機",{"health":8},money=-3500),
   C("硬撐過去",{"health":-16,"scores":{"學業":-6}},check=chk("VIT"),fail={"health":-24})],months=[3,4,10,11]),
 V4("v4_yoga","瑜珈體驗課","🧘","同學揪去上瑜珈體驗課，說對肩頸痠痛很有幫助。",[
   C("參加體驗課",{"health":14,"scores":{"人際":12},"rel":{"友情":12}},money=-600,ap=1),
   C("在宿舍自己拉筋",{"health":8},ap=1),
   C("把時間拿去讀書",{"scores":{"學業":14},"health":-4},ap=1)]),
 V4("v4_hiking","登山社邀約","⛰️","登山社揪爬郊山看日出，凌晨四點集合，景色據說絕美。",[
   C("凌晨集合攻頂",{"health":10,"scores":{"社團":18,"人際":16},"rel":{"友情":16}},money=-500,ap=2,check=chk("VIT"),fail={"health":-20}),
   C("睡飽去走步道就好",{"health":12,"scores":{"人際":10}},ap=1),
   C("婉拒補眠",{"health":12},ap=1)]),
 V4("v4_diet","飲食失衡警告","🍔","連續吃了一個月的泡麵和速食，體重上升、皮膚變差、精神不濟。",[
   C("開始自己煮健康餐",{"health":16,"scores":{"人際":8}},money=-2000,ap=1),
   C("改吃學餐均衡一點",{"health":8},money=-1200,ap=1),
   C("繼續泡麵人生",{"health":-18},money=1000)]),
 # --- 人際與家庭 ---
 V4("v4_family_package","家人寄來的包裹","📦","家人寄了一大箱家鄉食物和日用品，還附了一張手寫卡片。",[
   C("打電話回家道謝",{"scores":{"人際":16},"rel":{"家人":26},"health":8},ap=1),
   C("分給室友一起吃",{"scores":{"人際":20},"rel":{"友情":20,"家人":14},"health":6},ap=1),
   C("忙到忘記回覆",{"rel":{"家人":-10},"health":-2})]),
 V4("v4_parents_visit","爸媽來探望","👪","爸媽難得來學校看你，想逛校園、吃你平常吃的餐廳，順便看看宿舍。",[
   C("陪他們逛一整天",{"scores":{"人際":18},"rel":{"家人":30},"health":-6},money=-1000,ap=2),
   C("吃頓飯就送他們回去",{"scores":{"人際":10},"rel":{"家人":16},"health":-2},money=-600,ap=1),
   C("說太忙了改天吧",{"rel":{"家人":-18},"scores":{"學業":10},"health":-4},ap=1)]),
 V4("v4_friend_birthday","朋友生日驚喜","🎂","好友生日快到了，大家想辦驚喜派對，你負責訂蛋糕和場地。",[
   C("用心籌備派對",{"scores":{"人際":26},"rel":{"友情":30},"health":-8},money=-1500,ap=2),
   C("簡單吃飯慶祝",{"scores":{"人際":16},"rel":{"友情":18},"health":2},money=-600,ap=1),
   C("傳訊息祝福就好",{"scores":{"人際":4},"rel":{"友情":2},"health":4})]),
 V4("v4_crush_message","暗戀對象傳訊息","💌","暗戀的人突然傳訊息問你週末有沒有空，你心跳加速。",[
   C("鼓起勇氣約見面",{"scores":{"人際":22},"rel":{"愛情":26},"health":-6},money=-800,ap=1,check=chk("CHA"),fail={"scores":{"人際":-8},"health":-12}),
   C("先聊天慢慢來",{"scores":{"人際":14},"rel":{"愛情":14},"health":2},ap=1),
   C("太緊張已讀不回",{"scores":{"人際":-8},"rel":{"愛情":-10},"health":-6})]),
 V4("v4_friend_breakup","朋友失戀了","💔","好友剛分手，半夜打電話哭訴，需要有人陪。",[
   C("陪他聊到半夜",{"scores":{"人際":24},"rel":{"友情":28},"health":-14},ap=1),
   C("約他出來散心",{"scores":{"人際":18},"rel":{"友情":20},"health":-6},money=-700,ap=1),
   C("傳訊息安慰就好",{"scores":{"人際":6},"rel":{"友情":4},"health":2})]),
 V4("v4_grad_trip_save","畢業旅行存錢計畫","🧳","同學提議從現在開始每月存錢，畢業時一起去旅行。",[
   C("加入存錢計畫",{"scores":{"人際":18},"rel":{"友情":18},"health":2},money=-2000,ap=1,flag="grad_trip"),
   C("到時候再說",{"scores":{"人際":6},"health":4}),
   C("把錢投資自己",{"scores":{"職場力":14},"health":-4},money=-2000,ap=1)],years=[3,4]),
 # --- 季節節日 ---
 V4("v4_mid_autumn","中秋烤肉趴","🌕","中秋節同學揪烤肉，宿舍頂樓香氣四溢，還有人帶了柚子和月餅。",[
   C("參加烤肉趴",{"scores":{"人際":24},"rel":{"友情":24},"health":-6},money=-700,ap=1),
   C("回家過節",{"scores":{"人際":14},"rel":{"家人":26},"health":8},money=-1200,ap=1),
   C("在宿舍讀書",{"scores":{"學業":16},"health":-2},ap=1)],months=[9,10],type="seasonal"),
 V4("v4_christmas","聖誕交換禮物","🎄","系上辦聖誕交換禮物，預算五百元，要準備有創意的禮物。",[
   C("用心準備禮物",{"scores":{"人際":22},"rel":{"友情":22},"health":2},money=-800,ap=1),
   C("隨便買個禮物",{"scores":{"人際":10},"rel":{"友情":8}},money=-500),
   C("不參加省錢",{"health":4,"scores":{"人際":-6}})],months=[12],type="seasonal"),
 V4("v4_new_year","跨年夜抉擇","🎆","跨年夜同學揪去看煙火，人潮洶湧，但一年就這麼一次。",[
   C("去現場看煙火",{"scores":{"人際":24},"rel":{"友情":24},"health":-12},money=-800,ap=1),
   C("在宿舍看直播",{"scores":{"人際":12},"health":6},ap=1),
   C("早睡迎接新年",{"health":14,"scores":{"學業":6}},ap=1)],months=[12,1],type="seasonal"),
 V4("v4_lunar_new_year","農曆新年紅包","🧧","過年回家領紅包，親戚們輪番問成績和感情狀況。",[
   C("回家過年領紅包",{"scores":{"人際":14},"rel":{"家人":24},"health":8},money=6000,ap=1),
   C("留在學校打工賺加倍薪",{"scores":{"職場力":16},"health":-14},money=8000,ap=2),
   C("去旅行避開親戚",{"scores":{"人際":16},"health":10},money=-5000,ap=2)],months=[1,2],type="seasonal"),
 V4("v4_valentine","情人節的街頭","💝","情人節街上都是情侶，餐廳全客滿，單身的你決定怎麼過？",[
   C("和朋友聚餐慶祝單身",{"scores":{"人際":20},"rel":{"友情":20},"health":4},money=-700,ap=1),
   C("買巧克力送暗戀的人",{"scores":{"人際":16},"rel":{"愛情":20},"health":-4},money=-600,ap=1,check=chk("CHA"),fail={"health":-10}),
   C("在家追劇耍廢",{"health":10,"scores":{"社團":6}},ap=1)],months=[2],type="seasonal"),
 V4("v4_mothers_day","母親節的禮物","🌷","母親節快到了，你想給媽媽一個驚喜，但預算有限。",[
   C("訂花和蛋糕寄回家",{"scores":{"人際":14},"rel":{"家人":28},"health":4},money=-1800,ap=1),
   C("手寫卡片加視訊",{"scores":{"人際":10},"rel":{"家人":20},"health":6},money=-200,ap=1),
   C("忙到忘記了",{"rel":{"家人":-14},"health":-4})],months=[5],type="seasonal"),
 V4("v4_dragon_boat","端午立蛋挑戰","🥚","端午節宿舍辦立蛋比賽，還有粽子吃到飽。",[
   C("參加立蛋比賽",{"scores":{"人際":18},"rel":{"友情":18},"health":2},ap=1,check=chk("LUK"),fail={"health":-4}),
   C("吃粽子就好",{"scores":{"人際":12},"health":6},money=-300,ap=1),
   C("回家過節",{"rel":{"家人":22},"health":8},money=-1000,ap=1)],months=[5,6],type="seasonal"),
 V4("v4_heatwave","夏日停電夜","🔌","大熱天宿舍停電，冷氣電扇全停，大家跑到走廊乘涼聊天。",[
   C("和室友聊天到半夜",{"scores":{"人際":22},"rel":{"友情":22},"health":-10},ap=1),
   C("去超商吹冷氣",{"health":2},money=-400,ap=1),
   C("硬撐睡覺",{"health":-18},check=chk("VIT"),fail={"health":-26})],months=[6,9],type="seasonal"),
 V4("v4_cold_wave","寒流來襲","🥶","寒流南下，宿舍沒有暖氣，棉被怎麼蓋都不暖。",[
   C("買電暖器和厚棉被",{"health":10},money=-2500),
   C("和室友煮火鍋取暖",{"scores":{"人際":20},"rel":{"友情":20},"health":6},money=-700,ap=1),
   C("硬撐過去",{"health":-16},check=chk("VIT"),fail={"health":-24})],months=[12,1,2],type="seasonal"),
 V4("v4_book_fair","開學書展","📚","開學書展教科書打折，還有二手書交換區，人潮滿滿。",[
   C("買齊這學期用書",{"scores":{"學業":16}},money=-3000,ap=1),
   C("只買二手書",{"scores":{"學業":10}},money=-1200,ap=1),
   C("借同學的書影印",{"scores":{"人際":8},"health":-6},money=-600,ap=1)],months=[2,9],type="seasonal"),
]


# V4.7 學校性質事件：依大學類型出現（頂大學術、體育競賽、藝術展演、一般私立社交打工…）
def PF(id,title,icon,desc,choices,profiles,**kw):
    return E(id,title,icon,desc,choices,type="profile",profiles=profiles,**kw)
events += [
 # 頂尖研究型：學術壓力與機會
 PF("pf_top_lab","教授實驗室招募","🔬","知名教授的實驗室在招大學部研究助理，競爭激烈，學長姐說進去等於半隻腳踏進研究所。",[
   C("投履歷爭取面試",{"scores":{"學業":34,"職場力":16},"stats":{"INT":1}},ap=2,check=chk("INT","困難"),fail={"scores":{"學業":8},"health":-6}),
   C("先修好基礎課再說",{"scores":{"學業":18},"stats":{"WIL":1}},ap=1),
   C("研究生活太苦，跳過",{"health":6})],["頂尖研究型"],years=[2,3,4]),
 PF("pf_top_paper","國際研討會徵稿","📄","系上鼓勵學生投稿國際研討會，錄取可以出國發表，但全英文論文寫到天亮。",[
   C("熬夜趕論文投稿",{"scores":{"學業":42,"職場力":18},"health":-14},ap=2,check=chk("WIL","困難"),fail={"scores":{"學業":10},"health":-12}),
   C("先投稿國內研討會練功",{"scores":{"學業":22}},ap=1),
   C("等研究所再說",{"health":6})],["頂尖研究型","強勢國立"],years=[3,4]),
 PF("pf_top_peer","同學都是怪物","🧠","期中考全班平均 88，你讀到半夜還是吊車尾。原來考上頂大只是拿到被電的門票。",[
   C("組讀書會互相電",{"scores":{"學業":30,"人際":14},"rel":{"友情":14}},ap=2,check=chk("CHA"),fail={"scores":{"學業":8},"health":-6}),
   C("自己加倍用功",{"scores":{"學業":24},"health":-10},ap=2),
   C("調整心態，及格就好",{"health":8,"stats":{"EMO":1}})],["頂尖研究型"]),
 PF("pf_top_exchange","交換學生名額之爭","✈️","姐妹校交換名額只有兩個，申請者 GPA 一個比一個高，還要英文面試。",[
   C("全力準備申請",{"scores":{"學業":26,"職場力":22}},ap=2,check=chk("INT","困難"),fail={"health":-8}),
   C("改申請短期海外課程",{"scores":{"職場力":14,"人際":10}},money=-8000,ap=1),
   C("留在國內顧學分",{"scores":{"學業":14}},ap=1)],["頂尖研究型","強勢國立"],years=[2,3]),
 PF("pf_top_startup","學長的新創團隊","🚀","學長拿著比賽獎金組新創團隊，邀你加入寫程式／做研究，說以後分股份。",[
   C("加入團隊拚一波",{"scores":{"職場力":36,"學業":-8},"health":-12},ap=2,check=chk("LUK","困難"),fail={"scores":{"職場力":8,"學業":-14},"health":-10}),
   C("兼職顧問就好",{"scores":{"職場力":18}},money=4000,ap=1),
   C("專心課業婉拒",{"scores":{"學業":16}},ap=1)],["頂尖研究型"],years=[3,4]),
 PF("pf_top_library","總圖通宵戰場","📚","期末總圖 24 小時開放，凌晨三點還是滿座，隔壁同學已經讀到在跟咖啡說話。",[
   C("跟著通宵拚期末",{"scores":{"學業":36},"health":-18},ap=2,check=chk("WIL"),fail={"scores":{"學業":12},"health":-16}),
   C("讀到午夜就回去睡",{"scores":{"學業":20},"health":4},ap=1),
   C("佛系複習重點",{"scores":{"學業":10},"health":8})],["頂尖研究型","強勢國立"],months=[1,6]),
 # 強勢國立
 PF("pf_strong_civil","公職講座爆滿","🏛️","校友回來分享國考上榜經驗，講堂擠爆，學長說大三開始準備剛剛好。",[
   C("報名國考補習班",{"scores":{"職場力":24,"學業":10}},money=-12000,ap=1),
   C("先買書自讀看看",{"scores":{"職場力":12,"學業":8}},money=-1500,ap=1),
   C("公職不適合我",{"health":6})],["強勢國立","一般國立"],years=[3,4]),
 PF("pf_strong_research","大專生研究計畫","🧪","國科會大專生研究計畫開始申請，通過有研究經費，還能跟教授做專題。",[
   C("找教授寫計畫書",{"scores":{"學業":34,"職場力":14}},ap=2,check=chk("INT"),fail={"scores":{"學業":10},"health":-6}),
   C("先當學長姐的助理",{"scores":{"學業":18,"職場力":10}},ap=1),
   C("專題太累跳過",{"health":6})],["強勢國立","頂尖研究型"],years=[2,3]),
 PF("pf_strong_alumni","校友企業參訪","🏢","系上辦校友企業參訪，學長姐在知名公司當主管，現場還收實習履歷。",[
   C("帶履歷去參訪 networking",{"scores":{"職場力":30,"人際":12}},ap=1,check=chk("CHA"),fail={"scores":{"職場力":10}}),
   C("純參觀長見識",{"scores":{"職場力":14}},ap=1),
   C("翹掉去打工",{"scores":{"職場力":8}},money=3000,ap=1)],["強勢國立","私立強勢"],years=[3,4]),
 PF("pf_strong_debate","校際辯論賽","🎤","學校辯論隊招募新生，要跟其他強校打校際盃，訓練每週三次。",[
   C("加入辯論隊",{"scores":{"社團":30,"學業":12},"stats":{"CHA":1},"health":-8},ap=2,check=chk("CHA","困難"),fail={"scores":{"社團":10},"health":-8}),
   C("當觀眾加油",{"scores":{"人際":12},"rel":{"友情":12}},ap=1),
   C("沒興趣",{"health":6})],["強勢國立","私立強勢"]),
 # 一般國立
 PF("pf_gen_local","在地社區合作案","🏘️","學校跟在地社區合作做地方創生專題，要田野調查、訪談居民。",[
   C("加入專題跑田野",{"scores":{"學業":24,"人際":18,"職場力":12},"health":-8},ap=2),
   C("幫忙做簡報就好",{"scores":{"學業":14,"職場力":8}},ap=1),
   C("太遠了跳過",{"health":6})],["一般國立","教育類"]),
 PF("pf_gen_small","小校的人情味","🍲","學校不大，教授都叫得出你的名字，系辦阿姨還會問你吃飽沒。",[
   C("跟教授聊聊未來方向",{"scores":{"學業":16,"職場力":14,"人際":10}},ap=1),
   C("參加系上聚餐",{"scores":{"人際":20},"rel":{"友情":20},"health":4},money=-500,ap=1),
   C("享受清靜",{"health":8})],["一般國立","宗教人文"]),
 PF("pf_gen_resource","資源有限的專題","🛠️","專題經費有限，器材要排隊借，學長說：在這裡學會用有限資源做事，以後到哪都行。",[
   C("自己想辦法土法煉鋼",{"scores":{"學業":26,"職場力":16},"stats":{"WIL":1},"health":-8},ap=2,check=chk("LUK"),fail={"scores":{"學業":8},"health":-8}),
   C("跟別組共用器材",{"scores":{"學業":16,"人際":12},"rel":{"友情":12}},ap=1),
   C("降低專題規格",{"scores":{"學業":8},"health":6})],["一般國立"],years=[3,4]),
 # 教育類
 PF("pf_edu_practicum","教學實習初體驗","👩‍🏫","到國小教學實習，小朋友精力無限，你講課講到喉嚨沙啞，卻被一句「老師好」融化。",[
   C("認真備課帶班",{"scores":{"職場力":32,"人際":16},"health":-12},ap=2,check=chk("CHA"),fail={"scores":{"職場力":12},"health":-12}),
   C("先觀摩學習",{"scores":{"職場力":16,"學業":10}},ap=1),
   C("發現自己不適合教書",{"scores":{"學業":8},"stats":{"EMO":1}})],["教育類"],years=[3,4]),
 PF("pf_edu_camp","偏鄉教育營隊","🏕️","寒假偏鄉教育營隊招募隊輔，要設計課程、陪小朋友一週。",[
   C("報名當隊輔",{"scores":{"社團":28,"人際":22,"職場力":14},"health":-14},ap=2),
   C("幫忙募物資",{"scores":{"人際":14,"社團":10}},ap=1),
   C("寒假想回家休息",{"health":10,"rel":{"家人":12}})],["教育類","宗教人文"],months=[12,1,6]),
 PF("pf_edu_exam","教檢讀書會","📖","同學組了教師資格檢定讀書會，每週刷題、互相出考卷，氣氛像重考班。",[
   C("加入讀書會拚教檢",{"scores":{"學業":32,"職場力":16},"health":-10},ap=2,check=chk("WIL"),fail={"scores":{"學業":12},"health":-8}),
   C("自己讀就好",{"scores":{"學業":18}},ap=1),
   C("畢業再說",{"health":8})],["教育類"],years=[3,4]),
 PF("pf_edu_tutor","課輔志工","✏️","學校招募課後輔導志工，陪弱勢學童寫作業，一週兩次。",[
   C("固定去課輔",{"scores":{"人際":22,"職場力":16,"社團":10},"health":-6},ap=1),
   C("偶爾支援",{"scores":{"人際":12}},ap=1),
   C("時間排不開",{"health":6})],["教育類"]),
 # 藝術類
 PF("pf_art_exhibit","畢業展籌備","🎨","畢業展進入倒數，作品、場地、宣傳全要自己來，工作室燈火通明到天亮。",[
   C("拚了命完成作品",{"scores":{"社團":34,"學業":18,"職場力":16},"health":-18},ap=2,check=chk("APP","困難"),fail={"scores":{"社團":12},"health":-14}),
   C("穩扎穩打照進度",{"scores":{"社團":20,"學業":12},"health":-8},ap=1),
   C("作品隨緣就好",{"health":6})],["藝術類"],years=[4]),
 PF("pf_art_perform","校外展演邀約","🎭","校外藝文空間邀請學生展演／演出，要自己寫企劃、拉贊助。",[
   C("接下邀約辦展演",{"scores":{"社團":32,"人際":18,"職場力":18},"health":-12},money=-4000,ap=2,check=chk("CHA"),fail={"scores":{"社團":10},"health":-10}),
   C("先當工作人員學習",{"scores":{"社團":16,"職場力":12}},ap=1),
   C("婉拒顧課業",{"scores":{"學業":14}},ap=1)],["藝術類"],years=[2,3,4]),
 PF("pf_art_material","材料費大失血","🖌️","這學期材料費、印刷費、裱框費加起來嚇死人，戶頭直接見底。",[
   C("接案賺材料費",{"scores":{"職場力":24,"社團":12},"health":-10},money=6000,ap=2),
   C("跟同學團購材料省錢",{"scores":{"人際":14,"社團":10}},money=-3000,ap=1),
   C("改用便宜材料湊合",{"scores":{"學業":-8},"health":4},money=-1000)],["藝術類"]),
 PF("pf_art_critique","作品講評被電","💬","講評課上教授毫不留情：「這件作品沒有靈魂。」全班安靜，你站在作品旁邊。",[
   C("虛心接受重做",{"scores":{"學業":28,"社團":16},"stats":{"WIL":1},"health":-8},ap=2),
   C("堅持自己的創作理念",{"scores":{"社團":18},"stats":{"EMO":1}},ap=1,check=chk("EMO"),fail={"health":-12}),
   C("心情低落躲起來",{"health":-10})],["藝術類"]),
 PF("pf_art_film","學生影展拍片","🎬","同學組劇組拍畢製短片，缺人手，拍攝要連續三天清晨開工。",[
   C("加入劇組拚拍攝",{"scores":{"社團":30,"人際":20,"職場力":16},"health":-16},ap=2),
   C("客串一天就好",{"scores":{"人際":14,"社團":10}},ap=1),
   C("睡覺比較重要",{"health":10})],["藝術類"],years=[3,4]),
 PF("pf_art_market","文創市集擺攤","🧺","週末文創市集開放學生攤位，賣自己的手作／插畫作品。",[
   C("擺攤賣作品",{"scores":{"職場力":22,"社團":16,"人際":12}},money=3500,ap=1,check=chk("CHA"),fail={"health":-6}),
   C("去逛市集找靈感",{"scores":{"社團":12,"人際":10}},money=-800,ap=1),
   C("在家創作",{"scores":{"社團":14}},ap=1)],["藝術類","一般私立"]),
 # 體育類
 PF("pf_sport_compete","全國大專盃出征","🏆","校隊要打全國大專盃，集訓一個月，每天清晨五點操場報到。",[
   C("拚了，集訓加比賽",{"scores":{"社團":38,"人際":18},"stats":{"VIT":2},"health":-18},ap=2,check=chk("VIT","困難"),fail={"scores":{"社團":14},"health":-20}),
   C("當替補兼加油團",{"scores":{"社團":18,"人際":16},"health":-6},ap=1),
   C("顧課業不參賽",{"scores":{"學業":16}},ap=1)],["體育類"]),
 PF("pf_sport_injury","訓練受傷警訊","🩹","膝蓋隱隱作痛，防護員說再硬撐可能要開刀，但下個月就是重要比賽。",[
   C("乖乖復健休息",{"health":16,"scores":{"社團":-8}},ap=1),
   C("打針硬撐上場",{"scores":{"社團":26},"health":-24},ap=1,check=chk("LUK","困難"),fail={"health":-36,"scores":{"社團":-10}}),
   C("改練上半身維持狀態",{"scores":{"社團":12},"stats":{"VIT":1},"health":4},ap=1)],["體育類"]),
 PF("pf_sport_coach","當小朋友的教練","🏀","社區球隊缺教練，邀請體育系學生假日帶小朋友練球，有鐘點費。",[
   C("接下教練工作",{"scores":{"職場力":26,"人際":18}},money=5000,ap=1),
   C("偶爾代班",{"scores":{"職場力":12,"人際":10}},money=2000,ap=1),
   C("假日要休息",{"health":8})],["體育類","教育類"]),
 PF("pf_sport_science","運動科學檢測","📊","運動科學中心幫校隊做體能檢測，數據出來：你的爆發力全隊前三，但柔軟度墊底。",[
   C("照數據加強訓練",{"scores":{"社團":24},"stats":{"VIT":2},"health":-10},ap=2),
   C("參考就好",{"scores":{"社團":10,"學業":8}},ap=1),
   C("數據看看就忘",{"health":6})],["體育類"]),
 PF("pf_sport_sponsor","運動品牌贊助","👟","運動品牌想贊助校隊裝備，要拍宣傳照、發社群貼文。",[
   C("接贊助拍宣傳",{"scores":{"社團":22,"人際":16,"職場力":14}},money=3000,ap=1,check=chk("APP"),fail={"health":-6}),
   C("低調拒絕",{"scores":{"社團":8}},ap=1),
   C("只拿裝備不宣傳（被拒）",{"health":-4})],["體育類"],years=[2,3,4]),
 PF("pf_sport_morning","晨操的日常","🌅","體育系晨操雷打不動，冬天五點半天還沒亮，你已經在操場跑圈。",[
   C("咬牙跟上晨操",{"stats":{"VIT":2,"WIL":1},"health":-8,"scores":{"社團":14}},ap=1),
   C("偶爾請假補眠",{"health":8,"scores":{"社團":-6}}),
   C("晨操後大吃早餐",{"health":6,"scores":{"人際":12},"rel":{"友情":12}},money=-300,ap=1)],["體育類"]),
 # 醫學類
 PF("pf_med_clerk","醫院見習初體驗","🏥","第一次進醫院見習，跟著主治醫師查房，病人的一句謝謝讓你記很久。",[
   C("認真跟診做筆記",{"scores":{"學業":34,"職場力":22},"health":-12},ap=2,check=chk("INT"),fail={"scores":{"學業":12},"health":-10}),
   C("先觀察適應環境",{"scores":{"學業":18,"職場力":12}},ap=1),
   C("被醫院氣氛嚇到",{"health":-8,"stats":{"EMO":1}})],["醫學類"],years=[3,4]),
 PF("pf_med_anatomy","解剖學考試地獄","🦴","解剖學跑台考試，一百個構造要在一分鐘內寫出來，學長說這是醫學生的成年禮。",[
   C("泡實驗室背到半夜",{"scores":{"學業":38},"health":-16},ap=2,check=chk("INT","困難"),fail={"scores":{"學業":12},"health":-14}),
   C("組共筆互相考",{"scores":{"學業":26,"人際":14},"rel":{"友情":14}},ap=2),
   C("放棄治療佛系考",{"scores":{"學業":6},"health":6})],["醫學類"],years=[1,2]),
 PF("pf_med_volunteer","偏鄉醫療服務隊","🚑","寒暑假醫療服務隊去偏鄉義診，學長姐帶隊，學弟妹負責量血壓和衛教。",[
   C("參加醫療服務隊",{"scores":{"人際":26,"職場力":24,"社團":16},"health":-14},ap=2),
   C("幫忙籌備物資",{"scores":{"人際":14,"社團":10}},ap=1),
   C("假期想休息",{"health":10})],["醫學類"],months=[1,7,8]),
 PF("pf_med_shift","值班的夜晚","🌙","見習值夜班，半夜被叫起來看病人，隔天還有課，你靠咖啡撐著。",[
   C("撐完夜班認真學",{"scores":{"學業":28,"職場力":24},"health":-20},ap=2,check=chk("VIT","困難"),fail={"scores":{"學業":10},"health":-22}),
   C("跟同學換班",{"scores":{"人際":10},"health":6},ap=1),
   C("偷睡值班室",{"health":8,"scores":{"學業":-8}})],["醫學類"],years=[4]),
 PF("pf_med_healthtalk","社區衛教講座","🩺","學校派學生去社區做衛教講座，阿公阿嬤問題超多，還塞水果給你。",[
   C("認真準備衛教內容",{"scores":{"職場力":22,"人際":20,"學業":10}},ap=1),
   C("照投影片唸完",{"scores":{"職場力":10,"人際":10}},ap=1),
   C("推給同學去",{"health":6})],["醫學類"]),
 # 私立強勢
 PF("pf_pstrong_intern","知名企業實習爭奪","💼","知名企業暑期實習開放申請，學校歷屆錄取率不錯，但競爭者個個有備而來。",[
   C("全力準備面試",{"scores":{"職場力":36,"學業":10},"health":-10},ap=2,check=chk("CHA","困難"),fail={"scores":{"職場力":12},"health":-8}),
   C("先投中小企業練經驗",{"scores":{"職場力":20}},ap=1),
   C("暑假打工賺錢就好",{"scores":{"職場力":10}},money=6000,ap=1)],["私立強勢","強勢國立"],years=[3,4]),
 PF("pf_pstrong_english","全英文授課挑戰","🌐","這學期有門全英文授課的課，教授是外籍老師，報告也要全英文。",[
   C("硬著頭皮修下去",{"scores":{"學業":30,"職場力":18},"health":-10},ap=2,check=chk("INT"),fail={"scores":{"學業":10},"health":-8}),
   C("先修英文加強班",{"scores":{"學業":16,"職場力":10}},money=-4000,ap=1),
   C("退選保平安",{"health":6,"scores":{"學業":-6}})],["私立強勢","頂尖研究型"]),
 PF("pf_pstrong_case","商業個案競賽","📈","全國商業個案競賽報名，獎金豐厚，要組隊熬夜做簡報跟別校拚。",[
   C("組隊參賽拚獎金",{"scores":{"職場力":34,"人際":16,"學業":10},"health":-14},ap=2,check=chk("CHA","困難"),fail={"scores":{"職場力":12},"health":-10}),
   C("當觀眾學習",{"scores":{"職場力":12,"學業":8}},ap=1),
   C("沒興趣",{"health":6})],["私立強勢"],years=[2,3,4]),
 PF("pf_pstrong_network","校友人脈之夜","🤝","系上辦校友交流之夜，學長姐在各行各業，名片交換到手軟。",[
   C("主動認識校友",{"scores":{"職場力":26,"人際":22}},ap=1,check=chk("CHA"),fail={"scores":{"人際":8}}),
   C("跟同學吃吃喝喝",{"scores":{"人際":18},"rel":{"友情":18},"health":4},ap=1),
   C("社交太累先回家",{"health":8})],["私立強勢","一般私立"],years=[3,4]),
 # 一般私立：社交、玩樂、打工
 PF("pf_priv_party","系上夜唱團","🎤","同學揪夜唱，包廂訂好了，說不去就是不合群，明天還有早八。",[
   C("去！唱到天亮",{"scores":{"人際":30,"學業":-12},"rel":{"友情":30},"health":-16},money=-800,ap=1),
   C("去兩小時就先走",{"scores":{"人際":18,"學業":-4},"rel":{"友情":18},"health":-6},money=-500,ap=1),
   C("拒絕回家讀書",{"scores":{"學業":16},"health":6},ap=1)],["一般私立"]),
 PF("pf_priv_job","打工機會滿天飛","🧾","學校附近店家都在徵工讀生，時薪不錯，同學們人手一份打工。",[
   C("再多接一份打工",{"scores":{"職場力":22,"學業":-10},"health":-14},money=7000,ap=2),
   C("維持現有打工就好",{"scores":{"職場力":12}},money=3000,ap=1),
   C("專心課業不打工",{"scores":{"學業":18},"health":6},ap=1)],["一般私立"]),
 PF("pf_priv_club","社團活動超熱鬧","🎉","學校社團活動一個接一個，迎新、社遊、成果發表，行事曆全滿。",[
   C("全都參加玩好玩滿",{"scores":{"社團":32,"人際":24,"學業":-12},"health":-12},money=-1500,ap=2),
   C("挑喜歡的參加",{"scores":{"社團":18,"人際":16},"rel":{"友情":16}},money=-600,ap=1),
   C("顧課業少參加",{"scores":{"學業":16},"health":6},ap=1)],["一般私立"]),
 PF("pf_priv_trip","同學揪團出遊","🚌","同學揪三天兩夜小旅行，包棟民宿、烤肉、看海，費用分攤下來不便宜。",[
   C("跟團去玩",{"scores":{"人際":34,"學業":-8},"rel":{"友情":34},"health":6},money=-6000,ap=2),
   C("只去一天的行程",{"scores":{"人際":18},"rel":{"友情":18}},money=-2000,ap=1),
   C("省錢不去",{"health":6,"scores":{"學業":10}},ap=1)],["一般私立"]),
 PF("pf_priv_ktv","生日派對連環揪","🎂","這學期同學一個接一個生日，慶生聚餐、KTV、送禮，錢包大失血。",[
   C("每場都到送禮到齊",{"scores":{"人際":32},"rel":{"友情":32},"health":-8},money=-4500,ap=1),
   C("挑交情好的去",{"scores":{"人際":18},"rel":{"友情":18}},money=-1500,ap=1),
   C("訊息祝福就好",{"scores":{"人際":6},"health":6})],["一般私立"]),
 PF("pf_priv_biz","校園小生意","🛍️","同學在宿舍賣零食、代購、接美甲，賺得比打工還多，問你要不要入夥。",[
   C("入夥一起做生意",{"scores":{"職場力":28,"人際":14,"學業":-8},"health":-8},money=5000,ap=2,check=chk("LUK"),fail={"scores":{"職場力":8},"health":-8}),
   C("小額投資就好",{"scores":{"職場力":12}},money=2000,ap=1),
   C("專心讀書婉拒",{"scores":{"學業":16}},ap=1)],["一般私立"],years=[2,3,4]),
 # 宗教人文
 PF("pf_religion_retreat","靜修營的邀請","🕯️","學校辦週末靜修營，關手機、冥想、寫日記，學長說去完人生都不一樣了。",[
   C("參加靜修沉澱自己",{"health":18,"stats":{"EMO":2},"scores":{"人際":10}},ap=1),
   C("半天體驗就好",{"health":10,"stats":{"EMO":1}},ap=1),
   C("沒手機活不下去",{"health":4})],["宗教人文"]),
 PF("pf_religion_volunteer","服務學習課程","🤲","服務學習必修要去社福機構服務，陪長輩聊天、幫忙整理物資。",[
   C("認真投入服務",{"scores":{"人際":26,"社團":14,"職場力":12},"health":-6},ap=1),
   C("把時數做完就好",{"scores":{"人際":12}},ap=1),
   C("能混就混",{"scores":{"學業":-6},"health":4})],["宗教人文","教育類"]),
 PF("pf_religion_philosophy","人生哲學課的衝擊","💭","通識哲學課討論「人生的意義」，你下課後坐在湖邊想了很久。",[
   C("認真寫反思報告",{"scores":{"學業":24},"stats":{"EMO":2},"health":4},ap=1),
   C("跟同學討論到半夜",{"scores":{"人際":18,"學業":12},"rel":{"友情":18},"health":-6},ap=1),
   C("想太多頭好痛",{"health":-4})],["宗教人文"]),
 PF("pf_religion_festival","校慶園遊會義賣","🎪","校慶園遊會系上擺義賣攤，收入捐給公益團體，要輪班顧攤。",[
   C("顧攤一整天",{"scores":{"社團":24,"人際":22},"health":-10},ap=2),
   C("顧半天就好",{"scores":{"社團":14,"人際":14}},ap=1),
   C("去逛別的攤",{"scores":{"人際":12},"health":4},money=-500,ap=1)],["宗教人文","一般國立"]),
]


# V4.8 年級節奏＋家人/感情/旅遊/生涯/畢業事件
def CAT(id,title,icon,desc,choices,cat,**kw):
    return E(id,title,icon,desc,choices,cat=cat,**kw)
events += [
 # 大一生活適應
 CAT("cat_adapt_homesick","想家的夜晚","🌙","開學一個月，宿舍熄燈後你盯著天花板，突然很想家，想念媽媽煮的菜。",[
   C("打電話回家聊聊",{"rel":{"家人":24},"health":8},ap=1),
   C("和室友吃宵夜排解",{"scores":{"人際":18},"rel":{"友情":18},"health":4},money=-400,ap=1),
   C("把自己埋進課業",{"scores":{"學業":16},"health":-6},ap=1)],"adapt",years=[1]),
 CAT("cat_adapt_laundry","第一次自己洗衣服","🧺","你把白色衣服和深色衣服一起丟進洗衣機，洗完得到一堆粉紅色衣服。",[
   C("學乖分開洗，順便學做家事",{"stats":{"WIL":1},"health":4},money=-600,ap=1),
   C("打電話問媽媽怎麼辦",{"rel":{"家人":16},"health":4},ap=1),
   C("粉紅色也很好看",{"scores":{"人際":10},"stats":{"APP":1}})],"adapt",years=[1]),
 CAT("cat_adapt_budget","月底只剩三百塊","🍞","第一次自己管錢，月底戶頭剩三百塊，你看著便利商店的友善食光發呆。",[
   C("向爸媽求救匯款",{"rel":{"家人":-10}},money=3000),
   C("吃土撐到下個月",{"health":-14,"stats":{"WIL":1}}),
   C("找短期打工救急",{"scores":{"職場力":14},"health":-10},money=3500,ap=2)],"adapt",years=[1,2]),
 CAT("cat_adapt_roommate","室友生活習慣大不同","🛏️","室友凌晨打遊戲大呼小叫，你早上八點有課，忍了兩週快爆炸。",[
   C("好好溝通訂公約",{"scores":{"人際":20},"rel":{"友情":16}},ap=1,check=chk("CHA"),fail={"health":-10}),
   C("買耳塞眼罩硬撐",{"health":-8},money=-500),
   C("申請換宿舍",{"health":-6,"scores":{"學業":-6}},ap=1)],"adapt",years=[1,2]),
 CAT("cat_adapt_lost","在校園裡迷路","🗺️","學校太大，你找教室找到遲到二十分鐘，教授在台上看著你走進來。",[
   C("課後去把校園摸熟",{"scores":{"學業":12},"health":4},ap=1),
   C("跟同學要校園地圖攻略",{"scores":{"人際":14},"rel":{"友情":14}},ap=1),
   C("遲到就遲到吧",{"scores":{"學業":-8}})],"adapt",years=[1]),
 # 社團：大一大二參與迎新
 CAT("cat_club_welcome","迎新茶會","🍵","社團迎新茶會，學長姐熱情招呼，說加入社團大學生活才完整。",[
   C("加入社團試試看",{"scores":{"社團":26,"人際":16},"rel":{"友情":16}},money=-500,ap=1),
   C("先觀望一學期",{"scores":{"人際":10},"rel":{"友情":10}},ap=1),
   C("專心課業不加社團",{"scores":{"學業":14}},ap=1)],"club_join",years=[1,2],months=[9,10,2,3]),
 CAT("cat_club_try","社團體驗課","🎸","社團開放體驗課，吉他、熱舞、桌遊、攝影……你被拉去試了一輪。",[
   C("找到有興趣的加入",{"scores":{"社團":24,"人際":14},"rel":{"友情":14}},ap=1),
   C("體驗完就好",{"scores":{"人際":12},"health":4},ap=1),
   C("回家休息",{"health":8})],"club_join",years=[1,2]),
 # 社團：大二大三經營幹部
 CAT("cat_club_leader","被推舉當社長","👑","學長姐畢業，社團幹部改選，大家看著你：「社長就你了。」",[
   C("接下社長扛起社團",{"scores":{"社團":40,"人際":20,"職場力":18,"學業":-10},"health":-14},ap=2,check=chk("CHA","困難"),fail={"scores":{"社團":14},"health":-12}),
   C("當副社長輔助",{"scores":{"社團":24,"職場力":12},"health":-8},ap=1),
   C("婉拒專心課業",{"scores":{"學業":16},"health":6},ap=1)],"club_run",years=[2,3]),
 CAT("cat_club_event","辦大型社團活動","🎪","社團要辦全校性活動，場地、經費、宣傳、人力全要你統籌，活動前一週天天開會到半夜。",[
   C("全力辦好活動",{"scores":{"社團":38,"職場力":22,"人際":16,"學業":-8},"health":-16},money=-3000,ap=2,check=chk("WIL","困難"),fail={"scores":{"社團":12},"health":-14}),
   C("縮小規模穩穩辦",{"scores":{"社團":20,"職場力":12},"health":-8},money=-1000,ap=1),
   C("交給學弟妹練兵",{"scores":{"社團":12,"人際":10},"health":4},ap=1)],"club_run",years=[2,3]),
 CAT("cat_club_fund","社團經費危機","💸","社團帳戶見底，下學期活動經費沒著落，幹部們愁眉苦臉。",[
   C("寫企劃向學校申請補助",{"scores":{"社團":26,"職場力":16}},ap=1,check=chk("INT"),fail={"scores":{"社團":8},"health":-6}),
   C("辦義賣籌經費",{"scores":{"社團":20,"人際":14}},money=2500,ap=2),
   C("幹部自掏腰包",{"scores":{"社團":16}},money=-3000)],"club_run",years=[2,3]),
 CAT("cat_club_handover","社團傳承交接","🔑","要把社團交給學弟妹了，你整理了一整晚的交接資料，有點捨不得。",[
   C("認真交接帶新人",{"scores":{"社團":26,"人際":18,"職場力":12},"health":-8},ap=1),
   C("簡單交接就好",{"scores":{"社團":12},"health":4},ap=1),
   C("捨不得退社再留一年",{"scores":{"社團":18,"學業":-8},"health":-8},ap=1)],"club_run",years=[3,4]),
 # 課業：專題分組（大三大四）
 CAT("cat_proj_team","畢業專題組隊","🧩","畢業專題開始組隊，找誰當組員決定你未來一年的幸福指數。",[
   C("找可靠的同學組隊",{"scores":{"學業":30,"人際":14},"rel":{"友情":14}},ap=1,check=chk("CHA"),fail={"scores":{"學業":10},"health":-6}),
   C("跟朋友一組開心就好",{"scores":{"人際":20,"學業":12},"rel":{"友情":20}},ap=1),
   C("自己一個人做",{"scores":{"學業":18},"health":-12},ap=2)],"project",years=[3,4]),
 CAT("cat_proj_report","分組報告修羅場","📊","分組報告明天要交，組員的進度還停留在「我晚點傳」，你盯著訊息已讀不回。",[
   C("自己扛起來做完",{"scores":{"學業":32,"人際":-10},"health":-16},ap=2),
   C("開會把工作重新分配",{"scores":{"學業":22,"人際":10}},ap=1,check=chk("CHA"),fail={"scores":{"學業":8},"health":-10}),
   C("跟教授反映組員問題",{"scores":{"學業":14,"人際":-14},"health":-6},ap=1)],"project",years=[2,3,4]),
 CAT("cat_proj_defense","專題發表日","🎤","專題發表當天，台下坐著三位教授，你的簡報在最後一刻還在改。",[
   C("自信上台發表",{"scores":{"學業":36,"職場力":18},"health":-10},ap=1,check=chk("CHA","困難"),fail={"scores":{"學業":12},"health":-12}),
   C("照稿念完求穩",{"scores":{"學業":20},"health":-6},ap=1),
   C("讓組員上台自己躲後面",{"scores":{"學業":10,"人際":-8}})],"project",years=[3,4]),
 # 生涯規劃（大三大四）
 CAT("cat_career_grad","考研究所還是就業","🤔","大三了，身邊同學一半準備研究所、一半投實習，你站在十字路口。",[
   C("報名研究所補習班",{"scores":{"學業":30,"職場力":10},"health":-12},money=-15000,ap=2),
   C("投履歷找實習",{"scores":{"職場力":30,"學業":-6},"health":-8},ap=2,check=chk("CHA"),fail={"scores":{"職場力":10},"health":-8}),
   C("先想清楚再決定",{"health":8,"stats":{"EMO":1}})],"career",years=[3,4]),
 CAT("cat_career_military","兵役問題","🪖","畢業後要當兵，役期、兵種、替代役……學長們的經驗談聽得你心慌慌。",[
   C("研究替代役與專長申請",{"scores":{"職場力":16,"學業":8}},ap=1),
   C("先考研究所延畢緩徵",{"scores":{"學業":24},"health":-8},ap=2),
   C("船到橋頭自然直",{"health":6})],"career",years=[3,4]),
 CAT("cat_career_abroad","出國深造計畫","🌍","你想申請國外研究所，語言考試、推薦信、讀書計畫，每一樣都是硬仗。",[
   C("全力準備申請",{"scores":{"學業":34,"職場力":20},"health":-14},money=-8000,ap=2,check=chk("INT","困難"),fail={"scores":{"學業":12},"health":-12}),
   C("先考語言檢定再說",{"scores":{"學業":18,"職場力":10}},money=-6000,ap=1),
   C("留在國內發展",{"scores":{"職場力":14},"health":6},ap=1)],"career",years=[3,4]),
 CAT("cat_career_jobfair","校園徵才博覽會","🏢","校園徵才博覽會，企業攤位排滿操場，你拿著履歷手心冒汗。",[
   C("主動投遞面試",{"scores":{"職場力":34,"人際":10},"health":-8},ap=2,check=chk("CHA"),fail={"scores":{"職場力":12},"health":-8}),
   C("逛逛收集資訊",{"scores":{"職場力":16}},ap=1),
   C("畢業再找工作",{"health":6})],"career",years=[3,4]),
 CAT("cat_career_intern","實習轉正機會","💼","實習主管暗示畢業後可以轉正，但工作內容跟你的興趣不太一樣。",[
   C("接受轉正求穩定",{"scores":{"職場力":36,"人際":10},"health":-8},money=8000,ap=1),
   C("婉拒追尋興趣",{"scores":{"職場力":14},"stats":{"EMO":1},"health":4},ap=1),
   C("先實習完再決定",{"scores":{"職場力":22}},money=5000,ap=1)],"career",years=[4]),
 # 畢業相關（大四）
 CAT("cat_grad_photo","拍畢業照","📸","全班拍畢業照，學士服穿起來有點大，大家在校門口笑成一團。",[
   C("認真拍好拍滿買紀念冊",{"scores":{"人際":28},"rel":{"友情":28},"health":6},money=-2500,ap=1),
   C("拍完就走",{"scores":{"人際":14},"rel":{"友情":14}},ap=1),
   C("翹掉畢業照",{"scores":{"學業":10},"rel":{"友情":-10}},ap=1)],"grad",years=[4],months=[3,4,5,6]),
 CAT("cat_grad_dinner","謝師宴籌備","🍽️","謝師宴要訂餐廳、做影片、準備感謝詞，班代忙到焦頭爛額找你幫忙。",[
   C("幫忙籌備謝師宴",{"scores":{"人際":26,"社團":16,"職場力":12},"health":-10},money=-1500,ap=2),
   C("出席就好",{"scores":{"人際":16},"rel":{"友情":16},"health":4},money=-1200,ap=1),
   C("不參加省錢",{"health":6,"rel":{"友情":-8}})],"grad",years=[4],months=[5,6]),
 CAT("cat_grad_ball","畢業舞會","💃","畢業舞會門票開賣，這是大學最後一場派對，大家都在找舞伴。",[
   C("盛裝參加舞會",{"scores":{"人際":30,"社團":14},"rel":{"友情":24,"愛情":14},"health":4},money=-2000,ap=1),
   C("跟朋友去玩就好",{"scores":{"人際":20},"rel":{"友情":20}},money=-1200,ap=1),
   C("在家準備畢業考",{"scores":{"學業":18},"health":4},ap=1)],"grad",years=[4],months=[5,6]),
 CAT("cat_grad_trip","畢旅去哪吵翻天","🧳","畢旅要去哪吵了三個月，出國還是國內、預算多少，群組訊息爆炸。",[
   C("出國畢旅玩大的",{"scores":{"人際":36,"學業":-10},"rel":{"友情":36},"health":8},money=-18000,ap=2),
   C("國內小旅行就好",{"scores":{"人際":24},"rel":{"友情":24},"health":6},money=-6000,ap=1),
   C("不去畢旅省錢",{"health":6,"rel":{"友情":-12}})],"grad",years=[4]),
 CAT("cat_grad_ceremony","畢業典禮彩排","🎓","畢業典禮彩排，撥穗、致詞、丟學士帽，你突然意識到真的要畢業了。",[
   C("邀爸媽來參加典禮",{"rel":{"家人":30},"scores":{"人際":16},"health":8},ap=1),
   C("跟同學約好一起丟帽子",{"scores":{"人際":20},"rel":{"友情":20},"health":6},ap=1),
   C("低調參加就好",{"health":6})],"grad",years=[4],months=[6]),
 CAT("cat_grad_thesis","畢業論文最後衝刺","📑","論文截止日倒數，指導教授的修改意見一封接一封，你的肝在哀嚎。",[
   C("熬夜改完論文",{"scores":{"學業":38},"health":-18},ap=2,check=chk("WIL","困難"),fail={"scores":{"學業":12},"health":-16}),
   C("跟教授溝通延期",{"scores":{"學業":20,"人際":8},"health":-8},ap=1),
   C("交出初稿賭一把",{"scores":{"學業":8},"health":4},check=chk("LUK","困難"),fail={"scores":{"學業":-12},"health":-10})],"grad",years=[4]),
 # 家人事件
 CAT("cat_family_call","爸媽的關心電話","📞","媽媽打來問你吃飽沒、錢夠不夠用、什麼時候回家，聊了半小時還捨不得掛。",[
   C("耐心陪爸媽聊天",{"rel":{"家人":26},"health":8},ap=1),
   C("匆匆掛掉去忙",{"rel":{"家人":-8},"scores":{"學業":10}},ap=1),
   C("順便撒嬌要生活費",{"rel":{"家人":10}},money=3000)],"family"),
 CAT("cat_family_fight","和家裡吵架","💢","你跟爸媽為了未來方向大吵一架，電話那頭沉默了很久。",[
   C("冷靜下來好好溝通",{"rel":{"家人":20},"stats":{"EMO":1},"health":-6},ap=1,check=chk("EMO"),fail={"rel":{"家人":-16},"health":-12}),
   C("冷戰幾天不聯絡",{"rel":{"家人":-18},"health":-10}),
   C("寫訊息道歉",{"rel":{"家人":14},"health":4},ap=1)],"family"),
 CAT("cat_family_visit","爸媽突襲探望","🚗","爸媽突然說要來學校看你，宿舍亂成一團，你趕緊收拾。",[
   C("帶爸媽逛校園吃飯",{"rel":{"家人":30},"scores":{"人際":12},"health":6},money=-1000,ap=1),
   C("匆匆見面就送他們走",{"rel":{"家人":10},"health":-4},ap=1),
   C("藉口忙碌婉拒",{"rel":{"家人":-14},"scores":{"學業":12}},ap=1)],"family"),
 CAT("cat_family_home","週末回家一趟","🏠","好久沒回家了，媽媽說煮了你愛吃的菜，問你這週末回不回去。",[
   C("回家陪家人",{"rel":{"家人":30},"health":12},money=-1200,ap=1),
   C("留在學校讀書",{"scores":{"學業":18},"rel":{"家人":-8}},ap=1),
   C("跟朋友出去玩",{"scores":{"人際":20},"rel":{"友情":20,"家人":-10}},money=-1000,ap=1)],"family"),
 CAT("cat_family_sibling","弟妹的升學煩惱","👧","弟弟／妹妹要考大學了，打來問你選校選系的意見，爸媽也在旁邊聽。",[
   C("認真分享經驗給建議",{"rel":{"家人":24},"scores":{"人際":12}},ap=1),
   C("叫他自己想清楚",{"rel":{"家人":-6},"health":4}),
   C("約全家一起討論",{"rel":{"家人":28},"health":6},ap=1)],"family",years=[2,3,4]),
 CAT("cat_family_money","家裡經濟壓力","💰","爸媽委婉地說家裡最近比較緊，下學期生活費可能要減少。",[
   C("主動說我可以打工分擔",{"rel":{"家人":22},"scores":{"職場力":16},"health":-8},ap=1),
   C("省吃儉用調整預算",{"stats":{"WIL":1},"health":-6},ap=1),
   C("心情低落不知所措",{"health":-12,"rel":{"家人":-6}})],"family"),
 CAT("cat_family_health","家人身體不舒服","🏥","媽媽說爸爸最近身體不太舒服，已經去看醫生了，叫你不要擔心。",[
   C("立刻請假回家探望",{"rel":{"家人":32},"scores":{"學業":-12},"health":-8},money=-1500,ap=2),
   C("每天打電話關心",{"rel":{"家人":22},"health":-4},ap=1),
   C("相信沒事專心課業",{"scores":{"學業":14},"rel":{"家人":-12},"health":-8},ap=1)],"family"),
 CAT("cat_family_expect","爸媽的期望壓力","🎯","爸媽逢人就說你以後要考公職／當醫生／進大公司，你壓力山大。",[
   C("跟爸媽談你的想法",{"rel":{"家人":16},"stats":{"EMO":1},"health":-6},ap=1,check=chk("CHA"),fail={"rel":{"家人":-14},"health":-12}),
   C("默默承受拚給他們看",{"scores":{"學業":22},"health":-14},ap=2),
   C("左耳進右耳出",{"health":6,"rel":{"家人":-8}})],"family"),
 # 感情事件
 CAT("cat_love_meet","通識課的心動","💗","通識課分組，你跟一個人聊得特別投機，下課後他加了你的聯絡方式。",[
   C("主動約他喝咖啡",{"rel":{"愛情":28},"scores":{"人際":16},"health":4},money=-500,ap=1,check=chk("CHA"),fail={"health":-8}),
   C("慢慢認識當朋友",{"rel":{"愛情":14,"友情":14},"scores":{"人際":12}},ap=1),
   C("專心課業不發展",{"scores":{"學業":14},"health":4},ap=1)],"love"),
 CAT("cat_love_confess","告白的時刻","💌","你喜歡他很久了，朋友慫恿你告白，說再不說就被別人追走了。",[
   C("鼓起勇氣告白",{"rel":{"愛情":36},"scores":{"人際":14},"health":4},ap=1,check=chk("CHA","困難"),fail={"health":-18,"rel":{"愛情":-10}}),
   C("繼續默默喜歡",{"health":-6,"scores":{"學業":8}}),
   C("先當朋友再觀察",{"rel":{"愛情":12,"友情":12},"scores":{"人際":10}},ap=1)],"love"),
 CAT("cat_love_date","約會日","🌹","週末約會，你精心安排了行程，錢包和心跳一起加速。",[
   C("精心安排浪漫約會",{"rel":{"愛情":32},"scores":{"人際":14},"health":6},money=-2500,ap=1),
   C("簡單吃飯散步",{"rel":{"愛情":20},"health":6},money=-800,ap=1),
   C("取消約會去讀書",{"scores":{"學業":18},"rel":{"愛情":-16}},ap=1)],"love"),
 CAT("cat_love_fight","和伴侶吵架","⚡","你跟伴侶為了小事大吵，冷戰三天，訊息停在「隨便你」。",[
   C("主動溝通和好",{"rel":{"愛情":22},"stats":{"EMO":1},"health":-6},ap=1,check=chk("EMO"),fail={"rel":{"愛情":-20},"health":-14}),
   C("冷戰到底看誰先低頭",{"rel":{"愛情":-22},"health":-12}),
   C("找朋友訴苦",{"rel":{"友情":16,"愛情":-8},"health":4},ap=1)],"love"),
 CAT("cat_love_breakup","他說我們不適合","💔","他說「我們不適合」，你站在路邊，腦袋一片空白。",[
   C("好好道別祝福彼此",{"stats":{"EMO":2},"health":-14,"rel":{"愛情":-20}},ap=1),
   C("找朋友陪你大哭一場",{"rel":{"友情":24},"health":-10},money=-800,ap=1),
   C("用課業麻痺自己",{"scores":{"學業":20},"health":-16},ap=2)],"love"),
 CAT("cat_love_longdistance","遠距離的考驗","📱","伴侶在別的城市讀書，視訊變成日常，你們開始為小事吵架。",[
   C("搭車去找他",{"rel":{"愛情":30},"scores":{"學業":-8},"health":-8},money=-2000,ap=2),
   C("約定固定視訊時間",{"rel":{"愛情":18},"health":4},ap=1),
   C("漸漸淡了就放手",{"rel":{"愛情":-18},"health":-10})],"love"),
 CAT("cat_love_anniversary","交往紀念日","🎁","交往一週年快到了，你想準備驚喜，但最近忙到忘記訂餐廳。",[
   C("精心準備驚喜禮物",{"rel":{"愛情":34},"health":6},money=-3000,ap=1),
   C("手寫卡片加小禮物",{"rel":{"愛情":24},"health":6},money=-800,ap=1),
   C("忙到忘記被唸一頓",{"rel":{"愛情":-18},"health":-8})],"love"),
 CAT("cat_love_single","單身也很好","🌈","情人節宿舍只剩你一個人，你決定好好犒賞自己。",[
   C("買好吃的追劇放鬆",{"health":14,"stats":{"EMO":1}},money=-800,ap=1),
   C("跟單身朋友聚會",{"scores":{"人際":22},"rel":{"友情":22},"health":6},money=-1000,ap=1),
   C("去圖書館讀書",{"scores":{"學業":18},"health":4},ap=1)],"love",months=[2,11]),
 # 旅遊事件
 CAT("cat_travel_daytrip","一日小旅行","🚆","週末天氣超好，朋友揪去鄰近城市一日遊，說走就走。",[
   C("說走就走去旅行",{"scores":{"人際":26},"rel":{"友情":26},"health":10},money=-2500,ap=2),
   C("半天近郊走走",{"scores":{"人際":16},"health":8},money=-1000,ap=1),
   C("留在宿舍休息",{"health":10,"scores":{"學業":8}},ap=1)],"travel"),
 CAT("cat_travel_class","班遊出發","🚌","系上辦班遊，遊覽車上唱歌、烤肉、看海，這是大學最快樂的回憶之一。",[
   C("參加班遊玩好玩滿",{"scores":{"人際":34,"社團":12},"rel":{"友情":34},"health":8},money=-3500,ap=2),
   C("參加但早點休息",{"scores":{"人際":20},"rel":{"友情":20},"health":6},money=-3500,ap=1),
   C("不去省錢讀書",{"scores":{"學業":16},"rel":{"友情":-10}},ap=1)],"travel"),
 CAT("cat_travel_club","社團出遊","🏕️","社團辦兩天一夜出遊，幹部要帶隊、訂房、排行程。",[
   C("參加社團出遊",{"scores":{"社團":28,"人際":24},"rel":{"友情":24},"health":6},money=-3000,ap=2),
   C("幫忙籌備但不去",{"scores":{"社團":16,"職場力":10}},ap=1),
   C("不參加",{"health":8})],"travel",years=[1,2,3]),
 CAT("cat_travel_spring","春遊賞花","🌸","春天到了，校園櫻花／杜鵑開滿，同學約去野餐拍照。",[
   C("野餐賞花拍照",{"scores":{"人際":22},"rel":{"友情":22},"health":10},money=-600,ap=1),
   C("自己散步賞花",{"health":12,"stats":{"EMO":1}},ap=1),
   C("花粉過敏躲室內",{"scores":{"學業":12},"health":4},ap=1)],"travel",months=[3,4]),
 CAT("cat_travel_solo","一個人的旅行","🎒","你想試試獨自旅行，訂了車票和青旅，背著背包就出發。",[
   C("獨旅三天探索自己",{"health":14,"stats":{"EMO":2,"WIL":1},"scores":{"人際":10}},money=-6000,ap=2),
   C("獨自一日遊就好",{"health":10,"stats":{"EMO":1}},money=-2000,ap=1),
   C("想想還是算了",{"health":6})],"travel",years=[2,3,4]),
 CAT("cat_travel_island","離島之旅","🏝️","同學揪去澎湖／綠島／小琉球，浮潛、騎車環島、吃海鮮。",[
   C("衝了！離島之旅",{"scores":{"人際":34},"rel":{"友情":34},"health":8},money=-9000,ap=2),
   C("預算不夠改本島海邊",{"scores":{"人際":20},"rel":{"友情":20},"health":8},money=-2500,ap=1),
   C("不去打工賺錢",{"scores":{"職場力":14}},money=4000,ap=1)],"travel",months=[6,7,8,9]),
 CAT("cat_travel_backpack","暑假背包客計畫","🗺️","暑假想去東南亞／日本背包旅行，你開始存錢做功課。",[
   C("存錢規劃出國旅行",{"scores":{"人際":20,"職場力":12},"health":10},money=-15000,ap=2),
   C("國內環島就好",{"scores":{"人際":18},"health":10},money=-7000,ap=2),
   C("暑假打工實習比較實際",{"scores":{"職場力":24},"health":-8},money=8000,ap=2)],"travel",months=[6,7,8]),
]


# V4.9 情侶專屬事件（交往中才出現：額外花費，但有戀愛分）
events += [
 CAT("cat_couple_gift","伴侶生日驚喜","🎂","伴侶生日快到了，你想準備驚喜，但最近手頭有點緊。",[
   C("買禮物訂餐廳慶祝",{"rel":{"愛情":36},"health":6},money=-4000,ap=1),
   C("手作禮物加卡片",{"rel":{"愛情":26},"health":6},money=-1000,ap=1),
   C("忙到忘記，補請一杯飲料",{"rel":{"愛情":-16},"health":-6},money=-200)],"love",requires="partner"),
 CAT("cat_couple_trip","情侶小旅行","💑","你們計畫週末去溫泉小旅行，訂房、車票、餐廳，樣樣要錢。",[
   C("溫泉旅行好好放鬆",{"rel":{"愛情":38},"health":12,"scores":{"學業":-8}},money=-9000,ap=2),
   C("近郊一日約會",{"rel":{"愛情":24},"health":8},money=-3000,ap=1),
   C("取消旅行省錢讀書",{"scores":{"學業":18},"rel":{"愛情":-18}},ap=1)],"love",requires="partner"),
 CAT("cat_couple_study","一起讀書的夜晚","📖","期末考前你們約在圖書館一起讀書，互相考對方，累了就買宵夜。",[
   C("一起拚期末",{"scores":{"學業":26},"rel":{"愛情":20},"health":-8},money=-600,ap=2),
   C("讀一小時就去吃宵夜",{"scores":{"學業":10},"rel":{"愛情":22},"health":4},money=-800,ap=1),
   C("各自讀書效率比較高",{"scores":{"學業":20},"rel":{"愛情":-8}},ap=1)],"love",requires="partner",months=[1,6,11,4]),
 CAT("cat_couple_meetfamily","見伴侶的爸媽","🍽️","伴侶說爸媽想見你，約了週末吃飯，你緊張到失眠。",[
   C("帶伴手禮認真應對",{"rel":{"愛情":32,"家人":10},"scores":{"人際":16},"health":-6},money=-2000,ap=1,check=chk("CHA"),fail={"rel":{"愛情":-10},"health":-10}),
   C("輕鬆吃飯做自己",{"rel":{"愛情":20},"health":4},money=-800,ap=1),
   C("藉口忙碌延期",{"rel":{"愛情":-18},"health":-6})],"love",requires="partner",years=[3,4]),
 CAT("cat_couple_expense","約會開銷檢討","🧾","月底結算發現約會花費驚人，你們決定談談怎麼分攤。",[
   C("坦誠溝通 AA 制",{"rel":{"愛情":18},"stats":{"EMO":1}},ap=1,check=chk("EMO"),fail={"rel":{"愛情":-14},"health":-8}),
   C("繼續全包維持面子",{"rel":{"愛情":14},"health":-6},money=-3000),
   C("減少約會次數",{"rel":{"愛情":-12},"health":4})],"love",requires="partner"),
]

# 健康不再是目標分：把所有事件的 scores.健康 轉成 HP 增減（正值減半、負值全額，提高難度）
def _hp_transform(effects):
    if not effects: return effects
    scores = effects.get("scores") or {}
    if "健康" in scores:
        v = scores.pop("健康")
        effects["health"] = effects.get("health", 0) + (max(2, v // 2) if v > 0 else v)
        if not scores: effects.pop("scores", None)
    return effects
for _ev in events:
    for _ch in _ev["choices"]:
        _hp_transform(_ch.get("effects"))
        _hp_transform(_ch.get("failEffects"))

# V3 難度：收益縮水、成本上升、檢定失敗懲罰化（賭博不再划算）
import math
for _ev in events:
    for _ch in _ev["choices"]:
        if _ch.get("money",0) > 0: _ch["money"] = int(_ch["money"]*0.75)
        elif _ch.get("money",0) < 0: _ch["money"] = -int(round(-_ch["money"]*1.4/100)*100)
        _eff = _ch.get("effects") or {}
        for _k,_v in list((_eff.get("scores") or {}).items()):
            if _v > 0: _eff["scores"][_k] = max(1, round(_v*0.75))
        if _eff.get("health",0) > 0: _eff["health"] = max(1, round(_eff["health"]*0.85))
        # V5.0 平衡：事件扣 HP 全面調輕（真人試玩健康歸零失敗率八成以上）
        if _eff.get("health",0) < 0:
            _f = 0.7 if _ev["type"] == "crisis" else 0.45 if _ev["id"].startswith("v4_") else 0.6
            _eff["health"] = -max(1, round(-_eff["health"]*_f))
        if _ch.get("check"):
            _fail = _ch.get("failEffects") or {}
            for _k,_v in list((_fail.get("scores") or {}).items()):
                _fail["scores"][_k] = -math.ceil(_v*0.6) if _v > 0 else round(_v*1.2)
            for _k,_v in list((_fail.get("rel") or {}).items()):
                if _v > 0: _fail["rel"][_k] = -math.ceil(_v*0.6)
            for _k,_v in list((_fail.get("stats") or {}).items()):
                if _v > 0: _fail["stats"][_k] = -1
            _fail["health"] = -max(1, round(-min(_fail.get("health",0),0)*0.6)) - 3  # V5.0 失敗額外 HP 調輕
            _ch["failEffects"] = _fail
# V4.3 檢定獎懲加入個人屬性：成功鍛鍊該屬性（困難以上 +2），困難以上失敗挫折使該屬性 -1
for _ev in events:
    for _ch in _ev["choices"]:
        if not _ch.get("check"): continue
        _stat = _ch["check"]["stat"]; _hard = _ch["check"]["difficulty"] in ("困難","非常困難","特殊挑戰")
        _eff = _ch.setdefault("effects", {}); _st = _eff.setdefault("stats", {})
        _st[_stat] = max(_st.get(_stat, 0), 2 if _hard else 1)
        if _hard:
            _fst = _ch.setdefault("failEffects", {}).setdefault("stats", {})
            if _stat not in _fst: _fst[_stat] = -1
data = {"config":config,"locations":locations,"universities":universities,"departments":departments,
        "personalities":personalities,"families":families,"jobs":jobs,"names":names,"events":events,"endings":endings}
(ROOT/"data").mkdir(exist_ok=True); (ROOT/"js").mkdir(exist_ok=True)
files = {"config.json":config,"locations.json":locations,"universities.json":universities,
 "departments.json":departments,"personalities.json":personalities,"families.json":families,
 "jobs.json":jobs,"events.json":events,"endings.json":endings}
for fn,obj in files.items():
    (ROOT/"data"/fn).write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding="utf-8")
(ROOT/"js"/"data.js").write_text(
 "// Embedded fallback data (generated by tools/build_data.py). The game first tries data/*.json via fetch,\n"
 "// and falls back to this copy so index.html also works by double-click (file://).\n"
 "window.ULS_DATA = "+json.dumps(data,ensure_ascii=False)+";\n",encoding="utf-8")
print(f"events={len(events)} universities={len(universities)} locations={len(locations)}")
