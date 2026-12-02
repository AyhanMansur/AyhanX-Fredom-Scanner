const $ = (s) => document.querySelector(s);
const RD =
  "https://raw.githubusercontent.com/AyhanMansur/AyhanX-Fredom-Scanner/refs/heads/main/";
const LISTS = {
  domains: RD + "domains.txt",
  ipv4:
    RD +
    "%F0%9D%94%B8%F0%9D%95%AA%F0%9D%95%99%F0%9D%95%92%F0%9D%95%9F%F0%9D%95%8F-%F0%9D%94%BD%F0%9D%95%A3%F0%9D%95%96%F0%9D%95%95%F0%9D%95%A0%F0%9D%95%9E-%F0%9D%95%8A%F0%9D%95%94%F0%9D%95%92%F0%9D%95%9F%F0%9D%95%9F%F0%9D%95%96%F0%9D%95%A3-%F0%9F%A7%91%E2%80%8D%F0%9F%92%BB%F0%9F%8C%BF/IPV4.Range.txt",
};
let mode = "ipv4",
  results = [],
  ctl = null,
  running = false;
const esc = (s) =>
  s.replace(
    /[&<>"]/g,
    (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c],
  );
const b64e = (s) => btoa(String.fromCharCode(...new TextEncoder().encode(s)));
const b64d = (s) =>
  new TextDecoder().decode(Uint8Array.from(atob(s), (c) => c.charCodeAt(0)));
function log(k, m) {
  const L = $("#log"),
    d = document.createElement("div");
  d.className = { i: "i", w: "w", e: "e" }[k];
  d.textContent = { i: "[+] ", w: "[!] ", e: "[x] " }[k] + m;
  L.appendChild(d);
  while (L.children.length > 60) L.removeChild(L.firstChild);
  L.scrollTop = L.scrollHeight;
}
document.querySelectorAll("#tabs button").forEach(
  (t) =>
    (t.onclick = () => {
      document
        .querySelectorAll("#tabs button")
        .forEach((x) => x.classList.remove("on"));
      t.classList.add("on");
      mode = t.dataset.m;
      $("#load").style.display = mode === "custom" ? "none" : "";
    }),
);
$("#clr").onclick = () => ($("#input").value = "");
$("#load").onclick = async () => {
  log("i", "downloading list…");
  try {
    const r = await fetch(LISTS[mode]);
    if (!r.ok) throw new Error("HTTP " + r.status);
    const t = (await r.text())
      .split(/\r?\n/)
      .map((l) => l.trim())
      .filter((l) => l && !l.startsWith("#"));
    $("#input").value = t.join("\n");
    log("i", `loaded ${t.length} items`);
  } catch (e) {
    log("e", "download failed: " + e.message);
  }
};
function expand(cidr, cap) {
  const m = cidr.match(/^(\d+)\.(\d+)\.(\d+)\.(\d+)(?:\/(\d+))?$/);
  if (!m) return [];
  const p = m[5] === undefined ? 32 : +m[5];
  const ip = ((+m[1] << 24) | (+m[2] << 16) | (+m[3] << 8) | +m[4]) >>> 0;
  const size = 2 ** (32 - p),
    start = p < 32 ? (ip & (~0 << (32 - p))) >>> 0 : ip,
    out = [];
  for (let i = p < 32 && size > 2 ? 1 : 0; i < size && out.length < cap; i++) {
    const v = (start + i) >>> 0;
    out.push([v >>> 24, (v >>> 16) & 255, (v >>> 8) & 255, v & 255].join("."));
  }
  return out;
}
function targets() {
  const lines = $("#input")
    .value.split(/\r?\n/)
    .map((l) => l.trim())
    .filter((l) => l && !l.startsWith("#"));
  let out = [];
  for (const l of lines) {
    if (/^[\d.]+(\/\d+)?$/.test(l))
      out.push(...expand(l, Math.min(65536, 200000 - out.length)));
    else if (!l.includes("/") && !l.includes(":")) out.push(l);
    if (out.length >= 200000) break;
  }
  if ($("#shuf").checked)
    for (let i = out.length - 1; i > 0; i--) {
      const j = (Math.random() * (i + 1)) | 0;
      [out[i], out[j]] = [out[j], out[i]];
    }
  return out.slice(0, Math.max(1, +$("#limit").value || 500));
}
async function probe(h, to, strict, tpl, sig) {
  const c = new AbortController(),
    t0 = performance.now(),
    tm = setTimeout(() => c.abort(), to);
  sig.addEventListener("abort", () => c.abort(), { once: true });
  try {
    await fetch(tpl.replace("{host}", h), {
      mode: "no-cors",
      cache: "no-store",
      signal: c.signal,
    });
    return { host: h, ms: Math.round(performance.now() - t0), s: "ok" };
  } catch (e) {
    const ms = Math.round(performance.now() - t0);
    if (!strict && !c.signal.aborted && ms > 10)
      return { host: h, ms, s: "tls?" };
    return null;
  } finally {
    clearTimeout(tm);
  }
}
const sorted = () => [...results].sort((a, b) => a.ms - b.ms);
function render(done, total) {
  const s = sorted();
  $("#s1").textContent = done;
  $("#s2").textContent = s.length;
  $("#s3").textContent = s.length ? s[0].ms + "ms" : "–";
  $("#s4").textContent = s.length
    ? Math.round(s.reduce((a, r) => a + r.ms, 0) / s.length) + "ms"
    : "–";
  $("#pb").style.width = (total ? (done / total) * 100 : 0) + "%";
  if (s.length)
    $("#res").innerHTML = s
      .slice(0, 500)
      .map(
        (r, i) =>
          `<div><span class="n">${i + 1}</span><span class="ar">►</span><span>${esc(r.host)}</span>${r.s !== "ok" ? '<span class="w">tls?</span>' : ""}<span class="ms">${r.ms}ms</span></div>`,
      )
      .join("");
}
$("#go").onclick = async () => {
  if (running) {
    ctl.abort();
    return;
  }
  const list = targets();
  if (!list.length) {
    log("w", "no valid targets (IPv4 CIDR / IP / domain)");
    return;
  }
  results = [];
  $("#res").innerHTML = '<div class="d">scanning…</div>';
  ctl = new AbortController();
  running = true;
  $("#go").textContent = "⏹ STOP";
  $("#go").classList.add("stop");
  const to = +$("#to").value || 3000,
    strict = $("#strict").checked,
    tpl = $("#probe").value || "https://{host}/",
    n = Math.min(100, Math.max(1, +$("#thr").value || 24));
  let i = 0,
    done = 0,
    last = 0;
  log("i", `🔍 scanning ${list.length} hosts with ${n} threads…`);
  const worker = async () => {
    while (i < list.length && !ctl.signal.aborted) {
      const h = list[i++],
        r = await probe(h, to, strict, tpl, ctl.signal);
      done++;
      if (r) {
        results.push(r);
        log("i", "✅ " + h + "  " + r.ms + "ms");
      }
      if (performance.now() - last > 250) {
        last = performance.now();
        render(done, list.length);
      }
    }
  };
  await Promise.all(Array.from({ length: n }, worker));
  render(done, list.length);
  if (!results.length)
    $("#res").innerHTML = '<div class="d">no active hosts found</div>';
  log(
    ctl.signal.aborted ? "w" : "i",
    (ctl.signal.aborted ? "stopped — " : "done — ") +
      `${results.length} active / ${done} scanned`,
  );
  running = false;
  $("#go").textContent = "🚀 START SCAN";
  $("#go").classList.remove("stop");
};
function mk(tpl, h) {
  tpl = tpl.trim();
  const hh = h.includes(":") ? `[${h}]` : h,
    sc = tpl.split("://")[0].toLowerCase();
  if (sc === "vmess") {
    const d = JSON.parse(b64d(tpl.slice(8)));
    d.add = h;
    return "vmess://" + b64e(JSON.stringify(d));
  }
  if (sc === "ss") {
    const [b, f] = tpl.slice(5).split("#");
    if (!b.includes("@")) {
      const d = b64d(b).replace(/@(\[[^\]]+\]|[^:@]+):/, `@${hh}:`);
      return "ss://" + b64e(d) + (f ? "#" + f : "");
    }
  }
  return tpl.replace(
    /^([a-z0-9]+:\/\/(?:[^@\/?#]*@)?)(\[[^\]]+\]|[^:\/?#]+)/i,
    (_, a) => a + hh,
  );
}
<<<<<<< HEAD
const hosts = () => sorted().map((r) => r.host);
const links = () => {
  const t = $("#tpl").value.trim();
  if (!t) return [];
  try {
    return hosts().map((h) => mk(t, h));
  } catch (e) {
    log("w", "template error: " + e.message);
    return [];
  }
};
const copy = async (t, l) => {
  if (!t) {
    log("w", "nothing to copy");
    return;
  }
  try {
    await navigator.clipboard.writeText(t);
    log("i", "✅ copied " + l);
  } catch {
    log("w", "clipboard blocked by browser");
  }
};
$("#cH").onclick = () => copy(hosts().join("\n"), "hosts");
$("#cL").onclick = () => copy(links().join("\n"), "links");
$("#dl").onclick = () => {
  const l = links(),
    t =
      "# AyhanX Freedom Scanner\n# https://github.com/AyhanMansur/AyhanX-Fredom-Scanner\n" +
      sorted()
        .map((r) => `${r.host}  # ${r.ms}ms ${r.s}`)
        .join("\n") +
      (l.length ? "\n\n# links\n" + l.join("\n") : "") +
      "\n";
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([t], { type: "text/plain" }));
  a.download = "scan-results.txt";
  a.click();
  URL.revokeObjectURL(a.href);
=======
const hosts=()=>sorted().map(r=>r.host);
const links=()=>{const t=$("#tpl").value.trim();if(!t)return[];try{return hosts().map(h=>mk(t,h))}catch(e){log("w","template error: "+e.message);return[]}};
const copy=async(t,l)=>{if(!t){log("w","nothing to copy");return}
  try{await navigator.clipboard.writeText(t);log("i","✅ copied "+l)}catch{log("w","clipboard blocked by browser")}};
$("#cH").onclick=()=>copy(hosts().join("\n"),"hosts");
$("#cL").onclick=()=>copy(links().join("\n"),"links");
$("#dl").onclick=()=>{
  const l=links(),t="# AyhanX Freedom Scanner\n# https://github.com/AyhanMansur/AyhanX-Fredom-Scanner\n"+
    sorted().map(r=>`${r.host}  # ${r.ms}ms ${r.s}`).join("\n")+(l.length?"\n\n# links\n"+l.join("\n"):"")+"\n";
  const a=document.createElement("a");a.href=URL.createObjectURL(new Blob([t],{type:"text/plain"}));
  a.download="scan-results.txt";a.click();URL.revokeObjectURL(a.href);
>>>>>>> a2657d53c63ee848827cb09eb322978998cc130d
};
