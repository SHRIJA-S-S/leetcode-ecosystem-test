from pathlib import Path
import subprocess
import time
from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
SITE = ROOT / "site"
OUTPUT = SITE / "preview.gif"
FRAME_COUNT = 72
FRAME_DURATION_MS = 100

def main():
    SITE.mkdir(exist_ok=True)
    server = subprocess.Popen(
        ["python", "-m", "http.server", "8765", "--directory", str(ROOT)],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
    )
    try:
        time.sleep(2)
        frames = []
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True, args=["--no-sandbox"])
            page = browser.new_page(viewport={"width": 1100, "height": 680}, device_scale_factor=1)
            page.goto("http://127.0.0.1:8765/site/index.html", wait_until="networkidle", timeout=90000)
            page.wait_for_function(
                "() => document.querySelector('#status')?.textContent.includes('SUCCESSFULLY GENERATED')",
                timeout=60000
            )
            page.wait_for_function("() => typeof window.setGardenRotation === 'function'")
            page.wait_for_timeout(700)
            for i in range(FRAME_COUNT):
                angle = (2 * 3.141592653589793 * i) / FRAME_COUNT
                page.evaluate("(a) => window.setGardenRotation(a)", angle)
                page.wait_for_timeout(35)
                raw = page.screenshot(animations="disabled")
                from io import BytesIO
                frame = Image.open(BytesIO(raw)).convert("RGB").resize((880, 544))
                frames.append(frame.quantize(colors=192))
            browser.close()
        # Use identical first/last angular spacing so the loop closes smoothly.
        frames[0].save(
            OUTPUT, save_all=True, append_images=frames[1:],
            duration=FRAME_DURATION_MS, loop=0, optimize=True, disposal=2
        )
        print(f"Created full 360-degree rotating preview: {OUTPUT}")
    finally:
        server.terminate()
        server.wait(timeout=10)

if __name__ == "__main__":
    main()
