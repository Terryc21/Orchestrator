#!/usr/bin/env python3
"""Run one break-the-fix check (a negative control) the same way every time, with an attempt budget.

  break_check.py run --id ID --attempts FILE --file PATH
                     (--find TEXT --replace TEXT | --patch FILE)
                     [--build SHELL_CMD] [--trial SHELL_CMD] --check SHELL_CMD
                     [--expect-minutes E] [--trial-minutes T] [--build-minutes B]
                     [--slot-config CFG | --lock-dir DIR] [--label TEXT]
  break_check.py status --attempts FILE [--id ID]

A break-the-fix check breaks a fix on purpose, runs the test that should catch it, and puts the fix
back. Builders used to write their own version each time. On 12/02/2026 one such check cost about
103 minutes of build-slot time over five attempts: three applied a change that did not build, one
hung for 62 minutes, and one passed with the fix broken (Stuffolio Orc 2l, proposals 3 and 5). This
script does the steps in a fixed order and stops where an attempt has already failed:

  1. budget   two failed attempts already recorded for this --id: run nothing, exit 79. Carry the
              check forward as an open item in the READY note; never repair it a third time
  2. apply    hash --file, keep a copy, apply the break: --find must match exactly once (a
              malformed break fails here, before any build), or --patch must apply with
              `git apply` (or `patch` outside a git checkout); the file must have changed
  3. build    --build, when given (compile only): a break that does not build is a failed attempt
              ("malformed break"), found in a build's time rather than a test run's
  4. trial    --trial, when given: one test that should catch the break, run first; it must fail
              (not pass, not time out) before the longer --check runs
  5. check    --check: the run that should catch the break; it must fail (any exit except 0 and
              the time-out code)
  6. restore  always, also on an error or a signal: the copy goes back and its hash is compared
              with the hash from step 2. A restore that does not match exits 80: stop and tell the
              coordinator, the worktree is not as it was

Each command runs through build_slot.py with a time limit: --expect-minutes (the check's own
estimate) sets it at builds.overrun_factor (default 3) times the estimate, as build_slot does; the
trial and build take --trial-minutes and --build-minutes. A run that passes its limit is "timed out"
(build_slot exit 78), which is a failed attempt, never a pass or a fail of the test.

Every attempt is appended to --attempts (JSON lines: id, time, result, the step it stopped at, the
file's hash before and after). `status` prints them. Results:
  caught          the check failed with the fix broken, as it should (exit 0)
  passed-broken   a run passed with the fix broken: the test does not catch the break (exit 1)
  timed-out       a run passed its time limit (exit 1)
  malformed       the break did not apply or did not build (exit 1)
  not-run         the slot was not taken or the gate never passed (exit 1; not counted against
                  the budget, since nothing was tested)

Exit codes: 0 caught; 1 a failed attempt; 79 budget spent, nothing run; 80 restore failed; 2 usage.
"""
import argparse
import datetime
import hashlib
import json
import os
import shutil
import signal
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SLOT = os.path.join(HERE, "build_slot.py")
BUDGET = 2
FAILED = {"passed-broken", "timed-out", "malformed"}
TIMED_OUT = 78
NOT_RUN = {75, 77}
BUDGET_SPENT = 79
RESTORE_FAILED = 80


def say(msg):
    print(f"break_check: {msg}", file=sys.stderr, flush=True)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def now_text():
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def read_attempts(path):
    out = []
    try:
        with open(path, encoding="utf-8") as f:
            for line in f:
                try:
                    out.append(json.loads(line))
                except ValueError:
                    continue
    except FileNotFoundError:
        pass
    return out


def record(path, entry):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")


def failed_attempts(attempts, check_id):
    return [a for a in attempts if a.get("id") == check_id and a.get("result") in FAILED]


def apply_break(a, path):
    """Apply the break; return None on success or the reason it did not apply."""
    if a.find is not None:
        with open(path, encoding="utf-8") as f:
            text = f.read()
        n = text.count(a.find)
        if n != 1:
            return f"--find matched {n} times in {path}; it must match exactly once"
        with open(path, "w", encoding="utf-8") as f:
            f.write(text.replace(a.find, a.replace, 1))
        return None
    patch = os.path.abspath(a.patch)
    folder = os.path.dirname(os.path.abspath(path))
    inside = subprocess.run(["git", "-C", folder, "rev-parse", "--show-toplevel"],
                            capture_output=True, text=True)
    if inside.returncode == 0:
        r = subprocess.run(["git", "-C", inside.stdout.strip(), "apply", patch],
                           capture_output=True, text=True)
    else:
        r = subprocess.run(["patch", "-p1", "-d", folder, "-i", patch], capture_output=True, text=True)
    if r.returncode != 0:
        return f"the patch did not apply: {(r.stderr or r.stdout).strip()[:300]}"
    return None


def slot_cmd(a, label, minutes, shell_cmd, expect=True):
    argv = [sys.executable, "-I", SLOT, "run", "--label", label]
    if a.slot_config:
        argv += ["--config", a.slot_config]
    if a.lock_dir:
        argv += ["--lock-dir", a.lock_dir]
    if minutes:
        argv += ["--expect-minutes" if expect else "--max-minutes", f"{minutes:g}"]
    return argv + ["--", "/bin/sh", "-c", shell_cmd]


def run_step(a, step, minutes, shell_cmd):
    say(f"{step}: running through the build slot"
        + (f" (estimate {minutes:g} min)" if minutes else ""))
    r = subprocess.run(slot_cmd(a, f"{a.label or a.id}-{step}", minutes, shell_cmd))
    say(f"{step}: exit {r.returncode}")
    return r.returncode


def run(a):
    if (a.find is None) == (a.patch is None):
        say("give either --find and --replace, or --patch")
        return 2
    if a.find is not None and a.replace is None:
        say("--find needs --replace")
        return 2
    attempts = read_attempts(a.attempts)
    spent = failed_attempts(attempts, a.id)
    if len(spent) >= BUDGET:
        say(f"budget spent: {len(spent)} failed attempts recorded for {a.id} "
            f"({', '.join(x['result'] for x in spent)}). Nothing was run. Carry this check forward as "
            "an open item in your READY note; do not repair it a third time")
        return BUDGET_SPENT
    path = os.path.abspath(a.file)
    if not os.path.isfile(path):
        say(f"no such file: {path}")
        return 2
    before = sha256(path)
    keep = tempfile.mkdtemp(prefix="break_check-")
    copy = os.path.join(keep, "original")
    shutil.copy2(path, copy)
    entry = {"id": a.id, "at": now_text(), "file": path, "before": before}
    result, step = None, None

    def on_signal(signum, _frame):
        raise KeyboardInterrupt(signum)

    for signum in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
        signal.signal(signum, on_signal)
    try:
        problem = apply_break(a, path)
        step = "apply"
        if problem is None and sha256(path) == before:
            problem = "the break left the file unchanged"
        if problem:
            say(f"malformed break: {problem}")
            result, entry["detail"] = "malformed", problem
        else:
            entry["broken"] = sha256(path)
            for name, minutes, cmd in (("build", a.build_minutes, a.build),
                                       ("trial", a.trial_minutes, a.trial),
                                       ("check", a.expect_minutes, a.check)):
                if not cmd:
                    continue
                step = name
                code = run_step(a, name, minutes, cmd)
                entry[f"{name}_exit"] = code
                if code in NOT_RUN:
                    result = "not-run"
                elif code == TIMED_OUT:
                    result = "timed-out"
                elif name == "build":
                    if code != 0:
                        result = "malformed"
                        entry["detail"] = "the break does not build"
                elif code == 0:
                    result = "passed-broken"
                if result:
                    break
            if result is None:
                result = "caught"
    except KeyboardInterrupt:
        result = result or "not-run"
        entry["detail"] = "stopped by a signal"
    finally:
        shutil.copy2(copy, path)
        after = sha256(path)
        shutil.rmtree(keep, ignore_errors=True)
        entry.update({"result": result, "step": step, "after": after})
        try:
            record(a.attempts, entry)
        except OSError as e:
            say(f"could not record the attempt: {e}")
    if after != before:
        say(f"RESTORE FAILED: {path} hashes {after}, not {before} as before the break. Stop and tell "
            "the coordinator: the worktree is not as it was")
        return RESTORE_FAILED
    say(f"restored {path} (hash {before[:16]}... matches)")
    left = BUDGET - len(failed_attempts(read_attempts(a.attempts), a.id))
    if result == "caught":
        say(f"caught: the check failed with the fix broken, as it should")
        return 0
    say(f"{result} at step {step}"
        + (f"; {left} attempt(s) left for {a.id}" if result in FAILED and left > 0 else "")
        + ("; budget spent: carry it forward as an open item" if result in FAILED and left <= 0 else ""))
    return 1


def status(a):
    attempts = [x for x in read_attempts(a.attempts) if not a.id or x.get("id") == a.id]
    if not attempts:
        print("no attempts recorded")
        return 0
    for x in attempts:
        print(f"{x.get('at')} id={x.get('id')} result={x.get('result')} step={x.get('step')}"
              + (f" detail={x['detail']!r}" if x.get("detail") else ""))
    ids = sorted({x.get("id") for x in attempts})
    for i in ids:
        n = len(failed_attempts(attempts, i))
        print(f"{i}: {n} failed of {BUDGET} allowed" + (" (budget spent)" if n >= BUDGET else ""))
    return 0


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--id", required=True, help="the check's name; the budget counts by it")
    r.add_argument("--attempts", required=True, help="the attempts file, in the notes folder")
    r.add_argument("--file", required=True, help="the file the break changes")
    r.add_argument("--find")
    r.add_argument("--replace")
    r.add_argument("--patch")
    r.add_argument("--build", help="compile-only command; a break that does not build is malformed")
    r.add_argument("--trial", help="one test that should catch the break, run before --check")
    r.add_argument("--check", required=True, help="the run that should catch the break")
    r.add_argument("--expect-minutes", type=float, help="the check's estimate; its limit is 3 x this")
    r.add_argument("--trial-minutes", type=float)
    r.add_argument("--build-minutes", type=float)
    r.add_argument("--slot-config", help="the orchestrator config, passed to build_slot.py --config")
    r.add_argument("--lock-dir", help="passed to build_slot.py --lock-dir")
    r.add_argument("--label", default="")
    s = sub.add_parser("status")
    s.add_argument("--attempts", required=True)
    s.add_argument("--id")
    a = p.parse_args()
    return run(a) if a.cmd == "run" else status(a)


if __name__ == "__main__":
    sys.exit(main())
