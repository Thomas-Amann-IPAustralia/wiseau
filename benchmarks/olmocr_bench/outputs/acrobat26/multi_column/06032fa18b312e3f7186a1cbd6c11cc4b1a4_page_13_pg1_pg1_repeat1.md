Hierarchical and View-invariant Light Field Segmentation by Maximizing Entropy Rate on 4D Ray Graphs • 39:13 
·-
11 •1-
-\ •• 11• 
Fig. 18. Failure case illustration. First Row: we test our method in wide 
baseline cases of light field, segmentation tends to inconsistent due to 
large view point changes. Second Row: The visual results of the non-
Lambertian cases. Our method discovers correct object boundaries, 
but mistakenly separates objects due to incorrect depth matches. 
7 APPLICATIONS 
Segmentation is a starting point for many processes in image manip-
ulation and computer vision. In the following we highlight several 
applications of our light field segmentation method. 
7.1 
User-guided Object Segmentation. 
Like most 2D and video segmentation methods, our method seg-
ments the light field into regions of consistent appearance, but not 
into semantic objects. However with a simple user interface, we can 
can manually select multiple regions that comprise a single objec-
t. Examples of this user-guided object segmentation are shown in 
Fig. 19. 
7.2 
Light Field Flattening 
Image flattening refers to the suppression of texture detail while 
preserving strong scene edges and overall image structure. Here, we 
extend an existing 2D method [Bi et al. 2015] to 4D. Specifically, 
we take into consideration the L1 sparsity in spatial slices, angular 
patches as well as the 4D light field segmentation, and jointly mini-
mize the pixel variation and approximation error as detailed in the 
following. 
Spatial Term. fi is the Lab feature vector of pixel Pi. 
Ez = L L 
WijllL(i) - L(j)lli, 
(24) 
i 
p1 ENh(Pi) 
where Nh(Pi) is a spatial local h x h patch. Wij is the affinity 
between pixel Pi and pj. Here, we simply use Euclidean distance 
with a normalization function. 
Submission ID: 223. 2019-08-28 22:39. Page 13 of 1-15. 
Fig. 19. User guided object segmentation. Regions comprising a s-
ingle object are selected by a user. The regions themselves are not 
manually altered. 
Angular Term. We prefer a uniform intensity values over simple 
angular patches of the light field, and smooth exposure variation in 
different spatial slices. Similar to Eqn. 24, we formulate our angular 
flattening term as 
Ea= L L 
WiJIIL(i) - L(j)ll1, 
(25) 
i 
Pj EN a (p;) 
where N aPi is the angular patch that Pi lies in. 
Segmentation Term. The segmentation provides extra cues to in-
clude more pixels for avoiding the influence of shading, reflectance 
or noise. 
Data Fidelity Term. To avoid trivial solution, smoothed light field 
should be similar to original light field, which is formulated as, 
(27) 
where L ini is original light field data. The overall objective function 
is the sum of those terms, 
(28) 
where a, (3, 1 are weight parameters. 
Fig. 20 shows the results of the light field segmentation, where we 
then utilize the segmentation cue to remove fine details and preserve 
the main edges of the light field. 
In the example of Fig. 21, we visualize our light field segmentation, 
edge detection results and pencil sketching. We first utilize our light 
field segmentation for removing fine details of light field. Then, we 
apply conventional edge detection method [Dollar and Zitnick 2015] 
ACM Trans. Graph., Vol. 9, No. 4, Article 39. Publication date: March 2019. 
