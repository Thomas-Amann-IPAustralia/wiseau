5 Evaluation

Both qualitative and quantitative evaluation of the

integration of surface text-based and knowledge
based metho ds for Q/A is imp osed. Quantitatively,

Table 3 summarizes the scores obtained when only

shallow metho ds were employed, in contrast with

the results when knowledge-based metho ds were in
tegrated. We have separately measured the e�ect

of the integration of the knowledge-based metho ds

at question pro cessing and answer pro cessing level.

We have also evaluated the precision of the sys
tem when b oth integrations were implemented. The

results were the �rst �ve answers returned within

250 bytes of text, when approximatively half mil
lion TREC do cuments are mined. We have used the

200 questions from TREC-8, and the correct answers

provided by NIST. The p erformance was measured

b oth with the NIST scoring metho d employed in the

TREC-8 and by simply assigning a score of 1 for the

question having a correct answer, regardless of its

p osition.

Percentage of NIST score

correct answers

in top 5 returns

Text-surface-based 77.7% 64.5%

Know ledge-based 83.2% 71.5%

Question Processing

(only)

Text-surface-based 77.7% 73%

only with Answer

Justi�cation

Know ledge-based 89.5% 84.75%

Question Processing

with Answer

Justi�cation

Table 3: Accuracy p erformance

When using the NIST scoring metho d to eval
uate an individual answer, we used only six

values:(1; :5; :33; :25; :2; 0), representing the score the

answer's question obtains. If the �rst answer is cor
rect, it obtains a score of 1, if the second one is cor
rect, it is scored with :5, if the third one is correct,

the score b ecomes :33, if the fourth is correct, the

score is :25 and if the �fth one is correct, the score

is :2. Otherwise, it is scored with 0. No credit is

given if multiple answers are correct. Table 3 shows

that b oth knowledge-based metho ds enhanced the

precision, regardless of the scoring metho d.

To further evaluate the contribution of the justi
�cation option, we evaluated separately the preci
sion of the prover for those questions for which the

surface-text-based metho ds of our system, when op
erating alone, cannot �nd correct answers. We had

45 TREC-8 questions for which the evaluation of the

prover was p erformed. Table 4 summarizes the ac
curacy of the prover.

Proven Proven Precision

correct incorrect

Incorrect answers 3 210 98.5%

(no knowledge)

Correct answers 127 5 96.2%

(KB-based)

Incorrect answers 4 38 90.04%

(KB-based)

Table 4: Prover p erformance

Qualitatively, we �nd that the integration of

knowledge-based metho ds is very b ene�cial. Table 2

illustrates the correct answer obtained with these

metho ds, in contrast to the incorrect answer pro
vided when only the shallow techniques are applied.

6 Conclusions

We b elieve that the p erformance of a Q/A system

dep ends on the knowledge sources it employs. In

this pap er we have presented the e�ect of the in
tegration of knowledge derived from question tax
onomies and pro duced by answer justi�cations on

the Q/A precision. Our knowledge-based metho ds

are lightweight, since we do not generate precise se
mantic representations of questions or answers, but

mere approximations determined by syntactic de
p endencies. Furthermore, our prover op erates on

very simple logical representations, in which syntac
tic and semantic ambiguities are completely ignored.

Nevertheless, we have shown that these approxima
tions are functional, since we implemented a prover

that justi�es answers with high precision. Similarly,

our knowledge-based question pro cessing is a mere

combination of word class information and syntactic

dep endencies.

References

Michael Collins. A New Statistical Parser Based on Bigram

Lexical Dep endencies. In Proceedings of the 34st Annual

Meeting of the Association for Computational Linguistics,

ACL-96, pages 184{191, 1996.

Christiane Fellbaum (Ed). WordNet - An Electronic Lexical

Database. MIT Press, 1998.

Jerry R. Hobbs. Discourse and Inference. Unpublished

manuscript, 1986.

Jerry R. Hobbs. Overview of the TACITUS Pro ject. In Com
putational Linguistics, 12:(3), 1986.

Jerry Hobbs, Mark Stickel, Doug App elt, and Paul Mar
tin. Interpretation as ab duction. Arti�cial Intel ligence, 63,

pages 69{142, 1993.

Wendy Lehnert. The pro cessing of question answering.

Lawrence Erlbaum Publishers, 1978.

Dan Moldovan, Sanda Harabagiu, Marius Pa�sca, Rada Mi
halcea, Richard Go  - drum, Roxana G^�rju and Vasile Rus.

Lasso: a to ol for sur�ng the answer net. In Proceedings of

TREC-8, 1999.

Ellen Rilo� and Rosie Jones. Learning Dictionaries for Infor
mation Extraction by Multi-Level Bo otstrapping. In Pro
ceedings of the 16th National Conference on Arti�cial In
tel ligence, AAAI-99, 1999.
