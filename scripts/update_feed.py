#!/usr/bin/env python3
"""Fetch public RSS feeds and publish attributed, unverified intelligence items."""
import datetime as dt, json, pathlib, re, urllib.request, xml.etree.ElementTree as ET, html
ROOT=pathlib.Path(__file__).resolve().parents[1]
SOURCES=[
 ('CISA Advisories','Cybersecurity','https://www.cisa.gov/cybersecurity-advisories/all.xml'),
 ('CISA News','Cybersecurity','https://www.cisa.gov/news.xml'),
 ('Google Security Blog','Cybersecurity','https://security.googleblog.com/feeds/posts/default'),
 ('The Hacker News','Cybersecurity','https://feeds.feedburner.com/TheHackersNews'),
 ('OpenAI News','Agentic AI','https://openai.com/news/rss.xml'),
 ('Google AI Blog','Agentic AI','https://blog.google/technology/ai/rss/'),
 ('Microsoft Research','Agentic AI','https://www.microsoft.com/en-us/research/feed/'),
]
def txt(s):
 return re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>',' ',s or ''))).strip()[:700]
def tag(el,name):
 x=el.find(name)
 return ''.join(x.itertext()).strip() if x is not None else ''
def get_items(xml):
 root=ET.fromstring(xml)
 for item in root.findall('.//item'):
  yield tag(item,'title'),tag(item,'link'),txt(tag(item,'description')),tag(item,'pubDate')
 ns='{http://www.w3.org/2005/Atom}'
 for item in root.findall('.//'+ns+'entry'):
  link=next((a.get('href','') for a in item.findall(ns+'link') if a.get('rel','alternate')=='alternate'), '')
  yield tag(item,ns+'title'),link,txt(tag(item,ns+'summary') or tag(item,ns+'content')),tag(item,ns+'published') or tag(item,ns+'updated')
def main():
 items=[];status=[];seen=set()
 for name,category,url in SOURCES:
  try:
   req=urllib.request.Request(url,headers={'User-Agent':'DailyIntelligenceV2/1.0 (RSS reader)'})
   with urllib.request.urlopen(req,timeout=18) as r: raw=r.read(1_500_000)
   count=0
   for title,link,summary,published in get_items(raw):
    if not title or not link.startswith('https://'):continue
    key=link.split('?')[0].rstrip('/').lower()
    if key in seen:continue
    seen.add(key);count+=1
    items.append(dict(id='feed-'+str(len(items)+1),type='news',category=category,title=txt(title),summary=summary or '請參閱原文。',impact='尚未評估；請檢視原文與實際適用性。',action='如與你嘅環境相關，先核實官方來源及影響範圍。',verification='來源已擷取；內容未經獨立交叉核證。',url=link,rag='Grey',importance='Medium',mitre='',flags='',source=name,published=published))
    if count>=12:break
   status.append({'source':name,'count':count,'ok':True})
  except Exception as e:status.append({'source':name,'count':0,'ok':False,'error':str(e)[:150]})
 dest=ROOT/'feed.json'
 if not items and dest.exists():
  print('No new results; keeping previous feed');return
 payload={'updatedAt':dt.datetime.now(dt.timezone.utc).isoformat(),'items':items,'sources':status,'note':'Automated source ingestion; summaries are source excerpts, not AI-verified conclusions.'}
 dest.write_text(json.dumps(payload,ensure_ascii=False,indent=2),encoding='utf-8')
 print(f'Published {len(items)} items from {sum(x["ok"] for x in status)} sources')
if __name__=='__main__':main()
