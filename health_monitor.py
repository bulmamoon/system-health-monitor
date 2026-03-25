"""
System Health Monitor
======================
An IT Help Desk tool that monitors local system resources in real time,
generates health reports, and alerts when thresholds are exceeded.

Monitors: CPU usage, RAM usage, disk space, running processes, uptime.

Usage:
    pip install psutil
    python health_monitor.py
"""

import json
import os
import datetime
import time
import platform
import sys

try:
    import psutil
except ImportError:
    print("[ERROR] psutil is required. Install it with: pip install psutil")
    sys.exit(1)

CONFIG_FILE  = "config.json"
LOG_FILE     = "health_log.csv"
REPORT_FILE  = "health_report.txt"

DEFAULT_CONFIG = {
    "thresholds": {
        "cpu_percent":    85.0,
        "ram_percent":    80.0,
        "disk_percent":   90.0,
        "swap_percent":   70.0
    },
    "monitor_interval_seconds": 5,
    "monitor_duration_seconds": 30,
    "top_process_count": 5
}


# âââ Config âââââââââââââââââââââââââââââââââââââââââââââââââââââââââââââââââââ
def load_config():
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE) as f:
            return json.load(f)
    # Write defaults if missing
    with open(CONFIG_FILE, "w") as f:
        json.dump(DEFAULT_CONFIG, f, indent=2)
    return DEFAULT_CONFIG


# âââ Logging ââââââââââââââââââââââââââââââââââââââââââââââââââââââââââââââââââ
def log_snapshot(snapshot):
    header = not os.path.exists(LOG_FILE)
    with open(LOG_FILE, "a") as f:
        if header:
            f.write("timestamp,cpu_percent,ram_percent,disk_percent,swap_percent\n")
        f.write(
            f"{snapshot['timestamp']},"
            f"{snapshot['cpu_percent']},"
            f"{snapshot['ram_percent']},"
            f"{snapshot['disk_percent']},"
            f"{snapshot['swap_percent']}\n"
        )


# âââ Data Collection ââââââââââââââââââââââââââââââââââââââââââââââââââââââââââ
def get_snapshot(config):
    thresholds = config["thresholds"]
    cpu    = psutil.cpu_percent(interval=1)
    ram    = psutil.virtual_memory()
    disk   = psutil.disk_usage("/")
    swap   = psutil.swap_memory()
    uptime = datetime.timedelta(seconds=int(time.time() - psutil.boot_time()))

    snapshot = {
        "timestamp":    datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "cpu_percent":  cpu,
        "cpu_cores":    psutil.cpu_count(logical=True),
        "ram_percent":  ram.percent,
        "ram_used_gb":  round(ram.used / (1024**3), 2),
        "ram_total_gb": round(ram.total / (1024**3), 2),
        "disk_percent": disk.percent,
        "disk_used_gb": round(disk.used / (1024**3), 2),
        "disk_total_gb":round(disk.total / (1024**3), 2),
        "swap_percent": swap.percent,
        "uptime":       str(uptime),
        "alerts":       []
    }

    # Evaluate alerts
    if snapshot["cpu_percent"]  >= thresholds["cpu_percent"]:
        snapshot["alerts"].append(f"HIGH CPU: {cpu}% (threshold: {thresholds['cpu_percent']}%)")
    if snapshot["ram_percent"]  >= thresholds["ram_percent"]:
        snapshot["alerts"].append(f"HIGH RAM: {ram.percent}% (threshold: {thresholds['ram_percent']}%)")
    if snapshot["disk_percent"] >= thresholds["disk_percent"]:
        snapshot["alerts"].append(f"LOW DISK SPACE: {disk.percent}% used (threshold: {thresholds['disk_percent']}%)")
    if snapshot["swap_percent"] >= thresholds["swap_percent"]:
        snapshot["alerts"].append(f"HIGH SWAP: {swap.percent}% (threshold: {thresholds['swap_percent']}%)")

    return snapshot


def get_top_processes(n=5):
    procs = []
    for p in psutil.process_iter(["pid", "name", "cpu_percent", "memory_percent"]):
        try:
            procs.append(p.info)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass
    procs = sorted(procs, key=lambda x: x["cpu_percent"] or 0, reverse=True)
    return procs[:n]


def get_system_info():
    uname = platform.uname()
    return {
        "hostname":  uname.node,
        "os":        f"{uname.system} {uname.release}",
        "processor": uname.processor or uname.machine,
        "python":    platform.python_version()
    }


# âââ Display ââââââââââââââââââââââââââââââââââââââââââââââââââââââââââââââââââ
def print_snapshot(snapshot, config):
    alerts = snapshot["alerts"]
    color  = "\033[91m" if alerts else "\033[92m"  # red / green
    reset  = "\033[0m"

    print(f"\n{'='*55}")
    print(f"  SYSTEM HEALTH SNAPSHOT â {snapshot['timestamp']}")
    print(f"{'='*55}")
    print(f"  CPU Usage   : {snapshot['cpu_percent']:>6.1f}%  ({snapshot['cpu_cores']} logical cores)")
    print(f"  RAM Usage   : {snapshot['ram_percent']:>6.1f}%  ({snapshot['ram_used_gb']} / {snapshot['ram_total_gb']} GB)")
    print(f"  Disk Usage  : {snapshot['disk_percent']:>6.1f}%  ({snapshot['disk_used_gb']} / {snapshot['disk_total_gb']} GB)")
    print(f"  Swap Usage  : {snapshot['swap_percent']:>6.1f}%")
    print(f"  System Uptime: {snapshot['uptime']}")

    if alerts:
        print(f"\n  {color}â   ALERTS:{reset}")
        for alert in alerts:
            print(f"  {color}  â {alert}{reset}")
    else:
        print(f"\n  {color}â  All metrics within normal thresholds.{reset}")

    # Top processes
    top = get_top_processes(config.get("top_process_count", 5))
    print(f"\n  Top Processes by CPU:")
    print(f"  {'PID':<8} {'Name':<30} {'CPU%':>6}  {'MEM%':>6}")
    print(f"  {'-'*55}")
    for p in top:
        print(f"  {p['pid']:<8} {(p['name'] or 'N/A')[:28]:<30} {p['cpu_percent'] or 0:>6.1f}  {p['memory_percent'] or 0:>6.1f}")


# âââ Actions ââââââââââââââââââââââââââââââââââââââââââââââââââââââââââââââââââ
def single_snapshot(config):
    snap = get_snapshot(config)
    print_snapshot(snap, config)
    log_snapshot(snap)


def continuous_monitor(config):
    interval = config.get("monitor_interval_seconds", 5)
    duration = config.get("monitor_duration_seconds", 30)
    cycles   = max(1, duration // interval)
    print(f"\n  Starting continuous monitor: {cycles} checks every {interval}s "
          f"(total ~{duration}s). Press Ctrl+C to stop.")
    try:
        for i in range(cycles):
            snap = get_snapshot(config)
            print_snapshot(snap, config)
            log_snapshot(snap)
            if i < cycles - 1:
                time.sleep(interval)
    except KeyboardInterrupt:
        print("\n  [INFO] Monitoring stopped by user.")
    print(f"\n  Log saved to: {LOG_FILE}")


def generate_report(config):
    snap    = get_snapshot(config)
    sysinfo = get_system_info()
    top     = get_top_processes(config.get("top_process_count", 5))

    lines = [
        "=" * 60,
        "  SYSTEM HEALTH REPORT",
        f"  Generated: {snap['timestamp']}",
        "=" * 60,
        "",
        "SYSTEM INFORMATION",
        "-" * 40,
        f"  Hostname  : {sysinfo['hostname']}",
        f"  OS        : {sysinfo['os']}",
        f"  Processor : {sysinfo['processor']}",
        "",
        "RESOURCE USAGE",
        "-" * 40,
        f"  CPU       : {snap['cpu_percent']}%  ({snap['cpu_cores']} cores)",
        f"  RAM       : {snap['ram_percent']}%  ({snap['ram_used_gb']} / {snap['ram_total_gb']} GB)",
        f"  Disk      : {snap['disk_percent']}%  ({snap['disk_used_gb']} / {snap['disk_total_gb']} GB)",
        f"  Swap      : {snap['swap_percent']}%",
        f"  Uptime    : {snap['uptime']}",
        "",
        "ALERTS",
        "-" * 40,
    ]
    if snap["alerts"]:
        for a in snap["alerts"]:
            lines.append(f"  [!] {a}")
    else:
        lines.append("  No alerts â all systems normal.")

    lines += [
        "",
        "TOP PROCESSES BY CPU",
        "-" * 40,
        f"  {'PID':<8} {'Name':<28} {'CPU%':>6}  {'MEM%':>6}",
    ]
    for p in top:
        lines.append(f"  {p['pid']:<8} {(p['name'] or 'N/A')[:26]:<28} "
                     f"{p['cpu_percent'] or 0:>6.1f}  {p['memory_percent'] or 0:>6.1f}")
    lines += ["", "=" * 60]

    with open(REPORT_FILE, "w") as f:
        f.write("\n".join(lines))
    print(f"\n  [OK] Report saved to: {REPORT_FILE}")
    print("\n".join(lines))


def view_log():
    if not os.path.exists(LOG_FILE):
        print("  No log file found. Run a snapshot first.")
        return
    print(f"\n  Contents of {LOG_FILE}:")
    with open(LOG_FILE) as f:
        print(f.read())


def edit_thresholds(config):
    print("\n  Current thresholds:")
    for k, v in config["thresholds"].items():
        print(f"    {k}: {v}%")
    print("\n  Enter new values (press Enter to keep current):")
    for k in config["thresholds"]:
        val = input(f"    {k} [{config['thresholds'][k]}]: ").strip()
        if val:
            try:
                config["thresholds"][k] = float(val)
            except ValueError:
                print(f"    Invalid value for {k}, keeping {config['thresholds'][k]}")
    with open(CONFIG_FILE, "w") as f:
        json.dump(config, f, indent=2)
    print("  [OK] Thresholds updated.")
    return config


# âââ Main Menu ââââââââââââââââââââââââââââââââââââââââââââââââââââââââââââââââ
def main():
    config = load_config()
    sysinfo = get_system_info()

    print("\n" + "="*55)
    print("  IT HELP DESK â SYSTEM HEALTH MONITOR")
    print(f"  Host: {sysinfo['hostname']}  |  OS: {sysinfo['os']}")
    print("="*55)

    menu = {
        "1": "Single health snapshot",
        "2": "Continuous monitor",
        "3": "Generate health report (saved to file)",
        "4": "View historical log",
        "5": "Edit alert thresholds",
        "6": "Exit",
    }
    while True:
        print("\n  MENU:")
        for k, v in menu.items():
            print(f"    {k}. {v}")
        choice = input("\n  Select option: ").strip()
        if   choice == "1": single_snapshot(config)
        elif choice == "2": continuous_monitor(config)
        elif choice == "3": generate_report(config)
        elif choice == "4": view_log()
        elif choice == "5": config = edit_thresholds(config)
        elif choice == "6":
            print("\n  Goodbye!\n")
            break
        else:
            print("  Invalid option.")


if __name__ == "__main__":
    main()
