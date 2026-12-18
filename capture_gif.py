
from pathlib import Path
from io import BytesIO
import subprocess
import time
import math

from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent

SITE = ROOT / "site"
OUTPUT = SITE / "preview.gif"

FRAME_COUNT = 72
FRAME_DURATION_MS = 100

WIDTH = 1100
HEIGHT = 680


def main():

    SITE.mkdir(
        parents=True,
        exist_ok=True
    )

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

        frames = []

        with sync_playwright() as p:

            browser = p.chromium.launch(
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
                () => document.querySelector('#status')
                ?.textContent.includes('GARDEN SUCCESSFULLY GENERATED')
                """,
                timeout=60000
            )

            page.wait_for_function(
                """
                () => typeof window.setGardenRotation === 'function'
                """
            )

            page.wait_for_timeout(1000)

            print("Capturing complete garden rotation...")

            for i in range(FRAME_COUNT):

                angle = (
                    2 * math.pi * i / FRAME_COUNT
                )

                page.evaluate(
                    "(angle) => window.setGardenRotation(angle)",
                    angle
                )

                page.wait_for_timeout(45)

                screenshot = page.screenshot(
                    animations="disabled"
                )

                frame = Image.open(
                    BytesIO(screenshot)
                ).convert("RGB")

                frames.append(frame)

                print(
                    f"Frame {i + 1}/{FRAME_COUNT}"
                )

            browser.close()

        # Use one shared palette for consistent colours.

        palette = frames[0].quantize(
            colors=192,
            method=Image.Quantize.MEDIANCUT
        )

        gif_frames = [
            frame.quantize(
                palette=palette,
                dither=Image.Dither.NONE
            )
            for frame in frames
        ]

        gif_frames[0].save(
            OUTPUT,
            save_all=True,
            append_images=gif_frames[1:],
            duration=FRAME_DURATION_MS,
            loop=0,
            optimize=True,
            disposal=2
        )

        print()
        print("SUCCESS!")
        print(f"GIF saved to: {OUTPUT}")

    finally:

        server.terminate()
        server.wait(timeout=10)


if __name__ == "__main__":
    main()
