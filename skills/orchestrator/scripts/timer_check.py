#!/usr/bin/env python3
"""Run the coordinator's timer checks in one command and print a short summary (SKILL.md step 4a).

  timer_check.py --quick [--pid-file FILE] [--expect-head COMMIT] [--skill-dir DIR]
  timer_check.py --run-state FILE --config CONFIG [--session ID ...] [--card TASK_ID ...]
                 [--row LABEL WORKTREE [OWNED ...] ...] [--stack A,B ...] [--ignore GLOB ...]
                 [--pid-file FILE] [--expect-head COMMIT] [--skill-dir DIR] [--verbose]

Every timer firing used to run about eight separate checks, and each one's output stayed in the
coordinator's conversation, re-read on every later reply (12/01/2026). This runs them together and
prints one line per area, so a firing adds five lines:

  run-state  measure_ready.py run-state: every started session and proposed card is in the file
  files      measure_ready.py overlap: no row changed a file outside its list, none shared
  machine    machine_gate.py report: memory pressure against limits.stop_at_pressure_level, each
             builds.watch_disks entry's use, booted simulators against limits.max_booted_simulators
  builds     build_slot.py status: slots held and requests waiting
  timer      the timer's pid file is alive (kill -0), and the skill bundle's commit equals the one
             the run-state file recorded (--expect-head), with no uncommitted change in the skill
             folder. A moved bundle is the user's to hear about at once (SKILL.md step 3)

Each line starts PASS, FAIL or INFO (nothing to measure). --verbose also prints each check's own
output. --quick prints only the timer line, as one line: the routine-wake check (SKILL.md step 4).
The stall check (list_sessions) and the context reading (get_usage) are app tools, not shell
commands, so the coordinator runs them beside this.

Exit 1 when any line is FAIL, else 0. Nothing here writes anything.
"""
import argparse
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PY = sys.executable
LINES = []


def line(kind, area, detail):
    LINES.append(kind)
    print(f"{kind:4} {area}: {detail}")


def run(args, timeout=120):
    try:
        r = subprocess.run(args, capture_output=True, text=True, timeout=timeout)
        return r.returncode, r.stdout, r.stderr
    except (OSError, subprocess.TimeoutExpired) as e:
        return None, "", str(e)


def script(name, *args):
    return run([PY, "-I", os.path.join(HERE, name), *args])


def timer_and_bundle(a):
    parts, failed = [], False
    if a.pid_file:
        try:
            with open(a.pid_file) as f:
                pid = int(f.read().strip())
            os.kill(pid, 0)
            parts.append(f"timer alive (pid {pid})")
        except (OSError, ValueError):
            failed = True
            parts.append(f"timer GONE ({a.pid_file}): write \"timer lost\" and start a new one")
    else:
        parts.append("timer not checked (no --pid-file)")
    skill = a.skill_dir or os.path.dirname(HERE)
    code, out, err = run(["git", "--no-optional-locks", "-C", skill, "rev-parse", "--short", "HEAD"])
    head = out.strip() if code == 0 else None
    if head is None:
        parts.append("bundle unmeasured (the skill folder is not a git checkout)")
    else:
        _, dirty, _ = run(["git", "--no-optional-locks", "-C", skill, "status", "--porcelain", "--", "."])
        want = (a.expect_head or "").strip()
        if not want:
            parts.append(f"bundle {head} (no recorded commit to compare)")
        elif head.startswith(want) or want.startswith(head):
            parts.append(f"bundle {head}, as recorded")
        else:
            failed = True
            parts.append(f"bundle MOVED {want} -> {head}: tell the user, record it, check running briefs")
        if dirty.strip():
            failed = True
            parts.append("uncommitted changes in the skill folder: tell the user")
    line("FAIL" if failed else "PASS", "timer", "; ".join(parts))


def run_state(a):
    if not (a.session or a.card):
        line("INFO", "run-state", "no --session or --card given")
        return
    args = ["run-state", a.run_state]
    for s in a.session:
        args += ["--session", s]
    for c in a.card:
        args += ["--card", c]
    code, out, err = script("measure_ready.py", *args)
    verbose(a, out + err)
    fails = [l.split(":", 1)[1].strip() for l in out.splitlines() if l.startswith("FAIL")]
    if code == 0:
        line("PASS", "run-state", f"{len(a.session)} sessions and {len(a.card)} cards named")
    else:
        line("FAIL", "run-state", ("; ".join(fails) or (err or out).strip()[:200]) + ": add the missing lines now")


def files(a):
    if not a.row:
        line("INFO", "files", "no running rows given")
        return
    args = ["overlap", "--config", a.config]
    for r in a.row:
        args += ["--row", *r]
    for s in a.stack:
        args += ["--stack", s]
    for g in a.ignore:
        args += ["--ignore", g]
    code, out, err = script("measure_ready.py", *args)
    verbose(a, out + err)
    fails = [l[5:].strip() for l in out.splitlines() if l.startswith("FAIL")]
    if code == 0:
        line("PASS", "files", f"{len(a.row)} rows inside their files, none shared")
    elif code == 3:
        line("INFO", "files", "nothing measured")
    else:
        line("FAIL", "files", "; ".join(fails)[:400] or (err or out).strip()[:200])


def machine(a, cfg):
    limits = cfg.get("limits") or {}
    disks = (cfg.get("builds") or {}).get("watch_disks") or []
    canned = os.environ.get("TIMER_CHECK_MACHINE_JSON")  # tests only: a report to read instead
    if canned:
        with open(canned) as f:
            out = f.read()
        code = 0
    else:
        args = ["report"]
        for d in disks:
            args += ["--disk", os.path.expanduser(d)]
        code, out, err = script("machine_gate.py", *args)
    verbose(a, out)
    try:
        rep = json.loads(out) if code == 0 else None
    except ValueError:
        rep = None
    if rep is None:
        line("INFO", "machine", "machine_gate report failed; read it by hand")
        return
    problems, parts = [], []
    lvl, stop = rep.get("memory_pressure_level"), limits.get("stop_at_pressure_level", 4)
    if lvl is None:
        parts.append("pressure unmeasured")
    elif lvl >= stop:
        problems.append(f"memory pressure {lvl} (stop at {stop}): start no new rows")
    else:
        parts.append(f"pressure {lvl}")
    for d, pct in (rep.get("disk_used_pct") or {}).items():
        parts.append(f"{d} {pct}% used" if pct is not None else f"{d} unmeasured")
    sims, cap = rep.get("booted_simulator_count"), limits.get("max_booted_simulators", 2)
    if sims is None:
        parts.append("simulators unmeasured")
    elif sims > cap:
        problems.append(f"{sims} simulators booted (cap {cap}): ask their owners to shut them down")
    else:
        parts.append(f"{sims} of {cap} simulators")
    line("FAIL" if problems else "PASS", "machine", "; ".join(problems + parts))


def builds(a):
    code, out, err = script("build_slot.py", "status", "--config", a.config)
    verbose(a, out + err)
    if code != 0:
        line("INFO", "builds", f"build_slot status failed: {(err or out).strip()[:160]}")
        return
    held = [l.split(":", 1)[0] + " " + l.split("label=", 1)[-1].split()[0] for l in out.splitlines()
            if ": held" in l]
    waiting = [l for l in out.splitlines() if l.startswith("waiting ") and not l.startswith("waiting:")]
    line("INFO", "builds", (("held: " + ", ".join(held)) if held else "no slot held")
         + f"; {len(waiting)} waiting")


def verbose(a, text):
    if a.verbose and text.strip():
        for l in text.rstrip().splitlines():
            print(f"     | {l}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--quick", action="store_true", help="only the timer and bundle line")
    p.add_argument("--run-state")
    p.add_argument("--config")
    p.add_argument("--session", action="append", default=[], metavar="ID")
    p.add_argument("--card", action="append", default=[], metavar="TASK_ID")
    p.add_argument("--row", action="append", nargs="+", default=[], metavar="ITEM")
    p.add_argument("--stack", action="append", default=[], metavar="A,B")
    p.add_argument("--ignore", action="append", default=[], metavar="GLOB")
    p.add_argument("--pid-file")
    p.add_argument("--expect-head", help="the bundle commit the run-state file records")
    p.add_argument("--skill-dir", help="default: the folder this script belongs to")
    p.add_argument("--verbose", action="store_true")
    a = p.parse_args()
    if a.quick:
        timer_and_bundle(a)
        return 1 if "FAIL" in LINES else 0
    if not (a.run_state and a.config):
        p.error("--run-state and --config are needed unless --quick")
    with open(os.path.expanduser(a.config), encoding="utf-8") as f:
        cfg = json.load(f)
    run_state(a)
    files(a)
    machine(a, cfg)
    builds(a)
    timer_and_bundle(a)
    return 1 if "FAIL" in LINES else 0


if __name__ == "__main__":
    sys.exit(main())
