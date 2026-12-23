# "What's new" after an update:  python3 tests/news_test.py   (site served from /tmp/site on :8765)
import json
from playwright.sync_api import sync_playwright
URL="http://localhost:8765/";R={}
NEWS=json.load(open("src/news.json"));V0,V1=NEWS[0]["v"],NEWS[1]["v"]
fa=lambda v:v.translate(str.maketrans("0123456789.","۰۱۲۳۴۵۶۷۸۹٫"))
def seed(extra):return "try{if(!localStorage.getItem('arabibazi:state'))localStorage.setItem('arabibazi:state',JSON.stringify(Object.assign({name:'سارا مرادی',grade:10,theme:'cyber',look:1,ui:{intro:1,tour:1,qtip:1}},%s)))}catch(e){}"%extra
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"]);errs=[]
    def page(extra="{}"):
        c=b.new_context(viewport={"width":390,"height":844});c.add_init_script(seed(extra));pg=c.new_page();pg.on("pageerror",lambda e:errs.append(str(e)))
        pg.goto(URL);pg.wait_for_selector("#lrow .lcard",timeout=15000);return pg
    pg=page();pg.wait_for_selector("#dlg:not([hidden]) .news",timeout=9000);txt=pg.inner_text("#dlg")
    R["shown_after_update"]="تازه‌های این نسخه" in txt and fa(V0) in txt.replace(".","٫")
    R["two_latest_versions"]=pg.locator("#dlg .news b").count()==2;pg.screenshot(path="/tmp/news.png")
    pg.click("#dlg button");pg.reload();pg.wait_for_selector("#lrow .lcard");pg.wait_for_timeout(5000);R["once_only"]=pg.is_hidden("#dlg")
    pg.click('[data-act="settings"]');pg.click('[data-act="news"]');pg.wait_for_selector("#dlg:not([hidden]) .news");R["from_settings_three"]=pg.locator("#dlg .news b").count()==3;pg.context.close()
    pg=page('{seenVer:"%s"}'%V1);pg.wait_for_selector("#dlg:not([hidden]) .news",timeout=9000);R["only_newer_than_seen"]=pg.locator("#dlg .news b").count()==1;pg.context.close()
    c=b.new_context(viewport={"width":390,"height":844});pg=c.new_page();pg.goto(URL);pg.wait_for_selector("#intro",state="hidden",timeout=8000);pg.fill("#nm","کاربر تازه");pg.click('[data-act="pickGrade"][data-g="11"]');pg.wait_for_selector("#look:not([hidden])");pg.click('[data-act="lookGo"]')
    pg.wait_for_timeout(6000);R["not_for_new_students"]=pg.locator("#dlg .news").count()==0;c.close()
    pg=page('{seenVer:"%s"}'%V0);pg.wait_for_timeout(1500);pg.screenshot(path="/tmp/cyber_hero.png");pg.context.close()
    R["errors"]=errs;b.close()
print(json.dumps(R,ensure_ascii=False,indent=1));bad=[k for k,v in R.items() if v is False or (k=="errors" and v)];print("FAILED: "+", ".join(bad) if bad else "all passed")
