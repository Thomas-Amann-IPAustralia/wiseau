(a) (b)

Fig. 5. The network nodes are partitioned into cluster ¢1, cg and c3. (a)
The nodes {v2, v3, va, us} are the border nodes of cluster ce after Step II of
Section III-B3b. (b) Node v1 replaces vg and vg as the border node.

Algorithm 2: Reduce Redundant Border Nodes
1 for Each cluster c; do
2 | Set cluster weight as 1/(|b; U £i\).
3 Calculate MVC on cluster-level topology.
4 if Border node in non-VC cluster then
5 |. Change to the cluster-ID of neighbor VC cluster.
6 Calculate MVC on 67" U6?" as Aj.
7 Select Min{|b?"|, |A;|} as the border nodes of c?”.

c2 are {v3, U5, Ug, v9}, and the cluster border nodes between
cy and cg are {v2, V3, 04, Ve, U7}. Secondly, the intersection
area between c? and c} becomes cluster c; with border nodes
{v2, 03, 04, U5}. Although we select the minimum number of
border nodes for cf and c?, v, can replace v2 and v3 as the
border node of ¢; as shown in Fig. 5(b) to further decrease the
total number of border nodes. We formalize the approach to
reduce redundant border nodes as follows. The main operation
flow is shown in Alg. 2.

(i) We reset the cluster-ID of all the border nodes selected
in Section IN-B3b to a minimum number of clusters. We
convert it to the Minimum Vertex Cover (MVC) problem [12]
as follows. In the first place, we abstract the clusters into a
cluster-level topology as shown in Fig. 6, where each cluster-
level node represents a cluster. If there exists edges between
two clusters as in Fig. 6.(a), we connect the two cluster-level
nodes. Next, we set the weight of each node in the cluster-level
topology. The border nodes in cluster c; are b; after Alg. 1, and
we call all the other border nodes that have edge connections
with cluster c; as (;. The nodes set 6b; U 8; represents the
maximum set of border nodes in c; if re-categorizing the
cluster-ID of 8;. To concentrate more border nodes in fewer
clusters using MVC, we set weight value to each cluster. If the
number of all the possible border nodes |b; U §;| is high, we set
a low weight value to the cluster c;. In the implementation, we
set the weight of cluster c; to 1/(|b; U 6;|). After that, we run
the MVC algorithm on the cluster-level topology. If a border
node belongs to a non-VC cluster, it changes its cluster-ID to
the neighbor VC cluster. To differentiate with the notations
before this step, c; changes to ci” after re-categorizing the
border nodes, and 6; changes to 67”.

(ii) Name 67" as the subset of c/ — b”’, in which each node
has at least a neighbor in 5?". To simplify the analysis, we
suppose there are not sink nodes at 67" or 6/". The nodes in
bY” and 67” are not in cluster-contained-subnets. Name ®; =
be’ Udi". Fig. 5(a) illustrates the example @; of c,. Then we
calculate MVC on ®; as A;. We use A; as alternative border
nodes to bi”. Because each edge in ®; has at least one endpoint
in the MVC nodes ;, so monitoring ; can capture all the
flows passing over ®;. The number of ; is not necessarily
smaller than 6)”. Therefore, we select Min{|b/”|, |A;|} as the
new border nodes of ci”. If A; are selected as the border nodes
of cluster c7”, the non-VC nodes in 6)” do not need to monitor
the flow, and their cluster-ID are set to the neighbor cluster.

(a) (b)

Fig. 6. (a) The network nodes are partitioned into clusters with different
colors. (b) The clusters are abstracted into a cluster-level topology. The nodes
in solid blue are vertex cover clusters.

# C. Protocol for Cluster based SD-WSN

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

## IV. EXPERIMENTAL SETUP AND RESULTS

In this section, we test and evaluate CluFlow in simulation
and a real deployed WSN.

### A. Benchmark Approaches

To evaluate the performance of CluFlow, three benchmark
approaches are implemented to calculate the communication
flow among clusters.
