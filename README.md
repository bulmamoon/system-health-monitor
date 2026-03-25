# System Health Monitor

A Python-based IT Help Desk tool that monitors local system resources in real time, generates reports, and raises alerts when configurable thresholds are exceeded.

## Features

- **Live snapshots** â CPU, RAM, disk, swap usage + system uptime
- **Continuous monitoring** â repeated checks at a configurable interval
- **Threshold-based alerts** â automatic warnings when resources hit critical levels
- **Top processes** â identifies the most CPU/memory-hungry processes
- **Report generation** â saves a full health report to a `.txt` file
- **Historical logging** â all snapshots recorded to `health_log.csv`
- **Configurable thresholds** â edit limits directly from the menu

## Technologies

- Python 3.x
- [`psutil`](https://pypi.org/project/psutil/) â cross-platform system metrics

## Getting Started

```bash
# Clone the repo
git clone https://github.com/YOUR_USERNAME/system-health-monitor.git
cd system-health-monitor

# Install dependency
pip install psutil

# Run
python health_monitor.py
```

## Configuration

Edit `config.json` to adjust alert thresholds and monitoring intervals:

```json
{
  "thresholds": {
    "cpu_percent":  85.0,
    "ram_percent":  80.0,
    "disk_percent": 90.0,
    "swap_percent": 70.0
  },
  "monitor_interval_seconds": 5,
  "monitor_duration_seconds": 30,
  "top_process_count": 5
}
```

## Project Structure

```
system-health-monitor/
âââ health_monitor.py   # Main application
âââ config.json         # Threshold and monitor settings
âââ health_log.csv      # Auto-generated snapshot history
âââ health_report.txt   # Auto-generated text report
âââ README.md
```

## Sample Alert Output

```
â   ALERTS:
  â HIGH CPU: 91.2% (threshold: 85.0%)
  â LOW DISK SPACE: 93.5% used (threshold: 90.0%)
```

## Skills Demonstrated

- System monitoring and performance analysis
- Threshold-based alerting logic
- Cross-platform scripting with Python
- Data logging and report generation
- IT troubleshooting (identifying resource hogs)
