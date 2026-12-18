
import json
import math
import os
import random
import urllib.request
import xml.sax.saxutils as xml

USERNAME = os.getenv("LEETCODE_USERNAME", "SHRIJA_S_S")
OUTPUT = "leetcode-ecosystem.svg"

WIDTH, HEIGHT = 1000, 620
CENTER_X, CENTER_Y = 500, 310
MAX_PLANTS = 240


def fetch_leetcode_stats(username):
    query = """
    query getUserProfile($username: String!) {
      matchedUser(username: $username) {
        submitStats {
          acSubmissionNum {
            difficulty
            count
          }
        }
      }
    }
    """

    payload = json.dumps({
        "query": query,
        "variables": {"username": username}
    }).encode("utf-8")

    request = urllib.request.Request(
        "https://leetcode.com/graphql",
        data=payload,
        headers={
            "Content-Type": "application/json",
            "User-Agent": "Mozilla/5.0"
        }
    )

    with urllib.request.urlopen(request, timeout=20) as response:
        data = json.loads(response.read().decode("utf-8"))

    user = data.get("data", {}).get("matchedUser")

    if not user:
        raise RuntimeError("LeetCode user not found or API unavailable.")

    stats = user["submitStats"]["acSubmissionNum"]
    counts = {item["difficulty"]: int(item["count"]) for item in stats}

    return (
        counts.get("Easy", 0),
        counts.get("Medium", 0),
        counts.get("Hard", 0)
    )


def add(svg, element):
    svg.append(element)


def draw_fern(svg, x, y, scale, rng):
    add(svg, f'<g transform="translate({x:.1f} {y:.1f}) scale({scale:.2f})">')
    add(svg, '<path d="M0 0 Q-2 -12 0 -25" fill="none" stroke="#a0c77a" stroke-width="1.5"/>')

    for i in range(1, 5):
        yy = -i * 5
        for side in [-1, 1]:
            add(svg, f'<path d="M0 {yy} Q{side*8} {yy-8} {side*12} {yy-5} Q{side*6} {yy-1} 0 {yy}" fill="{rng.choice(["#477e48", "#669b55", "#83ae69"])}"/>')

    add(svg, '</g>')


def draw_shrub(svg, x, y, scale, rng):
    add(svg, f'<g transform="translate({x:.1f} {y:.1f}) scale({scale:.2f})">')
    add(svg, '<ellipse cx="0" cy="3" rx="17" ry="6" fill="#101c16" opacity=".5"/>')

    for _ in range(8):
        dx = rng.uniform(-13, 13)
        dy = rng.uniform(-10, 5)
        radius = rng.uniform(5, 10)
        color = rng.choice(["#315f39", "#477c43", "#578d4e", "#709e59"])
        add(svg, f'<ellipse cx="{dx:.1f}" cy="{dy:.1f}" rx="{radius:.1f}" ry="{radius*.7:.1f}" fill="{color}"/>')

    add(svg, '</g>')


def draw_tree(svg, x, y, scale, rng, flowering=False):
    add(svg, f'<g transform="translate({x:.1f} {y:.1f}) scale({scale:.2f})">')

    add(svg, '<ellipse cx="0" cy="5" rx="25" ry="9" fill="#101c16" opacity=".6"/>')
    add(svg, '<path d="M-3 5 L-2 -24 L3 -24 L5 5 Z" fill="#62452b"/>')
    add(svg, '<path d="M0 -15 L-13 -30 M1 -18 L14 -34" stroke="#62452b" stroke-width="3" fill="none"/>')

    colors = (
        ["#b85d80", "#d783a0", "#edabc0", "#f0c0cc"]
        if flowering else
        ["#285638", "#356d43", "#47804b", "#659456"]
    )

    for _ in range(13):
        dx = rng.uniform(-22, 22)
        dy = rng.uniform(-48, -17)
        rx = rng.uniform(5, 12)
        ry = rng.uniform(5, 11)
        color = rng.choice(colors)

        add(svg, f'<ellipse cx="{dx:.1f}" cy="{dy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" transform="rotate({rng.randint(-40,40)} {dx:.1f} {dy:.1f})" fill="{color}"/>')

    if flowering:
        for _ in range(12):
            dx = rng.uniform(-22, 22)
            dy = rng.uniform(-45, -17)
            add(svg, f'<circle cx="{dx:.1f}" cy="{dy:.1f}" r="2" fill="#ffe1b5"/>')

    add(svg, '</g>')


def generate_positions(easy, medium, hard):
    rng = random.Random(42)

    kinds = (
        ["easy"] * easy +
        ["medium"] * medium +
        ["hard"] * hard
    )

    rng.shuffle(kinds)

    # Keep the visual readable even for very large accounts.
    if len(kinds) > MAX_PLANTS:
        sampled = []
        for kind in ("easy", "medium", "hard"):
            count = {"easy": easy, "medium": medium, "hard": hard}[kind]
            amount = round(MAX_PLANTS * count / len(kinds))
            sampled.extend([kind] * amount)

        while len(sampled) > MAX_PLANTS:
            sampled.pop()

        while len(sampled) < MAX_PLANTS:
            sampled.append("easy")

        kinds = sampled

    positions = []

    for _ in range(len(kinds)):
        for attempt in range(100):
            x = rng.uniform(210, 790)
            y = rng.uniform(100, 510)

            # Organic garden boundary.
            nx = (x - CENTER_X) / 315
            ny = (y - CENTER_Y) / 220

            if nx * nx + ny * ny > rng.uniform(0.78, 1.0):
                continue

            # Leave the winding paths clear.
            path_x = 500 + 75 * math.sin((y - 100) / 85)

            if abs(x - path_x) < 27:
                continue

            if any(math.hypot(x-px, y-py) < 17 for py, px, _ in positions):
                continue

            positions.append((y, x, kinds[len(positions)]))
            break

    return sorted(positions)


def generate_svg(easy, medium, hard):
    rng = random.Random(42)
    svg = []

    add(svg, f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" width="100%">')

    add(svg, """
    <defs>
      <radialGradient id="background">
        <stop offset="0%" stop-color="#18251f"/>
        <stop offset="100%" stop-color="#090e12"/>
      </radialGradient>

      <linearGradient id="ground" x2="0" y2="1">
        <stop stop-color="#365b3c"/>
        <stop offset="100%" stop-color="#1b3425"/>
      </linearGradient>

      <linearGradient id="path" x2="0" y2="1">
        <stop stop-color="#a18b6d"/>
        <stop offset="100%" stop-color="#655a46"/>
      </linearGradient>
    </defs>
    """)

    add(svg, f'<rect width="{WIDTH}" height="{HEIGHT}" rx="18" fill="url(#background)"/>')

    # Natural garden boundary.
    add(svg, '<path d="M500 83 C650 85 786 157 826 276 C872 410 752 527 608 546 C452 575 245 527 176 405 C105 280 228 121 365 91 Q435 76 500 83Z" fill="url(#ground)" stroke="#577653" stroke-width="2"/>')

    # Subtle terrain details.
    for _ in range(170):
        x = rng.uniform(190, 810)
        y = rng.uniform(100, 535)
        if ((x-500)/320)**2 + ((y-310)/230)**2 < 0.92:
            radius = rng.uniform(0.7, 2.2)
            color = rng.choice(["#759263", "#91a56d", "#1a3022"])
            add(svg, f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{radius:.1f}" fill="{color}" opacity=".38"/>')

    # Winding gravel path.
    add(svg, '<path d="M500 550 C465 475 550 415 507 344 C470 278 536 220 493 85" stroke="#17261c" stroke-width="52" fill="none" stroke-linecap="round" opacity=".8"/>')
    add(svg, '<path d="M500 550 C465 475 550 415 507 344 C470 278 536 220 493 85" stroke="url(#path)" stroke-width="43" fill="none" stroke-linecap="round"/>')

    # Small stones beside the trail.
    for _ in range(65):
        y = rng.uniform(110, 525)
        x = 500 + 45 * math.sin((y - 85) / 70) + rng.choice([-1, 1]) * rng.uniform(25, 48)
        add(svg, f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{rng.uniform(2,5):.1f}" ry="{rng.uniform(1.5,3):.1f}" fill="{rng.choice(["#a79b84", "#746e60", "#c0ae8b"])}" opacity=".8"/>')

    # Render plants in depth order.
    for y, x, kind in generate_positions(easy, medium, hard):
        if kind == "easy":
            draw_fern(svg, x, y, rng.uniform(.65, 1.1), rng)

        elif kind == "medium":
            if rng.random() < .55:
                draw_shrub(svg, x, y, rng.uniform(.8, 1.2), rng)
            else:
                draw_tree(svg, x, y, rng.uniform(.7, .95), rng)

        else:
            draw_tree(svg, x, y, rng.uniform(1.0, 1.35), rng, True)

    # Extra natural ground cover.
    for _ in range(90):
        x = rng.uniform(185, 815)
        y = rng.uniform(100, 530)

        if ((x-500)/320)**2 + ((y-310)/230)**2 < .95:
            add(svg, f'<path d="M{x:.1f} {y:.1f} q-5 -9 -8 -4 q3 7 8 4 q5 -10 9 -5 q-3 8 -9 5" fill="{rng.choice(["#719c54", "#8ba96b", "#4f8248"])}" opacity=".8"/>')

    # Statistics panel.
    total = easy + medium + hard

    add(svg, '<rect x="285" y="15" width="430" height="62" rx="13" fill="#101a19" stroke="#49664c" stroke-width="1.2"/>')

    add(svg, '<text x="500" y="40" text-anchor="middle" fill="#e4eee0" font-family="Segoe UI, sans-serif" font-size="13" letter-spacing="2">MY LEETCODE GARDEN</text>')

    add(svg, f'<text x="500" y="62" text-anchor="middle" fill="#ffffff" font-family="Segoe UI, sans-serif" font-size="16" font-weight="bold">{total:,} PROBLEMS SOLVED</text>')

    # Difficulty legend.
    add(svg, '<rect x="185" y="568" width="630" height="38" rx="10" fill="#101a19" stroke="#344c3c"/>')

    legend = [
        (easy, "#83bd75", 280, "EASY"),
        (medium, "#c0a66c", 490, "MEDIUM"),
        (hard, "#dc87a5", 690, "HARD")
    ]

    for count, color, x, label in legend:
        add(svg, f'<circle cx="{x-58}" cy="587" r="5" fill="{color}"/>')
        add(svg, f'<text x="{x-45}" y="592" fill="#cbd5ca" font-family="Segoe UI, sans-serif" font-size="12">{label}: {count:,}</text>')

    add(svg, '</svg>')

    with open(OUTPUT, "w", encoding="utf-8") as file:
        file.write("\n".join(svg))

    print(f"Garden generated: Easy={easy}, Medium={medium}, Hard={hard}, Total={total}")


if __name__ == "__main__":
    easy, medium, hard = fetch_leetcode_stats(USERNAME)
    generate_svg(easy, medium, hard)
