import csv
import datetime
import os
import sys
import time
import urllib.error
import urllib.request
from zoneinfo import ZoneInfo

CSV_PATH = "status.csv"
DEFAULT_URL = "https://www.youtube.com"
IST = ZoneInfo("Asia/Kolkata")


def main() -> None:
    url = (
        sys.argv[1].strip()
        if len(sys.argv) > 1 and sys.argv[1].strip()
        else os.environ.get("TARGET_URL", DEFAULT_URL).strip()
    )

    timestamp_ist = datetime.datetime.now(IST).strftime("%Y-%m-%d %I:%M:%S %p IST")
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (X11; Linux x86_64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/124.0.0.0 Safari/537.36"
        )
    }

    start = time.perf_counter()
    ok = False
    status_or_error = ""

    try:
        req = urllib.request.Request(url, headers=headers, method="GET")
        with urllib.request.urlopen(req, timeout=15) as resp:
            code = resp.getcode()
            ok = 200 <= code < 400
            status_or_error = str(code)
    except urllib.error.HTTPError as exc:
        ok = False
        status_or_error = str(exc.code)
    except Exception as exc:
        ok = False
        status_or_error = str(exc)

    latency_ms = round((time.perf_counter() - start) * 1000)

    file_exists = os.path.exists(CSV_PATH) and os.path.getsize(CSV_PATH) > 0
    with open(CSV_PATH, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(["timestamp_ist", "url", "ok", "status_or_error", "latency_ms"])
        writer.writerow([timestamp_ist, url, ok, status_or_error, latency_ms])

    print(f"{timestamp_ist} | {url} | ok={ok} | {status_or_error} | {latency_ms}ms")


if __name__ == "__main__":
    main()
