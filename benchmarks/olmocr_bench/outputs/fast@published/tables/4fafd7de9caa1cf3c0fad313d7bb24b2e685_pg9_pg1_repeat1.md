The rational function ψs+2(−hA) is uniformly bounded and satisfies ψs+2(0) =
0 due to (15a). The second and third term of (16) are thus bounded as in the
previous theorem. For the term with ψs+1, we use the fact that due to (12)
and (15b)

ψs+1(−hA) = ψs+1(−hA) − ψs+1(0) = hA · ψs <sup>(1)</sup> +1 <sup>(−hA)</sup>

with ψs <sup>(1)</sup> +1 <sup>(0) = 0.</sup> <sup>Thus,</sup> <sup>we</sup> <sup>have</sup>

s <sup>(1)</sup> +1 <sup>(−hA)(hA�)1−β · AA�−1 ·</sup> <sup>A�βf (s)(tn).</sup>

h <sup>s+1</sup> ψs+1(−hA)f <sup>(s)</sup> (tn) = h <sup>s+1+β</sup> ψs <sup>(1)</sup>

With the help of Lemma 2, this term can be bounded in the desired way,
which concludes the proof. 2

Remark The restriction to β ≤ 1 in Theorem 3 was made just for simplicity.
If the source term has higher spatial regularity, and if further conditions of
the type (15) are fulfilled, then we can also show higher temporal order of
convergence. The additional conditions can be derived by expanding the defect
in (16) even further, and it can be shown as in Lemma 3 that they are implied
by the underlying quadrature rule being of higher order. In particular, full
(classical) order is achieved for sufficiently smooth source term with periodic
boundary conditions.

Example To illustrate the sharpness of the bounds in Theorem 3, we consider
the linear parabolic problem

<u>∂U</u>

∂t <sup>(x, t) −</sup> <sup><u>∂</u></sup> ∂x <sup>2U2</sup>

<u>∂U</u>

<sup>(x, t) =</sup>
∂x <sup>2</sup>

2 + x(1 − x) e <sup>t</sup> (17)

-

for x ∈ [0, 1] and t ∈ [0, 1], subject to homogeneous Dirichlet boundary conditions. For the initial value x(1 − x), the exact solution is U (x, t) = x(1 − x) e <sup>t</sup> .

We discretize this problem in space by standard finite differences, and in time
by the exponential 2-stage Gauss method, respectively. The numerically observed temporal orders of convergence in different norms are displayed in Table 1.

|H1|L1|L2|
|---|---|---|
|2.80|3.53|3.27|
|2.76|3.50|3.26|

200 2.75 3.50 3.25 3.00
Table 1
Numerically observed temporal orders of convergence in different norms for discretizations with N spatial degrees of freedom and h = 1/128.

The attainable value of β in Theorem 3 relies on the characterization of the
domains of fractional powers of elliptic operators. The source function in (17)

9
