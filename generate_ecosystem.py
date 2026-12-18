
import json
import os
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

USERNAME = os.getenv("LEETCODE_USERNAME", "SHRIJA_S_S")

QUERY = """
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


def fetch_stats():

    payload = json.dumps({
        "query": QUERY,
        "variables": {
            "username": USERNAME
        }
    }).encode("utf-8")

    request = urllib.request.Request(
        "https://leetcode.com/graphql",
        data=payload,
        headers={
            "Content-Type": "application/json",
            "User-Agent": "Mozilla/5.0",
            "Referer": "https://leetcode.com/"
        }
    )

    with urllib.request.urlopen(
        request,
        timeout=30
    ) as response:

        result = json.loads(
            response.read().decode("utf-8")
        )

    if result.get("errors"):
        raise RuntimeError(
            f"LeetCode API error: {result['errors']}"
        )

    user = (
        result.get("data", {})
        .get("matchedUser")
    )

    if not user:
        raise RuntimeError(
            f"LeetCode user not found: {USERNAME}"
        )

    submissions = (
        user["submitStats"]["acSubmissionNum"]
    )

    counts = {
        item["difficulty"]: int(item["count"])
        for item in submissions
    }

    easy = counts.get("Easy", 0)
    medium = counts.get("Medium", 0)
    hard = counts.get("Hard", 0)

    stats = {
        "username": USERNAME,
        "easy": easy,
        "medium": medium,
        "hard": hard,
        "total": easy + medium + hard,
        "updated_at": datetime.now(
            timezone.utc
        ).isoformat()
    }

    return stats


def main():

    stats = fetch_stats()

    output = Path("site/stats.json")

    output.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    output.write_text(
        json.dumps(stats, indent=2),
        encoding="utf-8"
    )

    print("LeetCode statistics updated:")
    print(json.dumps(stats, indent=2))

    print(
        f"Garden will contain {stats['total']} plants."
    )


if __name__ == "__main__":
    main()
