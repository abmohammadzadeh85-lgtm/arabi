# Version 2.3 in a real browser: the look picker, header XP, blitz charged 3 times by each lesson practice,
# the reward picker, each animal's own food, wood for the barn, and the football question timer.
#   python3 tests/v23_test.py   (site served from /tmp/site on :8765, built with MAILBOX=off)
import json,time
from playwright.sync_api import sync_playwright
URL="http://localhost:8765/";R={};VER=json.load(open("src/version.json"))["version"]
def until(pg,js,timeout=8000):   # the page's CSP forbids wait_for_function, so poll with evaluate
    t=time.time()+timeout/1000
    while time.time()<t:
        if pg.evaluate("(function(){try{return !!("+js+")}catch(e){return false}})()"):return True
        pg.wait_for_timeout(100)
    raise SystemExit("timeout: "+js)
def seed(state):return "try{if(!localStorage.getItem('arabibazi:state'))localStorage.setItem('arabibazi:state',JSON.stringify(Object.assign({name:'سارا مرادی',grade:10,ui:{intro:1,tour:1,qtip:1}},%s)))}catch(e){}"%state
def solve(pg,n=10,right=True):
    for i in range(n):
        pg.evaluate("__app.answer(__app.ses().qs[__app.ses().i].a%s)"%("" if right else "+1&3"));pg.wait_for_timeout(240)
    pg.wait_for_selector("#result:not([hidden])",timeout=8000)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"]);errs=[]
    def page(state="{}",lang=None):
        c=b.new_context(viewport={"width":390,"height":844});c.add_init_script(seed(state));pg=c.new_page()
        pg.on("pageerror",lambda e:errs.append(str(e)));pg.on("console",lambda m:errs.append(m.text) if m.type=="error" else None)
        pg.goto(URL);pg.wait_for_selector("#intro",state="hidden",timeout=9000);return pg
    S=lambda pg,js:pg.evaluate("__app.S."+js)
    # ---------- an existing student (old theme, old feed) meets the look picker once ----------
    pg=page("{theme:'paper',seenVer:'2.2.1',xp:640,farm:{feed:40,lvl:1,an:{sheep:80,cow:80,cat:80},ht:Date.now(),last:Date.now()}}")
    R["look_shown_to_existing"]=pg.is_visible("#look") and pg.locator("#look .lk").count()==3
    R["look_starts_on_oasis"]=pg.evaluate("document.documentElement.dataset.theme")=="oasis" and pg.locator('.lk[data-id="oasis"][aria-pressed="true"]').count()==1
    pg.click('.lk[data-id="kingdom"]');pg.wait_for_timeout(200)
    R["look_tap_applies_live"]=pg.evaluate("document.documentElement.dataset.theme")=="kingdom" and pg.evaluate("document.documentElement.classList.contains('adv')")
    pg.click('[data-act="lookGo"]');pg.wait_for_selector("#main:not([hidden])")
    R["look_saved"]=S(pg,"look")==1 and S(pg,"theme")=="kingdom"
    pg.wait_for_selector("#dlg:not([hidden]) .news",timeout=6000);R["news_after_look"]=pg.locator("#dlg .news b").count()>=1;pg.click("#dlg button")
    R["old_feed_split"]=pg.evaluate("JSON.stringify(__app.S.farm.res)")=='{"hay":20,"grain":10,"fish":10,"wood":10}' and S(pg,"farm.feed") is None
    R["header_xp_pill"]="۶۴۰" in pg.inner_text("#xpP") and pg.inner_text("#hName")=="عربی‌بازی"
    pg.reload();pg.wait_for_selector("#intro",state="hidden",timeout=9000);pg.wait_for_timeout(600);R["look_only_once"]=pg.is_hidden("#look") and pg.is_visible("#main")
    pg.click('[data-act="settings"]');pg.wait_for_selector("#sheet:not([hidden])")
    R["settings_three_looks_then_classic"]=pg.locator("#sheet .main3 .th").count()==3 and "کلاسیک" in pg.inner_text("#sheet") and pg.locator('#sheet .themes:not(.main3) .th[data-id="paper"]').count()==1
    pg.context.close()
    # ---------- blitz: locked at 0, one per finished lesson practice, at most 3 ----------
    pg=page("{look:1,seenVer:'%s'}"%VER)
    R["blitz_locked_tile"]="🔒" in pg.inner_text("#bzChg") and pg.locator("#gBz.lock").count()==1
    pg.click("#gBz");pg.wait_for_selector("#dlg:not([hidden])");R["blitz_locked_dialog"]="🔒" in pg.inner_text("#dlg h3")
    pg.click("#dlg button >> nth=0");pg.wait_for_selector("#play:not([hidden])");R["locked_goes_to_lesson"]=pg.evaluate("__app.ses().mode")=="chapter"
    solve(pg);R["lesson_charges_blitz_3"]=S(pg,"bz")==3 and "شارژ شد" in pg.inner_text("#rXP")
    R["reward_picker_four"]=pg.locator("#rRw .rwo").count()==4 and pg.locator("#rRw .rwo.sug").count()==1
    n=S(pg,"rwd.n");fish0=S(pg,"farm.res.fish");pg.click('#rRw .rwo[data-k="fish"]');pg.wait_for_timeout(200)
    R["picked_reward_goes_to_barn"]=S(pg,"farm.res.fish")==fish0+n and S(pg,"rwd") is None and "ماهی" in pg.inner_text("#rRw")
    pg.click('[data-act="home"]');pg.wait_for_selector("#main:not([hidden])");R["blitz_tile_shows_count"]="۳/۳" in pg.inner_text("#bzChg")
    pg.click("#gBz");pg.wait_for_selector("#play.bz:not([hidden])");R["blitz_spends_one"]=S(pg,"bz")==2
    for i in range(10):
        pg.evaluate("__app.choose(__app.ses().qs[__app.ses().i].a)");pg.wait_for_timeout(260)
    pg.wait_for_selector("#result:not([hidden])",timeout=8000);R["blitz_does_not_recharge_blitz"]=S(pg,"bz")==2 and pg.locator("#rRw .rwo").count()==4
    wood0=S(pg,"farm.res.wood");n=S(pg,"rwd.n");pg.click('#rRw .rwo[data-k="wood"]');R["wood_comes_at_half"]=S(pg,"farm.res.wood")==wood0+max(1,-(-n//2))
    pg.context.close()
    pg=page("{look:1,seenVer:'%s',bz:3}"%VER);pg.evaluate("__app.start('chapter',1)");pg.wait_for_selector("#play:not([hidden])");solve(pg)
    R["blitz_store_caps_at_3"]=S(pg,"bz")==3 and "پر است" in pg.inner_text("#rXP")
    before=pg.evaluate("JSON.stringify(__app.S.farm.res)");n=S(pg,"rwd")
    pg.click('[data-act="home"]');pg.wait_for_timeout(300);after=pg.evaluate("JSON.stringify(__app.S.farm.res)")
    R["leaving_claims_suggested_reward"]=bool(n) and S(pg,"rwd") is None and before!=after
    pg.context.close()
    # ---------- farm: each animal its own food, the barn grows with wood ----------
    farm="{look:1,seenVer:'%s',farm:{lvl:2,res:{hay:5,grain:0,fish:2,wood:15},an:{sheep:50,cow:50,cat:50,hen:50},ht:Date.now(),last:Date.now()}}"%VER
    pg=page(farm);pg.click('.dock [data-v="farm"]');pg.wait_for_selector("#v-farm:not([hidden])")
    ft=pg.inner_text("#v-farm");R["farm_shows_four_foods"]=all(w in ft for w in ["علوفه","دانه","ماهی","چوب"])
    pg.click('[data-act="feed"][data-a="cat"]');R["cat_eats_fish"]=S(pg,"farm.res.fish")==1 and S(pg,"farm.res.hay")==5 and S(pg,"farm.an.cat")==70
    pg.click('[data-act="feed"][data-a="sheep"]');R["sheep_eats_hay"]=S(pg,"farm.res.hay")==4 and S(pg,"farm.an.sheep")==70
    pg.click('[data-act="feed"][data-a="hen"]');R["no_grain_no_food_for_hen"]=S(pg,"farm.an.hen")==50 and S(pg,"farm.res.grain")==0
    R["upgrade_needs_30_wood"]=pg.locator('[data-act="farmUp"]').is_disabled() and "۳۰" in pg.inner_text('[data-act="farmUp"]')
    pg.evaluate("__app.S.farm.res.wood=30");pg.click('.dock [data-v="home"]');pg.click('.dock [data-v="farm"]');pg.click('[data-act="farmUp"]')
    R["upgrade_spends_wood"]=S(pg,"farm.lvl")==3 and S(pg,"farm.res.wood")==0 and S(pg,"farm.an.horse")==80
    pg.screenshot(path="/tmp/v23_farm.png",full_page=True);pg.context.close()
    # ---------- football: recharge questions run out after 10 seconds ----------
    pg=page("{look:1,seenVer:'%s'}"%VER);pg.click('[data-act="duel"]');pg.click('#dlg button >> nth=0');pg.wait_for_selector("#duel:not([hidden])")
    until(pg,"__app.duel()&&__app.duel().ph==='def'&&__app.duel().has===1||__app.duel().ph==='att'&&__app.duel().has===0")
    pg.evaluate("__app.duel().en[0]=0");pg.wait_for_timeout(200);pg.click('[data-act="dCharge"]');pg.wait_for_selector("#dQ:not([hidden])")
    R["timer_7_seconds"]=pg.locator("#dQ .dqt").count()==1 and "۷" in pg.inner_text("#dQ .dqt")
    pg.wait_for_timeout(4200);R["timer_counts_down"]="۳" in pg.inner_text("#dQ .dqt") or "۲" in pg.inner_text("#dQ .dqt")
    pg.wait_for_timeout(3300);R["timeout_shows_right_answer"]=pg.locator("#dQ .opt.ok").count()==1 and pg.locator("#dQ .opt.bad").count()==0
    pg.wait_for_timeout(1500);R["timeout_moves_on"]="۲ از ۳" in pg.inner_text("#dQ small")
    R["timeout_counts_wrong"]=pg.evaluate("Object.keys(__app.S.prog[10]).some(function(k){return __app.S.prog[10][k][1]>0})")
    pg.context.close()
    # ---------- English texts ----------
    pg=page("{look:1,lang:'en',seenVer:'%s',bz:0}"%VER);R["english_lock"]="Unlocks" in pg.inner_text("#bzSub")
    pg.evaluate("__app.start('chapter',1)");pg.wait_for_selector("#play:not([hidden])");solve(pg);rt=pg.inner_text("#rRw")
    R["english_rewards"]=all(w in rt for w in ["hay","grain","fish","wood","Pick your reward"]);pg.context.close()
    # ---------- the teacher panel keeps its own look ----------
    R["teacher_panel_still_ink"]='data-theme="ink"' in open("/tmp/site/t/index.html").read()
    R["errors"]=errs;b.close()
print(json.dumps(R,ensure_ascii=False,indent=1));bad=[k for k,v in R.items() if v is False or (k=="errors" and v)];print("FAILED: "+", ".join(bad) if bad else "all passed")
