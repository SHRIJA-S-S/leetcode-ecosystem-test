
import os
import subprocess
import time
from pathlib import Path

from PIL import Image

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
SITE = ROOT / "site"
OUTPUT = SITE / "preview.gif"

WIDTH = 1000
HEIGHT = 600
FRAME_COUNT = 24
FRAME_WAIT_MS = 250

def create_gif():

    SITE.mkdir(exist_ok=True)

    server = subprocess.Popen(
        [
            "python",
            "-m",
            "http.server",
            "8765",
            "--directory",
            str(ROOT)
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )

    try:
        time.sleep(2)

        with sync_playwright() as playwright:

            browser = playwright.chromium.launch(
                headless=True,
                args=["--no-sandbox"]
            )

            page = browser.new_page(
                viewport={
                    "width": WIDTH,
                    "height": HEIGHT
                },
                device_scale_factor=1
            )

            page.goto(
                "http://127.0.0.1:8765/site/index.html",
                wait_until="networkidle",
                timeout=90000
            )

            page.wait_for_function(
                """
                () => {
                    const status =
                        document.getElementById("status");

                    return status &&
                    status.textContent.includes(
                        "SUCCESSFULLY GENERATED"
                    );
                }
                """,
                timeout=60000
            )

            page.wait_for_timeout(2000)

            frames = []

            for number in range(FRAME_COUNT):

                frame_path = (
                    ROOT / f"garden-frame-{number:02d}.png"
                )

                page.screenshot(
                    path=str(frame_path),
                    animations="disabled"
                )

                frame = Image.open(frame_path).convert("RGB")
                frame = frame.resize((800, 480))
                frame = frame.quantize(colors=128)

                frames.append(frame)

                frame_path.unlink()

                page.wait_for_timeout(FRAME_WAIT_MS)

            browser.close()

        if not frames:
            raise RuntimeError("No garden frames were captured.")

        frames[0].save(
            OUTPUT,
            save_all=True,
            append_images=frames[1:],
            duration=180,
            loop=0,
            optimize=True,
            disposal=2
        )

        print(f"Animated garden created: {OUTPUT}")

    finally:
        server.terminate()
        server.wait(timeout=10)


if __name__ == "__main__":
    create_gif()
