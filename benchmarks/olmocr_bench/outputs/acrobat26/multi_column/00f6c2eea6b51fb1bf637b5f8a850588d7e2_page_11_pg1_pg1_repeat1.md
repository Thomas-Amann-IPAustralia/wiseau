10000)& 
80.00% 
60.00% 
4000¾ 
20.00% 
0.00% 
Training Loss and Accuracy 
\ 
-Tram_loss 
-Test_loss 
-
Tram_acc ----------
-
Test ace ----------
1~ 
20 
Epoch Number 
(a) First level (visual video) 
(IJACSA) International Journal of Advanced Computer Science and Applications, 
Vol. 14, No. 1, 2023 
Training Loss and Accuracy 
Training Loss and Accuracy 
~ 
-Tram_loss 
-Test_loss 
\ 
-
"""-'"' ~ 
-Test_loss 
-Tram_acc 
-Tram_acc 
-
Test ace -----------
-Test_acc---
10 
1~ 
lU 
l~ 
Epoch Number 
Epoch Number 
(b) Second level (audio) 
(c) Third level (whole multimodal video) 
Fig. 7. 
The accuracy and loss curves of the proposed deepfake video detection method on training and validation sets. 
Dccpfakc--
Genuine - -
Actual labels 
(a) First level (visual video) 
Dccpfakc--
Gcnuinc - -
Actual labels 
(b) Second level (audio) 
Dccpfakc--
Gcnuinc - -
Actual labels 
(c) Third level (whole multimodal video) 
Fig. 8. 
The confusion matrix visualization of the proposed deepfake video detection method. 
AUROC=0.9841 
,.,+--------------~ 
0.00 
!-Specificity 
(a) First level (visual video) 
~ 0.6 i 
Vl 
0.4 
AUROC=0.9762 
,.,+---------------~ 
0.00 
0.50 
I-Specificity 
(b) Second level (audio) 
,.,+---------------~ 
0.00 
(c) Third level (\vholc multimodt1! video) 
Fig. 9. 
The ROC curve and the AUROC curve of the proposed deepfake video detection method performance. 
Precision 
F-scorc 
■Exper1mentl(Theproposedmethodforthef1rstle\fel,v1sualv1deos) 
■VGG16 [60] 
■Xcept1onl7] 
(a) First level (visual video) 
10000'11: 
80.00'ic 
60.00% 
4000'X. 
20.00o/c 
o.oos-r ~l~~l 
Preos1on 
Recall 
Heare 
■Experiment! (The proposed method for the second level; audio) 
■Mel-frequencycepstru11 (MFC)+VGG16 [5D] 
■MFC+Xcept1on[60] 
CQT+Mob1IeNet[14J 
(b) Second level (audio) 
10000% 
8000% 
6000¾ 
4000% 
2000% 
000¾ 
Prec1s1on 
Recall 
F-score 
Spec1f1c1ty 
■ Experiment 3 (The proposed method for the third level: whole mult1modal video) 
■EnsembleSoft/hardvotmgbasedVGG16 [60] 
■TwoCNNblocks(onepNmodal1tyl·60' 
Xcept1on[7] 
(c) Third level (whole multimodal video) 
Fig. 10. The evaluation metrics of the proposed deepfake video detection method compared to recent state-of-the-art methods on the FakeAVCeleb dataset. 
V. 
CONCLUSION AND FUTURE WORK 
A newly smart system for detecting video deepfakes has 
been presented. Two methods were proposed to extract features 
from visual video frames and audio modalities, respectively. 
These methods produced useful spatial information for visual 
video and valuable time-frequency information for audio, 
which improved the performance of the deepfake detection 
method. In addition, the feature representations of both 
modalities were passed into a mid-layer to produce an 
informative bimodal representation per video. It proved that 
using bimodal information boosts learning during training 
compared to the method that ignores intercorrelation between 
modalities. The GRU-based attention mechanism was then 
applied to the different feature representations to extract the 
most significant temporal information and detect the 
4171Page 
www .ij acsa. thesai.org 
