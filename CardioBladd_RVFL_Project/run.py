"""
CardioBladd-RVFL CDSS - One-Click Application Launcher
Runs the Flask backend API and opens the modern clinical dashboard in the default web browser.
"""

import os
import sys
import webbrowser
import threading
import time

def open_browser(url):
    time.sleep(1.2)
    print(f"\n[Browser] Launching web interface at: {url}")
    try:
        webbrowser.open(url)
    except Exception as e:
        print(f"[Browser] Could not auto-open browser: {e}. Please navigate to {url} manually.")

if __name__ == "__main__":
    PORT = 5000
    URL = f"http://127.0.0.1:{PORT}"

    print("=" * 70)
    print("  CardioBladd-RVFL Clinical Decision Support System")
    print("  Paper: 'Randomized Explainable Machine Learning Models for Efficient Medical Diagnosis'")
    print("  Authors: M. Mounika, Pavani Ravulapalli, Karthik Kama, et al.")
    print("  Affiliation: Narasaraopeta Engineering College | Vardhaman | GRIET")
    print("=" * 70)
    print(f"[*] Starting Flask REST API Backend & Web Server on {URL}...")

    # Launch browser in separate thread
    threading.Thread(target=open_browser, args=(URL,), daemon=True).start()

    from backend.app import app
    app.run(host="127.0.0.1", port=PORT, debug=False)
