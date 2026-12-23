# Seeded test students have already seen this version's "what's new" and picked a look:
# "seenVer:'__VER__'" in an init script becomes "look:1,seenVer:'<the app's version>'".
import json,os
import playwright.sync_api as _pw
VER=json.load(open(os.path.join(os.path.dirname(__file__),"..","src","version.json")))["version"]
_orig=_pw.BrowserContext.add_init_script
def _add(self,script=None,**k):return _orig(self,script.replace("seenVer:'__VER__'","look:1,seenVer:'"+VER+"'").replace("__VER__",VER) if isinstance(script,str) else script,**k)
_pw.BrowserContext.add_init_script=_add
