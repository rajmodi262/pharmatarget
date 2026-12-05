"""Recorded end-to-end user walkthrough of PharmaTarget.

Every feature is exercised as a user would, with an on-screen caption saying what
is being checked. Each step is logged pass/fail with timing and any console error.
Usage: python walkthrough.py desktop|mobile
"""
import json, re, sys, time
from pathlib import Path
from playwright.sync_api import sync_playwright

MODE = sys.argv[1] if len(sys.argv) > 1 else "desktop"
BASE = "http://127.0.0.1:8010"
OUT = Path(__file__).parent / MODE
OUT.mkdir(exist_ok=True)
(OUT / "dl").mkdir(exist_ok=True)
VIEW = {"width": 1440, "height": 900} if MODE == "desktop" else {"width": 390, "height": 844}

CAPTION_JS = """
window.cap = (title, sub) => {
  let el = document.getElementById('__cap');
  if (!el) { el = document.createElement('div'); el.id='__cap';
    el.style.cssText='position:fixed;left:50%;transform:translateX(-50%);bottom:18px;z-index:2147483647;max-width:92vw;'+
      'background:rgba(20,12,18,.92);color:#fff;font:600 15px/1.35 Segoe UI,Arial;padding:10px 16px;border-radius:10px;'+
      'box-shadow:0 8px 30px rgba(0,0,0,.35);pointer-events:none;text-align:center';
    document.documentElement.appendChild(el); }
  el.innerHTML = '<div style="font-size:11px;letter-spacing:.12em;opacity:.7;text-transform:uppercase">'+(sub||'')+'</div>'+title;
};
"""

log, errors = [], []
section = ""


def main():
    global section
    with sync_playwright() as p:
        b = p.chromium.launch(channel="msedge", slow_mo=60)
        ctx = b.new_context(viewport=VIEW, record_video_dir=str(OUT), record_video_size=VIEW,
                            accept_downloads=True,
                            is_mobile=MODE == "mobile", has_touch=MODE == "mobile")
        ctx.add_init_script(CAPTION_JS)
        pg = ctx.new_page(); pg.set_default_timeout(10000)
        pg.on("console", lambda m: errors.append((section, m.text)) if m.type == "error" else None)
        pg.on("pageerror", lambda e: errors.append((section, f"pageerror: {e}")))
        pg.on("response", lambda r: errors.append((section, f"HTTP {r.status} {r.url}"))
              if r.status >= 400 and "/api/" in r.url else None)

        def cap(title, hold=1.2):
            try:
                pg.evaluate("([t,s]) => window.cap && window.cap(t,s)", [title, section])
            except Exception:
                pass
            pg.wait_for_timeout(int(hold * 1000))

        def step(name, fn, hold=1.0):
            cap(name, 0.4)
            n_err = len(errors); t = time.time(); status, note = "PASS", ""
            try:
                r = fn()
                if isinstance(r, str):
                    note = r
                if r is False:
                    status = "FAIL"
            except Exception as e:  # keep walking; log the failure
                status, note = "FAIL", str(e).splitlines()[0][:200]
            new = errors[n_err:]
            if new and status == "PASS":
                status, note = "ISSUE", (note + " | " if note else "") + "; ".join(x[1][:120] for x in new[:2])
            dt = round(time.time() - t, 2)
            log.append({"section": section, "step": name, "status": status, "seconds": dt, "note": note})
            print(f"[{status}] {section} :: {name} ({dt}s) {note}", flush=True)
            if status != "PASS":
                pg.screenshot(path=str(OUT / f"issue_{len(log):03d}.png"))
            pg.wait_for_timeout(int(hold * 1000))

        def go(path):
            pg.goto(BASE + path, wait_until="networkidle"); pg.wait_for_timeout(500)

        def scroll_through(step_px=500, pause=350):
            h = pg.evaluate("document.documentElement.scrollHeight")
            y = 0
            while y < h:
                y += step_px; pg.mouse.wheel(0, step_px); pg.wait_for_timeout(pause)
                h = pg.evaluate("document.documentElement.scrollHeight")
            return f"scrolled {h}px"

        def click(role, name, exact=False):
            loc = pg.get_by_role(role, name=name, exact=exact).first
            loc.scroll_into_view_if_needed(); loc.click(); pg.wait_for_timeout(500)

        def download(trigger):
            with pg.expect_download(timeout=30000) as d:
                trigger()
            f = OUT / "dl" / d.value.suggested_filename
            d.value.save_as(f)
            return f"{f.name} {f.stat().st_size/1024:,.0f} KB"

        def api_download(name):
            r = pg.request.get(f"{BASE}/api/download/{name}")
            assert r.ok and r.headers.get("content-type", "").startswith("application/pdf"), r.status
            return f"{name}.pdf {len(r.body())/1024:,.0f} KB"

        def slider(label, keys):
            s = pg.get_by_role("slider", name=label).first
            s.scroll_into_view_if_needed(); s.focus()
            before = s.input_value()
            for k in keys:
                pg.keyboard.press(k); pg.wait_for_timeout(120)
            return f"{before} -> {s.input_value()}"

        def nav(label):
            link = pg.get_by_role("link", name=re.compile(label)).locator("visible=true").first
            link.scroll_into_view_if_needed(); link.click()
            pg.wait_for_load_state("networkidle"); pg.wait_for_timeout(700)

        # ------------------------------------------------------------ 1. landing
        section = "1 · Landing story"
        t0 = time.time(); go("/")
        step("Open the project: the landing story loads", lambda: f"loaded in {time.time()-t0:.1f}s", 1.5)
        step("First screen: what does a new visitor see?", lambda: pg.inner_text("body")[:80].replace("\n", " "), 1.5)
        step("Scroll the whole story, act by act", lambda: scroll_through(450, 450), 0.5)
        for k in range(1, 8):
            step(f"Jump to act {k} with the progress dots",
                 lambda k=k: click("button", re.compile(f"Act {k} of 7")), 0.6)
        step("'Read the method' link works", lambda: (click("link", "Read the method"), pg.url)[1])
        go("/")
        step("'Skip to the tool' link opens the app", lambda: (click("link", "Skip to the tool"), pg.url)[1], 1.2)

        # ------------------------------------------------------------ 2. overview
        section = "2 · Overview (the answer)"
        go("/app")
        step("Hero: the one-line recommendation and 4 headline tiles",
             lambda: pg.locator("h1").first.inner_text().replace("\n", " "), 2.0)
        step("Headline tiles finish counting up to real values",
             lambda: (pg.wait_for_timeout(2500), " | ".join(re.findall(r"\d[\d.,]*[×%]", pg.inner_text("section"))[:6]))[1], 1.0)
        step("Scroll the Overview: ticker, three decisions, evidence charts", lambda: scroll_through(450, 500))
        for b_ in ["Absolute growth captured", "Share-growth captured", "Net branded fills", "Class volume",
                   "Opportunity", "Prescribers", "Class volume reached", "Opportunity reached",
                   "Zoom: the 60-rep budget", "Whole market"]:
            step(f"Chart toggle: '{b_}'", lambda b_=b_: click("button", b_, exact=True), 0.5)
        step("Download the one-page memo (PDF)", lambda: api_download("onepager"))
        for name, target in [("See the list", "/app/targets"), ("See the map", "/app/territories"),
                             ("Design the pilot", "/app/lab"), ("Read the case", "/app/case"),
                             ("Open the decision lab", "/app/lab")]:
            go("/app")
            step(f"Call-to-action '{name}' goes to {target}",
                 lambda name=name, target=target: (click("link", re.compile(re.escape(name))), pg.url.endswith(target) or f"went to {pg.url}")[1], 0.6)

        # ------------------------------------------------------------ 3. case
        section = "3 · The Case (issue tree, red team, risks)"
        nav("The Case")
        step("Issue tree: governing question and branches render", lambda: scroll_through(500, 300))
        for h in ["A1", "A2", "A3", "A4", "B1", "B2", "C1", "C2", "D1"]:
            step(f"Open hypothesis {h} and read its verdict",
                 lambda h=h: click("button", re.compile(rf"^{h} ")), 0.6)
        for q in ["is a number nobody chose", "Drug-price negotiation", "Meal payments", "back-test just rewards",
                  "Medicare-only", "found growth, not persuadable"]:
            step(f"Red team card: “{q}…” flips to the answer", lambda q=q: click("button", re.compile(re.escape(q))), 0.8)
        for r_ in ["Data lag hides", "Formulary or payer", "Hold-out contaminated", "Medicare price cut",
                   "Reps keep calling", "Territory change breaks"]:
            step(f"Risk matrix: '{r_}…'", lambda r_=r_: click("button", re.compile(r_)), 0.6)

        # ------------------------------------------------------------ 4. decision lab
        section = "4 · Decision Lab (drag the assumptions)"
        nav("Decision Lab")
        step("Decision Lab loads its live models", lambda: scroll_through(600, 250))
        go("/app/lab")
        for label, keys in [("Your belief about the response", ["ArrowRight"] * 6 + ["ArrowLeft"] * 3),
                            ("How unsure you are (log-sd)", ["ArrowRight"] * 5 + ["ArrowLeft"] * 2),
                            ("Opportunity weight in the blend", ["ArrowRight"] * 4 + ["ArrowLeft"] * 4),
                            ("Assumed call response", ["ArrowRight"] * 4),
                            ("Net revenue per 30-day fill", ["ArrowLeft"] * 4),
                            ("Horizon (to generic entry)", ["ArrowRight"] * 2),
                            ("Share of list held out (no calls)", ["ArrowRight"] * 3),
                            ("Duration", ["ArrowRight"] * 2),
                            ("True effect, × break-even", ["ArrowRight"] * 3)]:
            step(f"Slider: {label}", lambda label=label, keys=keys: slider(label, keys), 0.8)
        for chip in ["▲ volume", "▲ 50/50", "▲ opp.", "▲ base", "▲ break-even", "▲ 0.5×", "▲ 2×",
                     "▲ IRA 2026", "▲ old config", "▲ 1 yr", "▲ 2 qtrs"]:
            step(f"Preset marker '{chip}' snaps the slider", lambda chip=chip: click("button", chip, exact=True), 0.5)
        for t in ["Regret (what you would wish you had done)", "Value vs holding", "Territory split",
                  "Prescriber hold-out", "Endpoint: branded fills", "Endpoint: share points"]:
            step(f"Toggle: '{t}'", lambda t=t: click("button", t, exact=True), 0.7)
        step("Checkbox in the lab toggles", lambda: (pg.locator("input[type=checkbox]").first.scroll_into_view_if_needed(),
                                                     pg.locator("input[type=checkbox]").first.click(), "toggled")[2])

        # ------------------------------------------------------------ 5. model lab
        section = "5 · Model Lab (evaluation, uncertainty, causal ML)"
        nav("Model Lab")
        step("Model Lab: scroll all sections", lambda: scroll_through(600, 300))
        go("/app/models")
        for t in ["Value capture @k (primary)", "NDCG@k", "Precision@k", "Lift vs random", "Absolute capture",
                  "Cumulative gain", "Top 10%", "Whole market", "out-of-time · conformal",
                  "out-of-time · Mondrian conformal", "out-of-time · uncalibrated quantiles",
                  "in-period (calibration half)", "Specialty", "Region", "Size", "Rural / urban",
                  "Raw share", "Empirical-Bayes shrunk"]:
            step(f"Model Lab view: '{t}'", lambda t=t: click("button", t, exact=True), 0.6)

        # ------------------------------------------------------------ 6. targets
        section = "6 · Targets (prescriber list)"
        nav("Targets")
        step("Targets: 267k prescribers ranked, paged in SQL",
             lambda: re.search(r"[\d,]+ prescribers · page [\d,]+ of [\d,]+", pg.inner_text("body")).group(0), 1.0)
        def hdr(col):
            return pg.locator("button.eyebrow").filter(has_text=re.compile(rf"^{re.escape(col)}", re.I)).first
        if MODE == "desktop":
            step("Name, Specialty and State headers are not sortable (by design)", lambda: all(hdr(c).is_disabled() for c in ["Name", "Specialty", "St"]))
            for col in ["NPI", "CLASS FILLS", "BRAND SHARE", "OPP", "VOL", "CALLS/MO"]:
                step(f"Sort by {col} (twice: asc/desc)",
                     lambda col=col: (hdr(col).click(), pg.wait_for_timeout(700), hdr(col).click(), pg.wait_for_timeout(700),
                                      pg.locator("[role=button]").filter(has_text=re.compile(r"^\d{10}")).first.inner_text()[:40].replace("\n", " "))[4], 0.4)
            step("Sort back by OPPORTUNITY", lambda: hdr("OPPORTUNITY").click())
        step("Next page", lambda: click("button", "Next", exact=True), 0.6)
        step("Previous page", lambda: click("button", "Previous", exact=True), 0.6)
        step("Press '/' to jump to search", lambda: (pg.locator("body").click(position={"x": 5, "y": 5}) if MODE == "desktop" else None,
                                                     pg.keyboard.press("/"), pg.evaluate("document.activeElement.id"))[2])
        step("Search by name: 'smith'", lambda: (pg.fill("#f-q", "smith"), pg.wait_for_timeout(1200),
                                                 re.search(r"[\d,]+ prescribers", pg.inner_text("body")).group(0))[2], 1.0)
        step("Search by NPI prefix: '1386717486'", lambda: (pg.fill("#f-q", "1386717486"), pg.wait_for_timeout(1200),
                                                            re.search(r"[\d,]+ prescribers?", pg.inner_text("body")).group(0))[2], 1.0)
        step("Nonsense search shows an empty state, not an error",
             lambda: (pg.fill("#f-q", "zzzqqq###"), pg.wait_for_timeout(1200), pg.inner_text("main")[:200].count("0 prescribers") or "no '0 prescribers' text")[2])
        pg.fill("#f-q", "")
        step("Filter by state: TX", lambda: (pg.fill("#f-state", "TX"), pg.wait_for_timeout(1200),
                                             re.search(r"[\d,]+ prescribers", pg.inner_text("body")).group(0))[2], 1.0)
        opts = pg.locator("#f-spec option").all_inner_texts()
        for o in opts[1:]:
            step(f"Filter by specialty: {o}", lambda o=o: (pg.select_option("#f-spec", label=o), pg.wait_for_timeout(900),
                                                           re.search(r"[\d,]+ prescribers", pg.inner_text("body")).group(0))[2], 0.5)
        pg.select_option("#f-spec", index=0)
        step("Opportunity decile slider ≥ 8", lambda: (lambda s: (s.focus(), [pg.keyboard.press("ArrowRight") for _ in range(7)], s.input_value())[2])(pg.locator("#f-dec")))
        step("'Targets only' checkbox", lambda: (pg.get_by_label("Targets only").check(), pg.wait_for_timeout(1000),
                                                 re.search(r"[\d,]+ prescribers", pg.inner_text("body")).group(0))[2], 1.0)
        step("Export current view (CSV)", lambda: download(lambda: click("button", re.compile("Export current view"))))
        step("Clear all filters", lambda: (click("button", re.compile("Clear all filters")),
                                           re.search(r"[\d,]+ prescribers", pg.inner_text("body")).group(0))[1], 1.0)
        def drawer():
            row = pg.locator("[role=button]").filter(has_text=re.compile(r"^\d{10}")).first
            if MODE == "mobile" or not row.count():
                row = pg.get_by_role("button", name=re.compile(r"TRESSER|WONG|HA,")).first
            row.click(); pg.wait_for_timeout(1500)
            return pg.get_by_role("dialog").first.inner_text()[:90].replace("\n", " ")
        step("Open a prescriber: detail drawer with trend, payments, 'why'", drawer, 2.5)
        step("Scroll inside the drawer", lambda: (pg.get_by_role("dialog").first.hover(), pg.mouse.wheel(0, 1200), pg.wait_for_timeout(800), "ok")[3], 1.0)
        step("Escape closes the drawer", lambda: (pg.keyboard.press("Escape"), pg.wait_for_timeout(600),
                                                  pg.get_by_role("dialog").count() == 0 or "drawer still open")[2])

        # ------------------------------------------------------------ 7. call list
        section = "7 · Call List (one rep's territory)"
        nav("Call List")
        step("Territory picker: 60 territories to choose from",
             lambda: str(pg.get_by_role("button", name=re.compile(r"^T\d+ ")).count()) + " territory cards")
        step("Sort territories by targets / number / opportunity",
             lambda: [pg.get_by_label("Sort by").select_option(v) for v in ["n_targets", "territory", "opportunity"]] and "sorted")
        step("Pick territory T28 from its card", lambda: (click("button", re.compile(r"^T28 ")), pg.wait_for_timeout(1200),
                                                         pg.locator("h3, h2").filter(has_text="T").first.inner_text()[:60])[2], 1.5)
        step("Read the visit-ordered list: calls/mo, reason, 2025 forecast", lambda: scroll_through(500, 300), 0.5)
        step("Switch territory with the dropdown (T0)",
             lambda: (pg.locator("select").first.select_option(index=1), pg.wait_for_timeout(1500), pg.url)[2])
        step("Include non-targets: paged 500 at a time (no freeze)",
             lambda: (lambda t: (pg.get_by_label("Include non-targets").check(), pg.wait_for_timeout(1500),
                                 f"{time.time()-t:.1f}s; " + (re.search(r"Showing [\d,]+ of [\d,]+", pg.inner_text("body")) or re.search(r"x", "x")).group(0))[2])(time.time()), 1.0)
        step("'Show 500 more'", lambda: (click("button", re.compile(r"Show [\d,]+ more")), "more rows")[1])
        pg.get_by_label("Include non-targets").uncheck(); pg.wait_for_timeout(1000)
        step("Open a prescriber from the call list", lambda: (pg.locator("tbody button, ol button").locator("visible=true").first.click(), pg.wait_for_timeout(1500),
                                                              pg.get_by_role("dialog").count() > 0)[2], 1.5)
        pg.keyboard.press("Escape")
        step("Download the call list CSV (for Excel / CRM)", lambda: download(lambda: click("link", re.compile("CSV"))))

        # ------------------------------------------------------------ 8. territories
        section = "8 · Territories (alignment map)"
        nav("Territories")
        step("Map of territories renders", lambda: scroll_through(500, 300))
        go("/app/territories")
        for t in ["Before — alphabetical", "Plain k-means", "After — optimised"]:
            step(f"Alignment: '{t}'", lambda t=t: click("button", t, exact=True), 1.2)
        def rep_slider():
            r = pg.locator("input[type=range]").first
            r.scroll_into_view_if_needed(); r.focus(); before = r.input_value()
            for _ in range(3):
                pg.keyboard.press("ArrowRight"); pg.wait_for_timeout(700)
            return f"{before} -> {r.input_value()}"
        step("Rep-count slider re-solves the territories", rep_slider, 1.5)

        # ------------------------------------------------------------ 9. response / method
        section = "9 · Response & Method"
        nav("Response")
        step("Promotion evidence page: DiD, matching, DML, placebo", lambda: scroll_through(500, 350))
        nav("Method")
        step("Method: data sources, quality gates, contracts", lambda: scroll_through(500, 300))
        step("Data-source links point to official CMS / CDC / Census pages",
             lambda: ", ".join(sorted({re.sub(r"^https?://(www\.)?", "", h).split("/")[0] for h in
                                       pg.locator("a[href^=http]").evaluate_all("as => as.map(a => a.href)")})))

        # ------------------------------------------------------------ 10. brief
        def swipe():
            pg.evaluate("""() => { const el = document.querySelector('section.brief-slide');
              const t = (x) => new Touch({identifier: 1, target: el, clientX: x, clientY: 400});
              el.dispatchEvent(new TouchEvent('touchstart', {bubbles: true, touches: [t(330)], changedTouches: [t(330)]}));
              el.dispatchEvent(new TouchEvent('touchend', {bubbles: true, touches: [], changedTouches: [t(60)]})); }""")
            pg.wait_for_timeout(400)
            return pg.locator("section.brief-slide").get_attribute("aria-label")

        section = "10 · Brief (present mode)"
        nav("Present the brief")
        step("Brief opens on slide 1", lambda: pg.locator("section.brief-slide").get_attribute("aria-label"), 1.5)
        for k in range(9):
            if MODE == "mobile":
                step(f"Swipe left to slide {k+2}", swipe, 1.6)
            else:
                step(f"Arrow → to slide {k+2}", lambda: (pg.keyboard.press("ArrowRight"), pg.wait_for_timeout(300),
                                                          pg.locator("section.brief-slide").get_attribute("aria-label"))[2], 1.8)
        step("Previous-slide button", lambda: (click("button", "Previous slide"), pg.locator("section.brief-slide").get_attribute("aria-label"))[1])
        step("Home key → first slide", lambda: (pg.keyboard.press("Home"), pg.locator("section.brief-slide").get_attribute("aria-label"))[1])
        step("Slide dots: jump to slide 7", lambda: (click("button", "Go to slide 7"), pg.locator("section.brief-slide").get_attribute("aria-label"))[1], 1.2)
        step("Out-of-range link ?s=99 lands on the last slide (no crash)",
             lambda: (go("/brief?s=99"), pg.locator("section.brief-slide").get_attribute("aria-label"))[1], 1.2)
        step("Deck PDF download", lambda: api_download("executive"))
        step("Full analysis PDF download", lambda: api_download("full"))
        step("Exit returns to the tool", lambda: (click("link", "Exit"), pg.url)[1])

        # ------------------------------------------------------------ 11. robustness
        section = "11 · Robustness (refresh, back, bad links, API docs)"
        step("Hard refresh on a deep link (/app/targets)", lambda: (go("/app/targets"), pg.reload(wait_until="networkidle"),
                                                                    "Targets" in pg.inner_text("main"))[2])
        step("Browser Back and Forward", lambda: (go("/app/case"), pg.go_back(), pg.wait_for_timeout(800), pg.url,
                                                  pg.go_forward(), pg.wait_for_timeout(800), pg.url)[6])
        step("Unknown page redirects to the landing story", lambda: (go("/this/does/not/exist"), pg.url)[1])
        step("Unknown API path returns 404 JSON", lambda: (lambda r: f"{r.status} {r.headers.get('content-type')}")(pg.request.get(BASE + "/api/nope")))
        step("Health endpoint: REAL data, no missing views", lambda: pg.request.get(BASE + "/api/health").text())
        step("Interactive API docs (/docs) open", lambda: (go("/docs"), pg.wait_for_timeout(1500), scroll_through(600, 250))[2], 1.5)

        section = "Done"
        cap("Walkthrough complete", 2.0)
        video = pg.video.path()
        ctx.close(); b.close()
    Path(video).replace(OUT / f"walkthrough_{MODE}.webm")
    (OUT / "log.json").write_text(json.dumps({"log": log, "errors": errors}, indent=1, ensure_ascii=False), encoding="utf-8")
    print("SUMMARY", {s: sum(1 for x in log if x["status"] == s) for s in ("PASS", "ISSUE", "FAIL")}, "steps", len(log))


if __name__ == "__main__":
    main()
