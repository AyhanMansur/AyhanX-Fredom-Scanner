#!/usr/bin/env python3
# =============================================================================
#  AyhanX Freedom Scanner  —  IPv4 / IPv6 range + domain scanner → proxy link builder
#  Supports: VLESS · VMess · Trojan · Shadowsocks · Hysteria
#  Repo: https://github.com/AyhanMansur/AyhanX-Fredom-Scanner
# =============================================================================
import argparse, base64, concurrent.futures as cfut, ipaddress, itertools, json, os, platform
import random, re, shutil, socket, subprocess, sys, time, urllib.parse
from ipaddress import ip_network

# ───────── style (modern 256-color palette) ─────────
G   = "\033[38;5;46m"    # lime green      → success / active
Y   = "\033[38;5;214m"   # warm amber      → warnings
R   = "\033[38;5;196m"   # vivid red       → errors
C   = "\033[38;5;51m"    # bright aqua     → titles / cyan
B   = "\033[1m"          # bold
D   = "\033[2m"          # dim
N   = "\033[0m"          # reset
OKGREEN, WARNING, FAIL, ENDC = G, Y, R, N
LITBU   = "\033[38;5;39m"    # sky blue
YELLOW  = "\033[38;5;220m"   # soft gold
CYAN    = "\033[38;5;51m"    # bright aqua (same as C)
PURPLE  = "\033[38;5;135m"   # soft violet
BOLD    = B
colors  = [OKGREEN, LITBU, CYAN, PURPLE]

def info(*a): print(G + "[+]" + N, *a, flush=True)
def warn(*a): print(Y + "[!]" + N, *a, flush=True)
def die(*a):  print(R + "[x]" + N, *a, flush=True); sys.exit(1)
def head(t):  print(f"\n{B}{C}── {t} {'─' * max(2, 60 - len(t))}{N}")
def sh(cmd, t=60):
    try:
        return subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=t).stdout.strip()
    except Exception:
        return ""
def clear_screen():
    if not sys.stdout.isatty(): return
    if shutil.which("clear"): subprocess.run(["clear"], check=False)
    else: print("\033[2J\033[H", end="", flush=True)

BANNER = r"""
   █████████              █████                           █████ █████             █████████
  ███▒▒▒▒▒███            ▒▒███                           ▒▒███ ▒▒███             ███▒▒▒▒▒███
 ▒███    ▒███  █████ ████ ▒███████    ██████   ████████   ▒▒███ ███             ▒███    ▒▒▒   ██████   ██████   ████████   ████████    ██████  ████████
 ▒███████████ ▒▒███ ▒███  ▒███▒▒███  ▒▒▒▒▒███ ▒▒███▒▒███   ▒▒█████    ██████████▒▒█████████  ███▒▒███ ▒▒▒▒▒███ ▒▒███▒▒███ ▒▒███▒▒███  ███▒▒███▒▒███▒▒███
 ▒███▒▒▒▒▒███  ▒███ ▒███    ▒███ ▒███   ███████  ▒███ ▒███    ███▒███  ▒▒▒▒▒▒▒▒▒▒  ▒▒▒▒▒▒▒▒███▒███ ▒▒▒   ███████  ▒███ ▒███  ▒███ ▒███ ▒███████  ▒███ ▒▒▒
 ▒███    ▒███  ▒███ ▒███  ▒███ ▒███  ███▒▒███  ▒███ ▒███   ███ ▒▒███             ███    ▒███▒███  ███ ███▒▒███  ▒███ ▒███  ▒███ ▒███ ▒███▒▒▒   ▒███
 █████   █████ ▒▒███████  ████ █████▒▒████████ ████ █████ █████ █████           ▒▒█████████ ▒▒██████ ▒▒████████ ████ █████ ████ █████▒▒██████  █████
▒▒▒▒▒   ▒▒▒▒▒   ▒▒▒▒▒███ ▒▒▒▒ ▒▒▒▒▒  ▒▒▒▒▒▒▒▒ ▒▒▒▒ ▒▒▒▒▒ ▒▒▒▒▒ ▒▒▒▒▒             ▒▒▒▒▒▒▒▒▒   ▒▒▒▒▒▒   ▒▒▒▒▒▒▒▒ ▒▒▒▒ ▒▒▒▒▒ ▒▒▒▒ ▒▒▒▒▒  ▒▒▒▒▒▒  ▒▒▒▒▒
                ███ ▒███
               ▒▒██████
                ▒▒▒▒▒▒
"""
USER_REPO  = "https://github.com/AyhanMansur/AyhanX-Fredom-Scanner"
SCAN_TITLE = f"{B}{C}Proxy Scanner  ·  range / domain → link builder{N}"

# ───────── args ─────────
p = argparse.ArgumentParser(description="AyhanX Freedom Scanner")
for a in ("--template", "--mode", "--limit", "--threads", "--cdn", "--out"):
    p.add_argument(a)
for a in ("--yes", "--no-copy", "--fresh"):
    p.add_argument(a, action="store_true")
A = p.parse_args()

if os.name == "nt":
    os.system("")                       # enable ANSI colors on Windows 10+
try:    TTY = open("/dev/tty") if os.name != "nt" else sys.stdin
except Exception: TTY = sys.stdin if sys.stdin.isatty() else None
INTERACTIVE = not A.yes and TTY is not None
def ask(q, default=""):
    if not INTERACTIVE: return default
    print(f"{B}?{N} {q}" + (f" {D}[{default}]{N}" if default != "" else "") + ": ", end="", flush=True)
    return TTY.readline().strip() or default
def yes(q, default=True):
    return ask(q + (" (Y/n)" if default else " (y/N)"), "y" if default else "n").lower().startswith("y")

# ───────── scanning ─────────
def scan_host(host, timeout=2):
    if os.name == "nt":
        cmd = ["ping", "-n", "1", "-w", str(timeout * 1000)]
    elif sys.platform == "darwin":
        cmd = ["ping", "-c", "1", "-W", str(timeout * 1000)]
    else:
        cmd = ["ping", "-c", "1", "-W", str(timeout)]
        if ":" in host: cmd.insert(1, "-6")
    try:
        return subprocess.run(cmd + [host], capture_output=True, timeout=timeout + 2).returncode == 0
    except Exception:
        return False

def scan_many(hosts, threads, label):
    print(f"{random.choice(colors)}🔍 Scanning {label} ({len(hosts)}) with {threads} threads...{ENDC}")
    order = {h: i for i, h in enumerate(hosts)}
    active = []
    with cfut.ThreadPoolExecutor(threads) as ex:
        futs = {ex.submit(scan_host, h): h for h in hosts}
        for f in cfut.as_completed(futs):
            if f.result():
                active.append(futs[f]); print(f"{OKGREEN}   ✅ {futs[f]}{ENDC}")
    active.sort(key=order.get)
    return active

def expand_ranges(ranges, limit):
    out = []
    cap = limit if limit is not None else 65536
    for r in ranges:
        if len(out) >= cap: break
        try:
            n = ip_network(r, strict=False)
        except Exception as e:
            print(f"{FAIL}❌ {r}: {e}{ENDC}"); continue
        take = cap - len(out)
        if limit is None and n.num_addresses > 65536:
            warn(f"{r} is huge — capped at {take} hosts (use --limit to change)")
        out += [str(ip) for ip in itertools.islice(n.hosts(), take)]
    return out

def check_clean_ip(ip, cdn_host, port=443, timeout=6, max_ms=1500):
    r = sh(f"curl -s -o /dev/null -m{timeout} -w '%{{http_code}} %{{time_connect}}' "
           f"--resolve {cdn_host}:{port}:{ip} https://{cdn_host}:{port}/", timeout + 4)
    code, _, t = r.partition(" ")
    if not code or code == "000": return None
    try: ms = int(float(t or 0) * 1000)
    except Exception: ms = 9999
    return (ip, ms) if code in ("200", "204", "301", "302", "403") and ms <= max_ms else None

# ───────── proxy links ─────────
def _split(rest):
    pr = urllib.parse.urlparse('//' + rest)
    nl, q, fr = pr.netloc, pr.query, pr.fragment
    if nl.startswith("["):                       # [ipv6]:port
        h, _, ps = nl[1:].partition("]"); ps = ps.lstrip(":")
    else:
        h, _, ps = nl.partition(":")
    P = urllib.parse.parse_qs(q, keep_blank_values=True)
    for k, v in P.items(): P[k] = v[-1] if v else ''
    return h, (int(ps) if ps.isdigit() else 443), P, fr

def parse_proxy_link(link):
    link = link.strip()
    sc = link.split("://", 1)[0]
    if sc not in ("vless", "vmess", "trojan", "ss", "hysteria", "hysteria2"):
        raise ValueError("unsupported scheme")
    rest = link[len(sc) + 3:]
    if sc in ("vless", "trojan"):
        if "@" not in rest: raise ValueError(f"invalid {sc} link: missing '@'")
        ui, rest = rest.split("@", 1)
        h, pt, P, fr = _split(rest)
        return {"scheme": sc, "userinfo": ui, "host": h, "port": pt, "params": P, "fragment": fr, "raw": None}
    if sc == "vmess":
        b = rest + "=" * (-len(rest) % 4)
        try: d = json.loads(base64.b64decode(b).decode())
        except Exception as e: raise ValueError(f"invalid vmess link: {e}")
        return {"scheme": "vmess", "userinfo": None, "host": d.get("add", ""),
                "port": int(d.get("port") or 443), "params": {}, "fragment": "", "raw": d}
    if sc == "ss":
        fr = ""
        if "#" in rest: rest, fr = rest.split("#", 1)
        if "@" not in rest:
            b = rest + "=" * (-len(rest) % 4)
            try: rest = base64.b64decode(b).decode()
            except Exception: raise ValueError("invalid shadowsocks base64")
            if "@" not in rest: raise ValueError("invalid shadowsocks string")
        ui, hp = rest.split("@", 1)
        h, _, ps = hp.rpartition(":")
        return {"scheme": "ss", "userinfo": ui, "host": h, "port": int(ps) if ps.isdigit() else 443,
                "params": {}, "fragment": fr, "raw": None}
    h, pt, P, fr = _split(rest)                  # hysteria / hysteria2
    return {"scheme": sc, "userinfo": None, "host": h, "port": pt, "params": P, "fragment": fr, "raw": None}

def _qs(P): return '&'.join(f"{k}={urllib.parse.quote_plus(v)}" for k, v in P.items() if v)
def _hp(h, pt): return f"[{h}]:{pt}" if ":" in h else f"{h}:{pt}"
def build_proxy_link(c, h):
    sc = c["scheme"]
    if sc == "vmess":
        d = dict(c["raw"]); d["add"] = h
        return "vmess://" + base64.b64encode(json.dumps(d, separators=(",", ":"), ensure_ascii=False).encode()).decode()
    if sc == "ss":
        u = f"ss://{c['userinfo']}@{_hp(h, c['port'])}"
    elif sc in ("vless", "trojan"):
        u = f"{sc}://{c['userinfo']}@{_hp(h, c['port'])}"
    else:
        u = f"{sc}://{_hp(h, c['port'])}"
    q = _qs(c["params"])
    if q: u += f"?{q}"
    if c["fragment"]: u += f"#{c['fragment']}"
    return u

# ───────── lists / clipboard ─────────
def get_cached_list(url, cache_file):
    if A.fresh:
        try: os.remove(cache_file)
        except Exception: pass
    if os.path.exists(cache_file) and os.path.getsize(cache_file) > 0:
        try:
            items = [l.strip() for l in open(cache_file, encoding="utf-8")
                     if l.strip() and not l.startswith("#")]
            if items:
                info(f"loaded {len(items)} items from cache ({cache_file})"); return items
        except Exception: pass
    print(f"{LITBU}📡 Downloading list (cached for offline use)...{ENDC}")
    content = ""
    try:
        import urllib.request
        content = urllib.request.urlopen(url, timeout=20).read().decode("utf-8", "replace")
    except Exception as e:
        warn(f"{e} — trying curl")
        if shutil.which("curl"): content = sh(f"curl -fsSL -m 20 '{url}'", 30)
    if not content: die("download failed — check your connection")
    open(cache_file, "w", encoding="utf-8").write(content)
    items = [l.strip() for l in content.splitlines() if l.strip() and not l.startswith("#")]
    if not items: die("no items in downloaded file")
    info(f"cached {len(items)} items → {cache_file}")
    return items

def copy_to_clipboard(text):
    try:
        sysname = platform.system()
        if sysname == "Windows":
            subprocess.run(["clip"], input=text, text=True, check=True)
        elif sysname == "Darwin":
            subprocess.run(["pbcopy"], input=text, text=True, check=True)
        elif shutil.which("wl-copy"):
            subprocess.run(["wl-copy"], input=text, text=True, check=True)
        elif shutil.which("xclip"):
            subprocess.run(["xclip", "-selection", "clipboard"], input=text, text=True, check=True)
        else:
            warn("no clipboard tool (xclip / wl-copy) — results saved to file instead"); return
        info("copied to clipboard")
    except Exception as e:
        warn(f"clipboard: {e}")

# ═══════════════════════════════════════════════════════════════════════════
#  MAIN
# ═══════════════════════════════════════════════════════════════════════════
clear_screen()
print(f"{B}{C}{BANNER}{N}")
print(f"{D}        {SCAN_TITLE}{N}")
print(f"{D}        {USER_REPO}{N}\n")

if INTERACTIVE and not yes("Start scan?", True):
    print(f"{YELLOW}🚫 Cancelled.{ENDC}"); sys.exit(0)

# ── 1. template
head("1/4  Proxy link template")
print(f"  {D}vless / vmess / trojan / ss / hysteria — the address is replaced with each active host.{N}")
template = (A.template if A.template is not None else ask("Template (Enter = skip)", "")).strip()
pc = None
if template:
    try:
        pc = parse_proxy_link(template); info(f"template parsed · scheme: {pc['scheme']}")
    except Exception as e:
        warn(f"could not parse template: {e} — link generation skipped")

# ── 2. mode
head("2/4  What to scan")
if INTERACTIVE and not A.mode:
    print(f"  {B}1{N}) {G}IPv4 ranges{N}")
    print(f"  {B}2{N}) {C}IPv6 ranges{N}")
    print(f"  {B}3{N}) {Y}Domains{N}")
mode = (A.mode or ask("Choice", "1")).strip().lower()
mode = {"1": "ipv4", "2": "ipv6", "3": "domains", "ipv4": "ipv4", "ipv6": "ipv6",
        "domains": "domains", "domain": "domains"}.get(mode)
if not mode: die("--mode must be ipv4 | ipv6 | domains")

RD = ("https://raw.githubusercontent.com/AyhanMansur/AyhanX-Fredom-Scanner/refs/heads/main/"
      "%F0%9D%94%B8%F0%9D%95%AA%F0%9D%95%99%F0%9D%95%92%F0%9D%95%9F%F0%9D%95%8F-%F0%9D%94%BD"
      "%F0%9D%95%A3%F0%9D%95%96%F0%9D%95%95%F0%9D%95%A0%F0%9D%95%9E-%F0%9D%95%8A%F0%9D%95%94"
      "%F0%9D%95%92%F0%9D%95%9F%F0%9D%95%9F%F0%9D%95%96%F0%9D%95%A3-%F0%9F%A7%91%E2%80%8D"
      "%F0%9F%92%BB%F0%9F%8C%BF")
if mode == "domains":
    url, cache = ("https://raw.githubusercontent.com/AyhanMansur/AyhanX-Fredom-Scanner/"
                  "refs/heads/main/domains.txt"), "domains_cache.txt"
elif mode == "ipv6":
    url, cache = RD + "/IPV6.Range.txt", "ranges_v6_cache.txt"
else:
    url, cache = RD + "/IPV4.Range.txt", "ranges_v4_cache.txt"
items = get_cached_list(url, cache)

# ── 3. limits
head("3/4  Limits")
li = A.limit if A.limit is not None else ask("How many items to scan (Enter = all)", "")
lim = None
if li:
    try:
        lim = int(li)
        if lim <= 0: raise ValueError
    except ValueError:
        warn("invalid number — scanning all items"); lim = None
th = A.threads or ask("Parallel threads", "32")
try:    threads = max(1, min(256, int(th)))
except ValueError: threads = 32

# ── 4. scan
head("4/4  Scanning")
if mode == "domains":
    hosts = items[:lim] if lim else items
    label = "domains"
else:
    hosts = expand_ranges(items, lim)
    label = "IPv6 addresses" if mode == "ipv6" else "IPv4 addresses"
t0 = time.time()
active = scan_many(hosts, threads, label)
took = int(time.time() - t0)

head("Summary")
print(f"  scanned  {B}{len(hosts)}{N}   active  {B}{G}{len(active)}{N}   time  {took}s")
for it in active: print(f"  {OKGREEN}►{N} {it}")
if not active:
    warn("no active hosts found"); sys.exit(0)

# ── optional Cloudflare clean-IP verification
cdn = (A.cdn or "").strip().lower()
if not cdn and INTERACTIVE and mode != "domains":
    cdn = ask("Verify against a CDN domain? (Enter = skip)", "").strip().lower()
clean = []
if cdn:
    v4 = [h for h in active if re.match(r"^[\d.]+$", h)]
    if not shutil.which("curl"):
        warn("curl not found — clean-IP check skipped"); v4 = []
    if v4:
        head(f"Verifying against {cdn}")
        with cfut.ThreadPoolExecutor(16) as ex:
            for r in ex.map(lambda h: check_clean_ip(h, cdn), v4):
                if r: clean.append(r); print(f"  {OKGREEN}✔{N} {r[0]} ({r[1]}ms)")
        clean.sort(key=lambda t: t[1])
        info(f"{len(clean)}/{len(v4)} passed")
    else:
        warn("clean-IP check only supports IPv4 / resolved hosts — skipped")

# ── link generation
links = []
if pc:
    head(f"Generating {pc['scheme']} links")
    pool = [ip for ip, _ in clean] if clean else active
    for h in pool:
        try:
            l = build_proxy_link(pc, h); links.append(l); print(f"  {OKGREEN}➜{N} {l}")
        except Exception as e:
            warn(f"{h}: {e}")

# ── save + copy
out = A.out or "scan-results.txt"
try:
    with open(out, "w", encoding="utf-8") as f:
        f.write("# AyhanX Freedom Scanner — active hosts\n")
        for h in active: f.write(h + "\n")
        if clean:
            f.write("\n# clean (verified)\n")
            for ip, ms in clean: f.write(f"{ip}  # {ms}ms\n")
        if links:
            f.write("\n# links\n"); f.write("\n".join(links) + "\n")
    info(f"saved → {os.path.abspath(out)}")
except Exception as e:
    warn(f"{out}: {e}")

if not A.no_copy and yes("Copy results to clipboard?", False):
    copy_to_clipboard("\n".join(links) if links else "\n".join(active))

head("Done")
print(f"  active   {len(active)} / {len(hosts)}")
if clean: print(f"  clean    {len(clean)}")
if links: print(f"  links    {len(links)}")
print(f"  repo:    {USER_REPO}\n")