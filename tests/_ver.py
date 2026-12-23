# Seeded test students have already seen this version's "what's new": "__VER__" in an init script becomes the app's version.
import json,os
import playwright.sync_api as _pw
VER=json.load(open(os.path.join(os.path.dirname(__file__),"..","src","version.json")))["version"]
_orig=_pw.BrowserContext.add_init_script
def _add(self,script=None,**k):return _orig(self,script.replace("__VER__",VER) if isinstance(script,str) else script,**k)
_pw.BrowserContext.add_init_script=_add
