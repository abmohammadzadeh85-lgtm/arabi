# Teacher panel 2.3 end-to-end: the «امروز» dashboard, a class message the student sees and confirms,
# a teacher test whose result comes back in the report card, the hardest questions, the private note.
#   python3 tests/teacher_v23.py   (builds with MAILBOX=off and serves /tmp/site on :8765; the real teacher key is put back)
import json,os,atexit,subprocess,time
import _ver  # noqa: F401
from playwright.sync_api import sync_playwright
URL="http://localhost:8765/";SITE="https://abmohammadzadeh85-lgtm.github.io/arabi/";R={}
_REAL=open("src/teacher.json").read() if os.path.exists("src/teacher.json") else None
def _restore():
    if _REAL:open("src/teacher.json","w").write(_REAL)
    elif os.path.exists("src/teacher.json"):os.remove("src/teacher.json")
    subprocess.run(["node","build.mjs"],capture_output=True,env={**os.environ,"MAILBOX":"off"});subprocess.run("rm -rf /tmp/site && cp -r dist/pwa /tmp/site",shell=True)
atexit.register(_restore)
SEEN="if(!localStorage.getItem('arabibazi:state'))localStorage.setItem('arabibazi:state',JSON.stringify({name:'زهرا احمدی',grade:11,seenVer:'__VER__',ui:{intro:1,tour:1,qtip:1}}))"
def dl(pg,sel):
    with pg.expect_download() as d: pg.click(sel)
    return open(d.value.path()).read().strip().replace(SITE,URL)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"]);errs=[]
    T=b.new_context(viewport={"width":390,"height":844},accept_downloads=True);tp=T.new_page();tp.on("pageerror",lambda e:errs.append("T:"+str(e)))
    tp.goto(URL+"t/");tp.wait_for_selector("#s-setup:not([hidden])");pw="Arabi-Test-2026!"
    tp.fill("#p1",pw);tp.fill("#p2",pw);tp.click('[data-act="create"]');tp.wait_for_selector("#s-backup:not([hidden])",timeout=20000)
    tp.check("#bkOk");tp.click('[data-act="bkNext"]');tp.wait_for_selector("#s-code:not([hidden])");code=tp.inner_text("#tcode");tp.click('[data-act="codeNext"]');tp.wait_for_selector("#s-dash:not([hidden])")
    R["dashboard_opens_first"]=tp.is_visible("#v-today") and "کارهای امروز" in tp.inner_text("#todo")
    R["empty_class_hint"]="هنوز کارنامه‌ای نرسیده" in tp.inner_text("#todo")
    open("src/teacher.json","w").write(json.dumps({"code":code}))
    subprocess.run(["node","build.mjs"],check=True,capture_output=True,env={**os.environ,"MAILBOX":"off"});subprocess.run("rm -rf /tmp/site && cp -r dist/pwa /tmp/site",shell=True,check=True)
    # the teacher sends a message to grade 11 and makes a test of lesson 1
    tp.click('[data-act="msG"][data-g="11"]');tp.click('[data-act="msTpl"][data-k="1"]');R["template_fills_text"]="آزمون این هفته" in tp.input_value("#msX")
    tp.fill("#msT","آزمون شنبه");tp.click('[data-act="msPub"]');tp.wait_for_selector("#msOut .btn.wide",timeout=10000);mlink=dl(tp,"#msOut .btn.wide")
    R["message_listed"]="آزمون شنبه" in tp.inner_text("#msList") and "۰ از ۰" in tp.inner_text("#msList")
    tp.click('[data-act="tab"][data-v="lg"]');tp.click('[data-act="tsG"][data-g="11"]');tp.check('#tsL input[value="1"]');tp.fill("#tsT","آزمون درس ۱");tp.select_option("#tsN","5")
    tp.click('[data-act="tsPub"]');tp.wait_for_selector("#tsOut .btn.wide",timeout=10000);tlink=dl(tp,"#tsOut .btn.wide")
    R["test_listed_in_results"]="آزمون درس ۱" in tp.inner_text("#tsRes")
    # the student: message on the home screen, then the test, a practice with mistakes, then the report card
    S=b.new_context(viewport={"width":390,"height":844});S.add_init_script(SEEN);sp=S.new_page();sp.on("pageerror",lambda e:errs.append("S:"+str(e)))
    sp.goto(mlink);sp.wait_for_selector("#dlg:not([hidden])",timeout=12000);R["student_gets_message"]="پیام" in sp.inner_text("#dlg h3");sp.click("#dlg .btn")
    sp.wait_for_selector("#tmsg .tmsg",timeout=6000);R["message_on_home"]="آزمون شنبه" in sp.inner_text("#tmsg") and "آزمون این هفته" in sp.inner_text("#tmsg")
    sp.click('#tmsg [data-act="msgOk"]');R["message_confirmed_hides"]=sp.locator("#tmsg .tmsg").count()==0
    sp.goto(tlink);sp.wait_for_selector("#dlg:not([hidden])",timeout=12000);sp.click("#dlg .btn");sp.wait_for_selector('#minis [data-act="set"]',timeout=6000);sp.click('#minis [data-act="set"]');sp.wait_for_selector("#play:not([hidden])")
    for i in range(5):
        sp.evaluate("__app.answer(__app.ses().qs[__app.ses().i].a+(%d<2?1:0)&3)"%i);sp.wait_for_timeout(230)
    sp.wait_for_selector("#result:not([hidden])");R["test_result_kept"]=sp.evaluate("JSON.stringify(Object.values(__app.S.setRes)[0].slice(0,2))")=="[3,5]"
    for k in range(2):   # 20 answers in lesson 2, most of them wrong
        sp.click('[data-act="home"]');sp.evaluate("__app.start('chapter',2)");sp.wait_for_selector("#play:not([hidden])")
        for i in range(10):
            sp.evaluate("__app.answer(__app.ses().qs[__app.ses().i].a+(%d<8?1:0)&3)"%i);sp.wait_for_timeout(200)
        sp.wait_for_selector("#result:not([hidden])")
    sp.click('#result [data-act="sendReport"]');sp.wait_for_selector("#dlg:not([hidden]) code",timeout=15000);rlink=sp.inner_text("#dlg code")
    # the teacher imports it
    tp.click('[data-act="tab"][data-v="rep"]');tp.fill("#imp",rlink);tp.click('[data-act="import"]');tp.wait_for_timeout(2500)
    R["report_imported"]="زهرا احمدی" in tp.inner_text("#stList")
    tp.click('[data-act="tab"][data-v="today"]');tp.wait_for_timeout(1500);today=tp.inner_text("#v-today")
    R["todo_test_result"]="«آزمون درس ۱» (یازدهم): ۱ از ۱ نفر" in today
    R["todo_publish_league"]="جدول لیگ یازدهم" in today
    R["message_seen_count"]="۱ از ۱ نفر دیده‌اند" in tp.inner_text("#msList")
    R["week_card"]="۱ از ۱ نفر این هفته تمرین کرده‌اند" in tp.inner_text("#wk") and tp.locator("#wk .days span").count()==7 and "ستاره‌های هفته" in tp.inner_text("#wk")
    R["attention_low_accuracy"]="زهرا احمدی" in tp.inner_text("#att") and "درستی" in tp.inner_text("#att")
    tp.wait_for_selector("#weak .hqi",timeout=6000);R["hardest_questions_with_text"]=tp.locator("#weak .hqi").count()>=1 and "✓" in tp.inner_text("#weak .hqi >> nth=0")
    R["weak_lesson_listed"]=tp.locator('#weak [data-act="tsQuick"]').count()>=1
    tp.click('#weak [data-act="tsQuick"] >> nth=0');tp.wait_for_timeout(400);R["quick_test_prefilled"]=tp.is_visible("#v-lg") and tp.locator("#tsL input:checked").count()==1 and tp.input_value("#tsT").startswith("مرور")
    tsr=tp.inner_text("#tsRes");R["test_results_table"]="۱ از ۱ نفر" in tsr and "میانگین ۶۰٪" in tsr
    tp.click('[data-act="tab"][data-v="today"]');tp.click('#att [data-act="stu"] >> nth=0');tp.wait_for_selector("#dlg:not([hidden]) textarea")
    R["student_window_activity_and_test"]=tp.locator("#dlg .days.me span").count()==14 and "آزمون درس ۱: بار اول ۳ از ۵" in tp.inner_text("#dlg")
    tp.fill("#dlg textarea","با خانواده‌اش صحبت کردم");tp.click("#dlg .btn >> nth=0");tp.click('#att [data-act="stu"] >> nth=0');tp.wait_for_selector("#dlg:not([hidden]) textarea")
    R["private_note_kept"]=tp.input_value("#dlg textarea")=="با خانواده‌اش صحبت کردم";tp.click("#dlg .btn >> nth=0")
    tp.screenshot(path="/tmp/teacher_today.png",full_page=True)
    R["errors"]=errs;b.close()
print(json.dumps(R,ensure_ascii=False,indent=1));bad=[k for k,v in R.items() if v is False or (k=="errors" and v)];print("FAILED: "+", ".join(bad) if bad else "all passed")
