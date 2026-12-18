INSTALLATION
1. Replace your repository's site/index.html with the supplied site/index.html.
2. Replace the root capture_gif.py with the supplied capture_gif.py.
3. Ensure site/stats.json exists and contains valid easy, medium, hard, total values.
4. In your GitHub Actions workflow install: pip install playwright pillow; playwright install --with-deps chromium
5. Run: python capture_gif.py
6. Commit site/preview.gif. Your existing workflow can then publish it.

The new GIF capture sets the island angle explicitly for 72 evenly spaced frames over
exactly 360 degrees. The website itself rotates continuously using elapsed frame time.
