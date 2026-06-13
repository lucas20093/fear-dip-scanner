"""
Fear-Dip Scanner — daily scheduler.
Runs the scan at 8:00 AM ET every weekday.
Keep this process running in the background (or let launchd manage it).

Run manually: venv/bin/python scheduler.py
Auto-start:   see launchd/com.feardipcanner.plist
"""

import sys
import os
import time
import logging
from datetime import datetime
from zoneinfo import ZoneInfo

sys.path.insert(0, os.path.dirname(__file__))

from src.scanner import run_scan

ET = ZoneInfo("America/New_York")
SCAN_HOUR   = 8   # 8:00 AM ET
SCAN_MINUTE = 0

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler(os.path.join(os.path.dirname(__file__), "logs", "scheduler.log")),
    ],
)
log = logging.getLogger(__name__)


def main():
    os.makedirs(os.path.join(os.path.dirname(__file__), "logs"), exist_ok=True)
    log.info("Scheduler started — will scan at 08:00 AM ET on weekdays.")

    last_run_date = None

    while True:
        now = datetime.now(ET)
        today = now.date()

        is_weekday  = now.weekday() < 5          # Mon=0 … Fri=4
        is_scan_time = now.hour == SCAN_HOUR and now.minute == SCAN_MINUTE
        not_yet_run  = last_run_date != today

        if is_weekday and is_scan_time and not_yet_run:
            log.info("Triggering scheduled scan...")
            try:
                result = run_scan()
                n_flagged = len(result["flagged"])
                log.info(f"Scan complete — {len(result['signals'])} tickers checked, {n_flagged} flagged.")
            except Exception as e:
                log.error(f"Scan failed: {e}")
            last_run_date = today

        time.sleep(30)  # check every 30 seconds


if __name__ == "__main__":
    main()
