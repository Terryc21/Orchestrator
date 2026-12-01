#!/usr/bin/env python3
"""Run one build or test command inside a shared build slot, so parallel side sessions take turns.

  build_slot.py run [--config CFG] [--lock-dir DIR] [--slots N] [--wait-minutes M] [--label TEXT]
                    [--gate SHELL_CMD] [--abort-at-pressure-level N [--abort-after-seconds S]
                    [--abort-grace-seconds S]] -- COMMAND [ARG...]
  build_slot.py status [--config CFG] [--lock-dir DIR]     (slots, then waiters in turn order)
  build_slot.py waits [--config CFG] [--lock-dir DIR] [--last N]

--config reads the orchestrator config's `builds` block (lock_dir, max_concurrent_builds,
lock_wait_minutes, gate_command, abort_at_pressure_level, abort_after_seconds,
abort_grace_seconds); a flag given on the command line wins over the config. Passing --config is
the way to use a gate command: nothing has to be quoted inline.

Slots. A slot is the file DIR/slot-<i>.lock, held with an exclusive kernel lock (flock) for as long
as this script runs its command. Taking a lock is atomic, and the kernel frees it when this script
exits however it exits, so a crashed holder never leaves a slot stuck. The file also records the
command's process group. If this script is killed but its build keeps running, the next taker gets
the lock, finds that process group still alive, and treats the slot as held until it ends: one
build at a time holds even after a crash. A normal finish clears the record.

Turns. Waiters are served in the order they asked. Each run writes a ticket in DIR/queue/ (its
arrival time, pid and label) and holds an exclusive lock on it while it waits. A waiter may take a
free slot only while fewer than N live tickets are older than its own (N = the slot count, so with
one slot only the oldest waiter may take it). A ticket whose lock is free belongs to a waiter that
has exited, however it exited, so it is ignored and removed: a crashed waiter never blocks the line,
and a reused pid cannot hold one open. A waiter keeps its ticket through gate retries, so a failing
gate does not send it to the back, and removes it when its build starts, or on timeout. Waiters
running an older copy of this script write no ticket and can still take a free slot out of turn.
Before 11/29/2026 the first waiter to poll after a release won, and a session that asked first
waited its full lock_wait and got exit 75 while later arrivals built ahead of it.

Gate. With a gate command, the gate runs after a slot is taken. If it fails (memory pressure, busy
CPU, full disk, a build outside the slots), the slot is freed and the gate retried every
GATE_RETRY_SECONDS until it passes or the wait runs out. A gate that exits 2, 126 or 127 is broken,
not failing: the script stops at once with exit 77 and runs nothing.

Abort (off unless --abort-at-pressure-level is set). While the command runs, memory pressure is
read every WATCH_SECONDS. If it stays at or above the level for --abort-after-seconds, the command's
whole process group gets SIGTERM, then SIGKILL after --abort-grace-seconds. Nothing else is ever
signalled. A reading below the level resets the count; an unreadable reading leaves the build
running and is said once, and the watch keeps reading (it says so again when a reading returns).

A gate that passes while saying it could not take a reading (machine_gate.py prints
"... unmeasured" on stderr) is reported here as "gate passed without measuring: ..." and kept
in the wait record, so the side session can put it in its READY note.

Exit codes: the command's own code (128+N if signal N ended it); 75 when no slot came free or the
gate never passed in time; 76 when the build was stopped under memory pressure; 77 when the gate
command is broken; 2 for usage or config errors. Nothing runs on 75, 77 or 2. A command that itself
exits 75, 76 or 77 passes that code through; the "build_slot:" lines on stderr say which happened.

Waits. Every run appends one JSON line to DIR/waits.jsonl: its label, when it asked, how many
waiters were ahead of it then, how long it waited for a slot and how long for the gate, how many gate checks failed and the last reason given,
which slot it took, the outcome (ran, timeout, gate-broken, aborted, interrupted), any reading the
gate could not take, and the build's exit code and length. A wrapper ended by a signal it can catch
(SIGINT, SIGTERM, SIGHUP) records "interrupted", whether it was waiting or building; a SIGKILL
leaves no record. `waits` prints the last N records (default 20), one per line, with the waiters
ahead at the ask and the slot taken. A record that cannot be written is
reported on stderr and never stops a build.

Test hooks (environment): BUILD_SLOT_POLL_SECONDS (default 10), BUILD_SLOT_GATE_RETRY_SECONDS (30),
BUILD_SLOT_WATCH_SECONDS (15), BUILD_SLOT_PRESSURE_CMD (a shell command printing the level).
The lock folder must be on a local disk: flock is not reliable on network filesystems.
"""
import argparse
import fcntl
import json
import os
import signal
import subprocess
import sys
import time

WAIT_TIMEOUT = 75
ABORTED = 76
GATE_BROKEN = 77
BROKEN_GATE_CODES = {2, 126, 127}
CAUGHT_SIGNALS = (signal.SIGINT, signal.SIGTERM, signal.SIGHUP)


class Interrupted(Exception):
    def __init__(self, signum):
        super().__init__(signum)
        self.signum = signum
POLL_SECONDS = float(os.environ.get("BUILD_SLOT_POLL_SECONDS", "10"))
GATE_RETRY_SECONDS = float(os.environ.get("BUILD_SLOT_GATE_RETRY_SECONDS", "30"))
WATCH_SECONDS = float(os.environ.get("BUILD_SLOT_WATCH_SECONDS", "15"))

DEFAULTS = {"lock_dir": "~/.claude/orchestrator-locks", "slots": 1, "wait_minutes": 60.0,
            "gate": "", "abort_at_pressure_level": 0, "abort_after_seconds": 60.0,
            "abort_grace_seconds": 30.0}
CONFIG_KEYS = {"lock_dir": "lock_dir", "slots": "max_concurrent_builds",
               "wait_minutes": "lock_wait_minutes", "gate": "gate_command",
               "abort_at_pressure_level": "abort_at_pressure_level",
               "abort_after_seconds": "abort_after_seconds",
               "abort_grace_seconds": "abort_grace_seconds"}


def say(msg):
    print(f"build_slot: {msg}", file=sys.stderr, flush=True)


def group_alive(pgid):
    try:
        os.killpg(pgid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def read_record(fd):
    try:
        os.lseek(fd, 0, os.SEEK_SET)
        data = os.read(fd, 65536)
        return json.loads(data) if data.strip() else {}
    except (OSError, ValueError):
        return {}


def write_record(fd, record):
    os.ftruncate(fd, 0)
    os.lseek(fd, 0, os.SEEK_SET)
    os.write(fd, json.dumps(record).encode())


def try_take(path, label):
    """Return an open, locked fd for this slot, or None if it is held (by a live wrapper, or by an
    orphaned build whose wrapper died)."""
    fd = os.open(path, os.O_RDWR | os.O_CREAT, 0o644)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        os.close(fd)
        return None
    orphan = read_record(fd).get("pgid")
    if orphan and group_alive(int(orphan)):
        os.close(fd)  # its wrapper died, but its build still runs: the slot is still held
        return None
    write_record(fd, {"pid": os.getpid(), "label": label, "started": time.strftime("%Y-%m-%d %H:%M:%S")})
    return fd


def queue_dir(lock_dir):
    return os.path.join(lock_dir, "queue")


def enqueue(lock_dir, label, asked):
    """Write and lock this run's ticket. Returns (path, fd). The ticket is locked under a temporary
    name and only then renamed into place, so no reader ever sees it unlocked and removes it."""
    qdir = queue_dir(lock_dir)
    os.makedirs(qdir, exist_ok=True)
    name = f"{time.time_ns():020d}-{os.getpid()}"
    tmp = os.path.join(qdir, name + ".tmp")
    fd = os.open(tmp, os.O_RDWR | os.O_CREAT | os.O_EXCL, 0o644)
    fcntl.flock(fd, fcntl.LOCK_EX)
    os.write(fd, json.dumps({"pid": os.getpid(), "label": label, "asked": asked}).encode())
    path = os.path.join(qdir, name + ".json")
    os.rename(tmp, path)
    return path, fd


def dequeue(ticket):
    if not ticket:
        return
    path, fd = ticket
    try:
        os.remove(path)
    except FileNotFoundError:
        pass
    os.close(fd)


def live_tickets(lock_dir):
    """Live waiters' tickets, oldest first: [(path, record)]. A ticket whose lock can be taken
    belongs to a waiter that has exited; it is removed and left out."""
    qdir = queue_dir(lock_dir)
    try:
        names = sorted(n for n in os.listdir(qdir) if n.endswith(".json"))
    except FileNotFoundError:
        return []
    out = []
    for n in names:
        path = os.path.join(qdir, n)
        try:
            fd = os.open(path, os.O_RDONLY)
        except FileNotFoundError:
            continue
        try:
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                out.append((path, read_record(fd)))
                continue
            try:
                os.remove(path)  # its waiter is gone
            except FileNotFoundError:
                pass
        finally:
            os.close(fd)
    return out


def ahead_of(lock_dir, ticket):
    if not ticket:
        return 0
    mine = os.path.basename(ticket[0])
    return sum(1 for path, _ in live_tickets(lock_dir) if os.path.basename(path) < mine)


def acquire(lock_dir, slots, deadline, label, ticket=None):
    os.makedirs(lock_dir, exist_ok=True)
    waited_since = time.time()
    said_ahead = None
    while True:
        ahead = ahead_of(lock_dir, ticket)
        if ahead < slots:
            for i in range(1, slots + 1):
                fd = try_take(os.path.join(lock_dir, f"slot-{i}.lock"), label)
                if fd is not None:
                    waited = time.time() - waited_since
                    say(f"took slot-{i} after waiting {int(waited)} s")
                    return fd, i, waited
        if time.time() >= deadline:
            return None, None, time.time() - waited_since
        if ahead != said_ahead:
            say(f"all {slots} slot(s) busy; {ahead} waiter(s) ahead of this one; waiting up to "
                f"{round(max(deadline - time.time(), 0) / 60, 1)} min")
            said_ahead = ahead
        time.sleep(POLL_SECONDS)


def release(fd):
    try:
        write_record(fd, {})
    except OSError:
        pass
    os.close(fd)


def run_gate(gate):
    """Return ('pass' | 'fail' | 'broken', the gate's reasons)."""
    try:
        r = subprocess.run(gate, shell=True, capture_output=True, text=True, timeout=120)
    except subprocess.TimeoutExpired:
        say("gate timed out; treating as not passed")
        return "fail", "gate timed out"
    if r.returncode == 0:
        # A pass can still carry readings the gate could not take (finding 27, 11/30/2026):
        # machine_gate.py notes them as "unmeasured" and passes; keep them so they are reported.
        return "pass", "; ".join(line.strip() for line in (r.stdout + r.stderr).splitlines()
                                 if "unmeasured" in line)
    reasons = "; ".join(line.strip() for line in (r.stdout + r.stderr).splitlines() if line.strip())
    if r.returncode in BROKEN_GATE_CODES:
        say(f"gate command is broken (exit {r.returncode}): {reasons or 'no output'}")
        return "broken", reasons
    say(f"gate not passed (exit {r.returncode}): {reasons or 'no reason given'}")
    return "fail", reasons


def log_wait(lock_dir, record):
    """Append one run's wait record to <lock_dir>/waits.jsonl; never fail the build over it."""
    try:
        with open(os.path.join(lock_dir, "waits.jsonl"), "a") as f:
            f.write(json.dumps(record) + "\n")
    except OSError as e:
        say(f"could not record the wait: {e}")


# sysctl lives in /usr/sbin, which a side session's PATH may lack; the bare name raised ENOENT and
# the build ran without the abort watch (11/29/2026, finding 21).
SYSCTL = "/usr/sbin/sysctl" if os.path.exists("/usr/sbin/sysctl") else "sysctl"


def pressure_level():
    cmd = os.environ.get("BUILD_SLOT_PRESSURE_CMD")
    try:
        if cmd:
            s = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=10).stdout
        else:
            s = subprocess.run([SYSCTL, "-n", "kern.memorystatus_vm_pressure_level"],
                               capture_output=True, text=True, timeout=10).stdout
        return int(s.strip())
    except (OSError, ValueError, subprocess.TimeoutExpired):
        return None


def watch(child, opts, signal_group):
    """Wait for the command. Returns (exit code, aborted?)."""
    high_since = None
    unreadable_said = False
    while True:
        try:
            return child.wait(timeout=WATCH_SECONDS), False
        except subprocess.TimeoutExpired:
            pass
        level = pressure_level()
        if level is None:
            if not unreadable_said:
                say("memory pressure unreadable; the abort watch keeps trying, but cannot stop "
                    "this build while the reading fails")
                unreadable_said = True
            continue
        if unreadable_said:
            say(f"memory pressure readable again (level {level}); the abort watch is on")
            unreadable_said = False
        if level < opts["abort_at_pressure_level"]:
            if high_since is not None:
                say(f"memory pressure back to {level}; carrying on")
            high_since = None
            continue
        now = time.time()
        if high_since is None:
            high_since = now
            say(f"memory pressure at {level}; stopping the build if it lasts {opts['abort_after_seconds']:g} s")
            continue
        if now - high_since < opts["abort_after_seconds"]:
            continue
        say(f"memory pressure at {level} for {int(now - high_since)} s; stopping this build "
            f"(SIGTERM, then SIGKILL after {opts['abort_grace_seconds']:g} s)")
        signal_group(signal.SIGTERM)
        try:
            child.wait(timeout=opts["abort_grace_seconds"])
        except subprocess.TimeoutExpired:
            signal_group(signal.SIGKILL)
            child.wait()
        say(f"build stopped under memory pressure; exit {ABORTED}. Rerun it through the slot: "
            "the gate holds it until pressure is normal")
        return ABORTED, True


def options(args):
    cfg = {}
    if args.config:
        try:
            with open(os.path.expanduser(args.config), encoding="utf-8") as f:
                cfg = json.load(f).get("builds") or {}
        except (OSError, ValueError) as e:
            raise SystemExit(f"build_slot: cannot read --config: {e}")
    opts = {}
    for key, default in DEFAULTS.items():
        given = getattr(args, key, None)
        from_cfg = cfg.get(CONFIG_KEYS[key])
        opts[key] = given if given is not None else (from_cfg if from_cfg is not None else default)
    opts["lock_dir"] = os.path.expanduser(opts["lock_dir"])
    opts["slots"] = int(opts["slots"])
    if opts["slots"] < 1:
        raise SystemExit("build_slot: slots must be at least 1")
    return opts


def run(args):
    if not args.command:
        say("no command given after --")
        return 2
    try:
        opts = options(args)
    except SystemExit as e:
        print(e, file=sys.stderr)
        return 2
    asked = time.time()
    deadline = asked + float(opts["wait_minutes"]) * 60
    asked_text = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(asked))
    rec = {"label": args.label, "asked": asked_text, "ahead_at_ask": 0,
           "slot_wait_s": 0.0, "gate_wait_s": 0.0, "gate_fails": 0, "gate_reason": "", "slot": None}

    def finish(outcome, **extra):
        rec.update({"slot_wait_s": round(rec["slot_wait_s"], 1),
                    "gate_wait_s": round(rec["gate_wait_s"], 1), "outcome": outcome, **extra})
        say(f"waited {rec['slot_wait_s']} s for a slot and {rec['gate_wait_s']} s for the gate"
            + (f" ({rec['gate_fails']} failed check(s); last: {rec['gate_reason']})"
               if rec["gate_fails"] else ""))
        log_wait(opts["lock_dir"], rec)

    os.makedirs(opts["lock_dir"], exist_ok=True)

    def interrupt_wait(signum, _frame):
        raise Interrupted(signum)

    for signum in CAUGHT_SIGNALS:
        signal.signal(signum, interrupt_wait)
    ticket = None
    try:
        ticket = enqueue(opts["lock_dir"], args.label, asked_text)
        rec["ahead_at_ask"] = ahead_of(opts["lock_dir"], ticket)
        while True:
            fd, slot_no, waited = acquire(opts["lock_dir"], opts["slots"], deadline, args.label, ticket)
            rec["slot_wait_s"] += waited
            if fd is None:
                say(f"no slot free (or gate not passed) within {opts['wait_minutes']} min; nothing was run")
                finish("timeout")
                return WAIT_TIMEOUT
            rec["slot"] = slot_no
            if not opts["gate"]:
                break
            gate_started = time.time()
            verdict, reasons = run_gate(opts["gate"])
            if verdict == "pass":
                rec["gate_wait_s"] += time.time() - gate_started
                if reasons:
                    rec["gate_unmeasured"] = reasons
                    say(f"gate passed without measuring: {reasons}; record this in your READY note")
                break
            release(fd)  # the ticket stays: a failing gate keeps this run's place in the line
            if verdict == "broken":
                rec["gate_reason"] = reasons
                say(f"nothing was run; fix the gate command (exit {GATE_BROKEN})")
                finish("gate-broken")
                return GATE_BROKEN
            rec["gate_fails"] += 1
            rec["gate_reason"] = reasons or "no reason given"
            if time.time() + GATE_RETRY_SECONDS >= deadline:
                rec["gate_wait_s"] += time.time() - gate_started
                say(f"gate still not passed near the end of {opts['wait_minutes']} min; nothing was run")
                finish("timeout")
                return WAIT_TIMEOUT
            time.sleep(GATE_RETRY_SECONDS)
            rec["gate_wait_s"] += time.time() - gate_started
    except Interrupted as e:
        # Finding 28 / R1-c (11/30/2026): an interrupted run left no record, so slot answers
        # undercounted. A held slot (fd) is a kernel lock and goes with this process.
        say(f"interrupted by signal {e.signum} while waiting; nothing was run")
        finish("interrupted", signal=e.signum)
        return 128 + e.signum
    finally:
        dequeue(ticket)  # the build starts now (or nothing runs): the next waiter is first

    child = None
    stopped_by = []

    def signal_group(signum):
        try:
            os.killpg(child.pid, signum)
        except (ProcessLookupError, PermissionError):
            pass

    def forward(signum, _frame):
        stopped_by.append(signum)
        if child and child.poll() is None:
            signal_group(signum)

    for signum in CAUGHT_SIGNALS:
        signal.signal(signum, forward)
    try:
        # Its own process group, so a stop reaches its helpers. The lock fd is not passed on, so a
        # long-lived helper that outlives the build cannot hold the slot by holding the fd.
        child = subprocess.Popen(args.command, start_new_session=True)
        record = read_record(fd)
        record["pgid"] = child.pid
        write_record(fd, record)
        build_started = time.time()
        if opts["abort_at_pressure_level"]:
            code, aborted = watch(child, opts, signal_group)
        else:
            code, aborted = child.wait(), False
        code = 128 - code if code < 0 else code
        outcome = "aborted" if aborted else ("interrupted" if stopped_by else "ran")
        extra = {"signal": stopped_by[0]} if stopped_by and not aborted else {}
        finish(outcome, exit=code, build_s=round(time.time() - build_started, 1), **extra)
        return code
    finally:
        release(fd)
        say(f"freed slot-{slot_no}")


def status(args):
    try:
        opts = options(args)
    except SystemExit as e:
        print(e, file=sys.stderr)
        return 2
    lock_dir = opts["lock_dir"]
    try:
        names = sorted(n for n in os.listdir(lock_dir) if n.startswith("slot-") and n.endswith(".lock"))
    except FileNotFoundError:
        names = []
    if not names:
        print("no slots")
    for n in names:
        fd = os.open(os.path.join(lock_dir, n), os.O_RDWR)
        try:
            rec = read_record(fd)
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                print(f"{n[:-5]}: held label={rec.get('label')} pid={rec.get('pid')} started={rec.get('started')}")
                continue
            pgid = rec.get("pgid")
            if pgid and group_alive(int(pgid)):
                print(f"{n[:-5]}: held by an orphaned build pgid={pgid} label={rec.get('label')}")
            else:
                print(f"{n[:-5]}: free")
        finally:
            os.close(fd)
    waiting = live_tickets(lock_dir)
    if not waiting:
        print("waiting: none")
    for pos, (path, t) in enumerate(waiting, 1):
        arrived = int(os.path.basename(path).split("-")[0]) / 1e9
        print(f"waiting {pos}: label={t.get('label') or '-'} pid={t.get('pid')} "
              f"waited={int(time.time() - arrived)}s asked={t.get('asked')}")
    return 0


def waits(args):
    try:
        opts = options(args)
    except SystemExit as e:
        print(e, file=sys.stderr)
        return 2
    try:
        with open(os.path.join(opts["lock_dir"], "waits.jsonl")) as f:
            lines = f.read().splitlines()
    except FileNotFoundError:
        print("no waits recorded")
        return 0
    for line in lines[-max(args.last, 1):]:
        try:
            r = json.loads(line)
        except ValueError:
            continue
        print(f"{r.get('asked')} label={r.get('label') or '-'} ahead_at_ask={r.get('ahead_at_ask')} "
              f"slot={r.get('slot')} slot_wait={r.get('slot_wait_s')}s "
              f"gate_wait={r.get('gate_wait_s')}s gate_fails={r.get('gate_fails')} "
              f"outcome={r.get('outcome')}" + (f" exit={r['exit']} build={r.get('build_s')}s" if "exit" in r else "")
              + (f" last_gate_reason={r['gate_reason']!r}" if r.get("gate_reason") else "")
              + (f" gate_unmeasured={r['gate_unmeasured']!r}" if r.get("gate_unmeasured") else "")
              + (f" signal={r['signal']}" if r.get("signal") else ""))
    return 0


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    s = sub.add_parser("status")
    w = sub.add_parser("waits")
    w.add_argument("--last", type=int, default=20)
    for sp in (r, s, w):
        sp.add_argument("--config")
        sp.add_argument("--lock-dir")
    r.add_argument("--slots", type=int)
    r.add_argument("--wait-minutes", type=float)
    r.add_argument("--label", default="")
    r.add_argument("--gate", help="shell command that must exit 0 after a slot is taken; prefer "
                   "--config with builds.gate_command, which needs no quoting")
    r.add_argument("--abort-at-pressure-level", type=int,
                   help="stop the build if memory pressure stays at or above this level "
                   "(macOS: 4 = critical); 0 turns the watch off (default)")
    r.add_argument("--abort-after-seconds", type=float)
    r.add_argument("--abort-grace-seconds", type=float)
    r.add_argument("command", nargs=argparse.REMAINDER)
    args = p.parse_args()
    if args.cmd == "run":
        if args.command and args.command[0] == "--":
            args.command = args.command[1:]
        return run(args)
    if args.cmd == "waits":
        return waits(args)
    return status(args)


if __name__ == "__main__":
    sys.exit(main())
