#!/usr/bin/env python3
"""Production gate check for ArtSource/<Theme>/PRODUCTION.md (blender-director briefs).

It checks only what the skills already require, and only facts a script can verify:
  1. a gate logged PASS/SHIP in the gate log has its checkbox ticked, and a ticked gate has a log entry.
     Both formats are read: theme-production gates (`- [x] G3 ...` / `- **G3 ...: PASS ...**`) and the
     older numeric phases (`- [x] 3 ...` / `- **Phase 3 ...: PASS**`, e.g. City Festival)
  2. every cited `Renders/...` file exists, and no evidence cites a mutable "latest" capture
  3. the final QA (G6, or phase 12 in the old format) carries a verdict from an independent reviewer
  4. every revision has Before + After evidence (After newer than Before, different files),
     an independent QA verdict, and a Docs updated line
  5. a '**Verification skipped (user instruction):** "<user's words>"' line exempts its revision (check 4)
     or its gate (the G6/12 QA line) - but never checks 1 and 2. A waiver line that is new since
     `git HEAD` counts only if the quoted words are found in a real user message (prompt or
     AskUserQuestion answer) in this session's transcript, or in another transcript in the same folder
Quality itself (does it look right?) is judged by the independent QA agent, not here.

Usage:
  production_check.py [PRODUCTION.md ...]   check the given briefs (default: all), print the report
  production_check.py --hook                Claude Code Stop hook: reads the hook JSON on stdin, checks the
                                            themes whose files changed this session, blocks the stop on failure
                                            (gives up after 3 blocks for the same failures and warns the user).
                                            While a subagent is still running (Stop input `background_tasks`, or an
                                            Agent launch in the transcript with no completion notice yet) it does
                                            not block and does not count a block.
In manual mode there is no transcript, so new waiver lines only get an "unverifiable" warning.
"""
import glob, hashlib, json, os, re, subprocess, sys, time, unicodedata

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
STATE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".state")
MAX_BLOCKS = 3
VERDICT = r"(SHIP WITH NOTES|NO-SHIP|SHIP)"
MUTABLE = {"Renders/unity_view.png", "Renders/unity_floor_debug.png"}   # overwritten by every Unity build
WAIVER = "Verification skipped (user instruction)"
WAIVER_LINE = re.compile(r"\*\*" + re.escape(WAIVER) + r":?\*\*:?(.*)")
PENDING_MSG = "독립 검수 대기 중 — 검사 보류"
# texts in the transcript that look like user turns but are not the user's words
NOT_USER = ("Stop hook feedback", "<system-reminder>", "<task-notification>", "[Request interrupted",
            "This session is being continued", "Another Claude session sent a message", "<teammate-message",
            "<agent-message", "<local-command-")
DONE_STATUS = {"completed", "complete", "done", "failed", "error", "killed", "stopped", "cancelled", "canceled"}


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


# ---------------------------------------------------------------- transcripts

def _jsonl(path):
    try:
        f = open(path, encoding="utf-8", errors="replace")
    except OSError:
        return
    with f:
        for line in f:
            try:
                d = json.loads(line)
            except ValueError:
                continue
            if isinstance(d, dict):
                yield d


def _texts(content):
    """message.content (str or blocks) -> its plain text parts (tool results excluded)."""
    if isinstance(content, str):
        return [content]
    if isinstance(content, list):
        return [b.get("text", "") for b in content if isinstance(b, dict) and b.get("type") == "text"]
    return []


def _result_text(block):
    c = block.get("content")
    return c if isinstance(c, str) else "\n".join(_texts(c))


def _strings(obj):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for v in obj.values():
            yield from _strings(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from _strings(v)


def _human_text(text):
    text = re.sub(r"<system-reminder>.*?</system-reminder>", "", text, flags=re.S).strip()
    return "" if not text or text.startswith(NOT_USER) else text


def _origin_ok(d):
    o = d.get("origin")
    return not isinstance(o, dict) or o.get("kind") in (None, "human")


def _ask_answers(entry, block):
    """The user's own answers in an AskUserQuestion result - never the question text, which Claude wrote."""
    if block.get("is_error"):
        return []
    tur = entry.get("toolUseResult")
    if isinstance(tur, dict) and ("answers" in tur or "annotations" in tur):
        notes = [v.get("notes") for v in (tur.get("annotations") or {}).values() if isinstance(v, dict)] \
            if isinstance(tur.get("annotations"), dict) else []
        # only the user's free-text notes; an annotation's "preview" is option text Claude wrote
        return list(_strings(tur.get("answers"))) + list(_strings(notes))
    # fallback: '... answered: "<question>"="<answer>", "<question>"="<answer>". ...'
    text = _result_text(block)
    if not re.match(r"\s*(The user answered|Your questions have been answered)", text):
        return []
    return re.findall(r'"="(.*?)"(?=, "|\.\s|\.?\s*$)', text, re.S)


def _tool_names(entries):
    names = {}
    for d in entries:
        if d.get("type") == "assistant" and isinstance(d.get("message"), dict):
            for b in d["message"].get("content") or []:
                if isinstance(b, dict) and b.get("type") == "tool_use":
                    names[b.get("id")] = b.get("name")
    return names


_utter_cache = {}


def user_utterances(path):
    """Normalised texts the user really wrote: prompts (incl. queued prompts) and AskUserQuestion answers.
    Not counted: other tool results, hook feedback, system notices, interrupts, compaction summaries."""
    if path in _utter_cache:
        return _utter_cache[path]
    entries = [d for d in _jsonl(path) if not d.get("isSidechain")]
    tools = _tool_names(entries)
    out = []
    for d in entries:
        t = d.get("type")
        if t == "attachment":
            a = d.get("attachment") or {}
            if a.get("type") == "queued_command" and a.get("commandMode", "prompt") == "prompt" and _origin_ok(a):
                out += [x for x in (_human_text(s) for s in _texts(a.get("prompt"))) if x]
            continue
        if t != "user" or not isinstance(d.get("message"), dict):
            continue
        content = d["message"].get("content")
        if isinstance(content, list):
            for b in content:
                if isinstance(b, dict) and b.get("type") == "tool_result" and \
                        tools.get(b.get("tool_use_id")) == "AskUserQuestion":
                    out += _ask_answers(d, b)
        if d.get("isMeta") or d.get("isCompactSummary") or d.get("isVisibleInTranscriptOnly") or not _origin_ok(d):
            continue
        out += [x for x in (_human_text(s) for s in _texts(content)) if x]
    _utter_cache[path] = [norm(x) for x in out]
    return _utter_cache[path]


def running_agents(path):
    """Agents launched in the background (Agent tool result: 'Async agent launched ... agentId: X' or
    'Spawned successfully ... agent_id: X / name: Y') with no completion notice after it yet
    (<task-notification> with <task-id>X</task-id>, or a teammate idle_notification from Y).
    Only the Agent tool's own result counts as a launch, so the same text inside grep output does not."""
    entries = [d for d in _jsonl(path) if not d.get("isSidechain")]
    tools = _tool_names(entries)
    running = {}                                   # agent id -> name (or None)

    def finished(text):
        for blk in re.findall(r"<task-notification>(.*?)(?:</task-notification>|$)", text, re.S):
            for tid in re.findall(r"<task-id>\s*([^<\s]+)\s*</task-id>", blk):
                running.pop(tid, None)
        for tm in re.finditer(r'<teammate-message\s+teammate_id="([^"]+)"[^>]*>(.*?)(?:</teammate-message>|$)',
                              text, re.S):
            if re.search(r'"type"\s*:\s*"idle_notification"', tm.group(2)):
                for k, v in list(running.items()):
                    if v and v == tm.group(1).split("@")[0]:
                        running.pop(k)

    for d in entries:
        t = d.get("type")
        if t == "attachment":
            finished("\n".join(_texts((d.get("attachment") or {}).get("prompt"))))
            continue
        if t == "queue-operation" and d.get("operation") == "enqueue" and isinstance(d.get("content"), str):
            finished(d["content"])
            continue
        if t != "user" or not isinstance(d.get("message"), dict):
            continue
        content = d["message"].get("content")
        if isinstance(content, list):
            for b in content:
                if not (isinstance(b, dict) and b.get("type") == "tool_result"):
                    continue
                if tools.get(b.get("tool_use_id")) not in ("Agent", "Task"):
                    continue                       # e.g. a grep result that happens to contain the text
                text, tur = _result_text(b), d.get("toolUseResult")
                tur = tur if isinstance(tur, dict) else {}
                m = re.search(r"Async agent launched successfully.*?\bagentId:\s*(\S+)", text, re.S)
                n = re.search(r"Spawned successfully.*?\bagent_id:\s*(\S+)(?:.*?\bname:\s*(\S+))?", text, re.S)
                if m or tur.get("status") == "async_launched":
                    aid = tur.get("agentId") or (m.group(1) if m else None)
                    if aid:
                        running[aid] = None
                elif n or tur.get("status") == "teammate_spawned":
                    aid = tur.get("agent_id") or tur.get("agentId") or (n.group(1) if n else None)
                    if aid:
                        running[aid] = tur.get("name") or (n.group(2) if n else None)
        for s in _texts(content):
            finished(s)
    return running


def background_running(payload):
    """(a) Stop hook input `background_tasks`: in-flight tasks, each {id, type, status, description, ...};
    `type` is a label such as subagent / teammate / shell (https://code.claude.com/docs/en/hooks#stop-input)."""
    out = []
    for task in payload.get("background_tasks") or []:
        if not isinstance(task, dict):
            continue
        kind, status = str(task.get("type", "")).lower(), str(task.get("status", "")).lower()
        if kind == "subagent" and status not in DONE_STATUS or kind == "teammate" and status == "running":
            out.append(task.get("id"))
    return out


# ---------------------------------------------------------------- brief checks

def norm(s):
    """whitespace differences are ignored"""
    return re.sub(r"\s+", "", unicodedata.normalize("NFC", s))


def committed_lines(path):
    """lines of the brief in git HEAD, or None if it was never committed"""
    try:
        r = subprocess.run(["git", "-C", os.path.dirname(path), "show", "HEAD:./" + os.path.basename(path)],
                           capture_output=True, timeout=10)
    except (OSError, subprocess.SubprocessError):
        return None
    if r.returncode != 0:
        return None
    return {l.rstrip() for l in r.stdout.decode("utf-8", "replace").splitlines()}


def waiver_quotes(rest):
    """the quoted user words after the waiver label ("..." or “...”)"""
    q = re.findall(r'"([^"]*)"', rest) + re.findall(r"“([^”]*)”", rest)
    return [x for x in q if x.strip()]


def check_waiver(line, ctx):
    """-> (accepted, error or None, warning or None) for one waiver line"""
    rest = WAIVER_LINE.search(line).group(1)
    if ctx["committed"] is not None and line.rstrip() in ctx["committed"]:
        return True, None, None                   # already in the last commit: accepted earlier
    quotes = waiver_quotes(rest)
    if not quotes:
        return False, ('new waiver line without the user\'s words in quotes - write '
                       f'\'**{WAIVER}:** "<the user\'s exact words>"\''), None
    tp = ctx["transcript"]
    if tp is None:                                 # manual run: no transcript to look in
        return True, None, f"new waiver line \"{quotes[0][:60]}\" cannot be verified without a transcript (확인 불가)"
    # this session first, then the other transcripts in the same project folder (waivers given in an
    # earlier session but not committed yet)
    tp = os.path.abspath(tp) if tp else ""
    others = sorted(set(glob.glob(os.path.join(os.path.dirname(tp), "*.jsonl"))) - {tp}) if tp else []
    for q in quotes:
        nq = norm(q)
        if not any(nq in u for t in ([tp] if tp else []) + others for u in user_utterances(t)):
            return False, (f"new waiver line quotes \"{q[:80]}\", but those words are not in any user message "
                           "(prompt or AskUserQuestion answer) in the transcripts - ask the user and quote "
                           "their exact words"), None
    return True, None, None


def check_brief(path, transcript=None):
    """-> (theme, errors, warnings). `transcript` is the hook's transcript_path; None in manual mode."""
    errs, warns = [], []
    base = os.path.dirname(path)
    theme = os.path.basename(base)
    raw = open(path, encoding="utf-8").read()
    text = re.sub(r"^[ \t]*(```|~~~).*?^[ \t]*\1[^\n]*$", "", raw, flags=re.S | re.M)   # skip example blocks
    ctx = {"committed": committed_lines(path), "transcript": transcript}

    def exists(ref):
        return os.path.isfile(os.path.join(base, ref))

    def waived(entry):
        ok = False
        for line in entry.splitlines():
            if WAIVER_LINE.search(line):
                accepted, err, warn = check_waiver(line, ctx)
                errs.extend([f"{label(entry)}: {err}"] if err else [])
                warns.extend([f"{label(entry)}: {warn}"] if warn else [])
                ok = ok or accepted
        return ok

    def label(entry):
        m = re.match(r"- \*\*(?:(Phase \d+|Revision \d+)|(G\d+))\b", entry)
        if not m:
            return entry.splitlines()[0][:40]
        return m.group(1).lower() if m.group(1) else "gate " + m.group(2)

    # 1. checkboxes vs gate log (old numeric phases and G gates)
    boxes = {int(n): mark.strip().lower() == "x"
             for mark, n in re.findall(r"^- \[( |x|X)\] (\d+) ", text, re.M)}
    boxes.update({"G" + n: mark.strip().lower() == "x"
                  for mark, n in re.findall(r"^- \[( |x|X)\] G(\d+)\b", text, re.M)})
    log = text.split("## Gate log", 1)[1] if "## Gate log" in text else ""
    if not log:
        errs.append("'## Gate log' section missing")
    entries = split_entries(log)
    passed = {}
    for e in entries:
        m = re.match(r"- \*\*(?:Phase (\d+)|G(\d+)\b)[^:]*:\s*" + VERDICT + r"?(PASS)?", e)
        if m and (m.group(3) or m.group(4)):
            passed[int(m.group(1)) if m.group(1) else "G" + m.group(2)] = e
    for n, ticked in sorted(boxes.items(), key=lambda kv: (isinstance(kv[0], str), str(kv[0]).zfill(4))):
        what = f"gate {n}" if isinstance(n, str) else f"phase {n}"
        if n in passed and not ticked:
            errs.append(f"{what} is PASS/SHIP in the gate log but its checkbox is not ticked")
        if ticked and n not in passed:
            errs.append(f"{what} checkbox is ticked but the gate log has no PASS/SHIP entry for it")

    # 2. evidence files
    for ref in sorted(set(renders_refs(text))):
        if ref in MUTABLE:
            errs.append(f"`{ref}` is a mutable 'latest' capture (overwritten by every build) - cite the time-stamped file")
        elif not exists(ref):
            errs.append(f"cited evidence `{ref}` does not exist")
    for tok in sorted(set(re.findall(r"`([^`/\s]+\.(?:png|jpg|jpeg|json|mp4))`", text))):
        if exists("Renders/" + tok) or "Renders/" + tok in MUTABLE:
            errs.append(f"`{tok}` is cited without the `Renders/` prefix, so it cannot be checked - write `Renders/{tok}`")

    # 3. final QA must be independent (phase 12 in the old format, G6 in the new one)
    for key, what in ((12, "phase 12"), ("G6", "gate G6")):
        if key not in passed or waived(passed[key]):
            continue
        v = field(passed[key], "Visual QA (independent)")
        if not v or not re.search(VERDICT, v):
            errs.append(f"{what} has no '**Visual QA (independent):** <SHIP|SHIP WITH NOTES|NO-SHIP> ...' line "
                        "(the verdict must come from a separate reviewer agent, not the builder)")
    qa_entries = [passed[k] for k in (12, "G6") if k in passed]
    for e in entries:                              # waivers on the other gates: still verify the user's words
        if re.match(r"- \*\*(?:Phase \d+|G\d+\b)", e) and not any(e is q for q in qa_entries):
            waived(e)

    # 4. revisions
    for e in entries:
        m = re.match(r"- \*\*Revision (\d+)", e)
        if not m:
            continue
        rev = f"revision {m.group(1)}"
        if waived(e):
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
    return theme, errs, warns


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
    if not isinstance(payload, dict):
        payload = {}
    t0 = session_start(payload)
    tp = payload.get("transcript_path") or ""
    failures = []
    for b in all_briefs():
        theme = os.path.basename(os.path.dirname(b))
        if not touched_since(theme, t0):
            continue
        _, errs, _ = check_brief(b, transcript=tp)
        failures += [f"[{theme}] {e}" for e in errs]

    sid = re.sub(r"[^\w-]", "_", payload.get("session_id") or "nosession")
    state_path = os.path.join(STATE_DIR, sid + ".json")
    if not failures:
        if os.path.exists(state_path):
            os.remove(state_path)
        return 0

    # an independent reviewer (or any subagent) is still working: wait for it, do not block or count a block
    if background_running(payload) or (tp and running_agents(tp)):
        print(json.dumps({"systemMessage": PENDING_MSG}, ensure_ascii=False))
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
                      "Fix these before finishing, or ask the user and record their exact words as "
                      "'**Verification skipped (user instruction):** \"<the user\'s exact words>\"' on the revision "
                      "or gate entry (the quoted words must appear in a user message):\n" + listing,
        }, ensure_ascii=False))
    else:
        print(json.dumps({"systemMessage": "⚠ 제작 게이트 검사 미통과 상태로 종료됨 (3회 재시도 후 포기):\n" + listing},
                         ensure_ascii=False))
    return 0


def main():
    if "--hook" in sys.argv:
        return hook()
    paths = [p for p in sys.argv[1:]] or all_briefs()
    bad = 0
    for p in paths:
        theme, errs, warns = check_brief(os.path.abspath(p))
        print(f"{theme}: {'PASS' if not errs else f'{len(errs)} problem(s)'}")
        for e in errs:
            print("  - " + e)
        for w in warns:
            print("  ! warning: " + w)
        bad += len(errs)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
