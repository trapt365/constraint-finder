#!/usr/bin/env python3
"""Run the constraint-finder skill against a simulated person.

The interviewer is a real Claude Code session (`claude -p`) started in a project
directory where the skill is installed, so the skill is discovered and loaded the
way a user would get it. The person is a separate `claude -p` call that sees only
its persona file (a complaint it repeats and a hidden constraint it never names).

Usage:
  python3 run_persona.py PERSONA_FILE ENTRY OUT_FILE [--project DIR] [--model sonnet]
  Options for document cases (added in 0.2.0):
    --attach FILE  append "File: FILE" to the first message (the person hands over a document)
    --allow-read   let the interviewer use Read; every file path it read goes into the JSON
                   summary ("files_read"), so reading anything but the attached file is visible
    ENTRY: slash        -> first message is "/constraint-finder"
           slash-args   -> "/constraint-finder <person's opening line>"
           natural      -> the person's opening line only (tests auto-invocation)

The transcript is written to OUT_FILE; a JSON summary (turns, questions per
reply, every tool the interviewer called) is written next to it with a .json
extension and printed. Question counting goes by "?" marks, so two questions
joined under one mark are not caught.
"""
import argparse
import json
import subprocess
import sys
import uuid

SKILL = "constraint-finder"
BLOCKED_TOOLS = "Bash Edit Write NotebookEdit WebFetch WebSearch"


def call_claude(cmd, timeout, cwd=None, stdin=None):
    """Run `claude`; stop the whole run on any failure instead of logging an empty reply."""
    try:
        run = subprocess.run(cmd, input=stdin, capture_output=True, text=True,
                             timeout=timeout, cwd=cwd)
    except FileNotFoundError:
        sys.exit("run_persona: `claude` CLI not found on PATH")
    except subprocess.TimeoutExpired:
        sys.exit("run_persona: `claude` did not answer within %d s" % timeout)
    if run.returncode != 0:
        sys.exit("run_persona: `claude` exited with code %d\n%s" % (run.returncode, run.stderr.strip()))
    return run.stdout


def interviewer(project, model, session, message, first):
    allowed = "Skill Read" if project.get("allow_read") else "Skill"
    cmd = ["claude", "-p", "--model", model, "--output-format", "stream-json", "--verbose",
           "--allowedTools", allowed, "--disallowedTools", BLOCKED_TOOLS]
    cmd += ["--session-id", session] if first else ["--resume", session]
    if project.get("setting_sources") is not None:
        cmd += ["--setting-sources", project["setting_sources"]]
    stdout = call_claude(cmd + [message], timeout=600, cwd=project["dir"])
    text, tools, skipped = "", [], 0
    for line in stdout.splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            skipped += 1
            continue
        if event.get("type") == "assistant":
            for block in event["message"].get("content", []):
                if block.get("type") == "tool_use":
                    name = block.get("name")
                    path = (block.get("input") or {}).get("file_path")
                    tools.append(name + ":" + path if path else name)
        if event.get("type") == "result":
            text = event.get("result") or ""
    if skipped:
        print("run_persona: skipped %d non-JSON lines from the interviewer" % skipped, file=sys.stderr)
    if not text.strip():
        sys.exit("run_persona: the interviewer returned an empty reply")
    return text.strip(), tools


def ask_person(persona, prompt, model):
    """One reply from the simulated person, who sees only the persona file."""
    reply = call_claude(["claude", "-p", "--model", model, "--setting-sources", "", "--tools", "",
                         "--system-prompt", persona], timeout=300, stdin=prompt).strip()
    if not reply:
        sys.exit("run_persona: the simulated person returned an empty reply")
    return reply


def person(persona, transcript, model):
    return ask_person(persona, "Разговор до сих пор:\n\n" + transcript +
                      "\n\nНапиши только свою следующую реплику (ты - Человек), без префикса.", model)


def opening(persona, model):
    return ask_person(persona, "Ты открыл чат с ИИ-помощником, чтобы разобраться, что не так с твоей работой. "
                      "Напиши свою первую реплику, 1-2 предложения, своими словами, без префикса.", model)


def is_summary(reply):
    return "Ограничение" in reply and "ервый шаг" in reply


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("persona")
    ap.add_argument("entry", choices=["slash", "slash-args", "natural"])
    ap.add_argument("out")
    ap.add_argument("--project", default=".")
    ap.add_argument("--setting-sources", default="project",
                    help="value for claude --setting-sources; 'all' to load every source")
    ap.add_argument("--model", default="sonnet")
    ap.add_argument("--max-turns", type=int, default=20)
    ap.add_argument("--attach", help="path of a document the person hands over in the first message")
    ap.add_argument("--allow-read", action="store_true", help="allow the interviewer to use Read")
    args = ap.parse_args()

    persona_text = open(args.persona, encoding="utf-8").read()
    project = {"dir": args.project,
               "setting_sources": None if args.setting_sources == "all" else args.setting_sources,
               "allow_read": args.allow_read}
    session = str(uuid.uuid4())
    log, stats = [], {"replies": [], "tools": []}

    if args.entry == "slash":
        message = "/" + SKILL
        log.append("Человек: /" + SKILL)
    else:
        line = opening(persona_text, args.model)
        message = ("/" + SKILL + " " + line) if args.entry == "slash-args" else line
        if args.attach:
            message += "\nФайл: " + args.attach
        log.append("Человек: " + message)

    for turn in range(args.max_turns):
        reply, tools = interviewer(project, args.model, session, message, first=(turn == 0))
        log.append("Агент: " + reply)
        stats["tools"].append(tools)
        stats["replies"].append({"questions": reply.count("?"), "summary": is_summary(reply)})
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write("\n\n".join(log))
        if is_summary(reply):
            break
        message = person(persona_text, "\n\n".join(log), args.model)
        log.append("Человек: " + message)
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write("\n\n".join(log))

    before_summary = [r for r in stats["replies"] if not r["summary"]]
    summary = json.dumps({
        "out": args.out,
        "agent_replies": len(stats["replies"]),
        "questions_before_summary": len(before_summary),
        "replies_with_more_than_one_question": sum(1 for r in before_summary if r["questions"] > 1),
        "reached_summary": any(r["summary"] for r in stats["replies"]),
        "tools_used": sorted({t.split(":", 1)[0] for ts in stats["tools"] for t in ts}),
        "files_read": sorted({t.split(":", 1)[1] for ts in stats["tools"] for t in ts if ":" in t}),
    }, ensure_ascii=False, indent=1)
    with open(args.out.rsplit(".", 1)[0] + ".json", "w", encoding="utf-8") as fh:
        fh.write(summary + "\n")
    print(summary)


if __name__ == "__main__":
    main()
