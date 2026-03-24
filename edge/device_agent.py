"""Minimal edge agent demo.

Usage:
    python edge/device_agent.py --device-id demo-device-01 --server http://127.0.0.1:8000
"""

from __future__ import annotations

import argparse
import random
import time

import requests


def send_heartbeat(server: str, device_id: str) -> None:
    payload = {
        "device_id": device_id,
        "status": "online",
        "temperature_c": round(random.uniform(32.0, 45.0), 2),
        "cpu_percent": round(random.uniform(5.0, 65.0), 2),
        "firmware_version": "0.1.0",
    }
    r = requests.post(f"{server}/v1/device/heartbeat", json=payload, timeout=5)
    r.raise_for_status()


def fetch_state(server: str, device_id: str) -> dict:
    r = requests.get(f"{server}/v1/state/{device_id}", timeout=5)
    r.raise_for_status()
    return r.json()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--device-id", required=True)
    parser.add_argument("--server", default="http://127.0.0.1:8000")
    parser.add_argument("--interval", type=float, default=3.0)
    args = parser.parse_args()

    print(f"[edge] start device_agent for {args.device_id} -> {args.server}")
    while True:
        send_heartbeat(args.server, args.device_id)
        state = fetch_state(args.server, args.device_id)
        print(
            f"[edge] online={state['status']} cpu={state.get('cpu_percent')} "
            f"temp={state.get('temperature_c')} emotion={state.get('latest_emotion')}"
        )
        time.sleep(args.interval)


if __name__ == "__main__":
    main()
