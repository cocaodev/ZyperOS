# SPDX-License-Identifier: GPL-3.0-only
"""Whether checks that measure real time run now, said where every program of
this user can read it: a small job at low priority (a page's build, a look at
a page in a headless browser) may run beside a make check or a merge train,
but not beside a check that times a hold of half a second.

A file in timing/ of the user's ZyperOS cache folder (CHECK_TIMING_DIR), named
by the pid that writes it: line 1 that pid, line 2 "on" or "off", line 3 what
runs, line 4 when the pid began (ps's lstart: a number given again to another
program is not the writer). "off" says that the program will say "on" itself,
so nobody need wait for all of it. The file goes as the program ends; one whose
writer is gone (a run that was killed) counts for nothing, and the next to
write one takes it away.

tools/check-run.py says "on" as its quiet lane begins. Then it waits until the
small jobs that hold a place have let go of it (light.lock and light.lock.2,
folders with a file "pid", CHECK_LIGHT_LOCK; they stop at an "on"), LEAD s at
most. No fixed pause: with no such job it waits for nothing. A job still there
after that is named, and the runner fails the check it measures beside it.

In Ubuntu (Docker) the runner's pid is no pid of this computer, and the places
are not to be seen from there. So who starts the container says it (in_box):
a folder is shared, the runner puts "ask" there as its lane begins and waits
for "calm", the program outside says "on", waits for the places, and answers;
"ask" gone, or the container ended, is "off" again. The runner waits twice LEAD
there: the program outside takes up to LEAD for the places before it answers.

Nothing here stops a check from running: a folder that cannot be written, a ps
that cannot be started are said (stderr) and passed over.
"""
import contextlib
import fcntl
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import threading
import time

CACHE = (Path.home() / 'Library/Caches/ZyperOS' if sys.platform == 'darwin' else
         Path(os.environ.get('XDG_CACHE_HOME') or Path.home() / '.cache') / 'zyperos')
DIR = Path(os.environ.get('CHECK_TIMING_DIR') or CACHE / 'timing')
LIGHT = os.environ.get('CHECK_LIGHT_LOCK') or str(CACHE / 'light/light.lock')
BOX = 'CHECK_TIMING_BOX'        # the shared folder, in a container
LEAD = 20.0
BESIDE = 'a small job kept its place beside it: '       # what on() says of one
ALSO = '; and it failed of itself'       # said after it, of a check that did
LOOK = 0.2


def born(pid):
    """When the pid began, '' when it is nobody's. ps writes it in the time zone
    and the language of whoever asks, and two programs compare what they got: so
    it is asked with neither (no TZ: the computer's own)"""
    r = subprocess.run(['ps', '-o', 'lstart=', '-p', str(pid)], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                       text=True, env={'LC_ALL': 'C', 'PATH': '/bin:/usr/bin'})
    return ' '.join(r.stdout.split())


def lives(pid, since=''):
    """The pid runs, and began at `since` when that is known"""
    now = born(pid) if pid.isdigit() else ''
    return bool(now) and since in ('', now)


def lines(path):
    try:
        return [' '.join(l.split()) for l in path.read_text(errors='replace').splitlines()] + [''] * 4
    except OSError:
        return [''] * 4


def places():
    """The small jobs' places that a living process holds: the one that took
    it, or the job it started ("job": its pid and when that began)"""
    held = []
    for p in (Path(LIGHT), Path(LIGHT + '.2')):
        job = lines(p / 'job')[0].partition(' ')
        if lives(lines(p / 'pid')[0], lines(p / 'born')[0]) or lives(job[0], job[2]):
            held.append(p)
    return held


def guard_free():
    """Nobody takes a place at this moment. A job that looked before the "on"
    was written has its place by now; one that looks later sees it."""
    try:
        with open(LIGHT + '.guard') as f:
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        return False
    except OSError:
        return True         # no such lock, or none this user can read
    return True


def until(ok, stopped=lambda: False):
    """ok() within LEAD s"""
    end = time.monotonic() + LEAD
    while not ok():
        if stopped() or time.monotonic() > end:
            return False
        time.sleep(LOOK)
    return True


@contextlib.contextmanager
def passed_over():
    """What the system refuses here is said, and is nobody's failure"""
    try:
        yield
    except OSError as e:
        print(f'calm: passed over ({type(e).__name__}: {e})', file=sys.stderr, flush=True)


class Calm:
    """What this process says of itself; silent (on CI, where a runner is one
    run) nothing at all"""

    def __init__(self, what, silent=False):
        self.what, self.silent, self.is_on = what, silent, False
        self.box = Path(os.environ[BOX]) if os.environ.get(BOX) else None
        self.born, self.lock = None, threading.Lock()

    @property
    def file(self):
        return DIR / str(os.getpid())

    def write(self, word):
        """A word that cannot be written is not said: the small jobs then wait
        for the whole run, and no check fails for it"""
        if self.silent or self.box:
            return
        with passed_over():
            DIR.mkdir(parents=True, exist_ok=True)
            for f in DIR.iterdir():
                if f.name.isdigit() and f != self.file and not lives(f.name, lines(f)[3]):
                    f.unlink(missing_ok=True)
            self.born = self.born or born(os.getpid())
            new = DIR / f'.{os.getpid()}.new'
            new.write_text(f'{os.getpid()}\n{word}\n{self.what}\n{self.born}\n')
            new.replace(self.file)

    def off(self):
        with self.lock, passed_over():
            self.is_on = False
            if self.box and not self.silent:
                (self.box / 'ask').unlink(missing_ok=True)
            self.write('off')

    def on(self, stopped=lambda: False):
        """Said, and the small jobs gone: '', or the one that is still there"""
        with self.lock, passed_over():
            if self.is_on or self.silent:
                return ''
            self.is_on = True
            if self.box:
                (self.box / 'calm').unlink(missing_ok=True)
                (self.box / 'ask').touch()
                # The program outside waits LEAD itself, and answers then
                if until((self.box / 'calm').exists, stopped) or until((self.box / 'calm').exists, stopped):
                    return lines(self.box / 'calm')[0]
                if not stopped():
                    print('calm: no answer from outside the container', file=sys.stderr, flush=True)
                return ''
            self.write('on')
            if until(lambda: guard_free() and not places(), stopped) or stopped():
                return ''
            return BESIDE + (', '.join(
                f'{lines(p / "what")[0] or p} (pid {lines(p / "pid")[0]})' for p in places()) or f'{LIGHT}.guard')
        return ''

    def end(self):
        with self.lock, passed_over():
            self.is_on = False
            if self.silent:
                return
            if self.box:
                (self.box / 'ask').unlink(missing_ok=True)
            else:
                self.file.unlink(missing_ok=True)

    @contextlib.contextmanager
    def in_box(self, tree):
        """docker run's arguments for a container whose runner may measure
        time, said by this process for it. A tree whose runner does not know
        how to ask (no tools/calm.py) may at any moment, and so may one with no
        folder to ask through: "on" for all of it"""
        own, box, done = None, None, threading.Event()
        try:
            if (Path(tree) / 'tools/calm.py').exists():
                with passed_over():
                    own = Path(tempfile.mkdtemp(prefix='zyperos-calm-'))
                    (own / 'box').mkdir()
                    (own / 'box').chmod(0o777)      # the container's user is another
                    box = own / 'box'
            if box is None:
                why = self.on()
                if why:
                    print(f'calm: the container measures time, and {why}', file=sys.stderr, flush=True)
                try:
                    yield []
                finally:
                    self.off()
                return

            def answer():
                while not done.wait(LOOK):
                    asked = (box / 'ask').exists()
                    if asked and not (box / 'calm').exists():
                        why = self.on(done.is_set)
                        # Written where the container cannot reach: a link it
                        # left in the box would be written through. A rename
                        # takes a link's place
                        with passed_over():
                            (own / 'answer').write_text(why + '\n')
                            (own / 'answer').replace(box / 'calm')
                    elif not asked and self.is_on:
                        self.off()
            t = threading.Thread(target=answer, daemon=True)
            self.off()
            t.start()
            try:
                yield ['-e', f'{BOX}=/calm', '-v', f'{box}:/calm']
            finally:
                done.set()
                t.join()
                self.off()
        finally:
            if own:
                shutil.rmtree(own, ignore_errors=True)
