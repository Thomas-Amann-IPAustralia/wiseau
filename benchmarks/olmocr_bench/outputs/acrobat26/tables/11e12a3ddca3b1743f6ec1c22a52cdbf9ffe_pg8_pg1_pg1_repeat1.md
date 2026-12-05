An Information Theoretic Approach to Expert Systems 
263 
Fund Type 
5 Year Diver- Beta 
Bull Bear Stocks Invest-Net 
Distri- Expense Turn- Total 
Return sity 
(Risk) Perl. Perl. 
% 
ment 
Asset 
butions Ratio % over 
Assets 
% 
lncm. $Value$ /%NAV) 
Rateo/oSM 
Balanced 
136 
C 
0.8 B 
D 
87 
0.67 
37.3 
17.63 
0.79 
34 
415 
Growth 
32.5 
C 
1.05 E 
B 
81 
-0.02 
12.5 
0.88 
1.4 
200 
16 
Growth& Income 
88.3 
A 
0.96 
C 
D 
82 
0.14 
11.9 
4.78 
1.34 
127 
27 
A9ressive 
-24 
A 
1.23 E 
E 
95 
0.02 
6.45 
9.30 
1.4 
1 61 
64 
Growth&lncome 
172 
E 
0.59 
A 
B 
73 
0.53 
13.6 
9.97 
1.09 
31 
113 
Balanced 
144 
C 
0. 71 
B 
B 
51 
0.72 
13 
10.44 
0.98 
239 
190 
Flgure1. 
Raw Mutual Funds Data 
Type Type Type Type 5 Year 
Beta 
Stocks Turn-
Assets 
Distri-
Diver- Bull Bear 
A 
B 
G 
GI 
Return % 
>90% 
over 
butions 
sity 
Perf. Perf. 
S&P:138% 
above S&P 
<100% <$100M <15%NAV C,D,E C,D,E C,D,E 
below S&P 
>100% >$100M >15%NAV 
A,B 
AB 
A,B 
no 
no 
yes 
no below 
under1 
no 
low 
large 
high 
low 
high 
low 
no 
no 
yes 
no below 
over1 
no 
high 
small 
low 
low 
low 
high 
no 
no 
no 
yes below 
under1 
no 
high 
small 
low 
high 
low 
low 
no 
no 
no 
yes above 
under1 
no 
low 
large 
low 
low 
high high 
no 
no 
no 
yes below 
under1 
yes 
low 
small 
high 
high 
low 
high 
no 
no 
ves 
no above 
under1 
no 
low 
larae 
hiah 
hiah 
hiah 
low 
Figure 2. 
Quantized Mutual Funds Data 
ITRULE rule output: Mutual Funds 
p(x/y) j(X;y) J(X;y) h(X;y) 
1 IF 
2 IF 
3 IF 
4 IF 
5 IF 
6 IF 
7 IF 
8 IF 
9 IF 
1 0 IF 
D D 
5yrRel>S&P 
Bull_perf 
Assets 
Bull_perf 
typeA 
Bull_perf 
typeGI 
Bull_perf 
typeG 
Assets 
above 
lHEN 
Bull_perf 
high 
0.97 
0.75 
0.235 
4.74 
low 
lHEN 
5yrRel>S&P 
below 
0.98 
0.41 
0.201 
4.31 
large 
lHEN 
Bull_perf 
high 
0.81 
0.28 
0.127 
2.02 
high 
lHEN 
5yrRel>S&P 
above 
0.40 
0.25 
0.127 
-1. 71 
yes 
lHEN 
typeG 
no 
0.04 
0.50 
0.123 
-3.87 
low 
lHEN 
Assets 
small 
0.18 
0.25 
0.121 
-1 .95 
yes 
lHEN 
typeG 
no 
0.05 
0.49 
0.109 
-3.74 
high 
lHEN 
Assets 
large 
0.72 
0.21 
0.109 
1.64 
yes 
lHEN 
typeA 
no 
0.97 
0.27 
0.108 
3.54 
small 
lHEN 
Bull pert 
low 
0.26 
0.19 
0.103 
-1 .57 
Figure 3. Top Ten Mutual Funds Rules 
nfo~atlo~ D D ~ ~ ~ Input laye<-llnearnni!, 
metric connection 
weights 
1 
I 
one unit per attribute 1 
1 
D D D D D D D D 
I 
Feedback connections 
weight= 1 
D 
output layer - sigmoid units 
Figure 4. Rule Network 
