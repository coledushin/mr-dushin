"""Download originals straight from upload.wikimedia.org, slowly, retrying on 429."""
import hashlib, subprocess, urllib.parse, os, time, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ORIG = os.path.join(os.path.dirname(HERE), "originals")
jobs = [l.split("|") for l in open(sys.argv[1]).read().strip().splitlines()]
time.sleep(int(sys.argv[2]) if len(sys.argv) > 2 else 0)
for key, name in jobs:
    fn = name.replace(" ", "_"); h = hashlib.md5(fn.encode()).hexdigest()
    url = f"https://upload.wikimedia.org/wikipedia/commons/{h[0]}/{h[:2]}/{urllib.parse.quote(fn)}"
    out = os.path.join(ORIG, key + os.path.splitext(fn)[1].lower())
    for wait in (0, 120, 240, 480):
        time.sleep(wait)
        if os.path.exists(out) and os.path.getsize(out) > 20000: break
        r = subprocess.run(["curl", "-s", "-w", "%{http_code}", "-A", "classroom-site-builder/1.0 (educational use)", "-o", out, url], capture_output=True, text=True)
        if r.stdout == "200": break
        os.path.exists(out) and os.remove(out)
    print(key, r.stdout, flush=True); time.sleep(20)
