
def generate_plant_positions(easy, medium, hard):
    rng = random.Random(42)

    plants = (
        ["easy"] * easy +
        ["medium"] * medium +
        ["hard"] * hard
    )

    rng.shuffle(plants)

    positions = []
    rows = 13

    for i, kind in enumerate(plants):
        # Spread plants across the island in staggered rows.
        row = i % rows
        column = i // rows

        y = 245 + row * 15.5

        # Diamond-shaped island boundary.
        available_width = 230 * (
            1 - abs(y - 340) / 125
        )

        if available_width < 12:
            continue

        columns = max(1, math.ceil(len(plants) / rows))
        spacing = (2 * available_width) / columns

        x = (
            500 - available_width +
            spacing * (column + 0.5)
        )

        x += rng.uniform(-spacing * 0.12, spacing * 0.12)
        y += rng.uniform(-3, 3)

        positions.append((y, x, kind))

    return sorted(positions)
