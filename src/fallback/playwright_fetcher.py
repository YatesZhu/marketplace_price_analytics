"""Project module for the public marketplace listing price analytics pipeline.

The module supports data collection, cleaning, analysis, reporting, or export tasks.
"""


import os
import subprocess
import sys
import tempfile
from pathlib import Path


def fetch_html(url: str, timeout_ms: int = 45000, headless: bool = False) -> str:
    """
    Fetch page HTML using Playwright in a subprocess so it can be called safely
    from Scrapy's asyncio-based runtime.
    """
    with tempfile.NamedTemporaryFile(delete=False, suffix=".html") as tmp_file:
        output_path = Path(tmp_file.name)

    script = r'''
import shutil
import sys
import tempfile
from pathlib import Path
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
from playwright.sync_api import sync_playwright

url = sys.argv[1]
timeout_ms = int(sys.argv[2])
headless = sys.argv[3].lower() == "true"
output_path = Path(sys.argv[4])

candidates = [
    {
        "name": "brave",
        "executable": Path(r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe"),
        "user_data": Path(r"C:\Users\86187\AppData\Local\BraveSoftware\Brave-Browser\User Data"),
        "profile": "Default",
    },
    {
        "name": "chrome",
        "executable": Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
        "user_data": Path(r"C:\Users\86187\AppData\Local\Google\Chrome\User Data"),
        "profile": "Default",
    },
    {
        "name": "edge",
        "executable": Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
        "user_data": Path(r"C:\Users\86187\AppData\Local\Microsoft\Edge\User Data"),
        "profile": "Default",
    },
]

last_error = None
with sync_playwright() as playwright:
    for candidate in candidates:
        if not candidate["executable"].exists() or not candidate["user_data"].exists():
            continue

        with tempfile.TemporaryDirectory(prefix=f"marketplace_pw_{candidate['name']}_") as temp_dir:
            temp_user_data = Path(temp_dir) / "User Data"
            shutil.copytree(
                candidate["user_data"] / candidate["profile"],
                temp_user_data / candidate["profile"],
                dirs_exist_ok=True,
            )
            local_state = candidate["user_data"] / "Local State"
            if local_state.exists():
                shutil.copy2(local_state, temp_user_data / "Local State")

            try:
                context = playwright.chromium.launch_persistent_context(
                    user_data_dir=str(temp_user_data),
                    executable_path=str(candidate["executable"]),
                    headless=headless,
                    args=[
                        "--disable-blink-features=AutomationControlled",
                        "--no-first-run",
                        "--disable-dev-shm-usage",
                    ],
                    viewport={"width": 1366, "height": 768},
                    locale="en-US",
                    timezone_id="America/Los_Angeles",
                    user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
                )
                context.add_init_script("""
Object.defineProperty(navigator, 'webdriver', {get: () => undefined});
Object.defineProperty(navigator, 'platform', {get: () => 'Win32'});
Object.defineProperty(navigator, 'language', {get: () => 'en-US'});
Object.defineProperty(navigator, 'languages', {get: () => ['en-US', 'en']});
window.chrome = { runtime: {} };
""")
                page = context.new_page()
                page.goto(url, wait_until="domcontentloaded", timeout=timeout_ms)
                page.wait_for_timeout(5000)
                try:
                    page.wait_for_load_state("networkidle", timeout=10000)
                except Exception:
                    pass
                output_path.write_text(page.content(), encoding="utf-8")
                context.close()
                last_error = None
                break
            except PlaywrightTimeoutError as exc:
                last_error = RuntimeError(f"Playwright timeout while fetching {url} via {candidate['name']}")
                try:
                    context.close()
                except Exception:
                    pass
            except Exception as exc:
                last_error = exc
                try:
                    context.close()
                except Exception:
                    pass
    if last_error is not None:
        raise last_error
'''

    try:
        result = subprocess.run(
            [sys.executable, "-c", script, url, str(timeout_ms), str(headless).lower(), str(output_path)],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="ignore",
            check=False,
            env={**os.environ, "PYTHONIOENCODING": "utf-8"},
        )
        if result.returncode != 0:
            error_text = (result.stderr or result.stdout or "").strip()
            raise RuntimeError(error_text or f"Playwright failed while fetching {url}")
        return output_path.read_text(encoding="utf-8")
    finally:
        output_path.unlink(missing_ok=True)
