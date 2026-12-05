member of New Right political party from Germany
|
R N
9 ° | x Ox X classifier: N
; :
| © classifier: R
|
«4 _ >
-0.10 0.048 0.013. | 0.014 ~—-0.029 4.0.10
0 0.025

Figure 2:
Continuous ranking of differential profiles (cf Section 4.1). Position on the scale indicates the
ranking score as given in Equation (3), based on optimal parameters k=4 and @=5. The marked data point
is assigned different categories by ranking and classification models (cf discussion in Section 4.2.2).

|  |  | Lexical |  |  | Emotion |  |  | Pattern |  |
|---|---|---|---|---|---|---|---|---|---|
|  |  | Features |  |  | Features |  |  | Features |  |
|  | Pp | R | Fy | P | R | F, | P | R | F, |
| discrete decoding snbalanced (ut as) | 0-79 | 0.85 | 0.81 | 0.38 | 0.62 | 047 | 1.00 | 0.08 | 0.14 |
| discrete decoding balanced (KelOe2=10) | 0:30 | 0.62 | 0.70 | 0.20 | 0.38 | 0.26 | 0.00 | 0.00 | 0.00 |
| discrete decoding balanced (k=1, £=1) | 0.69 | 0.69 | 069 | 048 | 0.85 | 061 | 063 | 038 | 048 |

Table 2: Results of analyzing the impact of individual feature groups in the ranking model when being
used in isolation (on test set)

First, higher degrees of emotion in language use
are clearly associated with category R profiles.
Individual emotions most strongly associated
with one of the categories are surprise, trust and
disgust (for right-wing extremists), and love and
sadness (for non-extremist users). Second, the
most highly weighted pattern features for category
R are GEGEN _Masseneinwanderung (mass
immigration’), UNSER-Politiker ( politicians’),
UNSER Fahne (banner’), GEGEN_Syrien
(Syria?) and GEGEN_Merkel, whereas
UNSER Land (country’), © GEGEN Rechts
(Right-wing’), GEGEN-_Gebietsreform (‘territo-
rial reform’), PRO_Aufklérung ( information’)
and UNSER_Jugendkandidat*innen (youth
contestants’) are the most indicative patterns of
category N.

## 5 Conclusions and Outlook

In this paper, we have presented a ranking model
to identify Twitter profiles which display traits or
attitudes of right-wing extremism. Our work is
motivated by the goal of supporting human experts
in their monitoring activities which are currently
carried out purely manually.

Similarly to standard nearest-neighbour classifi-
cation approaches, the model is based on estimat-
ing the relative proximity of an unseen profile to
a limited number of manually annotated groups
of seed profiles in high-dimensional vector space.
We apply this model in the two settings of dis-
crete decoding and continuous ranking. Our evalu-
ation shows a significant advantage of the ranking
model over a binary classification approach (Har-
tung et al., 2017). At the same time, the ranking
model is found to deliver plausible predictions for
a sample of borderline cases which specifically ad-
dress actors from New Right political movements
in Germany, whose categorization as right-wing ex-
tremists is currently debated in the social sciences
(cf. Zick et al., 2016).

The latter finding clearly deserves a more thor-
ough investigation based on a larger sample of
cases, which we would like to address in future
work. Additionally, we aim at developing this
method further into a learning-to-rank approach
in order to enable the comparison of profiles based
on weighted properties. Finally, we propose the
development of features that are based on deeper
methods of natural language analysis in order to
be able to address more fine-grained aspects in the
conceptualization of right-wing extremism.
