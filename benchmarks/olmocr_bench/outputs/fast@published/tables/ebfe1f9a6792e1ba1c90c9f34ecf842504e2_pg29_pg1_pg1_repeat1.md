29

application sets respectively. In particular, employing a reduced set of templates for

template selection leads to an average area reduction of over 27%.

Finally, Table 3 reports on the efficiency that is obtained when the reduced set of

templates and the full set of templates are used for template selection. The efficiency

is calculated as shown in (8), where _ESCS_ is the Effective Software Cycle Savings

which accounts for the hardware execution delay of the custom instructions _pi_

( _TC(pi)_ ), where _i_ = 1, …, _n_, and is calculated as shown in (9). _TC(pi)_ is obtained by

calculating the number of clusters in the critical path of the custom instructions. For

example, _TC_ of the custom instruction in Figure 4(a) is 2. Note that we have assumed

that the delay of each cluster is equivalent to two software clock cycle executions.

This is a reasonable assumption as the FPGA logic can generally execute at a

significantly higher clock frequency than a commercially available soft processor core

which is implemented on the same fabric [55].

_<u>ESCS</u>_
_Efficiency_ = _ARFUK_ (8)

_n_

# ∑

= _F_ ( _p_ ) × ( _T_ ( _p_ ) - 2 ⋅

_ESCS_ = _F_ ( _pi_ ) × ( _TSW_ ( _pi_ ) - 2 ⋅ _TC_ ( _pi_

_i_ =

_i_

_F_ ( _pi_ ) × ( _TSW_ ( _pi_ ) - 2 ⋅ _TC_ ( _pi_ )) (9)

1

|Domain|Reduced Templates<br>ESCS Area Efficiency|Full Templates<br>ESCS Area Efficiency|
|---|---|---|
|Automotive-<br>Industrial<br>Image<br>Network<br>Security<br>Telecomm<br>Generic|14664576<br>45182539.6<br>0.325<br>1538018<br>364687641.1<br>0.004<br>102859967<br>64546485.15<br>1.594<br>19207719<br>142002267.3<br>0.135<br>5823638<br>41955215.34<br>0.139<br>146359636<br>635782878.68<br>0.230|14814576<br>64546485.15<br>0.230<br>1559449<br>416324829.2<br>0.004<br>129603704<br>80683106.43<br>1.606<br>22467162<br>264640589.1<br>0.085<br>6873517<br>71001133.66<br>0.097<br>176180091<br>761648524.7<br>0.231|

Table 3: Comparing the efficiency when reduced set and full set of templates are used

for template selection

It can be observed in Table 3 that the efficiency of the proposed method is higher than

the case when the full set of templates is used in a number of application domains

(with comparable results in the remaining domains). In particular, the average

efficiency gain when a reduced set of templates is used is over 25%.
