"""Python 3.9+。仅读取本次快照，输出证据表到指定目录，离线执行。"""
from pathlib import Path
from collections import Counter
from datetime import date, timedelta
import sys, csv
D = Path(__file__).resolve().parent
E = D / "实跑记录/reelfork/20261222T084659Z" / "raw"
O = Path(sys.argv[1]) if len(sys.argv)>1 else D / "离线复算"
O.mkdir(parents=True, exist_ok=True)
def load(name):
    with (E / name).open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f))
def write(name, header, rows):
    with (O / (name+".csv")).open("w",encoding="utf-8-sig",newline="") as f:
        w = csv.writer(f)
        w.writerow(header.split())
        w.writerows(rows)
s = [r for r in load('作品核查579页.csv') if r['前370页']=='1']
a = load('中国区iOS评论计数.csv')
assert len(s)==len(set(x['原页'] for x in s))==370
assert [int(x['地图行号']) for x in s]==list(range(1,371))
assert len(a)==len(set(x['评论ID'] for x in a))==67
for x in s:
    x["d"]=x['日期_东八区'][5:]
    x["i"]=x['作者主页ID']
    assert x["i"]
assert s[-1]['d']=='10-13' and all(r['d']<='10-12' for r in s[:367])
s = sorted([x for x in s if x["d"]<="10-12"],key=lambda x:x['日期_东八区'])
assert len(s)==367
first={}
for x in s: first.setdefault(x["i"],x["d"])
def div(l,r):
    z=[x for x in s if l<=x["d"]<=r]
    c=Counter(x["i"] for x in z)
    count=Counter(x["形式"] for x in z)
    top,n=c.most_common(1)[0] if c else ("",0)
    return [l,r,len(z),len(c),sum(first[i]>=l for i in c),sum(first[i]<l for i in c),next((x["显示名"] for x in z if x["i"]==top),""),n,len(z)-n, count["剧集"],count["互动剧"],sum(1 for i in c if first[i]<="09-06")]
h="起日 止日 作品页 发布主页 本期首次可见主页 此前有作品主页 页数最多的账号 该账号页数 剔除该期第一名后页数 剧集页 互动剧页 其中截至0906已见主页"
periods=[('03-31','05-31'),('06-01','09-06'),('03-31','09-06'),('09-07','09-30'),('09-24','09-26'),('09-27','09-29'),('09-30','10-02'),('10-03','10-05'),('10-06','10-08'),('10-09','10-11'),('10-01','10-12')]
out=[div(*p) for p in periods]
for row in out: print(*row)
write("窗口对照",h,out)
def md(d):return d.strftime("%m-%d")
days=[date(2026,9,1)+timedelta(days=i) for i in range(42)]
write("每日供给",h,[div(md(d),md(d)) for d in days])
roll=[div(md(d),md(d+timedelta(days=2))) for d in days[:-2]]
write("滚动三日",h,roll)
for j in (2,3,4):print(h.split()[j],sorted(roll,key=lambda x:-x[j])[:2])
oct_ids=sorted(set(x['i'] for x in s if x['d']>='10-01'),key=lambda i:(first[i],i))
rows=[]
for i in oct_ids:
    z=[x for x in s if x['i']==i]
    o=[x for x in z if x['d']>='10-01']
    rows.append([o[0]['显示名'],i,first[i],len(z)-len(o),len(o),len(set(x['d'] for x in o)),o[0]['标题'],o[0]['原页']])
write('十月发布账号','展示名 主页ID 样本首见日期 十月前页数 十月1至12日页数 期间发布天数 期间首条标题 期间首条原页',rows)
print('十月按首发期拆分',[(l,r,len([x for x in rows if l<=x[2]<=r]),sum(x[4] for x in rows if l<=x[2]<=r)) for l,r in [('03-31','09-06'),('09-07','09-30'),('10-01','10-12')]])
w=[x for x in s if x['i']=='0b5b7a61-370d-41bb-9c6c-67127cafe0d1']
print('B站简介同ID',w[0]['d'],sum(x['d']<'09-25' for x in w),w[-1]['d'])
write('教程作者同ID','行号 日期 展示名 主页ID 标题 原页',[[x[k] for k in ['地图行号','日期_东八区','显示名','作者主页ID','标题','原页']] for x in w])
f=[]
for l,r in [('05-01','09-30'),('10-01','10-08'),('10-09','10-11'),('10-12','10-18'),('10-19','10-25'),('10-26','12-22'),('05-01','12-22')]:
    z=[x for x in a if l<=x["更新日期_东八区"][5:]<=r]
    f.append([l,r,len(z),sum(x['星级']=='1' for x in z),sum(x['星级']=='5' for x in z),*[sum(int(x[k]) for x in z) for k in ('卡顿词','支付词','明确提抖音','明确提小红书')],sum(x['明确提抖音']=='1' or x['明确提小红书']=='1' for x in z)])
print('评论',f)
write("国区评论分期","起日 止日 评论数 一星 五星 卡顿词 支付词 明确提抖音 明确提小红书 两平台任一",f)
import statistics, re
from datetime import datetime
m=[x for x in s if x['i']=='ac1a84a3-2c03-4e3c-9506-e1d4a9769d23']
m.sort(key=lambda r:r['datePublished'])
ts=[datetime.strptime(x["datePublished"],"%Y-%m-%dT%H:%M:%S.%f%z") for x in m]
nums=[int(re.search(r'第(\d+)集',x['标题'])[1]) for x in m]
print("顺序号去重",len(set(nums)),"首尾集号",min(nums),max(nums),"首末时长",ts[-1]-ts[0],"间隔中位分",statistics.median((b-a).total_seconds()/60 for a,b in zip(ts,ts[1:])))
print('7月29日距10月9日天数',(date(2026,10,9)-date(2026,7,29)).days)
write("同账号分集","行号 时间UTC 序号 标题 原页",[[r['地图行号'],r['datePublished'],n,r['标题'],r['原页']] for r,n in zip(m,nums)])
cohort=[]
for i,v in first.items():
    if '09-08'<=v<='09-10':
        x=next(x for x in s if x['i']==i)
        after=[r for r in s if r['i']==i and '09-11'<=r['d']<='10-10']
        cohort.append([i,v,x['形式'],x['原页'],len(after),after[0]['原页'] if after else ""])
print('9月8至10日首见账号',len(cohort),'首条互动剧',sum(x[2]=='互动剧' for x in cohort),'其后30天再发',sum(x[4]>0 for x in cohort))
write("九月首次发布","主页ID 首见日 首条形式 原页 0911至1010再发页数 再发首条",cohort)
