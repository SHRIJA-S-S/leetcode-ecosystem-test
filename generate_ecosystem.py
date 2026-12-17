import urllib.request
import json
import random
import math
import os

USERNAME = os.getenv("LEETCODE_USERNAME", "YOUR_LEETCODE_USERNAME")

def fetch_leetcode_stats(username):
    url = "https://leetcode.com/graphql"
    query = """
    query getUserProfile($username: String!) {
      matchedUser(username: $username) {
        submitStats {
          acSubmissionNum {
            difficulty
            count
          }
        }
        submissionCalendar
      }
    }
    """
    payload = json.dumps({"query": query, "variables": {"username": username}}).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=payload,
        headers={
            "Content-Type": "application/json",
            "User-Agent": "Mozilla/5.0"
        }
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as res:
            data = json.loads(res.read().decode("utf-8"))
            stats = data["data"]["matchedUser"]["submitStats"]["acSubmissionNum"]
            counts = {item["difficulty"]: item["count"] for item in stats}
            cal = json.loads(data["data"]["matchedUser"]["submissionCalendar"] or "{}")
            active_days = len(cal)
            return counts.get("Easy", 79), counts.get("Medium", 18), counts.get("Hard", 4), min(active_days, 12)
    except Exception as e:
        print(f"Fetch failed ({e}), using fallback stats.")
        return 79, 18, 4, 8

def generate_svg(easy, medium, hard, planets):
    rng = random.Random(42)  # Deterministic layout so plants don't jump randomly
    w, h = 800, 500
    cx, cy = 400, 290

    points = []
    for _ in range(easy + medium + hard):
        u = rng.uniform(-0.85, 0.85)
        v = rng.uniform(-0.85, 0.85)
        iso_x = cx + (u - v) * 115
        iso_y = cy + (u + v) * 57.5
        points.append((iso_y, iso_x))

    points.sort()  # Sort by Y for 3D depth (back-to-front)
    types = ["easy"] * easy + ["medium"] * medium + ["hard"] * hard
    rng.shuffle(types)

    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="100%" height="100%">']
    svg.append('''
    <defs>
      <radialGradient id="bg" cx="50%" cy="45%" r="65%">
        <stop offset="0%" stop-color="#1b2332"/>
        <stop offset="100%" stop-color="#0d1117"/>
      </radialGradient>
      <linearGradient id="topGrass" x1="0%" y1="0%" x2="100%" y2="100%">
        <stop offset="0%" stop-color="#4e7a44"/>
        <stop offset="100%" stop-color="#2d4c27"/>
      </linearGradient>
      <linearGradient id="leftRock" x1="0%" y1="0%" x2="0%" y2="100%">
        <stop offset="0%" stop-color="#5c5346"/>
        <stop offset="100%" stop-color="#2b2620"/>
      </linearGradient>
      <linearGradient id="rightRock" x1="0%" y1="0%" x2="0%" y2="100%">
        <stop offset="0%" stop-color="#3f382f"/>
        <stop offset="100%" stop-color="#1a1713"/>
      </linearGradient>
      <radialGradient id="sakuraGlow" cx="35%" cy="35%" r="65%">
        <stop offset="0%" stop-color="#ffc2d4"/>
        <stop offset="60%" stop-color="#ff759f"/>
        <stop offset="100%" stop-color="#b8325a"/>
      </radialGradient>
      <radialGradient id="treeGlow" cx="35%" cy="35%" r="65%">
        <stop offset="0%" stop-color="#88c46c"/>
        <stop offset="65%" stop-color="#478234"/>
        <stop offset="100%" stop-color="#234719"/>
      </radialGradient>
      <filter id="glow" x="-30%" y="-30%" width="160%" height="160%">
        <feGaussianBlur stdDeviation="3.5" result="blur"/>
        <feComposite in="SourceGraphic" in2="blur" operator="over"/>
      </filter>
    </defs>
    ''')

    # Background & Stars
    svg.append(f'<rect width="{w}" height="{h}" rx="16" fill="url(#bg)"/>')
    for _ in range(45):
        sx, sy, sr = rng.randint(20, w - 20), rng.randint(20, h - 20), rng.uniform(0.6, 1.8)
        svg.append(f'<circle cx="{sx}" cy="{sy}" r="{sr:.1f}" fill="#ffffff" opacity="{rng.uniform(0.2, 0.8):.2f}"/>')

    # Orbiting Planets (Active Days)
    for i in range(planets):
        angle = math.pi * (0.15 + 0.7 * (i / max(1, planets - 1)))
        px = cx + math.cos(angle) * 280
        py = cy - 110 - math.sin(angle) * 95
        pr = rng.uniform(5, 10)
        color = rng.choice(["#f6d365", "#84fab0", "#a1c4fd", "#ff9a9e"])
        svg.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{pr:.1f}" fill="{color}" filter="url(#glow)"/>')
        if i % 2 == 0:
            svg.append(f'<ellipse cx="{px:.1f}" cy="{py:.1f}" rx="{pr * 2.1:.1f}" ry="{pr * 0.55:.1f}" fill="none" stroke="{color}" stroke-width="1.2" opacity="0.7" transform="rotate(-18 {px:.1f} {py:.1f})"/>')

    # 3D Isometric Floating Island Base
    top_pts = f"{cx},{cy-115} {cx+230},{cy} {cx},{cy+115} {cx-230},{cy}"
    left_pts = f"{cx-230},{cy} {cx},{cy+115} {cx},{cy+165} {cx-185},{cy+55}"
    right_pts = f"{cx+230},{cy} {cx},{cy+115} {cx},{cy+165} {cx+185},{cy+55}"

    svg.append(f'<polygon points="{left_pts}" fill="url(#leftRock)"/>')
    svg.append(f'<polygon points="{right_pts}" fill="url(#rightRock)"/>')
    svg.append(f'<polygon points="{top_pts}" fill="url(#topGrass)" stroke="#72a863" stroke-width="1.5"/>')

    # Render Plants back-to-front
    for (py, px), ptype in zip(points, types):
        if ptype == "easy":
            svg.append(f'<ellipse cx="{px:.1f}" cy="{py+2:.1f}" rx="6" ry="3" fill="#172914" opacity="0.5"/>')
            svg.append(f'<path d="M{px:.1f},{py:.1f} Q{px-7:.1f},{py-9:.1f} {px-10:.1f},{py-4:.1f} Q{px-4:.1f},{py-2:.1f} {px:.1f},{py:.1f}" fill="#68b853"/>')
            svg.append(f'<path d="M{px:.1f},{py:.1f} Q{px+7:.1f},{py-9:.1f} {px+10:.1f},{py-4:.1f} Q{px+4:.1f},{py-2:.1f} {px:.1f},{py:.1f}" fill="#85d66d"/>')
            svg.append(f'<path d="M{px:.1f},{py:.1f} Q{px:.1f},{py-13:.1f} {px+2:.1f},{py-11:.1f} Q{px+3:.1f},{py-5:.1f} {px:.1f},{py:.1f}" fill="#a4eb8d"/>')
        elif ptype == "medium":
            svg.append(f'<ellipse cx="{px:.1f}" cy="{py+2:.1f}" rx="12" ry="6" fill="#142411" opacity="0.55"/>')
            svg.append(f'<rect x="{px-2:.1f}" y="{py-14:.1f}" width="4" height="14" rx="1" fill="#4a3219"/>')
            svg.append(f'<circle cx="{px-5:.1f}" cy="{py-17:.1f}" r="9" fill="url(#treeGlow)"/>')
            svg.append(f'<circle cx="{px+5:.1f}" cy="{py-16:.1f}" r="8.5" fill="url(#treeGlow)"/>')
            svg.append(f'<circle cx="{px:.1f}" cy="{py-23:.1f}" r="10.5" fill="url(#treeGlow)"/>')
        elif ptype == "hard":
            svg.append(f'<ellipse cx="{px:.1f}" cy="{py+3:.1f}" rx="16" ry="8" fill="#142411" opacity="0.6"/>')
            svg.append(f'<path d="M{px-3:.1f},{py:.1f} L{px-1.5:.1f},{py-20:.1f} L{px+1.5:.1f},{py-20:.1f} L{px+3:.1f},{py:.1f} Z" fill="#3d2314"/>')
            svg.append('<g filter="url(#glow)">')
            svg.append(f'<circle cx="{px-8:.1f}" cy="{py-23:.1f}" r="11" fill="url(#sakuraGlow)"/>')
            svg.append(f'<circle cx="{px+8:.1f}" cy="{py-22:.1f}" r="10.5" fill="url(#sakuraGlow)"/>')
            svg.append(f'<circle cx="{px:.1f}" cy="{py-31:.1f}" r="13.5" fill="url(#sakuraGlow)"/>')
            svg.append('</g>')

    svg.append(f'<polygon points="{top_pts}" fill="none" stroke="#a8e6cf" stroke-width="1.5" opacity="0.45"/>')

    # Legend Footer
    total = easy + medium + hard
    svg.append(
        f'<text x="400" y="478" text-anchor="middle" fill="#8b949e" '
        f'font-family="Segoe UI, Ubuntu, sans-serif" font-size="13" letter-spacing="0.5">'
        f'🌿 Easy: {easy}   🌳 Medium: {medium}   🌸 Hard: {hard}   🪐 Total Solved: {total}'
        f'</text></svg>'
    )

    with open("leetcode-ecosystem.svg", "w", encoding="utf-8") as f:
        f.write("\n".join(svg))

if __name__ == "__main__":
    e, m, h, p = fetch_leetcode_stats(USERNAME)
    generate_svg(e, m, h, p)
