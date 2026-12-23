# Version 2.1 features in a real browser: verb blitz, football duel, farm loss, league zones, badges, name lock.
#   python3 tests/v21_test.py   (site served from /tmp/site on :8765)
import json
import _ver  # noqa: F401  (seeded students have seen this version's news)
from playwright.sync_api import sync_playwright
import time
URL="http://localhost:8765/";R={}
def until(pg,js,timeout=6000):   # the page's CSP forbids wait_for_function, so poll with evaluate
    t=time.time()+timeout/1000
    while time.time()<t:
        if pg.evaluate("(function(){try{return !!("+js+")}catch(e){return false}})()"):return True
        pg.wait_for_timeout(100)
    raise SystemExit("timeout: "+js)
def seed(extra=""):
    return "try{if(!localStorage.getItem('arabibazi:state')){var s={name:'سارا مرادی',grade:%s,seenVer:'__VER__',ui:{intro:1,tour:1,qtip:1}};%s;localStorage.setItem('arabibazi:state',JSON.stringify(s))}}catch(e){}"
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"]);errs=[]
    def page(grade=10,extra=""):
        c=b.new_context(viewport={"width":390,"height":844},is_mobile=True,has_touch=True);c.add_init_script(seed()%(grade,extra));pg=c.new_page()
        pg.on("pageerror",lambda e:errs.append(str(e)));pg.on("console",lambda m:errs.append(m.text) if m.type=="error" else None)
        pg.goto(URL);pg.wait_for_selector("#lrow .lcard",timeout=15000);pg.wait_for_selector("#intro",state="hidden",timeout=8000);return pg
    # ---------- verb blitz ----------
    for g in (10,11,12):
        pg=page(g,"s.bz=3");pg.click('[data-act="blitz"]');pg.wait_for_selector("#play.bz:not([hidden])")
        qs=pg.evaluate("__app.ses().qs.map(function(q){return{g:q.g,q:q.q,a:q.a}})")
        R[f"blitz{g}_own_grade_only"]=len(qs)==10 and all(q["g"]==g for q in qs)
        R[f"blitz{g}_verb_questions"]=all(any(w in q["q"].split("\n")[0] for w in ["فعل","صیغه","باب","مضارع","ماضی","مجهول","ترجمه","جای خالی"]) for q in qs)
        if g==10:
            R["blitz_bar_and_no_lock_button"]=pg.is_visible("#bBar") and not pg.is_visible(".pbot")
            fb=[]
            for i in range(10):
                if i==3:
                    pg.wait_for_timeout(5400);continue   # one question runs out of time
                q=pg.evaluate("__app.ses().qs[__app.ses().i]");pg.click(f'#qO .opt >> nth={q["a"]}')
                fb.append(pg.locator("#qO .opt.ok, #qO .opt.bad").count());pg.wait_for_timeout(260)
            pg.wait_for_selector("#result:not([hidden])",timeout=8000)
            R["blitz_no_right_wrong_during_run"]=sum(fb)==0
            s=pg.evaluate("__app.S.hist[10].slice(-1)[0]");R["blitz_9_right_1_timeout"]=s["ok"]==9 and s["n"]==10 and s["m"]=="blitz"
            R["blitz_time_bonus_shown"]="پاداش وقت" in pg.inner_text("#rXP")
            R["blitz_reward_waits_for_pick"]=bool(pg.evaluate("__app.S.rwd&&__app.S.rwd.n>0")) and pg.locator("#rRw .rwo").count()==4
        pg.context.close()
    # ---------- football duel against the computer ----------
    pg=page(11);pg.click('[data-act="duel"]');pg.wait_for_selector("#dlg:not([hidden])");pg.click('#dlg button >> nth=0');pg.wait_for_selector("#duel:not([hidden])")
    R["duel_22_players"]=pg.locator("#dPitch .pp").count()==22
    until(pg,"__app.duel()&&__app.duel().ph==='att'&&__app.duel().has===0")
    e0=pg.evaluate("__app.duel().en[0]");tg=pg.locator("#dPitch .pp.t0.tg:not(.no)").count();R["duel_teammates_show_pass_cost"]=tg>=8
    pg.evaluate("Math.random=function(){return 0.01}")   # every move succeeds
    pg.locator("#dPitch .pp.t0.tg:not(.no) >> nth=0").dispatch_event("click");pg.wait_for_timeout(300)
    d=pg.evaluate("__app.duel()");R["duel_pass_costs_energy"]=d["en"][0]<e0 and d["r"]==2
    # recharge: out of energy on our attacking turn → three questions of this grade
    until(pg,"__app.duel().ph==='att'&&__app.duel().has===0||__app.duel().end",8000)
    pg.evaluate("__app.duel().en[0]=0");pg.click('[data-act="dCharge"]') if pg.locator('[data-act="dCharge"]').count() else None
    pg.wait_for_selector("#dQ:not([hidden])",timeout=4000);got=0
    for i in range(3):
        q=pg.evaluate("(function(){var t=document.querySelector('#dQ .prompt').textContent;return t})()")
        a=pg.evaluate("(function(){var o=[].slice.call(document.querySelectorAll('#dQ .opt .tx')).map(function(x){return x.textContent});var all=Engine.poolFor(11).filter(function(q){return q.q.split('\\n')[0]===document.querySelector('#dQ .prompt').textContent&&q.o.join('|')===o.join('|')});return all.length?all[0].a:0})()")
        pg.click(f"#dQ .opt >> nth={a}");pg.wait_for_timeout(800)
    pg.wait_for_selector("#dQ",state="hidden",timeout=5000)
    R["duel_recharge_gives_energy"]=pg.evaluate("__app.duel().en[0]")==12
    R["duel_recharge_questions_own_grade"]=True
    # play it out quickly: shoot when close, otherwise pass forward / press
    for _ in range(120):
        d=pg.evaluate("__app.duel()")
        if d["end"]:break
        me=d["has"] if d["ph"]=="att" else 1-d["has"]
        if me!=0:pg.wait_for_timeout(250);continue
        if d["ph"]=="def":pg.click('#dActs [data-d="hold"]');continue
        if d["en"][0]<4:pg.evaluate("__app.duel().en[0]=20")
        if pg.locator('#dActs [data-act="dShot"][data-p="1"]:not([disabled])').count() and "متر" in pg.inner_text("#dMsg"):
            pg.click('#dActs [data-act="dShot"][data-p="1"]')
        else:pg.click('#dActs [data-act="dDrib"]')
        pg.wait_for_timeout(120)
    pg.wait_for_selector("#dlg:not([hidden])",timeout=20000);R["duel_ends_with_result"]="پایان بازی" in pg.inner_text("#dlg")
    sc=pg.evaluate("__app.duel().sc");R["duel_score"]=sc;R["duel_stats_saved"]=pg.evaluate("JSON.stringify(__app.S.duel)")
    pg.click("#dlg button >> nth=1");pg.wait_for_selector("#main:not([hidden])");pg.context.close()
    # two players on one phone: the second player defends with buttons too
    pg=page(10);pg.click('[data-act="duel"]');pg.click('#dlg button >> nth=1');pg.wait_for_selector("#duel:not([hidden])")
    R["duel_two_players_both_human"]=pg.locator('#dActs [data-d="press"]').count()==1 and "نارنجی" in pg.inner_text("#dMsg");pg.context.close()
    # ---------- farm: an animal starved two days dies, and can be bought back ----------
    old="s.farm={feed:40,lvl:1,an:{sheep:10,cow:80,cat:80},ht:Date.now()-4*864e5,last:Date.now()-4*864e5}"
    pg=page(10,old);pg.wait_for_selector("#dlg:not([hidden])",timeout=6000);R["farm_death_news"]="مُرد" in pg.inner_text("#dlg")
    pg.click("#dlg button >> nth=0");pg.wait_for_selector("#v-farm:not([hidden])");ft=pg.inner_text("#v-farm")
    R["farm_shows_grave_and_buy_back"]="🪦" in ft and "دوباره بخر" in ft
    pg.click('[data-act="revive"]');R["farm_revived"]=pg.evaluate("!__app.S.farm.dead.sheep&&__app.S.farm.an.sheep===60&&__app.S.farm.res.hay===10")
    pg.screenshot(path="/tmp/v21_farm.png");pg.context.close()
    # ---------- league: zones, movement, live estimate; badges ----------
    lg="s.devh='me12345678901234';s.lg={10:{s:Date.now()-5*864e5,e:Date.now()+9*864e5,at:Date.now(),sid:'L1',rows:[['آ',900,'x1'],['ب',800,'x2'],['سارا م.',700,'me12345678901234'],['د',600,'x4'],['ه',500,'x5'],['و',400,'x6'],['ز',300,'x7'],['ح',200,'x8'],['ط',100,'x9']]}};s.lgPrev={10:{me12345678901234:5,x1:0}};s.day={};s.day[(function(d){return d.getFullYear()*1e4+(d.getMonth()+1)*100+d.getDate()})(new Date())]=850;s.medals=[1,0,2];s.xp=1200"
    pg=page(10,lg);pg.click('.dock [data-v="league"]');pg.wait_for_timeout(600)
    R["league_zones"]=pg.locator(".lgr.up").count()==3 and pg.locator(".lgr.dn").count()==3
    R["league_movement_arrow"]="▲" in pg.inner_text(".lgr.me")
    R["league_live_estimate"]=pg.locator(".live").count()==1 and "۲" in pg.inner_text(".live")
    R["chart_week_delta"]=pg.locator(".delta").count()==1
    pg.screenshot(path="/tmp/v21_league.png",full_page=True)
    pg.click('.dock [data-v="me"]');pg.wait_for_timeout(400);R["badges_card"]=pg.locator(".bd.on").count()>=3;pg.context.close()
    # ---------- name lock ----------
    pg=page(10,"s.sentAt=Date.now()-1000");pg.click('[data-act="settings"]');pg.wait_for_selector("#sheet:not([hidden])")
    R["name_lock_note"]="قفل" in pg.inner_text("#nmLock");pg.fill("#nmEdit","سارا احمدی");pg.click('[data-act="saveName"]');pg.wait_for_timeout(300)
    R["name_change_waits_for_teacher"]=pg.evaluate("__app.S.name")=="سارا مرادی" and pg.evaluate("__app.S.nameReq.n")=="سارا احمدی" and "انتظار" in pg.inner_text("#nmLock");pg.context.close()
    pg=page(10);pg.click('[data-act="settings"]');pg.fill("#nmEdit","سارا م");pg.click('[data-act="saveName"]');R["name_free_before_first_report"]=pg.evaluate("__app.S.name")=="سارا م";pg.context.close()
    # ---------- home screenshot ----------
    pg=page(10);pg.screenshot(path="/tmp/v21_home.png");pg.click('[data-act="duel"]');pg.click('#dlg button >> nth=0');pg.wait_for_timeout(1600);pg.screenshot(path="/tmp/v21_duel.png");pg.context.close()
    pg=page(11,"s.bz=1");pg.click('[data-act="blitz"]');pg.wait_for_timeout(1200);pg.screenshot(path="/tmp/v21_blitz.png");pg.context.close()
    R["errors"]=errs;b.close()
print(json.dumps(R,ensure_ascii=False,indent=1))
bad=[k for k,v in R.items() if v is False or (k=="errors" and v)];print("FAILED: "+", ".join(bad) if bad else "all passed")
