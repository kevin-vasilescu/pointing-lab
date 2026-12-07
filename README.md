# pointing-lab

Run a Fitts' law pointing experiment in your browser and analyze it the ISO 9241-9 way: effective width, throughput, Fitts regression, and device comparison, plus a Keystroke-Level Model estimator.

## Why this exists

Pointing speed trades off against accuracy. Throughput folds both into one number so devices and designs can be compared. The method needs careful analysis details that are easy to get wrong; this toolkit pairs a clean experiment page with a transparent analysis.

## Installation

```bash
pip install git+https://github.com/kevin-vasilescu/pointing-lab.git
```

For Excel export:

```bash
pip install "pointing-lab[excel] @ git+https://github.com/kevin-vasilescu/pointing-lab.git"
```

## 60-second quickstart

```bash
pointlab sample --out sample-data
pointlab validate sample-data
pointlab analyze sample-data
pointlab predict --amplitude 224 --width 32 --a 0.2 --b 0.1
pointlab klm "M 4K P 2B"
pointlab web --out web-demo
```

## Running a study

Host or open the experiment page, collect one CSV per participant, put them in a folder, then run:

```bash
pointlab analyze folder/
```

Counterbalancing is handled by the participant index in the page.

## How to read the results

- **Effective width (We)**: derived from where people actually clicked, not the nominal target size.
- **Throughput (TP)**: IDe / MT in bits per second; combines speed and accuracy.
- **Regression**: MT = a + b x ID; IP = 1/b is information processing rate.
- **Error rate**: fraction of selections outside the target.
- **Paired comparison**: t test on participant throughput differences with a confidence interval.

## Input format

One row per selection with columns: participant, device, amplitude, width, block, trial, start_x, start_y, target_x, target_y, hit_x, hit_y, movement_time_ms, hit, and optional condition.

## Privacy and responsible use

Participant labels should be codes, never names. The page makes no network requests and stores nothing. Real participant data should be handled under the study's ethics and consent rules and not committed to a public repo. Sample data is synthetic.

## Limitations

Browser timing has limited resolution and unknown display and input latency. Pointer speed and acceleration are not controlled. Distances are CSS pixels, not millimeters. Throughput depends on methodology details, so values are comparable with other studies only when the method matches. KLM predicts error-free expert execution with published average times.

## License

MIT. See LICENSE.
