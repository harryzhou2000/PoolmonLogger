import time, os, datetime, subprocess


def get_log_file(pool_mon_exe: str, log_base: str):
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d_%H%M%S")
    fname = os.path.join(log_base, f"{timestamp}.poolmon.txt")
    fname = os.path.realpath(fname)
    exec_command = [pool_mon_exe, "-n", fname]
    ret = subprocess.run(exec_command)
    print(f"{timestamp}; log written to [{fname}]")


def run(pool_mon_exe: str, log_base: str, interval: float):
    os.makedirs(log_base, exist_ok=True)
    while True:
        get_log_file(pool_mon_exe, log_base)
        time.sleep(interval)


if __name__ == "__main__":
    import argparse, sys

    parser = argparse.ArgumentParser("poolmon_logger")
    parser.add_argument("poolmon_loc")
    parser.add_argument("log_base")
    parser.add_argument("--interval", "-i", type=float, default=60.0)
    args = parser.parse_args()
    print(args)
    assert os.path.exists(args.poolmon_loc)
    run(args.poolmon_loc, args.log_base, args.interval)
