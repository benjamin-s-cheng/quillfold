"""Start the four quillfold processes and wait until they answer /health."""

import os
import subprocess
import sys
import time
from urllib.request import urlopen

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SERVICES = [
    ("quillfold.services.indexer", "8101"),
    ("quillfold.services.retriever", "8102"),
    ("quillfold.services.chat", "8103"),
    ("quillfold.services.gateway", "8100"),
]


def wait_health(port, timeout=15):
    deadline = time.time() + timeout
    url = "http://127.0.0.1:%s/health" % port
    while time.time() < deadline:
        try:
            with urlopen(url, timeout=1) as res:
                if res.status == 200:
                    return
        except Exception:
            time.sleep(0.15)
    raise RuntimeError("timed out waiting for %s" % url)


def main():
    env = dict(os.environ)
    procs = []
    try:
        for module, port in SERVICES:
            child_env = dict(env)
            child_env["PORT"] = port
            procs.append(
                subprocess.Popen(
                    [sys.executable, "-m", module],
                    cwd=ROOT,
                    env=child_env,
                )
            )
        for _module, port in SERVICES:
            wait_health(port)
        print("gateway http://127.0.0.1:8100/ask")
        print("ctrl+c to stop")
        while True:
            time.sleep(0.5)
            for proc in procs:
                if proc.poll() is not None:
                    raise RuntimeError("a service exited (%s)" % proc.returncode)
    except KeyboardInterrupt:
        pass
    finally:
        for proc in procs:
            if proc.poll() is None:
                proc.terminate()
        for proc in procs:
            try:
                proc.wait(timeout=3)
            except Exception:
                proc.kill()


if __name__ == "__main__":
    main()
