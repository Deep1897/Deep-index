#!/usr/bin/env python3
import json
import time
import requests
from pathlib import Path

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager


class BulkPWAIndexer:
    def __init__(self, urls_file="urls.txt"):
        self.urls = self.load_urls(urls_file)
        self.results = []
        print(f"Loaded {len(self.urls)} URLs")

    def load_urls(self, file):
        try:
            with open(file, "r", encoding="utf-8", errors="ignore") as f:
                return [line.strip() for line in f if line.strip()]
        except FileNotFoundError:
            print(f"❌ {file} not found!")
            return []

    def create_pwa(self, url, index):
        pwa_dir = Path(f"pwa_{index}")
        pwa_dir.mkdir(exist_ok=True)

        # ---------- index.html ----------
        html_content = f"""<!DOCTYPE html>
<html>
<head>
    <title>Index Tool {index}</title>
    <link rel="manifest" href="manifest.json">
    <meta name="theme-color" content="#4285f4">
</head>
<body style="padding:40px;font-family:Arial;">
    <h1>PWA Indexer Active</h1>

    <div style="background:#f0f8ff;padding:20px;border-radius:10px;">
        <h2>
            Target:
            <a href="{url}" target="_blank">{url}</a>
        </h2>
        <p>Crawling triggered…</p>
    </div>

    <script>
        if ('serviceWorker' in navigator) {{
            navigator.serviceWorker.register('sw.js');
        }}

        fetch("https://www.google.com/ping?sitemap={url}");
        fetch("https://www.bing.com/webmaster/ping?sitemap={url}");
        fetch("https://archive.org/save/{url}");
    </script>
</body>
</html>
"""

        (pwa_dir / "index.html").write_text(html_content, encoding="utf-8")

        # ---------- manifest.json ----------
        manifest = {
            "name": f"IndexTool-{index}",
            "short_name": f"idx{index}",
            "start_url": "./index.html",
            "display": "standalone",
            "background_color": "#ffffff",
            "theme_color": "#4285f4",
            "icons": []
        }

        (pwa_dir / "manifest.json").write_text(
            json.dumps(manifest, indent=2),
            encoding="utf-8"
        )

        # ---------- sw.js ----------
        sw_content = """self.addEventListener('install', e => {
    self.skipWaiting();
});
self.addEventListener('activate', e => {
    self.clients.claim();
});
"""

        (pwa_dir / "sw.js").write_text(sw_content, encoding="utf-8")

        return pwa_dir

    def simulate_chrome(self, file_url):
        try:
            options = Options()
            options.add_argument("--headless=new")
            options.add_argument("--no-sandbox")
            options.add_argument("--disable-gpu")

            service = Service(ChromeDriverManager().install())
            driver = webdriver.Chrome(service=service, options=options)

            driver.get(file_url)
            time.sleep(2)
            driver.quit()
            return True
        except Exception as e:
            print("⚠️ Selenium error:", e)
            return False

    def send_pings(self, url):
        ping_urls = [
            f"https://www.google.com/ping?sitemap={url}",
            f"https://www.bing.com/webmaster/ping?sitemap={url}",
            f"https://archive.org/save/{url}",
        ]

        for p in ping_urls:
            try:
                requests.get(p, timeout=5)
            except:
                pass

    def process_url(self, url, index):
        print(f"[{index + 1}/{len(self.urls)}] Processing")

        pwa_dir = self.create_pwa(url, index)

        file_url = (pwa_dir / "index.html").resolve().as_uri()
        self.simulate_chrome(file_url)
        self.send_pings(url)

        self.results.append({
            "url": url,
            "pwa": str(pwa_dir),
            "status": "DONE"
        })

        print(f"✅ [{index + 1}] COMPLETE\n")

    def run_bulk(self):
        if not self.urls:
            print("❌ Add URLs to urls.txt")
            return

        for i, url in enumerate(self.urls):
            self.process_url(url, i)
            time.sleep(0.5)

        with open("results.json", "w", encoding="utf-8") as f:
            json.dump(self.results, f, indent=2)

        print("🎉 ALL DONE — check results.json")


if __name__ == "__main__":
    BulkPWAIndexer().run_bulk()
