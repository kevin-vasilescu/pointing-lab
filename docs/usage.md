# Usage

## CLI

- `pointlab analyze PATH... [--formulation] [--ew-coefficient] [--confidence] [--outlier-factor | --no-outlier-filter] [--max-mt-ms] [--min-trials] [--compare A,B] [--format md|json] [--out PATH]`
- `pointlab predict --amplitude A --width W --a SECONDS --b SECONDS_PER_BIT [--formulation]`
- `pointlab klm SEQUENCE [--compare SEQUENCE_B] [--time OP=SECONDS ...]`
- `pointlab validate PATH...`
- `pointlab sample [--participants N] [--blocks N] [--seed N] --out DIR`
- `pointlab --version`

## Exit codes

- 0: success
- 1: validation or data error
- 2: usage error

## JSON schema

The JSON output contains keys: cells, participants, devices, conditions, regression, comparisons, warnings, drop_counters, config. Values are rounded to 6 decimals where applicable.
