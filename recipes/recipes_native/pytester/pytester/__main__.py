import argparse
import pyjs_code_runner
import socket
from contextlib import closing, contextmanager
import os
from pyjs_code_runner.run import run
from pyjs_code_runner.backend.backend import BackendType
from pyjs_code_runner.get_file_filter import get_file_filter
from pathlib import Path
import shutil
import sys
import pprint
# dir of this file
THIS_DIR = os.path.dirname(os.path.realpath(__file__))
MAIN_MOUNT_DIR= Path(THIS_DIR) /"main_mount"
EMPACK_CONFIG= str(Path(THIS_DIR) / "empack_config.yaml")

def find_free_port():
    with closing(socket.socket(socket.AF_INET, socket.SOCK_STREAM)) as s:
        s.bind(("", 0))
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        return s.getsockname()[1]


def pool_options(text):
    """"8" or "8/4" (pool size / reported cores): the options of the emscripten Module"""
    size, _, cores = text.partition("/")
    options = {"pthreadPoolSize": int(size)}
    if cores:
        options["numLogicalCores"] = int(cores)
    return options


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--mode", choices=("worker", "worker-preloaded", "main", "thread"),
        help="Run one mode instead of all of them (worker disables preloading; thread: as worker, "
        "with all of pytest in a Python thread, threads flavor only).",
    )
    parser.add_argument(
        "--pool", nargs="+", type=pool_options, default=[pool_options("4")], metavar="SIZE[/CORES]",
        help="Threads flavor: the pthread pool of the runtime and the number of cores it reports "
        "(without /CORES: half the pool, at most the machine's). The first is used in every mode, "
        "each further one is one more run in the first mode, e.g. `--pool 4 8/4`. Default: 4, as "
        "a kernel in the browser.",
    )
    args = parser.parse_args()
    print("Running the main function")
    # get the conda env from the env var "PREFIX"
    prefix = os.environ["PREFIX"]
    # the flavor without threads: no pool, no thread to run in
    threads = any(Path(prefix, "conda-meta").glob("emscripten-abi-*-pthreads_*.json"))

    print(f"load file filter from  {EMPACK_CONFIG}")
    file_filter = get_file_filter([EMPACK_CONFIG])
    print(file_filter)


    # get cwd
    work_dir = os.getcwd()
    print("Current working directory is: ", work_dir)

    # find all "test_*.py" files in the current directory
    print("Finding all test files in the current directory")
    test_files = [f for f in os.listdir(work_dir) if f.startswith("test_") and f.endswith(".py")]

    # pprint test_files
    print("Test files found:")
    pprint.pprint(test_files)


    print("create a dir in the current work_dir named 'tests'")
    # create a dir in the current work_dir named "tests"


    tests_dir = Path(work_dir) / "tests"
    tests_dir.mkdir(exist_ok=True)

    print("copy all test files to the 'tests' dir")

    # copy all test files to the "tests" dir
    for test_file in test_files:
        shutil.copy(test_file, tests_dir)
    


    # work dir in the virtual file system
    virtual_work_dir = Path("/home/web_user/tests")
    


    backends = {
        "worker": (
            BackendType.browser_worker,
            lambda: dict(port=find_free_port(), slow_mo=1, headless=True, preload_shared_libs=False)
        ),
        "worker-preloaded": (
            BackendType.browser_worker,
            lambda: dict(port=find_free_port(), slow_mo=1, headless=True, preload_shared_libs=True)
        ),
        "main": (
            BackendType.browser_main,
            lambda: dict(port=find_free_port(), slow_mo=1, headless=True),
        )
    }
    backends["thread"] = backends["worker"]
    modes = [args.mode] if args.mode else list(backends)
    if threads:
        runs = [(mode, args.pool[0]) for mode in modes] + [(modes[0], pool) for pool in args.pool[1:]]
    else:
        runs = [(mode, {}) for mode in modes if mode != "thread"]
    print(
        "================================================================================"
    )
    print(
        "======================= Main test session starts ==============================="
    )
    exceptions = []
    for mode, module_options in runs:
        backend_type, backend_kwargs_factory = backends[mode]
        print(
            "================================================================================"
        )
        name = f"{mode} {module_options or ''}"
        print(f"Test mode: {name}")
        print(
            "================================================================================"
        )
        try:
            run(
                conda_env=prefix,
                relocate_prefix="/",
                backend_type=backend_type,
                script="main_in_thread.py" if mode == "thread" else "main.py",
                async_main=mode == "thread",
                mounts=[
                    (MAIN_MOUNT_DIR, virtual_work_dir),
                    (Path(tests_dir).resolve(), virtual_work_dir),
                ],
                work_dir=virtual_work_dir,
                pkg_file_filter=file_filter,
                pyjs_dir=None,
                cache_dir=None,
                use_cache=False,
                host_work_dir=None,
                backend_kwargs=backend_kwargs_factory(),
                module_options=module_options,
            )
        except Exception as e:
            print(f"Test mode: {name} FAILED {e}")
            exceptions.append(e)
    
    if exceptions:
        sys.exit(1)
    sys.exit(0)





if __name__ == "__main__":
    
    main()