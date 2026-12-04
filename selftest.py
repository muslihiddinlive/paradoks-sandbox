import base64, json, os, re, sys, time, urllib.request, urllib.error
MODE = os.environ.get("SANDBOX_MODE", "linux")
KEY = os.environ["SANDBOX_KEY"]
log = open("sandbox.url").read()
m = re.findall(r"(https://[a-z0-9-]+\.(?:trycloudflare\.com|lhr\.life))", log)
if not m:
    print("RESULT FAIL tunnel_url_yoq"); sys.exit(1)
BASE = m[-1]
print("TUNNEL", BASE, "MODE", MODE, flush=True)
OUT_HEAD = ["TUNNEL " + BASE, "MODE " + MODE]
res = []
OUT = []


def emit(line):
    OUT.append(line)
    print(line, flush=True)


def annotate(title, lines):
    msg = "%0A".join(x.replace("%", "%25").replace("\r", "").replace("\n", " ") for x in lines)
    print("::notice title=" + title + "::" + msg[:60000], flush=True)


def call(path, body=None, key=KEY, timeout=40):
    req = urllib.request.Request(BASE + path, data=json.dumps(body or {}).encode(), method="POST", headers={"x-key": key, "content-type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, json.load(r)
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.load(e)
        except Exception:
            return e.code, {"ok": False, "error": "json emas"}


def check(name, cond, extra=""):
    res.append(cond)
    emit(("RESULT PASS " if cond else "RESULT FAIL ") + name + (" | " + str(extra)[:300] if extra else ""))


# tunnel tayyor bo'lguncha kutish (Cloudflare DNS)
up = False
for i in range(60):
    try:
        with urllib.request.urlopen(BASE + "/ping", timeout=10) as r:
            if r.status == 200:
                up = True
                break
    except Exception:
        pass
    time.sleep(2)
check("tunnel_orqali_ping", up)
if not up:
    sys.exit(1)

s, r = call("/info", key="notogri"); check("noto'g'ri_kalit_401", s == 401, s)
s, r = call("/info"); check("info", s == 200 and r.get("os") == MODE, r)
W, H = (r.get("screen") or {}).get("width"), (r.get("screen") or {}).get("height")
emit(f"EKRAN {W} {H}")


def shot(tag, keep=False):
    s, r = call("/screenshot", {"format": "jpeg", "scale": 0.5})
    ok = s == 200 and r.get("base64")
    black = None
    if ok:
        b = base64.b64decode(r["base64"])
        try:
            from PIL import Image, ImageStat
            import io
            im = Image.open(io.BytesIO(b)).convert("L")
            st = ImageStat.Stat(im)
            black = st.stddev[0] < 2
        except Exception:
            pass
        if keep:
            print("::notice title=SHOT_" + tag + "::" + r["base64"][:60000], flush=True)
    check("skrinshot_" + tag, ok and (black is not True or tag == "boshlang'ich"), f"{r.get('mime')} {r.get('width')}x{r.get('height')} bytes={len(r.get('base64',''))} bir_xil_rang={black}")


shot("boshlang'ich")
echo = "echo hello_sandbox"
s, r = call("/exec", {"cmd": echo}); check("exec", s == 200 and "hello_sandbox" in r.get("output", ""), r.get("output"))

if MODE == "linux":
    s, r = call("/launch", {"cmd": "xterm -geometry 90x25+80+80 -bg black -fg green", "wait_s": 2}); check("xterm_launch", r.get("running"), r)
    time.sleep(1); call("/click", {"x": 300, "y": 250}); call("/type", {"text": "echo salom_linux > $HOME/sandbox/out.txt"}); call("/key", {"keys": "enter"}); time.sleep(1)
    s, r = call("/exec", {"cmd": "cat $HOME/sandbox/out.txt"}); check("klaviatura_xterm", "salom_linux" in r.get("output", ""), r.get("output"))
elif MODE == "windows":
    s, r = call("/launch", {"cmd": "notepad.exe", "wait_s": 3}); check("notepad_launch", r.get("running"), r)
    time.sleep(2); call("/click", {"x": 300, "y": 300}); s, r = call("/type", {"text": "salom_windows paradoks"}); check("windows_type", s == 200, r)
elif MODE == "android":
    s, r = call("/exec", {"cmd": "adb devices", "wait": 8}); check("adb_devices", "emulator" in r.get("output", ""), r.get("output"))
    s, r = call("/exec", {"cmd": "adb shell getprop ro.build.version.release", "wait": 8}); emit("ANDROID " + str(r.get("output")))
    s, r = call("/exec", {"cmd": "adb shell am start -a android.settings.SETTINGS", "wait": 8}); check("settings_launch", r.get("code") == 0, r.get("output"))
    time.sleep(3)
    s, r = call("/key", {"keys": "home"}); check("android_home_key", s == 200, r)
    s, r = call("/click", {"x": 540, "y": 1200}); check("android_tap", s == 200, r)
time.sleep(1.5)
shot("ilovadan_keyin", keep=True)
annotate("SELFTEST_PARTIAL", OUT_HEAD + OUT)

s, r = call("/install", {"url": "https://github.com/muslihiddinlive/paradoks-mcp/archive/refs/heads/main.zip", "name": "t.zip", "wait": 9})
jid = r.get("job_id")
for _ in range(25):
    if not r.get("running"):
        break
    time.sleep(1); s, r = call("/job", {"job_id": jid})
check("install_zip", r.get("code") == 0 and "ochildi" in r.get("output", ""), r.get("output", "")[-200:])
s, r = call("/info"); emit("INFO " + json.dumps(r))
emit(f"SUMMARY {sum(res)} / {len(res)}")
annotate("SELFTEST", OUT_HEAD + OUT)
call("/shutdown")
sys.exit(0 if all(res) else 1)
