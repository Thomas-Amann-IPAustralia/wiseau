The rational function y,42(—hA) is uniformly bounded and satisfies y,42(0) =
0 due to (15a). The second and third term of (16) are thus bounded as in the
previous theorem. For the term with 7,4, we use the fact that due to (12)
and (15b)

Wsit(-hA) = Ws4i(—hA) — to41(0) = hA- bo? (RA)

with ae, (0) = 0. Thus, we have

he 41(—RA) FO (ta) = Ret 8yO (—nA)(hA)*. AA! . AP FO (E,).

With the help of Lemma 2, this term can be bounded in the desired way,
which concludes the proof. O

Remark The restriction to G < 1 in Theorem 3 was made just for simplicity.
If the source term has higher spatial regularity, and if further conditions of
the type (15) are fulfilled, then we can also show higher temporal order of
convergence. The additional conditions can be derived by expanding the defect
in (16) even further, and it can be shown as in Lemma 3 that they are implied
by the underlying quadrature rule being of higher order. In particular, full
(classical) order is achieved for sufficiently smooth source term with periodic
boundary conditions.

Example To illustrate the sharpness of the bounds in Theorem 3, we consider
the linear parabolic problem

OU PU ;
ap (st) = Baa (at) = (2+2(1-2))e (17)

for x € [0,1] and t € [0, 1], subject to homogeneous Dirichlet boundary condi-
tions. For the initial value x(1—), the exact solution is U(x, t) = x(1—2) e’.

We discretize this problem in space by standard finite differences, and in time
by the exponential 2-stage Gauss method, respectively. The numerically ob-
served temporal orders of convergence in different norms are displayed in Ta-
ble 1.

At} ot L?

| N | \| |  |  | \| Le |
|---|---|---|---|---|
| 50 | \|] 2.80 | \| 3.53 | \| 3.27 | \| 3.00 |
| 100 | \|) 2.76 | \| 3.50 \| | 3.26 | \| 3.01 |
| 200 | \|} 2.75 | \| 3.50 | \| 3.25 | \| 3.00 |

Table 1

Numerically observed temporal orders of convergence in different norms for dis-
cretizations with N spatial degrees of freedom and h = 1/128.

The attainable value of 2 in Theorem 3 relies on the characterization of the
domains of fractional powers of elliptic operators. The source function in (17)
