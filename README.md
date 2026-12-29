# ChakraGuard v1 · When does a region trigger an alarm?

**Team project · Varsha S Rao and collaborators**

This project isolates the decision stage of a polyp segmentation pipeline. It applies a peak and area threshold to each connected region, then counts consecutive frames that qualify. It also checks saved still-frame results across three training seeds. The original study selected thresholds using test data, so these results are exploratory.

## Recorded observations

| Seed | Peak minimum | Standard hits | External hits | PolypGen false alarms | HyperKvasir false alarms |
|---|---:|---:|---:|---:|---:|
| 42 | 0.9995 | 85.46% | 77.30% | 4.54% | 2.71% |
| **43** | **0.995** | **86.59%** | **79.40%** | **4.21%** | **2.88%** |
| 44 | 0.9995 | 84.71% | 77.71% | 3.56% | 0.92% |

The saved configuration selects seed 43. It has the most positive-frame hits, while seed 44 has the fewest false alarms in both negative groups. The peak thresholds differ, so these differences cannot be attributed to the training seed alone. All three use a minimum area of one pixel.

- **Standard (det_in)** covers 798 positive frames from five test sets. A hit requires overlap with the reference lesion.
- **External (det_ext)** covers 4,801 positive frames from PICCOLO and PolypGen C1–6.
- **PolypGen (fa_pg)** and **HyperKvasir (fa_hk)** cover 4,275 and 2,947 frames labeled negative, respectively. Any accepted region on a negative frame counts as a false alarm.

The operating point was chosen to maximize detection under a 5% PolypGen false-alarm limit. A fresh evaluation needs separate calibration and untouched test data. These still-frame measurements cannot establish per-patient sensitivity, false alarms per procedure or the effect of requiring consecutive frames. Research use only.

## How the rule works

1. Start with a two-dimensional probability map. Group pixels strictly above 0.5 using eight-way connectivity, including diagonal neighbors.
2. Keep each group whose largest probability and pixel count both meet or exceed the recorded thresholds. With area set to one, even a single high-scoring pixel qualifies.
3. Count consecutive frames with at least one qualifying region. A miss clears the count. An alarm stays active on each qualifying frame from the Nth onward. This rule does not track the identity or position of a region across frames.

**Which grid?** The card specifies 352 × 352. The original predictor resizes probabilities to the frame dimensions with bilinear interpolation before it measures area and peak. Resizing can change both. This review requires an explicit grid choice and never resizes inputs. The saved rates alone cannot establish equivalence between the two paths.

**Which sequence?** The original loop also counts across sorted folder entries. Call the adapted function separately for each continuous clip, splitting at gaps. Use persistence one for independent stills. A higher setting delays the earliest alarm by N − 1 qualifying frame intervals. No video outcome was measured here.

## Run locally

Use Python 3.12. The report needs only the standard library.

```sh
python review.py
python -m pip install -r requirements.txt
python -m unittest -v
```

For your own ordered stream of probability maps, import the decision stage. Each element of maps must be a finite floating-point array with values in [0, 1] from the matching model seed.

```python
from alarm import summarize

def review_clip(maps, persistence):
    return summarize(maps, grid="card", seed=43, persist=persistence)
```

Use grid="native" for maps already restored to frame dimensions. The function returns the frame count and number of alarm-positive frames alongside the settings. It never writes a file. The seed selects thresholds only. Supplying another seed does not load another model.

## Evidence and scope

The source materials are the ChakraGuard v1 predictor, operating point and model card. The JSON preserves the recorded rates and adds frame totals from the card. The report derives the counts from those fractions, checking for whole frames. This is an arithmetic check, independent of any model run.

The alarm module adapts the original region and persistence logic. It adds input checks, an explicit grid option and an aggregate return value. Unit tests check saved values and rule boundaries. The test inputs are not study observations.

The package omits training and inference, images, masks, videos, weights, overlays, per-frame records and private paths. It makes no claim of independent replication or clinical validation.
