"""Runs model-written Python against a problem's tests in a separate, locked-down process (macOS sandbox-exec: no network, no file
writes, no reading of the home folder except the Python install and this repo's upstream checker). Upstream's own test code decides
(tasks/code/eval_code.py run_test); only the process around it is ours. Replaces upstream's check_correctness, which ran the code
unprotected and crashed when a run was killed before it had written a result.

    python src/code_sandbox.py --test     # self-test
"""
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SANDBOX = "/usr/bin/sandbox-exec"
MEM_LIMIT = 2 * 1024 ** 3     # bytes; a runaway list must not push the tested model out of memory
PROFILE = f"""(version 1)
(allow default)
(deny network*)
(deny file-write*)
(allow file-write* (literal "/dev/null"))
(deny file-read-data (subpath "{Path.home()}"))
(allow file-read-data (subpath "{ROOT / 'upstream/tasks/code'}") (literal "{Path(__file__).resolve()}") (subpath "{ROOT / '.venv'}"))
(deny process-fork)
(deny signal (target others))
"""


def check_correctness(sample, generation, tests, timeout, debug=False):
    """Same arguments and return value as upstream's: ([True / False / negative error code per test, stops at the first failure], metadata)."""
    n = len(json.loads(tests)["inputs"])
    if not Path(SANDBOX).exists():
        raise RuntimeError("sandbox-exec not found: model-written code is only run in the macOS sandbox")
    cmd = [SANDBOX, "-p", PROFILE, sys.executable, "-I", "-B", str(Path(__file__).resolve()), "--worker"]
    try:
        p = subprocess.run(cmd, input=json.dumps({"code": generation, "tests": tests, "timeout": timeout}).encode(), capture_output=True,
                           timeout=(timeout + 1) * n + 5, cwd="/", env={"PATH": "/usr/bin:/bin"})      # upstream's overall limit
    except subprocess.TimeoutExpired:
        return [-1] * n, {"error_message": "global timeout"}
    try:
        res, meta = json.loads(p.stdout)
    except ValueError:      # killed (memory limit, crash) before it could report: all tests failed
        return [-1] * n, {"error_message": f"the test process died (exit {p.returncode})", "stderr": p.stderr.decode(errors='replace')[-500:]}
    return res, meta


def worker():
    import importlib.util
    import resource
    import threading
    import time
    out = os.dup(1)                                   # the result goes here; whatever the tested code prints goes to /dev/null
    null = os.open("/dev/null", os.O_WRONLY)
    os.dup2(null, 1)
    write, leave, usage = os.write, os._exit, resource.getrusage

    def guard():
        while usage(resource.RUSAGE_SELF).ru_maxrss < base + MEM_LIMIT:      # bytes on macOS
            time.sleep(0.1)
        leave(9)
    job = json.loads(sys.stdin.buffer.read())
    base = usage(resource.RUSAGE_SELF).ru_maxrss
    threading.Thread(target=guard, daemon=True).start()
    spec = importlib.util.spec_from_file_location("eval_code", ROOT / "upstream/tasks/code/eval_code.py")
    ev = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ev)
    import numpy  # noqa: F401  (upstream's lock-down breaks a first import of numpy, so a correct solution using it would fail)
    res, meta = ev.run_test(None, job["tests"], test=job["code"], timeout=job["timeout"]) or ([-4], {})
    data = json.dumps([[r if isinstance(r, (bool, int)) else bool(r) for r in res], meta], default=str).encode()
    while data:
        data = data[write(out, data):]
    leave(0)


def self_test():
    tests = json.dumps({"inputs": ["[1, 2]\n3", "[]\n0"], "outputs": ["6", "0"], "fn_name": "f"})
    run = lambda code, t=2: check_correctness({}, code, tests, timeout=t)
    home = str(Path.home())
    assert run("def f(a, b):\n    print('noise')\n    return sum(a) + b")[0] == [True, True]
    assert run("def f(a, b):\n    return 6")[0] == [True, False]
    assert run("class Solution:\n    def f(self, a, b):\n        return sum(a) + b")[0] == [True, True]
    assert run("def f(a, b):\n    while True: pass")[0] == [-3]
    assert run("def f(a, b)\n    return 1")[0] == [-4]
    assert run("import os\ndef f(a, b):\n    os._exit(0)")[0] == [-1, -1]
    assert run("def f(a, b):\n    x = []\n    while True: x.append(bytearray(10**7))", 6)[0] in ([-1, -1], [-4])
    for bad in (f"import os\ndef f(a, b):\n    os.listdir({home!r}); return sum(a) + b",
                f"def f(a, b):\n    open({home + '/.zshrc'!r}).read(); return sum(a) + b",
                "def f(a, b):\n    open('/private/tmp/aai_sandbox_test', 'w'); return sum(a) + b",
                "import socket\ndef f(a, b):\n    socket.create_connection(('127.0.0.1', 8080), 1); return sum(a) + b"):
        res, meta = run(bad)
        assert res == [-4] and "PermissionError" in str(meta), (bad, res, meta)
    assert not os.path.exists("/private/tmp/aai_sandbox_test")
    for mod in ("numpy", "collections", "heapq", "bisect", "itertools", "functools", "math", "re", "string", "typing", "operator", "random",
                "fractions", "decimal", "statistics", "dataclasses", "enum", "abc", "queue", "array", "cmath", "copy", "datetime", "time",
                "hashlib", "json", "calendar", "textwrap", "unittest", "threading", "contextlib", "types", "secrets", "numbers", "graphlib"):
        assert run(f"import {mod}\ndef f(a, b):\n    return sum(a) + b")[0] == [True, True], f"import {mod} fails in the sandbox"
    print("code_sandbox.py: all checks passed")


if __name__ == "__main__":
    worker() if "--worker" in sys.argv else self_test()
