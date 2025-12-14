#!/usr/bin/env python3
"""
Network traffic monitor that tracks and logs peak bandwidth usage.
"""

import psutil
import json
import os
import time
import argparse
from datetime import datetime

# Configuration
INTERFACE = "wlo1"  # Change to your network interface (e.g., 'wlan0', 'enp0s3')
STATE_FILE = "network_max.json"
MIN_THRESHOLD_MBITS = 0.5  # Minimum bandwidth in Mbits/s to log new maximum
SAMPLE_INTERVAL = 1.0  # Seconds between measurements


def get_interface_stats(interface):
    """Get current network statistics for the specified interface."""
    stats = psutil.net_io_counters(pernic=True)

    if interface not in stats:
        available = list(stats.keys())
        raise ValueError(f"Interface '{interface}' not found. Available: {available}")

    return stats[interface]


def load_max_stats():
    """Load previously recorded maximum bandwidth."""
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, 'r') as f:
            return json.load(f)
    return {
        'max_mbits_per_sec': 0.0,
        'timestamp': None
    }


def save_max_stats(stats):
    """Save new maximum bandwidth to file."""
    with open(STATE_FILE, 'w') as f:
        json.dump(stats, f, indent=2)


def bytes_to_mbits(bytes_count):
    """Convert bytes to megabits."""
    return (bytes_count * 8) / 1_000_000


def measure_bandwidth():
    """Perform a single bandwidth measurement."""
    try:
        # Take first measurement
        stats1 = get_interface_stats(INTERFACE)
        time1 = time.time()

        # Wait for the sampling interval
        time.sleep(SAMPLE_INTERVAL)

        # Take second measurement
        stats2 = get_interface_stats(INTERFACE)
        time2 = time.time()

        # Calculate bytes transferred during interval
        bytes_sent = stats2.bytes_sent - stats1.bytes_sent
        bytes_recv = stats2.bytes_recv - stats1.bytes_recv
        total_bytes = bytes_sent + bytes_recv

        # Calculate actual time elapsed
        time_elapsed = time2 - time1

        # Calculate bandwidth in Mbits/s
        bytes_per_sec = total_bytes / time_elapsed
        mbits_per_sec = bytes_to_mbits(bytes_per_sec)

        sent_mbits = bytes_to_mbits(bytes_sent / time_elapsed)
        recv_mbits = bytes_to_mbits(bytes_recv / time_elapsed)

        # Display current bandwidth
        print(f"Current bandwidth:")
        print(f"  Upload:   {sent_mbits:.2f} Mbits/s")
        print(f"  Download: {recv_mbits:.2f} Mbits/s")
        print(f"  Total:    {mbits_per_sec:.2f} Mbits/s")

        # Load previous maximum
        max_stats = load_max_stats()
        previous_max = max_stats['max_mbits_per_sec']

        # Check if we have a new maximum
        if mbits_per_sec > previous_max and mbits_per_sec >= MIN_THRESHOLD_MBITS:
            print(f"\nNEW MAXIMUM BANDWIDTH!")
            print(f"  Previous max: {previous_max:.2f} Mbits/s")
            print(f"  New max:      {mbits_per_sec:.2f} Mbits/s")
            print(f"  Increase:     {mbits_per_sec - previous_max:.2f} Mbits/s")

            # Save new maximum
            new_max = {
                'max_mbits_per_sec': mbits_per_sec,
                'timestamp': datetime.now().isoformat()
            }
            save_max_stats(new_max)
            print(f"\n✓ New maximum saved to {STATE_FILE}")
        elif mbits_per_sec > previous_max:
            print(f"\nBandwidth increased to {mbits_per_sec:.2f} Mbits/s")
            print(f"Below threshold ({MIN_THRESHOLD_MBITS} Mbits/s) - not logging.")
        else:
            print(f"\nMaximum recorded: {previous_max:.2f} Mbits/s")
            if max_stats['timestamp']:
                print(f"Recorded at:      {max_stats['timestamp']}")

    except ValueError as e:
        print(f"Error: {e}")
        return 1
    except Exception as e:
        print(f"Unexpected error: {e}")
        return 1

    return 0


def main():
    """Main entry point with argument parsing."""
    parser = argparse.ArgumentParser(description='Monitor network bandwidth and track peak usage')
    parser.add_argument('--loop', type=int, metavar='SECONDS',
                        help='Run continuously, repeating every SECONDS (e.g., --loop 300 for 5 minutes)')
    args = parser.parse_args()

    print(f"Monitoring interface: {INTERFACE}")
    print(f"Sampling interval: {SAMPLE_INTERVAL}s")

    if args.loop:
        print(f"Loop mode: measuring every {args.loop} seconds")
        print("Press Ctrl+C to stop\n")

        try:
            while True:
                result = measure_bandwidth()
                if result != 0:
                    print("Measurement failed, continuing...")

                # Wait before next measurement
                time.sleep(args.loop)
                print("\n" + "="*50 + "\n")
        except KeyboardInterrupt:
            print("\n\nStopped by user")
            return 0
    else:
        print()
        return measure_bandwidth()


if __name__ == "__main__":
    exit(main())
