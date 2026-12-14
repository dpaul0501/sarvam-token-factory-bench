"""Execute model-generated code under limits.

The code here is written by a language model answering a benchmark task, not by
a person, so it is run as untrusted input:

  * a fresh empty temp directory per run, which is also the cwd, so nothing in
    the repository is visible by a relative path;
  * `python3 -I` so neither the cwd nor PYTHONPATH can inject a module -- a
    planted `json.py` would otherwise run on `import json`;
  * `env -i` equivalent: a minimal environment, so no API key reaches the child;
  * RLIMIT_CPU, RLIMIT_AS and RLIMIT_NPROC, plus a wall-clock timeout, so a
    runaway loop or allocation cannot take the machine with it;
  * the child is killed by process group, so a forked grandchild does not
    survive the timeout.

This stops accident and resource exhaustion. It is not a security boundary
against deliberate escape: there is no syscall filter here, and on macOS there
is no cgroup. Do not point this at code from an untrusted *author*.
"""
import os
import resource
import shutil
import signal
import subprocess
import sys
import tempfile

CPU_SECONDS = 5
ADDRESS_SPACE_BYTES = 512 * 1024 * 1024
MAX_PROCESSES = 64
WALL_TIMEOUT = 15


def _limits():
    resource.setrlimit(resource.RLIMIT_CPU, (CPU_SECONDS, CPU_SECONDS))
    try:
        resource.setrlimit(resource.RLIMIT_AS,
                           (ADDRESS_SPACE_BYTES, ADDRESS_SPACE_BYTES))
    except (ValueError, OSError):
        pass            # macOS declines RLIMIT_AS on some builds
    try:
        resource.setrlimit(resource.RLIMIT_NPROC, (MAX_PROCESSES, MAX_PROCESSES))
    except (ValueError, OSError):
        pass
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    os.setsid()         # own process group, so the timeout can kill the tree


def run_python(source, stdin_text=""):
    """Run `source` in isolation. Returns (ok, stdout, stderr_or_reason)."""
    workdir = tempfile.mkdtemp(prefix="sbx-")
    try:
        script = os.path.join(workdir, "m.py")
        with open(script, "w", encoding="utf-8") as fh:
            fh.write(source)
        proc = subprocess.Popen(
            [sys.executable, "-I", "-S", "m.py"],
            cwd=workdir, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.PIPE, text=True,
            env={"PATH": "/usr/bin:/bin", "HOME": workdir, "TMPDIR": workdir},
            preexec_fn=_limits)
        try:
            out, err = proc.communicate(stdin_text, timeout=WALL_TIMEOUT)
        except subprocess.TimeoutExpired:
            try:
                os.killpg(proc.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            proc.wait()
            return False, "", f"timeout after {WALL_TIMEOUT}s"
        return proc.returncode == 0, out, err
    finally:
        shutil.rmtree(workdir, ignore_errors=True)
