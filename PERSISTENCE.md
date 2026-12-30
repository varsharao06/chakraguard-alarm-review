# ChakraGuard alarm persistence audit

**Team project · Varsha S Rao and collaborators**

How many false alarms would remain if ChakraGuard needed three consecutive qualifying frames? The saved summaries give counts of individual frames. This audit shows how much the answer can change with their order.

## The same count can produce silence or a long alarm

For the selected seed (43), 180 of 4,275 PolypGen negative frames met the single-frame alarm rule. If all 180 were consecutive, the first two would start the streak and the next 178 would display the alarm. If every qualifying frame were isolated, the alarm would never appear.

| Negative set | Qualifying frames | Possible alarm frames | Possible episodes |
|---|---:|---:|---:|
| PolypGen | 180 / 4,275 | 0–178 | 0–60 |
| HyperKvasir | 85 / 2,947 | 0–83 | 0–28 |

These are separate mathematical ranges for a three-frame rule, assuming each row forms one uninterrupted sequence starting with the alarm off. The maxima occur in different orders. A single run of 180 frames gives one episode. Sixty separated runs of three give 60 episodes and 60 alarm frames.

## How the rule works

A qualifying frame contains at least one region passing both thresholds. Each miss resets the streak. Once the streak reaches the persistence requirement, the alarm stays on until the next miss or clip boundary. One **alarm frame** is one frame with the alarm on. One **episode** starts when the alarm switches on.

For H qualifying frames out of N and a requirement of K consecutive frames, the N − H misses create S = N − H + 1 possible places for a run.

- Each run can absorb K − 1 qualifying frames before the alarm turns on. The fewest alarm frames is max(0, H − S × (K − 1)).
- Keeping all qualifying frames together gives at most max(0, H − K + 1) alarm frames.
- Each episode needs a distinct run and at least K qualifying frames. The maximum episode count is the smaller of S and floor(H / K). The minimum is zero if silence is possible and one otherwise.

## What the records support

The script recovers whole counts from recorded.json with the existing review.count function. It uses only negative sets because a positive hit also requires overlap with a reference lesion. A region can activate the alarm without overlapping a lesion. The saved positive hit counts therefore cannot stand in for alarm inputs.

The original thresholds were selected on test data. The summaries provide neither frame order nor clip boundaries. These bounds do not estimate a video false alarm rate, an expected improvement or a clinical setting. No videos, model weights or individual predictions were used.

## Reproduce or measure locally

From the repository root, use Python 3.12. The bounds report requires only the standard library. The tests and optional clip analysis use the repository dependencies.

~~~bash
python persistence.py --persist 3
python -m pip install -r requirements.txt
python -m unittest -v
~~~

For private ordered negative clips, pass an iterable of clips to persistence.measure_clips(clips, k=3). Each clip must yield one Python boolean per frame in time order before persistence. Start a new clip after a gap or discontinuity. The function calls alarm.streaks separately for each clip and returns pooled counts only.

Tests compare the formulas against every Boolean sequence through length eight for persistence values from one to two beyond each sequence length. Those checks verify the rule and contribute no study observations.
