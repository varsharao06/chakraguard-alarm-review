"""Possible alarm frames and episodes given unordered negative-frame counts."""

import argparse
from dataclasses import dataclass

from review import count, load

NEGATIVE = {"fa_pg": "PolypGen", "fa_hk": "HyperKvasir"}


@dataclass(frozen=True)
class Bounds:
    alarm_frames: tuple[int, int]
    episodes: tuple[int, int]


def check_persistence(k):
    if type(k) is not int or k < 1:
        raise ValueError("Persistence must be a positive integer.")


def bounds(total, hits, k):
    """Extrema over all orderings in one uninterrupted sequence starting clear."""
    check_persistence(k)
    if type(total) is not int or type(hits) is not int or not 0 <= hits <= total:
        raise ValueError("Invalid negative-frame counts.")
    slots = total - hits + 1
    # Each run can absorb k - 1 qualifying frames before its alarm begins.
    fewest = max(0, hits - slots * (k - 1))
    most = max(0, hits - (k - 1))
    return Bounds((fewest, most), (int(fewest > 0), min(slots, hits // k)))


def measure_clips(clips, k):
    """Consume ordered, pre-persistence booleans separately for each negative clip."""
    from alarm import streaks

    check_persistence(k)
    totals = {
        "clips": 0,
        "frames": 0,
        "qualifying": 0,
        "alarm_frames": 0,
        "episodes": 0,
    }

    def checked(clip):
        for hit in clip:
            if type(hit) is not bool:
                raise ValueError("Each decision must be a Python bool.")
            totals["frames"] += 1
            totals["qualifying"] += int(hit)
            yield hit

    for clip in clips:
        previous = False
        totals["clips"] += 1
        for active in streaks(checked(clip), persist=k):
            totals["alarm_frames"] += int(active)
            totals["episodes"] += int(active and not previous)
            previous = active
    return totals


def reports(data, k):
    for seed, rule in data["per_seed"].items():
        for field, name in NEGATIVE.items():
            n = data["frames"][field]
            hits = count(rule[field], n)
            yield seed, name, hits, n, bounds(n, hits, k)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument(
        "--persist", type=int, default=3, help="Consecutive qualifying frames needed"
    )
    args = cli.parse_args()
    data = load()
    try:
        check_persistence(args.persist)
    except ValueError as exc:
        cli.error(str(exc))
    print(f"Persistence {args.persist}. One hypothetical sequence per row.")
    print("Separate possible ranges, no video measurements.")
    for seed, name, hits, n, result in reports(data, args.persist):
        a, b = result.alarm_frames
        c, d = result.episodes
        selected = " (selected)" if seed == str(data["chosen_seed"]) else ""
        print(
            f"{seed}{selected}  {name}  {hits}/{n} qualifying  {a}–{b} alarm frames  {c}–{d} episodes"
        )
