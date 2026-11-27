"""Start TilAlem locally without forgetting its existing accounts."""
import argparse
import os
from pathlib import Path
import socket
import sys
import threading
import time
from urllib.request import urlopen
import webbrowser

ROOT = Path(__file__).resolve().parent
URL = 'http://127.0.0.1:8000/'


def site_ready():
    try:
        with urlopen(URL, timeout=2) as response:
            return response.status == 200 and 'TilÁlem' in response.read().decode('utf-8')
    except (OSError, ValueError):
        return False


def open_when_ready():
    for _ in range(60):
        if site_ready():
            webbrowser.open(URL)
            return
        time.sleep(.5)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--no-browser', action='store_true')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    os.chdir(ROOT)
    vendor = ROOT.parents[1] / 'work' / 'vendor'
    if vendor.is_dir():
        sys.path.insert(0, str(vendor))
    try:
        import uvicorn
    except ImportError:
        print('Python packages are missing. Run this command in the project folder:')
        print(f'"{sys.executable}" -m pip install -r requirements.txt')
        return 1
    # The working database contains the accounts used during the coursework.
    # A copied release without the workspace uses its own data directory.
    existing = ROOT.parents[1] / 'work' / 'preview.db'
    if 'TILALEM_DB' not in os.environ:
        os.environ['TILALEM_DB'] = str(existing if existing.is_file() else ROOT / 'data' / 'tilalem.db')
    os.environ['TILALEM_BASE_URL'] = URL.rstrip('/')
    if args.check:
        from app.main import app
        print('Ready: FastAPI, templates and server dependencies are available.')
        print('Database:', os.environ['TILALEM_DB'])
        return 0
    if site_ready():
        print('TilAlem is already running:', URL)
        if not args.no_browser:
            webbrowser.open(URL)
        return 0
    try:
        with socket.socket() as probe:
            probe.bind(('127.0.0.1', 8000))
    except OSError:
        print('Port 8000 is occupied by another application. Close it and try again.')
        return 1
    print('\nTilAlem:', URL)
    print('Keep this window open while using the site.')
    print('To stop the site: press Ctrl+C or close this window.\n')
    if not args.no_browser:
        threading.Thread(target=open_when_ready, daemon=True).start()
    uvicorn.run('app.main:app', host='127.0.0.1', port=8000, access_log=False)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
