(a)

(b)

(a)

(b)

Fig. 5. The network nodes are partitioned into cluster _c_ 1, _c_ 2 and _c_ 3. (a)
The nodes _{v_ 2 _, v_ 3 _, v_ 4 _, v_ 5 _}_ are the border nodes of cluster _c_ 1 after Step II of
Section III-B3b. (b) Node _v_ 1 replaces _v_ 2 and _v_ 3 as the border node.

**<u>Algorithm</u>** **<u>2:</u>** <u>Reduce</u> <u>Redundant</u> <u>Border</u> <u>Nodes</u>

**1** **for** _Each_ _cluster_ _ci_ **do**

**2** Set cluster weight as 1 _/_ ( _|bi ∪_ _βi|_ ).

**3** Calculate MVC on cluster-level topology.

**4** **if** _Border_ _node_ _in_ _non-VC_ _cluster_ **then**

**5** Change to the cluster-ID of neighbor VC cluster.

has at least a neighbor in _bi_ <sup>.</sup> <sup>To</sup> <sup>simplify</sup> <sup>the</sup> <sup>analysis,</sup> <sup>we</sup>

suppose there are not sink nodes at _b_ <sup>_m_</sup> _i_ or _δi_ <sup>_m_</sup> <sup>.</sup> <sup>The</sup> <sup>nodes</sup> <sup>in</sup>

_b_ <sup>_m_</sup> _i_ and _δi_ <sup>_m_</sup> are not in cluster-contained-subnets. Name Φ _i_ =

_b_ <sup>_m_</sup> _i_ <sup>_∪_</sup> <sup>_δ_</sup> _i_ <sup>_m_</sup> <sup>.</sup> <sup>Fig.</sup> <sup>5(a)</sup> <sup>illustrates</sup> <sup>the</sup> <sup>example</sup> <sup>Φ1</sup> <sup>of</sup> <sup>_c_</sup> <sup>1.</sup> <sup>Then</sup> <sup>we</sup>

calculate MVC on Φ _i_ as _λi_ . We use _λi_ as alternative border
nodes to _b_ <sup>_m_</sup> <sup>. Because each edge in Φ</sup> <sup>_i_</sup> <sup>has at least one endpoint</sup>

nodes to _b_ <sup>_m_</sup> _i_ <sup>. Because each edge in Φ</sup> <sup>_i_</sup> <sup>has at least one endpoint</sup>

in the MVC nodes _λi_, so monitoring _λi_ can capture all the
flows passing over Φ _i_ . The number of _λi_ is not necessarily
smaller than _b_ <sup>_m_</sup> <sup>.</sup> <sup>Therefore,</sup> <sup>we</sup> <sup>select</sup> <sup>Min</sup> <sup>_{|bm|, |λi|}_</sup> <sup>as</sup> <sup>the</sup>

Fig. 6. (a) The network nodes are partitioned into clusters with different
colors. (b) The clusters are abstracted into a cluster-level topology. The nodes
in solid blue are vertex cover clusters.

has at least a neighbor in _b_ <sup>_m_</sup>

<sup>_m_</sup> _i_ and _δi_ <sup>_m_</sup>

<sup>_m_</sup> _i_ or _δi_ <sup>_m_</sup>

<sup>_m_</sup> _i_ <sup>_∪_</sup> <sup>_δ_</sup> _i_ <sup>_m_</sup>

**6** Calculate MVC on _b_ <sup>_m_</sup> _i_ <sup>_∪_</sup> <sup>_δ_</sup> _i_ <sup>_m_</sup>
_i_ <sup>_m_</sup> as _λi_ .

**7** Select Min _{|b_ <sup>_m_</sup> _i_ <sup>_|, |λi|}_</sup> <sup>as</sup> <sup>the</sup> <sup>border</sup> <sup>nodes</sup> <sup>of</sup> <sup>_cm_</sup> _i_ <sup>.</sup>

_i_ <sup>.</sup>

smaller than _b_ <sup>_m_</sup> _i_ <sup>.</sup> <sup>Therefore,</sup> <sup>we</sup> <sup>select</sup> <sup>Min</sup> <sup>_{|bm_</sup> _i_ <sup>_|, |λi|}_</sup> <sup>as</sup> <sup>the</sup>

new border nodes of _c_ <sup>_m_</sup> <sup>. If</sup> <sup>_λi_</sup> <sup>are selected as the border nodes</sup>

<sup>_m_</sup> _i_ <sup>.</sup> <sup>Therefore,</sup> <sup>we</sup> <sup>select</sup> <sup>Min</sup> <sup>_{|bm_</sup> _i_

_c_ 2 are _{v_ 3 _, v_ 5 _, v_ 8 _, v_ 9 _}_, and the cluster border nodes between
_c_ 1 and _c_ 3 are _{v_ 2 _, v_ 3 _, v_ 4 _, v_ 6 _, v_ 7 _}_ . Secondly, the intersection
area between _c_ <sup>2</sup> <sup>and</sup> <sup>_c_</sup> <sup>3</sup> <sup>becomes</sup> <sup>cluster</sup> <sup>_c_</sup> <sup>1</sup> <sup>with</sup> <sup>border</sup> <sup>nodes</sup>

new border nodes of _c_ <sup>_m_</sup> _i_ <sup>. If</sup> <sup>_λi_</sup> <sup>are selected as the border nodes</sup>

of cluster _c_ <sup>_m_</sup> _i_ <sup>, the non-VC nodes in</sup> <sup>_b_</sup> _i_ <sup>_m_</sup> <sup>do not need to monitor</sup>

the flow, and their cluster-ID are set to the neighbor cluster.

<sup>_m_</sup> _i_ <sup>, the non-VC nodes in</sup> <sup>_b_</sup> _i_ <sup>_m_</sup>

area between _c_ <sup>2</sup> 1 <sup>and</sup> <sup>_c_</sup> <sup>3</sup> 1 <sup>becomes</sup> <sup>cluster</sup> <sup>_c_</sup> <sup>1</sup> <sup>with</sup> <sup>border</sup> <sup>nodes</sup>

_{v_ 2 _, v_ 3 _, v_ 4 _, v_ 5 _}_ . Although we select the minimum number of
border nodes for _c_ <sup>2</sup> <sup>and</sup> <sup>_c_</sup> <sup>3,</sup> <sup>_v_</sup> <sup>1</sup> <sup>can</sup> <sup>replace</sup> <sup>_v_</sup> <sup>2</sup> <sup>and</sup> <sup>_v_</sup> <sup>3</sup> <sup>as</sup> <sup>the</sup>

border nodes for _c_ <sup>2</sup> 1 <sup>and</sup> <sup>_c_</sup> <sup>3</sup> 1 <sup>,</sup> <sup>_v_</sup> <sup>1</sup> <sup>can</sup> <sup>replace</sup> <sup>_v_</sup> <sup>2</sup> <sup>and</sup> <sup>_v_</sup> <sup>3</sup> <sup>as</sup> <sup>the</sup>

border node of _c_ 1 as shown in Fig. 5(b) to further decrease the
total number of border nodes. We formalize the approach to
reduce redundant border nodes as follows. The main operation
flow is shown in Alg. 2.

(i) We reset the cluster-ID of all the border nodes selected
in Section III-B3b to a minimum number of clusters. We
convert it to the Minimum Vertex Cover (MVC) problem [12]
as follows. In the first place, we abstract the clusters into a
cluster-level topology as shown in Fig. 6, where each clusterlevel node represents a cluster. If there exists edges between
two clusters as in Fig. 6.(a), we connect the two cluster-level
nodes. Next, we set the weight of each node in the cluster-level
topology. The border nodes in cluster _ci_ are _bi_ after Alg. 1, and
we call all the other border nodes that have edge connections
with cluster _ci_ as _βi_ . The nodes set _bi_ _∪_ _βi_ represents the
maximum set of border nodes in _ci_ if re-categorizing the
cluster-ID of _βi_ . To concentrate more border nodes in fewer
clusters using MVC, we set weight value to each cluster. If the
number of all the possible border nodes _|bi ∪_ _βi|_ is high, we set
a low weight value to the cluster _ci_ . In the implementation, we
set the weight of cluster _ci_ to 1 _/_ ( _|bi ∪_ _βi|_ ). After that, we run
the MVC algorithm on the cluster-level topology. If a border
node belongs to a non-VC cluster, it changes its cluster-ID to
the neighbor VC cluster. To differentiate with the notations
before this step, _ci_ changes to _c_ <sup>_m_</sup> _i_ after re-categorizing the

before this step, _ci_ changes to _ci_ after re-categorizing the

border nodes, and _bi_ changes to _b_ <sup>_m_</sup> _i_ <sup>.</sup>

nodes, and _bi_ changes to _bi_ <sup>.</sup>

(ii) Name _δ_ <sup>_m_</sup> as the subset of _c_ <sup>_m_</sup>

_i_ <sup>, in which each node</sup>
_i_ <sup>_m_</sup> as the subset of _c_ <sup>_m_</sup> _i_

<sup>_m_</sup> _i_ <sup>_−_</sup> <sup>_b_</sup> _i_ <sup>_m_</sup>

_C._ _Protocol_ _for_ _Cluster_ _based_ _SD-WSN_

CluFlow makes the SDN controller estimate flow among
clusters by monitoring the flow at border nodes. The SDN
controller controls traffic flow by injecting cluster-level routing
rules to the border nodes. The management procedure of the
SDN controller and nodes in WSN is shown in Alg. 3.

There are at least two benefits of utilizing SDN control in
cluster-level routing. Firstly, compared with SDN management
for every node in WSN, CluFlow trades granularity of SDN
control for less communication load. Only cluster border
nodes communicate with the SDN controller. The number of
nodes that communicate with the SDN controller decreases.
Secondly, cluster-level routing and local routing are decoupled.
The nodes inside the clusters use only distributed local routing
and do not need to request flow table entries from the SDN
controller. The communication delay caused by requesting
flow table entries therefore decreases.

IV. EXPERIMENTAL SETUP AND RESULTS

In this section, we test and evaluate CluFlow in simulation
and a real deployed WSN.

_A._ _Benchmark_ _Approaches_

To evaluate the performance of CluFlow, three benchmark
approaches are implemented to calculate the communication
flow among clusters.
