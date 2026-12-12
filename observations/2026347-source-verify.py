#!/usr/bin/env python3
"""Re-fetch and cross-check the user-supplied 2026341–2026346 records.

No external data is executed. The API and HTML archive are treated as data only.
This file captures hashes and parsed fields; it does not claim official or
regulatory certification. Run `python3 observations/2026347-source-verify.py`
to verify and save source snapshots/evidence.
"""
from __future__ import annotations
import argparse, gzip, hashlib, html, json, re, urllib.request
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT=Path(__file__).resolve().parents[1]
OBS=ROOT/'observations'
CAPTURE=OBS/'archive/2026347-sources'
API_TEMPLATE='https://history.macaumarksix.com/history/macaujc2/expect/{period}'
ARCHIVE_URL='https://kj.10260.net/kj/history/2033.html'
ORDER=['鼠','牛','虎','兔','龍','蛇','馬','羊','猴','鷄','狗','豬']
MAP={1:'馬',2:'蛇',3:'龍',4:'兔',5:'虎',6:'牛',7:'鼠',8:'豬',9:'狗',10:'鷄',11:'猴',12:'羊',13:'馬',14:'蛇',15:'龍',16:'兔',17:'虎',18:'牛',19:'鼠',20:'豬',21:'狗',22:'鷄',23:'猴',24:'羊',25:'馬',26:'蛇',27:'龍',28:'兔',29:'虎',30:'牛',31:'鼠',32:'豬',33:'狗',34:'鷄',35:'猴',36:'羊',37:'馬',38:'蛇',39:'龍',40:'兔',41:'虎',42:'牛',43:'鼠',44:'豬',45:'狗',46:'鷄',47:'猴',48:'羊',49:'馬'}
EXPECTED={
 2026341:{'date':'2026-12-07','numbers':[28,1,43,31,42,10,4],'zodiacs':['兔','馬','鼠','鼠','牛','鷄','兔'],'visible_date_in_user_image':True},
 2026342:{'date':'2026-12-08','numbers':[14,9,28,5,10,6,12],'zodiacs':['蛇','狗','兔','虎','鷄','牛','羊'],'visible_date_in_user_image':True},
 2026343:{'date':'2026-12-09','numbers':[31,10,19,9,45,39,1],'zodiacs':['鼠','鷄','鼠','狗','狗','龍','馬'],'visible_date_in_user_image':True},
 2026344:{'date':'2026-12-10','numbers':[34,36,38,20,23,40,13],'zodiacs':['鷄','羊','蛇','豬','猴','兔','馬'],'visible_date_in_user_image':True},
 2026345:{'date':'2026-12-11','numbers':[1,37,23,39,21,30,46],'zodiacs':['馬','馬','猴','龍','狗','牛','鷄'],'visible_date_in_user_image':False},
 2026346:{'date':'2026-12-12','numbers':[30,15,36,20,5,47,18],'zodiacs':['牛','龍','羊','豬','虎','猴','牛'],'visible_date_in_user_image':False},
}
SCREENSHOTS=[
 {'file':'image-4.png','periods':[2026341,2026342,2026343,2026344],'dates_visible':True,'sha256':'92e88cd8d84be640281407ea9ab245cb9dcca9cd179e905b4559602f826f528a'},
 {'file':'image-5.png','periods':[2026345],'dates_visible':False,'sha256':'7c6f14e98a4e6439819caf5783aaf15f9a497efc0f1169f46d115bd7d89934a1'},
 {'file':'image-6.png','periods':[2026346],'dates_visible':False,'sha256':'e58c8cf639ae4cffa3740497a814cce6e49707b4b5fed4ff176c3aef52d8e910'},
]

def sha(b): return hashlib.sha256(b).hexdigest()
def norm_zodiac(s): return {'雞':'鷄','鶏':'鷄'}.get(s,s)
def fetch(url):
    req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0 (compatible; draw-record cross-check)'})
    with urllib.request.urlopen(req,timeout=40) as r:
        body=r.read()
        return r.status,dict(r.headers.items()),body

def parse_archive(raw):
    page=raw.decode('utf-8','replace')
    pat=re.compile(r'<div class="kj-tit">(.*?)</div>\s*<div class="kj-box">\s*<ul[^>]*>(.*?)</ul>',re.S)
    out={}
    for title,body in pat.findall(page):
        text=html.unescape(re.sub(r'<[^>]*>','',title))
        pm=re.search(r'第\s*(20\d{5})\s*期',text)
        dm=re.search(r'(20\d{2})年(\d{2})月(\d{2})日',text)
        if not pm or not dm: continue
        period=int(pm.group(1))
        if period not in EXPECTED: continue
        nums=[int(x) for x in re.findall(r'<dt class="ball-[^"]*">\s*(\d+)\s*</dt>',body)]
        labels=[norm_zodiac(html.unescape(x)) for x in re.findall(r'<dd>\s*([^<\s]+)\s*<font class="grey-txt">',body)]
        if period in out: raise AssertionError(f'duplicate archive period {period}')
        out[period]={'period':period,'date':f'{dm.group(1)}-{dm.group(2)}-{dm.group(3)}','numbers':nums,'zodiacs':labels,'title':text.strip()}
    return out

def parse_api(raw,period):
    obj=json.loads(raw.decode('utf-8'))
    assert obj.get('result') is True and obj.get('code')==200
    assert isinstance(obj.get('data'),list) and len(obj['data'])==1
    d=obj['data'][0]
    nums=[int(x) for x in d['openCode'].split(',')]
    zods=[norm_zodiac(x) for x in d['zodiac'].split(',')]
    return {'period':int(d['expect']),'date':d['openTime'][:10],'openTime':d['openTime'],
            'numbers':nums,'zodiacs':zods,'api_zodiac_labels_raw':d['zodiac'].split(',')}

def capture(write=True):
    status_html,headers_html,archive_raw=fetch(ARCHIVE_URL)
    assert status_html==200
    archive=parse_archive(archive_raw)
    assert set(archive)==set(EXPECTED),f'archive periods: {sorted(archive)}'
    api_raws={}; api_rows={}; api_status={}
    for p in sorted(EXPECTED):
        status,headers,raw=fetch(API_TEMPLATE.format(period=p))
        assert status==200
        api_status[p]=status
        api_raws[p]=raw
        api_rows[p]=parse_api(raw,p)
    records=[]
    for p,want in EXPECTED.items():
        a=api_rows[p]; b=archive[p]
        for label,row in [('api',a),('archive',b)]:
            assert row['period']==p and row['date']==want['date'],(p,label,row)
            assert row['numbers']==want['numbers'],(p,label,'numbers',row['numbers'])
            assert row['zodiacs']==want['zodiacs'],(p,label,'zodiacs',row['zodiacs'])
            assert len(row['numbers'])==7 and len(row['zodiacs'])==7
            assert all(MAP[n]==z for n,z in zip(row['numbers'],row['zodiacs'])),(p,label,'2026 map')
        assert (a['date'],a['numbers'],a['zodiacs'])==(b['date'],b['numbers'],b['zodiacs']),p
        records.append({**a,'api_response_sha256':sha(api_raws[p]),'archive_title':b['title'],
                        'archive_page_sha256':sha(archive_raw)})
    evidence={'schema_version':'two-source-draw-crosscheck-v2',
      'retrieved_at_utc':datetime.now(timezone.utc).isoformat(timespec='seconds'),
      'retrieved_at_hong_kong':datetime.now(ZoneInfo('Asia/Hong_Kong')).isoformat(timespec='seconds'),
      'scope':'User screenshot records 2026341–2026346; screenshot dates are visibly present for 341–344 only.',
      'method':'For each period, compare exact period, date, ordered six main balls plus seventh special ball, and zodiac labels between the period-specific JSON endpoint and the archived HTML page. Normalize 雞/雞/鷄-equivalent glyphs to 鷄; independently check 2026 number-to-zodiac mapping and the user-supplied screenshot transcription.',
      'sources':[
       {'label':'macaujc history JSON endpoint','url_template':API_TEMPLATE,'distinct_domain':'history.macaumarksix.com','http_statuses':{str(p):api_status[p] for p in sorted(api_status)},'response_sha256_by_period':{str(p):sha(api_raws[p]) for p in sorted(api_raws)},'provenance_caveat':'The response identifies macaujc.com as its data source. Separate endpoint/domain does not establish independent official or regulatory certification.'},
       {'label':'kj.10260 historical archive page','url':ARCHIVE_URL,'http_status':status_html,'page_sha256':sha(archive_raw),'page_bytes':len(archive_raw),'provenance_caveat':'Third-party historical archive; not represented as an official operator or regulator.'}],
      'user_screenshot_transcription':{'screenshots':SCREENSHOTS,'dates_visible_for_periods':[2026341,2026342,2026343,2026344],'dates_not_visible_for_periods':[2026345,2026346]},
      'agreement':'PASS: all six periods match the user screenshot transcription and both endpoints for period/date/order/seven balls/zodiac labels after glyph normalization; 2026 mapping also agrees.',
      'official_or_regulatory_certification':False,
      'records':records}
    if write:
        CAPTURE.mkdir(parents=True,exist_ok=True)
        for p,raw in api_raws.items():
            path=CAPTURE/f'api-{p}.json'
            if path.exists() and path.read_bytes()!=raw: raise FileExistsError(f'refusing to overwrite {path}')
            path.write_bytes(raw)
        page_gz=CAPTURE/'kj-history-2033.html.gz'
        compressed=gzip.compress(archive_raw,mtime=0)
        if page_gz.exists() and page_gz.read_bytes()!=compressed: raise FileExistsError(f'refusing to overwrite {page_gz}')
        page_gz.write_bytes(compressed)
        evidence['captures']={'directory':'observations/archive/2026347-sources/','api_files':{str(p):f'api-{p}.json' for p in sorted(api_raws)},'archive_gzip':'kj-history-2033.html.gz','archive_gzip_sha256':sha(compressed),'archive_uncompressed_sha256':sha(archive_raw)}
        out=OBS/'2026347-source-verification.json'
        if out.exists(): raise FileExistsError(f'refusing to overwrite {out}')
        out.write_text(json.dumps(evidence,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        (CAPTURE/'README.md').write_text('# 2026347双源核验原始快照\n\n此目录保存公开网页的原始响应快照，供审计来源摘要中的SHA-256。接口和第三方归档仅作一致性核对，不等同运营方或监管机构认证。截图本身只记录文件SHA，不随站点公开。\n',encoding='utf-8')
    return evidence

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--check',action='store_true',help='fetch and verify without writing')
    a=ap.parse_args()
    result=capture(write=not a.check)
    print(json.dumps({'status':'SOURCE_CROSSCHECK_PASS_NO_WRITE' if a.check else 'SOURCE_CROSSCHECK_PASS_CAPTURED',
      'records':len(result['records']),'agreement':result['agreement'],
      'archive_page_sha256':result['sources'][1]['page_sha256'],
      'periods':[r['period'] for r in result['records']]},ensure_ascii=False,indent=2))
if __name__=='__main__': main()
