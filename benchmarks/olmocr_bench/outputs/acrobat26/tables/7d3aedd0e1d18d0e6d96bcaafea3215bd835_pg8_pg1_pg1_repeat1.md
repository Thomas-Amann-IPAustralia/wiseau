m 
~~~~~~NNmooo~~~ 
o~mmmmmmooNN~~~00~ 
I 
~N~~~©~oooooooooooom~ 
~~~~~~~~~~~~~~~~~ 
~~~~~~~~M~OOOOOOOOOOOOOO 
0000000000000000000000000000000000 
I 
I 
I 
I 
I 
I 
I 
I 
I 
I 
I 
I 
I 
I 
I 
I 
I 
~~~~~~~~~~~~~~~~~ 
0000000000000000000000000000000000 
0000000000000000000000000000000000 
I 
I 
I 
I 
I 
I 
I 
I 
I 
I 
I 
I 
I 
I 
I 
I 
I 
NNNNNNNNNooOOOOOOOOOOOOOO 
~~~~1711
1 
~N~~~©~ 
00 00 00 
N~ooooooooooooooooooo 
~~~moo~©~~~N~oo NNN 
I 
I 
I 
I 
I 
I 
I 
I 
I 
I 
I 
I IN~ N ~ 
to the quantizing level or dither noise 
would have to be added outside the 
passband. Fig 6 illustrates the signal-
to-noise ratio curve with external 
noise for the 10-m band and 40 dB of 
INA gain. Fig 5 shows the same curve 
without external noise and with INA 
gain of 60 dB. This much gain would 
not improve the sensitivity in the pres-
ence of external noise but would re-
duce blocking and IMD dynamic range 
by 20 dB. On the lower bands, 20 dB 
or lower INA gain is perfectly accept-
able given the higher external noise. 
Frequency Control 
Fig 7 illustrates the Analog Devices 
AD9854 quadrature DDS circuitry for 
driving the QSD/QSE. Quadrature lo-
cal-oscillator signals allow the elimi-
nation of the divide-by-four Johnson 
counter, described in Part 1, so that 
the DDS runs at the carrier frequency 
instead of its fourth harmonic. I have 
chosen to use the 200-MHz version of 
the part to minimize heat dissipation, 
and because it easily meets my fre-
quency coverage requirements of dc-
60 MHz. The DDS outputs are con-
nected to seventh-order elliptical 
low-pass filters that also provide a de 
reference for the high-speed compara-
tors. The AD9854 may be controlled 
either through a SPI port or a paral-
lel interface. There are timing issues 
in SPI mode that require special care 
in programming. Analog Devices have 
developed a protocol that allows the 
chip to be put into external I/0 update 
mode to work around the serial 
About Intel Performance 
Primitives 
Many readers have inquired about 
Intel's replacement of its Signal Pro-
cessing Library (SPL) with the Intel 
Performance Primatives (IPP). The 
SPL was a free distribution, but the 
Intel Web site states that IPP re-
quires payment of a $199 fee after a 
30 day evaluation period. A fully 
functional trial version of IPP may be 
downloaded from the Intel site at 
www. i nte I .com/software/prod-
ucts/global/eval.htm. The author 
has confirmed with Intel Product 
Management that no license fee is 
required for amateur experimenta-
tion using IPP, and there is no limit 
on the evaluation period for such 
use. Intel actually encourages this 
type of experimental use. Payment of 
the license fee is required if and only 
if there is a commercial distribution of 
the DLL code.-Gerald Youngblood 
q~ Mar/Apr 2003 27 
