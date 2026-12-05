An Information Theoretic Approach to Expert Systems 263

Fund Type 5 Year Diver- Beta Bull Bear Stocks Invest- Net Distri- Expense Turn- Total
Return sity (Risk)Perf.Perf. % ment Asset butions Ratio% over Assets
% Incm, $ Value $(%NAV) Rate % $M
Balanced 136 C 0.8 B D 87 0.67 37.3 17.63 0.79 34° 415
Growth 32.5 C 1.05 E B 81 -0.02 12.5 0.88 1.4 200 16
Growth&Income 88.3 A 0.96 C D 82 0.14 11.9 4.78 1.34 127 27
Agressive -24 A 1.23 E E 95 0.02 6.45 9.30 1.4 161 64
Growth&lncome 172 E 0.59 A B 73 0.53 13.6 9.97 1.09 31 113
Balanced 144 C 0.71 8B B 51 0.72 13. 10.44 0.98 239 190

Figure1. Raw Mutual Funds Data

Type Type Type Type 5 Year Beta Stocks Turn- Assets Distri- Diver- Bull Bear
AB G @ Return % >90% over butions sity Perf. Perf.
S&P=138%
above S&P <100% <$100M <15%NAV CDE C,D.E CDE
below S&P >100% >$100M >15%NAV AB AB AB
no no yes no below underl no low large high low high low
no no yes no below overt no high ~—s small low low low high
no no no yes below under1 no high ~—s small low high low tow
no m no yes above undert no low large low low high high
no mo no yes below undert yes low small high high low high
no no yes no above under1 no low large high high high low

Figure 2. Quantized Mutual Funds Data

ITRULE rule output: Mutual Funds p(x/y) j(Xiy) JOGy) ACSy)

| 11F | SyrRet>S&P | above | THEN | Bullperf | high | 0.97 | 0.75 | 0.235 | 4.74 |
|---|---|---|---|---|---|---|---|---|---|
| 2 IF | Bull_perf | low | THEN | 5yrRet>S&P | below | 0.98 | 0.41 | 0.201 | 4.31 |
| 3 IF | Assets | large | THEN | Bull_perf | high | 0.81 | 0.28 . | 0.127 | 2.02 |
| 41F | Bull_perf | high | THEN | 5SyrRet>S&P | above | 0.40 | 0.25 | 0.127 | -1.71 |
| 5 IF | typeA | yes | THEN | typeG | no | 0.04 | 0.50 | 0.123 | -3.87 |
| 6 IF | Bull_perf | low | THEN | Assets | small | 0.18 | 0.25 | 0.121 | -1.95 |
| 7 IF | typeGI | yes | THEN | typeG | no | 0.05 | 0.49 | 0.109 | -3.74 |
| 8 IF | Bull_perf | high | THEN | Asseis | large | 0.72 | 0.21 | 0.109 | 1.64 |
| 9 IF | typeG | yes | THEN | typeA | no | 0.97 | 0.27 | 0.108 | 3.54 |
| 10 iF | Assets | small | THEN | Bull perf | low | 0.26 | 0.19 | 0.103 | -1.57 |

Figure 3. Top Ten Mutual Funds Rules

| (| | | [| | input layer - linear units
nformation
metric connection !
weights ' Feedback connections
! [
one unit per attribute ,
ore e aT oe
weight = 1
output layer - sigmoid units

Figure 4. Rule Network
