(IJACSA) International Journal of Advanced Computer Science and Applications,

Training Loss and Accuracy Training Loss and Accuracy Training Loss and Accuracy

Vol. 14, No. 1, 2023

° e
o cy

Loss/ Accuracy
>
2

\

0.2- — Train_toss ODO

— Test_loss
— Train_ace

Le le
0.8 - os
= =
SB oe- Boe
g g
< 4
Bos- | Boa
g g
8 &
.
o2. —— Tram_loss 0?- —— Train_loss
— Test_loss — Test_loss
— Tram_ace — Train_ace
oc. TT Testace coo0- — Test_ace
é 5 10 1s 20 2s 0 Q 5 ao

Epoch Number

(a) First level (visual video)

Epoch Number

(b) Second level (audio)

_ — Test_ace SSS

zo 2b 0 3 10 1 20
Epoch Number

(c) Third level (whole multimodal video)

Fig. 7. The accuracy and loss curves of the proposed deepfake video detection method on training and validation sets.

Ea a 4
3 3 z TPH 125
= Deepfake xcs Deepfake = Decpfake TP= 125
i=] i=] S
& 2 2
3 3 3
é Genuine & Genuine TN= 100 & Genuine
Actual labels Actual labels Actual labels
(a) First level (visual video) (b) Second level (audio) (c) Third level (whole multimodal video)
Fig. 8. The confusion matrix visualization of the proposed deepfake video detection method.
10 10 10 OT
o8 o8 os
QB 06 2 O6 2 0.6
g = :
z 3 2
5 oa HB 04 % 04
O2 O2 O2
AUROC=0.9845 AUROC=0.9762 AUIROC = 0.9721
oo 00 0.0
0.00 025 050 O75 1.00 0.00 0.25 0.50 O75 1.00 0.00 0.25 0.50 0.75 1.00
1-Specificity 1-Specificity 1. specificity
(a) First level (visual video) {b) Sccond level (audio) ({c) Third level (whole multimodal video)
Fig.9. The ROC curve and the AUROC curve of the proposed deepfake video detection method performance.
100.00% 100.00% 100.00
20.00% 80.00% 80.00%
60.00% 60.00%
60.00%
40.00% 40.00%
40.00%
20.00% 20.00%
20.00% 0.00% 0.00%
0.00% Precision Recall F-score Precision Recall F-score Specificity
Precision Recall Fescore

Experiment 1 (The proposed method far the second level; audio)

Experiment 1 {The proposed method for the first level; visual videos}
mVGG16 [60] 1 MFC+ Xception [60]
= Xception [7] COT + MobileNet [14]

(a) First level (visual video)

mi Mel-frequency cepstrum (MFC]+ VGG16 [60]

(b) Second Ievel (audio)

Experiment 3 (The proposed method for the third level: whole multimodal video)
m Ensemble Soft/ hard voting based VGG16 [60]
Two CNN blocks (one per modality} '60°

Xception [7]

(c) Third level (whole multimodal video)

Fig. 10. The evaluation metrics of the proposed deepfake video detection method compared to recent state-of-the-art methods on the FakeA VCeleb dataset.

V. CONCLUSION AND FUTURE WORK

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

417|Page

www.ijacsa.thesai.org
