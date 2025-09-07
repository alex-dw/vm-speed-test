import speedtest
import csv
import time
from datetime import datetime
import os
import ssl

ssl._create_default_https_context = ssl._create_unverified_context

CSV_FILE = "speedtest_results.csv"

def run_speedtest():
    st = speedtest.Speedtest()
    st.get_best_server()
    download = st.download() / 1e6  # Convert to Mbps
    upload = st.upload() / 1e6      # Convert to Mbps
    ping = st.results.ping
    return download, upload, ping

def read_previous_results():
    if not os.path.exists(CSV_FILE):
        return []
    with open(CSV_FILE, "r") as f:
        reader = csv.reader(f)
        next(reader, None)  # Skip header
        return list(reader)

def log_results(download, upload, ping, seconds_since_last, avg_download, avg_upload):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    row = [
        timestamp,
        f"{download:.2f}",
        f"{upload:.2f}",
        f"{ping:.2f}",
        f"{seconds_since_last:.2f}",
        f"{avg_download:.2f}",
        f"{avg_upload:.2f}"
    ]
    write_header = not os.path.exists(CSV_FILE)
    with open(CSV_FILE, "a", newline="") as f:
        writer = csv.writer(f)
        if write_header:
            writer.writerow([
                "Timestamp",
                "Download (Mbps)",
                "Upload (Mbps)",
                "Ping (ms)",
                "Seconds Since Last Test",
                "Avg Download (All)",
                "Avg Upload (All)"
            ])
        writer.writerow(row)

if __name__ == "__main__":
    previous_results = read_previous_results()
    while True:
        try:
            download, upload, ping = run_speedtest()
            now = datetime.now()
            if previous_results:
                last_timestamp = previous_results[-1][0]
                last_time = datetime.strptime(last_timestamp, "%Y-%m-%d %H:%M:%S")
                seconds_since_last = (now - last_time).total_seconds()
            else:
                seconds_since_last = 0.0

            # Calculate averages over all results
            downloads = [float(r[1]) for r in previous_results] if previous_results else []
            uploads = [float(r[2]) for r in previous_results] if previous_results else []
            total_download = sum(downloads) + download
            total_upload = sum(uploads) + upload
            num_tests = len(previous_results) + 1
            avg_download = total_download / num_tests
            avg_upload = total_upload / num_tests

            log_results(download, upload, ping, seconds_since_last, avg_download, avg_upload)
            print(f"Logged: {download:.2f}Mbps down, {upload:.2f}Mbps up, {ping:.2f}ms ping, {seconds_since_last:.2f}s since last, avg down {avg_download:.2f}, avg up {avg_upload:.2f}")

            # Update previous_results for next iteration
            previous_results.append([
                now.strftime("%Y-%m-%d %H:%M:%S"),
                f"{download:.2f}",
                f"{upload:.2f}",
                f"{ping:.2f}",
                f"{seconds_since_last:.2f}",
                f"{avg_download:.2f}",
                f"{avg_upload:.2f}"
            ])
        except Exception as e:
            print(f"Error: {e}")
        time.sleep(10)  # 10 seconds
