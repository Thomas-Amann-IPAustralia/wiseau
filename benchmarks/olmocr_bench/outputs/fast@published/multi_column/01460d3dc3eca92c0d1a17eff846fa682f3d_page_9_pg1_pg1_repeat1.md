The load size of each packet is 64 bytes. The experiment lasts
for 600 seconds using CluFlow and each benchmark approach.

We count the number of cluster border nodes and the
communication cost, i.e., the number of sent and forwarded IP
packets in the border nodes. The results are shown in Fig. 11.
Compared with the benchmark approaches, CluFlow utilizes
the smallest number of border nodes and communication cost.

V. RELATED WORK

Most existing WSN structures utilize a distributed control
system. They are facing the same difficulties as traditional
wired networks. Existing WSN management does not provide
high-level abstraction. Dynamically changing control policy
in WSN becomes increasingly difficult as the scale of WSN
increases [6]. The research in [15] provides a solution to
utilize OpenFlow in wireless networks. It uses the OpenFlow
centralized controller for routing data traffic. SDN-WISE [16]
designs and implements a complete SDN system in a real
multi-hop wireless network. Its SDN components consist
of SDN controller, topology manager, protocol stacks, and
wireless motes. It provides a stateful solution and reduces
the amount of communication between nodes and SDN controllers. The research in [17] creates an SDN framework
for IoT systems based on SDN-WISE and Open Network
Operating System (ONOS) [18]. To connect IoT and SDN, it
extends the functionality of ONOS as the controller in WSN,
while the communication protocol relies on SDN-WISE. In
these frameworks, the SDN controller must rely on distributed
routing to setup control flow in the nodes that are several
hops away. To update flow table entries, the nodes and the
SDN controller have to exchange request and reply messages
over multiple hops periodically. This process causes much
communication delay and overhead in wireless networks.

Some researches focus on increasing the performance of
WSN, such as energy efficiency, task scheduling, routing,
etc., using SDN structure. SDN-ECCKN [19] proposes an
SDN-based energy management system for WSN. The system
reduces the total transmission time to increase the network
lifetime. [20] minimizes energy comsumption on sensors with
guaranteed quality-of-sensing in multi-task software defined
WSN. It utilizes a centralized SDN to formulate the minimumenergy sensor activation by jointly considering sensor activation and task mapping. The work in [21] presents an energyefficient routing algorithm based on the framework of software
defined WSN. To minimize the transmission distance and the
energy consumption of sensor nodes, the algorithm partitions
WSN into clusters and dynamically assigns tasks to the intracluster nodes by a cluster control node.

VI. CONCLUSION

We have presented a cluster-based SDN architecture CluFlow to manage communication flow in WSN, by controlling
and monitoring the incoming and outgoing flow of cluster
border nodes. CluFlow minimizes the number of border nodes
and the communication overhead used for SDN control. Based
on the simulations and the experiments in a real network, we
have demonstrated that CluFlow significantly decreases the
number of nodes and communication load needed by the SDN
controller to control and monitor cluster-level communication
flow compared with benchmark solutions.

REFERENCES

[1] B. A. A. Nunes, M. Mendonca, X.-N. Nguyen, K. Obraczka, and

T. Turletti, “A survey of software-defined networking: Past, present, and
future of programmable networks,” _IEEE_ _Communications_ _Surveys_ _&_
_Tutorials_, vol. 16, no. 3, pp. 1617–1634, 2014.

[2] I. T. Haque and N. Abu-Ghazaleh, “Wireless software defined net
working: A survey and taxonomy,” _IEEE_ _Communications_ _Surveys_ _&_
_Tutorials_, vol. 18, no. 4, pp. 2713–2737, 2016.

[3] H. Mostafaei and M. Menth, “Software-defined wireless sensor net
works: A survey,” _Journal_ _of_ _Network_ _and_ _Computer_ _Applications_, vol.
119, pp. 42–56, 2018.

[4] N. McKeown, T. Anderson, H. Balakrishnan, G. Parulkar, L. Peterson,

J. Rexford, S. Shenker, and J. Turner, “Openflow: enabling innovation
in campus networks,” _ACM SIGCOMM_, vol. 38, no. 2, pp. 69–74, 2008.

[5] F. Hu, Q. Hao, and K. Bao, “A survey on software-defined network

and openflow: From concept to implementation,” _IEEE Communications_
_Surveys_ _&_ _Tutorials_, vol. 16, no. 4, pp. 2181–2206, 2014.

[6] T. Luo, H.-P. Tan, and T. Q. Quek, “Sensor openflow: Enabling

software-defined wireless sensor networks,” _IEEE_ _Communications_ _let-_
_ters_, vol. 16, no. 11, pp. 1896–1899, 2012.

[7] R. Rahmani, H. Rahman, and T. Kanter, “On performance of logical
clustering of flow-sensors,” _International_ _Journal_ _of_ _Computer_ _Science_
_Issues_, vol. 10, no. 5, pp. 1–13, 2013.

[8] Y. Breitbart, C.-Y. Chan, M. Garofalakis, R. Rastogi, and A. Silber
schatz, “Efficiently monitoring bandwidth and latency in ip networks,”
in _INFOCOM_, vol. 2. IEEE, 2001, pp. 933–942.

[9] M. R. Garey and D. S. Johnson, _Computers_ _and_ _Intractability;_ _A_ _Guide_

_to_ _the_ _Theory_ _of_ _NP-Completeness_ . New York, NY, USA: W. H.
Freeman & Co., 1990.

[10] P. Sanders, C. Schulz, D. Strash, and R. Williger, “Distributed evo
lutionary k-way node separators,” in _Proceedings_ _of_ _the_ _Genetic_ _and_
_Evolutionary_ _Computation_ _Conference_ . ACM, 2017, pp. 345–352.

[11] Y. Boykov and V. Kolmogorov, “An experimental comparison of min
cut/max-flow algorithms for energy minimization in vision,” _IEEE_
_transactions on pattern analysis and machine intelligence_, vol. 26, no. 9,
pp. 1124–1137, 2004.

[12] G. Karakostas, “A better approximation ratio for the vertex cover

problem,” in _International_ _Colloquium_ _on_ _Automata,_ _Languages,_ _and_
_Programming_ . Springer, 2005, pp. 1043–1050.

[13] F. Aurenhammer, “Voronoi diagramsa survey of a fundamental geomet
ric data structure,” _ACM_ _Computing_ _Surveys_ _(CSUR)_, vol. 23, no. 3, pp.
345–405, 1991.

[14] T. Winter, P. Thubert, A. Brandt, T. Clausen, J. Hui, R. Kelsey, P. Levis,

K. Pister, R. Struik, and J. P. Vasseur, “Rpl: Ipv6 routing protocol for
low power and lossy networks.” ROLL Working Group, 2011.

[15] A. Detti, C. Pisa, S. Salsano, and N. Blefari-Melazzi, “Wireless mesh

software defined networks (wmsdn),” in _WiMob_ . IEEE, 2013, pp. 89–
95.

[16] L. Galluccio, S. Milardo, G. Morabito, and S. Palazzo, “Sdn-wise:

Design, prototyping and experimentation of a stateful sdn solution for
wireless sensor networks,” in _INFOCOM_ . IEEE, 2015, pp. 513–521.

[17] A.-C. G. Anadiotis, L. Galluccio, S. Milardo, G. Morabito, and

S. Palazzo, “Towards a software-defined network operating system for
the iot,” in _Internet_ _of_ _Things_ _(WF-IoT),_ _2015_ _IEEE_ _2nd_ _World_ _Forum_
_on_ . IEEE, 2015, pp. 579–584.

[18] P. Berde, M. Gerola, J. Hart, Y. Higuchi, M. Kobayashi, T. Koide,

B. Lantz, B. O’Connor, P. Radoslavov, W. Snow _et_ _al._, “Onos: towards
an open, distributed sdn os,” in _Proceedings_ _of_ _the_ _third_ _workshop_ _on_
_Hot_ _topics_ _in_ _software_ _defined_ _networking_ . ACM, 2014, pp. 1–6.

[19] Y. Wang, H. Chen, X. Wu, and L. Shu, “An energy-efficient sdn based

sleep scheduling algorithm for wsns,” _Journal of Network and Computer_
_Applications_, vol. 59, pp. 39–45, 2016.

[20] D. Zeng, P. Li, S. Guo, T. Miyazaki, J. Hu, and Y. Xiang, “Energy

minimization in multi-task software-defined sensor networks,” _IEEE_
_transactions_ _on_ _computers_, vol. 64, no. 11, pp. 3128–3139, 2015.

[21] W. Xiang, N. Wang, and Y. Zhou, “An energy-efficient routing algorithm

for software-defined wireless sensor networks,” _IEEE_ _Sensors_ _Journal_,
vol. 16, no. 20, pp. 7393–7400, 2016.
