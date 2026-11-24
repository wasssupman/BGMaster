#!/usr/bin/env python3
"""Production gate check for ArtSource/<Theme>/PRODUCTION.md (blender-director briefs).

It checks only what the skills already require, and only facts a script can verify:
  1. a phase logged PASS/SHIP in the gate log has its checkbox ticked, and a ticked phase has a log entry
  2. every cited `Renders/...` file exists, and no evidence cites a mutable "latest" capture
  3. the final QA (phase 12) carries a verdict from an independent reviewer
  4. every revision has Before + After evidence (After newer than Before, different files),
     an independent QA verdict, and a Docs updated line - or an explicit
     "Verification skipped (user instruction)" line
Quality itself (does it look right?) is judged by the independent QA agent, not here.

Usage:
  production_check.py [PRODUCTION.md ...]   check the given briefs (default: all), print the report
  production_check.py --hook                Claude Code Stop hook: reads the hook JSON on stdin, checks the
                                            themes whose files changed this session, blocks the stop on failure
                                            (gives up after 3 blocks for the same failures and warns the user)
"""
import glob, hashlib, json, os, re, sys, time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
STATE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".state")
MAX_BLOCKS = 3
VERDICT = r"(SHIP WITH NOTES|NO-SHIP|SHIP)"
MUTABLE = {"Renders/unity_view.png", "Renders/unity_floor_debug.png"}   # overwritten by every Unity build


def expand(ref):
    """Renders/a_{x,y}.png -> [Renders/a_x.png, Renders/a_y.png]"""
    m = re.search(r"\{([^}]*)\}", ref)
    if not m:
        return [ref]
    out = []
    for part in m.group(1).split(","):
        out += expand(ref[:m.start()] + part.strip() + ref[m.end():])
    return out


def renders_refs(text):
    refs = []
    for tok in re.findall(r"`(Renders/[^`\s]+)`", text):
        refs += expand(tok)
    return refs


def split_entries(log):
    """Top-level gate-log bullets: '- **Phase 3 Modeling: PASS.**' / '- **Revision 1 (user): ...**'"""
    entries, cur = [], None
    for line in log.splitlines():
        if line.startswith("- **"):
            cur = [line]
            entries.append(cur)
        elif cur is not None:
            cur.append(line)
    return ["\n".join(e) for e in entries]


def field(entry, label):
    m = re.search(r"\*\*" + re.escape(label) + r":?\*\*:?\s*(.*)", entry)
    return m.group(1).strip() if m else None


def check_brief(path):
    errs = []
    base = os.path.dirname(path)
    theme = os.path.basename(base)
    text = open(path, encoding="utf-8").read()

    def exists(ref):
        return os.path.isfile(os.path.join(base, ref))

    # 1. checkboxes vs gate log
    boxes = {int(n): mark.strip().lower() == "x"
             for mark, n in re.findall(r"^- \[( |x|X)\] (\d+) ", text, re.M)}
    log = text.split("## Gate log", 1)[1] if "## Gate log" in text else ""
    if not log:
        errs.append("'## Gate log' section missing")
    entries = split_entries(log)
    passed = {}
    for e in entries:
        m = re.match(r"- \*\*Phase (\d+)[^:]*:\s*" + VERDICT + r"?(PASS)?", e)
        if m and (m.group(2) or m.group(3)):
            passed[int(m.group(1))] = e
    for n, ticked in sorted(boxes.items()):
        if n in passed and not ticked:
            errs.append(f"phase {n} is PASS/SHIP in the gate log but its checkbox is not ticked")
        if ticked and n not in passed:
            errs.append(f"phase {n} checkbox is ticked but the gate log has no PASS/SHIP entry for it")

    # 2. evidence files
    for ref in sorted(set(renders_refs(text))):
        if ref in MUTABLE:
            errs.append(f"`{ref}` is a mutable 'latest' capture (overwritten by every build) - cite the time-stamped file")
        elif not exists(ref):
            errs.append(f"cited evidence `{ref}` does not exist")
    for tok in sorted(set(re.findall(r"`([^`/\s]+\.(?:png|jpg|jpeg|json|mp4))`", text))):
        if exists("Renders/" + tok) or "Renders/" + tok in MUTABLE:
            errs.append(f"`{tok}` is cited without the `Renders/` prefix, so it cannot be checked - write `Renders/{tok}`")

    # 3. final QA must be independent
    if 12 in passed:
        v = field(passed[12], "Visual QA (independent)")
        if not v or not re.search(VERDICT, v):
            errs.append("phase 12 has no '**Visual QA (independent):** <SHIP|SHIP WITH NOTES|NO-SHIP> ...' line "
                        "(the verdict must come from a separate reviewer agent, not the builder)")

    # 4. revisions
    for e in entries:
        m = re.match(r"- \*\*Revision (\d+)", e)
        if not m:
            continue
        rev = f"revision {m.group(1)}"
        skipped = field(e, "Verification skipped (user instruction)")
        if skipped:
            continue
        before = [r for r in renders_refs(field(e, "Before") or "") if exists(r)]
        after = [r for r in renders_refs(field(e, "After") or "") if exists(r)]
        if not before:
            errs.append(f"{rev}: no '**Before:**' line citing an existing `Renders/...` capture taken before the change")
        if not after:
            errs.append(f"{rev}: no '**After:**' line citing an existing `Renders/...` capture taken after the change")
        if before and after:
            if set(before) & set(after):
                errs.append(f"{rev}: Before and After cite the same file (evidence was overwritten)")
            elif max(os.path.getmtime(os.path.join(base, r)) for r in before) >= \
                    min(os.path.getmtime(os.path.join(base, r)) for r in after):
                errs.append(f"{rev}: an After capture is not newer than the Before captures")
        q = field(e, "QA (independent)")
        if not q or not re.search(VERDICT, q):
            errs.append(f"{rev}: no '**QA (independent):** <SHIP|SHIP WITH NOTES|NO-SHIP> ...' line")
        if not field(e, "Docs updated"):
            errs.append(f"{rev}: no '**Docs updated:**' line (brief tables / source comments that described the old state)")
    return theme, errs


def all_briefs():
    return sorted(glob.glob(os.path.join(ROOT, "ArtSource", "*", "PRODUCTION.md")))


def touched_since(theme, t0):
    for d in (os.path.join(ROOT, "ArtSource", theme), os.path.join(ROOT, "Assets", "Art", theme)):
        for dirpath, _, files in os.walk(d):
            for f in files:
                try:
                    if os.path.getmtime(os.path.join(dirpath, f)) >= t0:
                        return True
                except OSError:
                    pass
    return False


def session_start(payload):
    tp = payload.get("transcript_path") or ""
    try:
        st = os.stat(tp)
        return getattr(st, "st_birthtime", st.st_ctime)
    except OSError:
        return time.time() - 12 * 3600


def hook():
    try:
        payload = json.load(sys.stdin)
    except ValueError:
        payload = {}
    t0 = session_start(payload)
    failures = []
    for b in all_briefs():
        theme = os.path.basename(os.path.dirname(b))
        if not touched_since(theme, t0):
            continue
        _, errs = check_brief(b)
        failures += [f"[{theme}] {e}" for e in errs]

    sid = re.sub(r"[^\w-]", "_", payload.get("session_id") or "nosession")
    state_path = os.path.join(STATE_DIR, sid + ".json")
    if not failures:
        if os.path.exists(state_path):
            os.remove(state_path)
        return 0

    sig = hashlib.sha1("\n".join(failures).encode()).hexdigest()
    try:
        state = json.load(open(state_path))
    except (OSError, ValueError):
        state = {}
    if state.get("sig") != sig:
        state = {"sig": sig, "blocks": 0}
    state["blocks"] += 1
    os.makedirs(STATE_DIR, exist_ok=True)
    json.dump(state, open(state_path, "w"))

    listing = "\n".join("- " + f for f in failures)
    if state["blocks"] <= MAX_BLOCKS:
        print(json.dumps({
            "decision": "block",
            "reason": "Production gate check failed (blender-director evidence rules, .claude/hooks/production_check.py). "
                      "Fix these before finishing, or ask the user and record "
                      "'**Verification skipped (user instruction):** <their words>' on the revision:\n" + listing,
        }))
    else:
        print(json.dumps({"systemMessage": "⚠ 제작 게이트 검사 미통과 상태로 종료됨 (3회 재시도 후 포기):\n" + listing}))
    return 0


def main():
    if "--hook" in sys.argv:
        return hook()
    paths = [p for p in sys.argv[1:]] or all_briefs()
    bad = 0
    for p in paths:
        theme, errs = check_brief(os.path.abspath(p))
        print(f"{theme}: {'PASS' if not errs else f'{len(errs)} problem(s)'}")
        for e in errs:
            print("  - " + e)
        bad += len(errs)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
