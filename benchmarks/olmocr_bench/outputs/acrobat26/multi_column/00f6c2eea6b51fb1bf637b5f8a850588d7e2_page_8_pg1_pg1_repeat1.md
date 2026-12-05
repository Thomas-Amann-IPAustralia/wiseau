(IJACSA) International Journal of Advanced Computer Science and Applications, 
Vol. 14, No. 1, 2023 
3) Bimodal infonnation-based video features: The deep 
extracted features from visual video frames and audio 
modalities using the above-mentioned unimodality-based 
feature extraction methods are mid-fused at a concatenate 
layer. This produces a feature vector representation for the 
whole video, which is based on bimodal information. 
4) Temporal 
infonnation 
extraction-based 
attention 
mechanism: Most deepfake videos are generated based on 
synthesizing faces frame-by-frame, cloning voices, and 
synchronizing 
lips. 
They 
suffer 
from 
flickering 
and 
discontinuity of the face frames and lack of normal emotions, 
breathing, pauses, and the pace at which the target subject 
speaks among audio segments. As a result, the GRU-based 
attention mechanism is applied to the three levels of the 
extracted features independently; visual video frames, audio, 
and the whole video. This aims to capture the instructive 
temporal information that helps to differentiate real videos 
from fake ones. 
The GRU architecture is composed of two gates; update 
(upd) and reset (res), that modulate the information flow from 
the previous time step to the current step. At each time step t, 
the update gate decides the amount of previous information 
that should be retained, and the reset gate determines the 
amount of information that needs to be forgotten [53]. The 
GRU hidden state h at the time t is defined by the following 
formulae [ 54]: 
updt = s(wupctXt + Uupdht-1) 
(3) 
rest = S(WresXt + Uresht_1) 
(4) 
ht = tanh(Whxt + resto Uhht_1) 
(5) 
ht = (1 - updt) 0 ht + updt O ht-i (6) 
where x refers to the input, and Wand U represent the 
weight matrices. The symbol S(.) represents the sigmoid 
function, tanh(.) represents the Hyperbolic Tangent, o denotes 
the Hadamard product, and ht denotes the candidate hidden 
state. As can be seen in Fig. 4, a single GRU is applied to the 
above-mentioned feature representations on the three levels. It 
produced a matrix of hidden state vectors at each time step t, 
which represents the learned temporal information per visual 
video, audio, or the whole video. The hidden state vector is 
defined as follows: 
(7) 
The attention mechanism uses the weights to concentrate 
on the important features from the input sequence H. It is 
defined by the following equations [17, 55]: 
lit = tanh(Wht + b) ) 
(8) 
alphat = softmax(ut) 
ct = alphatht 
( 
V = Lt Ct 
(9) 
10) 
(11) 
where lit is a result of feeding a hidden vector ht into a 
single-layer Multi-Layer Perceptron (MLP) with the tanh 
activation function. W represents the weight matrix, and b 
refers to the bias term. The symbol alphat represents the 
normalized attention weights that are produced by applying the 
softmax layer to lit. vis a video representation that is formed 
by summing hidden vectors ht weighted by attention weights 
alphat. 
C. Classification 
After the instructive temporal features are produced from 
the GRU-based attention mechanism, a fully connected layer is 
used as an output layer with two classes. Softmax function is 
used to decide deepfake videos from real ones. The Softmax 
formula is defined as follows: 
eYi 
Softmax (ya = --y-
Ii e J 
(12) 
where Yi denotes the values resulting from the output layer 
neurons. 
D. Dataset 
The proposed method has been evaluated on the 
FakeA VCeleb multimodal videos 
dataset. 
This 
dataset 
consisted of 490 celebrity genuine videos that were selected 
from the VoxCeleb2 dataset based on various ethnic groups, 
gender, and age. Its genuine videos are face-centered and 
cropped. The fake videos of the FakeA VCeleb dataset were 
generated using DeepFaceLab, Faceswap, and FSGAN, while 
fake audios were generated using a real-time voice cloning tool 
(SV2TTS). Additionally, the Wav2Lip was applied to the 
deepfake videos to re-enact these videos based on the cloned 
audios. Thus, the FakeA VCeleb dataset had more realistic 
deepfakes. The FakeA VCeleb was divided into four groups; 
genuine visual videos with genuine audios, genuine visual 
videos with deepfake audios, deepfake visual videos with 
genuine audios, and deepfake visual videos with deepfake 
audios [4]. 
To evaluate the proposed method, 1215 genuine and 
deepfake videos of the FakeA VCeleb dataset are employed. 
These videos are divided into three subsets: training, 
validation, and testing. 
IV. 
EXPERIMENTAL RESULTS AND ANALYSIS 
The proposed deepfake video detection method is evaluated 
by the FakeA VCeleb dataset. Its performance is assessed using 
the following evaluation metrics [56]: 
precision= 
True_Positives 
(1 3) 
True Positives + False_Positives 
sensitivity= recall = 
True_Positives 
(14) 
True_Positives + False_N egatives 
F _ score = 2xprecisionxrecall 
(15) 
1 
precision+recall 
True_Positives+True_Negatives 
accuracy = True_Positives+ True_N egatives+ False_N egatives+ False_Positives 
(16) 
specificity = 
True_Negatives 
(17) 
True_N ega tives + False_Positives 
AUROC = J,1 sensitivity((l -
Specificity)-1(x))dx (1 8) 
o 
= p(X2 > X1) 
414 IP age 
www.ijacsa.thesai.org 
