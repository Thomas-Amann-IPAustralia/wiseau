Hierarchical and View-invariant Light Field Segmentation by Maximizing Entropy Rate on 4D Ray Graphs - 39:13

Fig. 18. Failure case illustration. First Row: we test our method in wide
baseline cases of light field, segmentation tends to inconsistent due to
large view point changes. Second Row: The visual results of the nonLambertian cases. Our method discovers correct object boundaries,
but mistakenly separates objects due to incorrect depth matches.

7 APPLICATIONS

Segmentation is a starting point for many processes in image manipulation and computer vision. In the following we highlight several
applications of our light field segmentation method.

7.1 User-guided Object Segmentation.

Like most 2D and video segmentation methods, our method segments the light field into regions of consistent appearance, but not
into semantic objects. However with a simple user interface, we can
can manually select multiple regions that comprise a single object. Examples of this user-guided object segmentation are shown in
Fig. 19.

7.2 Light Field Flattening

Image flattening refers to the suppression of texture detail while
preserving strong scene edges and overall image structure. Here, we
extend an existing 2D method [Bi et al. 2015] to 4D. Specifically,
we take into consideration the _L_ 1 sparsity in spatial slices, angular
patches as well as the 4D light field segmentation, and jointly minimize the pixel variation and approximation error as detailed in the
following.

_Spatial Term._ **f** _i_ is the _Lab_ feature vector of pixel _pi_ .

Fig. 19. User guided object segmentation. Regions comprising a single object are selected by a user. The regions themselves are not
manually altered.

_Angular Term._ We prefer a uniform intensity values over simple
angular patches of the light field, and smooth exposure variation in
different spatial slices. Similar to Eqn. 24, we formulate our angular
flattening term as

_pj_ _∈Na_ ( _pi_ )

_Ea_ =

_i_

_wij∥L_ ( _i_ ) _−_ _L_ ( _j_ ) _∥_ 1 _,_ (25)

where _Napi_ is the angular patch that _pi_ lies in.

_Segmentation Term._ The segmentation provides extra cues to include more pixels for avoiding the influence of shading, reflectance
or noise.

_pj_ _∈sk_

_Es_ =

_pi∈sk_

_wij∥L_ ( _i_ ) _−_ _L_ ( _j_ ) _∥_ 1 _,_ (26)

_Data Fidelity Term._ To avoid trivial solution, smoothed light field
should be similar to original light field, which is formulated as,

_Ed_ =

_i_

_∥L_ ( _i_ ) _−_ _L_ <sup>_ini_</sup> ( _i_ ) _∥_ 2 _,_ (27)

_pj_ _∈Nh_ ( _pi_ )

where _L_ <sup>_ini_</sup> is original light field data. The overall objective function
is the sum of those terms,

_E_ = _Ed_ + _αEl_ + _βEa_ + _γEs,_ (28)

where _α_, _β_, _γ_ are weight parameters.

Fig. 20 shows the results of the light field segmentation, where we
then utilize the segmentation cue to remove fine details and preserve
the main edges of the light field.

In the example of Fig. 21, we visualize our light field segmentation,
edge detection results and pencil sketching. We first utilize our light
field segmentation for removing fine details of light field. Then, we
apply conventional edge detection method [Dollar and Zitnick 2015]´

_El_ =

_i_

_wij∥L_ ( _i_ ) _−_ _L_ ( _j_ ) _∥_ 1 _,_ (24)

where _Nh_ ( _pi_ ) is a spatial local _h_ _×_ _h_ patch. _wij_ is the affinity
between pixel _pi_ and _pj_ . Here, we simply use Euclidean distance
with a normalization function.

Submission ID: 223. 2019-08-28 22:39. Page 13 of 1–15. ACM Trans. Graph., Vol. 9, No. 4, Article 39. Publication date: March 2019.
