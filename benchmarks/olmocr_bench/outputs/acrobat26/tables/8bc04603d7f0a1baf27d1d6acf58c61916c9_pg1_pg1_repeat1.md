A. Filter Intensities and their Respective Parameters 
In Section 4.1 we introduce abstract levels of intensities for each filter we apply to an image. We now map each intensity 
to actual parameters passed to editing libraries to achieve the given filter intensity. 
= 
0 :,e 
"' 
0 
i:i. 8 
0 u 
Distortion 
JPEG compression 
Defocus blur 
Motion blur 
Pixelate 
Gaussian noise 
Impulse noise 
Brightness 
Contrast 
Saturation 
Exposure 
Shadows 
Highlights 
Temperature 
Tint 
Vibrance 
Rotation 
Horizontal crop 
Vertical crop 
Left Diagonal crop 
Right Diagonal crop 
Image Ratio 
Intensity 
[0, ... +4, +5] 
[0, ... +4, +5] 
[0, ... +4, +5] 
[0, ... +4, +5] 
[0, ... +4, +5] 
[0, ... +4, +5] 
[-5, -4, ... , +4, +5] 
[-5, -4, ... , +4, +5] 
[-5, -4, ... , +4, +5] 
[-5, -4, ... , +4, +5] 
[-5, -4, ... , +2, +3] 
[-3, -2, ... , +4, +5] 
[-4, -3, ... , +4, +5] 
[-5, -4, ... , +4, +5] 
[-2, -1, ... , +3, +4] 
[-5, -4, ... , +4, +5] 
[-5, -4, ... , +4, +5] 
[-5, -4, ... , +4, +5] 
[-5, -4, ... , +4, +5] 
[-5, -4, ... , +4, +5] 
[-5, -4, ... , +4, +5] 
Actual Parameters 
The editing library accepts the technical intensities as is. 
[ - 1.0, -0.8, ... , 0.8, 1.0] 
[ - 1.0, -0.8, ... , 0.8, 1.0] 
[ - 1.0, -0.8, ... , 0.8, 1.0] 
[ -3.0, -2.4, ... , 2.4, 3.0] 
[-100, -60, -20, 20, 40, 50, 60, 80,100] 
[-100, -80, -60, -50, -40, -20, 20, 60,100] 
[2000, 3000, 5000, 6000, 6500, 7000, 8000, 10 000, 14 000, 18 000] 
[0. 75, 0.8, ... , 1.2,1.25] 
[0, 20, 25,40,60,80, 100] 
[10° 0, 8° 0, ... , 8° 0, 10° OJ 
We resize the image to 336px and then crop patches of size 224px from the 
resulting image. Intensity 0 is a centercrop, while a lintensityl == 5 results 
in a crop from the images' border. 
[stretch along y-axis 100 %, y80 %, ... , x80 %, stretch along x-axis 100 %] 
Table 3. Actual parameters and implementation specifics for each distortion and intensity level. Technical parameters are passed to 
imagenet-c [ ] and style parameters to darktable [ ] while compositional distortions are implemented by us. 
B. Dataset Content Analysis 
To show that the images of our dataset (Section 4.2) contain a large variety of contents, we apply a pretrained 
DenseNet121 [ ] for image classification and RetinaNet [ ] for object detection on our newly introduced dataset. We 
find that the images of our dataset spread across many different classes and contain a wide variety of objects and subjects. 
most common classes 
most common objects 
class 
count 
object 
count 
seashore 
3554 
person 
44301 
alp 
2568 
car 
3186 
lakeside 
2446 
cup 
2880 
fountain 
2265 
bird 
2788 
valley 
2011 
cell phone 
1749 
miniskirt 
1455 
boat 
1618 
gown 
1430 
dog 
1581 
bikini 
1176 
potted plant 
1580 
sloth_bear 
2 
refrigerator 
31 
affenpinscher 
2 
snowboard 
25 
patas 
skis 
23 
Seal yham_terrier 
hair dryer 
7 
Japanese_spaniel 
toaster 
7 
Table 4. Most commonly detected classes and objects in the images of our dataset. 
Full list: ht t ps: / / g i tlrnb. com/ J anpf / se 1 f- supervised-multi -task-aesthet i c-p:": et raining 
