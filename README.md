# NetPeak - Network Bandwidth Monitor

Simple Python script to monitor network bandwidth and track peak usage.

## Installation

```bash
pip install psutil
sudo ./install.sh
```

## Usage

```bash
# Run once
python3 network_monitor.py

# Run every 5 minutes
python3 network_monitor.py --loop 300

# Service commands
sudo systemctl status network-monitor
sudo journalctl -u network-monitor -f
cat /opt/netpeak/network_max.json
```

## Configuration

Edit `network_monitor.py`:
- `INTERFACE` - Network interface (default: `wlo1`)
- `MIN_THRESHOLD_MBITS` - Minimum to log (default: `0.5` Mbits/s)
