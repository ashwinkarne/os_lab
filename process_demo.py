import os
import sys
import multiprocessing
import subprocess


def child_process():
    print(f"Child PID: {os.getpid()}, "
          f"PPID: {os.getppid()}", flush=True)
    try:
        if os.name == "nt":
            result = subprocess.run(
                [sys.executable, "-c",
                 "print('Child ran Python via subprocess')"],
                check=False)
            os._exit(result.returncode)
        else:
            os.execlp("echo", "echo", "Child ran echo via exec")
    except OSError as error:
        print(f"exec failed: {error}", file=sys.stderr, flush=True)
        os._exit(127)

def main():
    print(f"Parent PID: {os.getpid()}", flush=True)

    if hasattr(os, "fork"):
        try:
            pid = os.fork()
        except OSError as error:
            print(f"fork failed: {error}", file=sys.stderr)
            return 1

        if pid == 0:
            child_process()

        try:
            child, status = os.wait()
        except OSError as error:
            print(f"wait failed: {error}", file=sys.stderr)
            return 1

        if os.WIFEXITED(status):
            code = os.WEXITSTATUS(status)
            print(f"Child {child} exited with status {code}")
            return code
        print(f"Child {child} did not exit normally")
        return 1

    child = multiprocessing.Process(target=child_process)
    child.start()
    child.join()
    print(f"Child {child.pid} exited with status {child.exitcode}")
    return child.exitcode or 0

if __name__ == "__main__":
    sys.exit(main())
