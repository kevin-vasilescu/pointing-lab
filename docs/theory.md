# Theory

## Fitts' law

Movement time MT = a + b x ID, where ID is the index of difficulty in bits, from target amplitude A (distance) and width W.

## Index of difficulty formulations

- Shannon: ID = log2(A / W + 1)
- Welford: ID = log2(A / W + 0.5)
- Fitts: ID = log2(2A / W), requires 2A / W > 1

## Effective width and throughput

We = 4.133 x SD of the selection coordinates measured along the task axis. De = the mean actual movement distance. IDe = log2(De / We + 1). TP = IDe / MT. Error trials are included in the We calculation because the accuracy adjustment is the point of the method.

## Regression

Ordinary least squares fit of MT (seconds) on nominal ID. IP = 1/b when b > 0.

## Student t distribution

Implemented with the exact finite series from Abramowitz and Stegun 26.7.3 and 26.7.4.

## KLM

Keystroke-Level Model with published default times: K 0.28, P 1.10, H 0.40, M 1.35, B 0.10 seconds. R:<seconds> is a system response wait.
