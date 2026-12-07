# Formulas

## Index of difficulty

- Shannon: ID = log2(A / W + 1)
- Welford: ID = log2(A / W + 0.5)
- Fitts: ID = log2(2A / W)

## Prediction

MT = a + b x ID (seconds).

## Trial geometry

L = distance(start, target). u = (target - start) / L. a = (hit - start) . u. dx = (hit - target) . u. r = distance(hit, target).

## Effective measures

De = mean(a). SD = sample SD (ddof=1) of dx. We = 4.133 x SD. IDe = log2(De / We + 1). TP = IDe / MT.

## Worked example

Start (0,0), target (30,40), hit (33,44): L = 50, u = (0.6, 0.8), a = 55, dx = 5, r = 5.
