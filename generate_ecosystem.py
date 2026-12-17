import urllib.request
import json
import random
import os

USERNAME = os.getenv("LEETCODE_USERNAME", "SHRIJA_S_S")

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
            return counts.get("Easy", 79), counts.get("Medium", 18), counts.get("Hard", 4)
    except Exception as e:
        print(f"Fetch failed ({e}), using fallback stats.")
        return 79, 18, 4

def draw_fern(px, py, rng):
    """Draws a realistic layered fern / grass tuft."""
    scale = rng.uniform(0.85, 1.25)
    parts = [
        f'<ellipse cx="{px:.1f}" cy="{py+1.5:.1f}" rx="{6*scale:.1f}" ry="{2.8*scale:.1f}" fill="#12210e" opacity="0.48"/>'
    ]
    # Back darker fronds
    fronds = [
        (-9, -6, -5, -11, "#2f6b28"),
        (9, -6, 5, -11, "#2a6124"),
        (-12, -2, -6, -7, "#3b7d31"),
        (12, -2, 6, -7, "#35732c"),
    ]
    for dx1, dy1, dx2, dy2, color in fronds:
        parts.append(
            f'<path d="M{px:.1f},{py:.1f} Q{px+dx2*scale:.1f},{py+dy2*scale:.1f} {px+dx1*scale:.1f},{py+dy1*scale:.1f} '
            f'Q{px+dx2*0.4*scale:.1f},{py+dy1*0.4*scale:.1f} {px:.1f},{py:.1f}" fill="{color}"/>'
        )
    # Front brighter sunlit fronds
    front = [
        (-6, -12, -2, -14, "#58a846"),
        (6, -11, 2, -13, "#64b851"),
        (0.5, -14, -1, -9, "#82d16b"),
    ]
    for dx1, dy1, dx2, dy2, color in front:
        parts.append(
            f'<path d="M{px:.1f},{py:.1f} Q{px+dx2*scale:.1f},{py+dy2*scale:.1f} {px+dx1*scale:.1f},{py+dy1*scale:.1f} '
            f'Q{px+dx1*0.35*scale:.1f},{py-3*scale:.1f} {px:.1f},{py:.1f}" fill="{color}"/>'
        )
    return "\n".join(parts)

def draw_oak_tree(px, py, rng):
    """Draws a realistic multi-layered leafy tree with tapered trunk and foliage clusters."""
    s = rng.uniform(0.9, 1.15)
    parts = [
        # Ground shadow
        f'<ellipse cx="{px+2*s:.1f}" cy="{py+2*s:.1f}" rx="{13*s:.1f}" ry="{6*s:.1f}" fill="#111f0e" opacity="0.52"/>',
        # Tapered trunk with slight roots
        f'<path d="M{px-3.2*s:.1f},{py+1*s:.1f} Q{px-1.8*s:.1f},{py-8*s:.1f} {px-1.6*s:.1f},{py-18*s:.1f} '
        f'L{px+1.6*s:.1f},{py-18*s:.1f} Q{px+1.8*s:.1f},{py-8*s:.1f} {px+3.2*s:.1f},{py+1*s:.1f} Z" fill="url(#bark)"/>',
        # Deep shadow under-canopy
        f'<circle cx="{px-6*s:.1f}" cy="{py-17*s:.1f}" r="{7.5*s:.1f}" fill="#1f4719"/>',
        f'<circle cx="{px+6*s:.1f}" cy="{py-16.5*s:.1f}" r="{7.2*s:.1f}" fill="#1a3d15"/>',
        f'<circle cx="{px:.1f}" cy="{py-18*s:.1f}" r="{8.5*s:.1f}" fill="#234f1c"/>',
        # Mid-tone foliage clusters
        f'<circle cx="{px-7.5*s:.1f}" cy="{py-20.5*s:.1f}" r="{6.2*s:.1f}" fill="#35702a"/>',
        f'<circle cx="{px+7*s:.1f}" cy="{py-20*s:.1f}" r="{6*s:.1f}" fill="#2f6625"/>',
        f'<circle cx="{px-2.5*s:.1f}" cy="{py-25*s:.1f}" r="{7.5*s:.1f}" fill="#3c7d2f"/>',
        f'<circle cx="{px+3.5*s:.1f}" cy="{py-24*s:.1f}" r="{6.8*s:.1f}" fill="#346e29"/>',
        f'<circle cx="{px:.1f}" cy="{py-28*s:.1f}" r="{7*s:.1f}" fill="#448c35"/>',
        # Sunlit top-left highlights
        f'<circle cx="{px-4.5*s:.1f}" cy="{py-25.5*s:.1f}" r="{3.8*s:.1f}" fill="#6ab552" opacity="0.85"/>',
        f'<circle cx="{px-1.5*s:.1f}" cy="{py-30*s:.1f}" r="{4.2*s:.1f}" fill="#7ec963" opacity="0.85"/>',
        f'<circle cx="{px+2*s:.1f}" cy="{py-26*s:.1f}" r="{3.2*s:.1f}" fill="#65ad4e" opacity="0.75"/>',
    ]
    return "\n".join(parts)

def draw_sakura_tree(px, py, rng):
    """Draws a detailed cherry blossom tree with branches, layered blossoms, and fallen petals."""
    s = rng.uniform(0.95, 1.15)
    parts = [
        # Ground shadow
        f'<ellipse cx="{px+2*s:.1f}" cy="{py+3*s:.1f}" rx="{17*s:.1f}" ry="{7.5*s:.1f}" fill="#121e0f" opacity="0.55"/>',
    ]
    # Fallen petals on grass
    for _ in range(5):
        pdx = rng.uniform(-14, 14) * s
        pdy = rng.uniform(-2, 6) * s
        parts.append(f'<ellipse cx="{px+pdx:.1f}" cy="{py+pdy:.1f}" rx="1.6" ry="0.9" fill="#ffb7d0" opacity="0.85"/>')

    # Gnarled trunk + small branching limbs
    parts.extend([
        f'<path d="M{px-4*s:.1f},{py+1.5*s:.1f} Q{px-1.5*s:.1f},{py-9*s:.1f} {px-2.2*s:.1f},{py-21*s:.1f} '
        f'L{px+1.8*s:.1f},{py-21*s:.1f} Q{px+2*s:.1f},{py-10*s:.1f} {px+4.2*s:.1f},{py+1.5*s:.1f} Z" fill="url(#sakuraBark)"/>',
        f'<path d="M{px-1.5*s:.1f},{py-15*s:.1f} L{px-9*s:.1f},{py-23*s:.1f} L{px-7.5*s:.1f},{py-24*s:.1f} L{px-0.5*s:.1f},{py-17*s:.1f} Z" fill="#3a231c"/>',
        f'<path d="M{px+1.5*s:.1f},{py-16*s:.1f} L{px+9.5*s:.1f},{py-22*s:.1f} L{px+8.2*s:.1f},{py-23.5*s:.1f} L{px+0.5*s:.1f},{py-18*s:.1f} Z" fill="#3a231c"/>',
        # Canopy with subtle glow
        '<g filter="url(#softGlow)">',
        # Under-shadow blossoms
        f'<circle cx="{px-9.5*s:.1f}" cy="{py-22*s:.1f}" r="{8.5*s:.1f}" fill="#b33963"/>',
        f'<circle cx="{px+9*s:.1f}" cy="{py-21.5*s:.1f}" r="{8*s:.1f}" fill="#a8325b"/>',
        f'<circle cx="{px:.1f}" cy="{py-24*s:.1f}" r="{9.5*s:.1f}" fill="#bd3f6b"/>',
        # Mid-tone blossom clusters
        f'<circle cx="{px-10.5*s:.1f}" cy="{py-26*s:.1f}" r="{7.5*s:.1f}" fill="#eb6c99"/>',
        f'<circle cx="{px+9.5*s:.1f}" cy="{py-25*s:.1f}" r="{7.2*s:.1f}" fill="#e05c8b"/>',
        f'<circle cx="{px-3*s:.1f}" cy="{py-31*s:.1f}" r="{9*s:.1f}" fill="#f27ba5"/>',
        f'<circle cx="{px+4.5*s:.1f}" cy="{py-29.5*s:.1f}" r="{8.2*s:.1f}" fill="#e86896"/>',
        f'<circle cx="{px:.1f}" cy="{py-34*s:.1f}" r="{8.5*s:.1f}" fill="#f589b0"/>',
        # Pale pink sunlit blossom highlights
        f'<circle cx="{px-6.5*s:.1f}" cy="{py-30*s:.1f}" r="{5*s:.1f}" fill="#ffc2d8" opacity="0.9"/>',
        f'<circle cx="{px-1.5*s:.1f}" cy="{py-35.5*s:.1f}" r="{5.5*s:.1f}" fill="#ffd4e4" opacity="0.9"/>',
        f'<circle cx="{px+4*s:.1f}" cy="{py-32*s:.1f}" r="{4.2*s:.1f}" fill="#ffc2d8" opacity="0.8"/>',
        '</g>',
    ])
    return "\n".join(parts)

def generate_svg(easy, medium, hard):
    rng = random.Random(42)
    w, h = 800, 420
    cx, cy = 400, 200

    points = []
    for _ in range(easy + medium + hard):
        u = rng.uniform(-0.84, 0.84)
        v = rng.uniform(-0.84, 0.84)
        iso_x = cx + (u - v) * 115
        iso_y = cy + (u + v) * 57.5
        points.append((iso_y, iso_x))

    points.sort()  # Back-to-front painter's algorithm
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
        <stop offset="55%" stop-color="#3b6332"/>
        <stop offset="100%" stop-color="#284722"/>
      </linearGradient>
      <linearGradient id="leftRock" x1="0%" y1="0%" x2="0%" y2="100%">
        <stop offset="0%" stop-color="#5c5346"/>
        <stop offset="100%" stop-color="#26211b"/>
      </linearGradient>
      <linearGradient id="rightRock" x1="0%" y1="0%" x2="0%" y2="100%">
        <stop offset="0%" stop-color="#3f382f"/>
        <stop offset="100%" stop-color="#171410"/>
      </linearGradient>
      <linearGradient id="bark" x1="0%" y1="0%" x2="100%" y2="0%">
        <stop offset="0%" stop-color="#6b4a2b"/>
        <stop offset="55%" stop-color="#4a311a"/>
        <stop offset="100%" stop-color="#2e1e0f"/>
      </linearGradient>
      <linearGradient id="sakuraBark" x1="0%" y1="0%" x2="100%" y2="0%">
        <stop offset="0%" stop-color="#5c3a30"/>
        <stop offset="55%" stop-color="#3d241d"/>
        <stop offset="100%" stop-color="#241410"/>
      </linearGradient>
      <filter id="softGlow" x="-25%" y="-25%" width="150%" height="150%">
        <feGaussianBlur stdDeviation="2" result="blur"/>
        <feComposite in="SourceGraphic" in2="blur" operator="over"/>
      </filter>
    </defs>
    ''')

    # Background & Stars
    svg.append(f'<rect width="{w}" height="{h}" rx="16" fill="url(#bg)"/>')
    for _ in range(45):
        sx, sy, sr = rng.randint(20, w - 20), rng.randint(20, h - 20), rng.uniform(0.6, 1.8)
        svg.append(f'<circle cx="{sx}" cy="{sy}" r="{sr:.1f}" fill="#ffffff" opacity="{rng.uniform(0.2, 0.8):.2f}"/>')

    # 3D Isometric Floating Island Base
    top_pts = f"{cx},{cy-115} {cx+230},{cy} {cx},{cy+115} {cx-230},{cy}"
    left_pts = f"{cx-230},{cy} {cx},{cy+115} {cx},{cy+165} {cx-185},{cy+55}"
    right_pts = f"{cx+230},{cy} {cx},{cy+115} {cx},{cy+165} {cx+185},{cy+55}"

    svg.append(f'<polygon points="{left_pts}" fill="url(#leftRock)"/>')
    svg.append(f'<polygon points="{right_pts}" fill="url(#rightRock)"/>')
    svg.append(f'<polygon points="{top_pts}" fill="url(#topGrass)" stroke="#6fa360" stroke-width="1.4"/>')

    # Subtle soil/grass texture patches on island surface
    for _ in range(18):
        u = rng.uniform(-0.8, 0.8)
        v = rng.uniform(-0.8, 0.8)
        tx = cx + (u - v) * 115
        ty = cy + (u + v) * 57.5
        svg.append(f'<ellipse cx="{tx:.1f}" cy="{ty:.1f}" rx="{rng.uniform(8,18):.1f}" ry="{rng.uniform(3,7):.1f}" fill="#24421d" opacity="0.28"/>')

    # Render Plants back-to-front
    for (py, px), ptype in zip(points, types):
        if ptype == "easy":
            svg.append(draw_fern(px, py, rng))
        elif ptype == "medium":
            svg.append(draw_oak_tree(px, py, rng))
        elif ptype == "hard":
            svg.append(draw_sakura_tree(px, py, rng))

    svg.append(f'<polygon points="{top_pts}" fill="none" stroke="#a8e6cf" stroke-width="1.2" opacity="0.4"/>')

    # Legend Footer
    total = easy + medium + hard
    svg.append(
        f'<text x="400" y="395" text-anchor="middle" fill="#8b949e" '
        f'font-family="Segoe UI, Ubuntu, sans-serif" font-size="13" letter-spacing="0.5">'
        f'🌿 Easy: {easy}   🌳 Medium: {medium}   🌸 Hard: {hard}   Total Solved: {total}'
        f'</text></svg>'
    )

    with open("leetcode-ecosystem.svg", "w", encoding="utf-8") as f:
        f.write("\n".join(svg))

if __name__ == "__main__":
    e, m, h = fetch_leetcode_stats(USERNAME)
    generate_svg(e, m, h)
