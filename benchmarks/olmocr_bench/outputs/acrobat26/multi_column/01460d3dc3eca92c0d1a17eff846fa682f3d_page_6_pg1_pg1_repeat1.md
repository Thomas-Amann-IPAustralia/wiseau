(a) 
(b) 
Fig. 5. The network nodes are partitioned into cluster ci, c2 and c3. (a) 
The nodes { v2, v3, v4, v5} are the border nodes of cluster ci after Step II of 
Section lll-B3b. (b) Node v1 replaces v2 and v3 as the border node. 
Algorithm 2: Reduce Redundant Border Nodes 
1 for Each cluster c; do 
2 L Set cluster weight as 1 / ( I b; U ,8.; I). 
3 Calculate MVC on cluster-level topology. 
4 if Border node in non-VC cluster then 
s L Change to the cluster-ID of neighbor VC cluster. 
6 Calculate MVC on b'/' U 5I" as Ai-
7 Select Min { I b;-" I, I Ai I} as the border nodes of ct. 
c2 are { v3 , v5 , v8 , v9 }, and the cluster border nodes between 
c1 and c3 are { v2 , v3 , v4 , v6 , v7 }. Secondly, the intersection 
area between er and cf becomes cluster c1 with border nodes 
{ v2 , v3 , v4 , v5 }. Although we select the minimum number of 
border nodes for er and cf, V1 can replace V2 and V3 as the 
border node of c1 as shown in Fig. 5(b) to further decrease the 
total number of border nodes. We formalize the approach to 
reduce redundant border nodes as follows. The main operation 
flow is shown in Alg. 2. 
(i) We reset the cluster-ID of all the border nodes selected 
in Section III-B3b to a minimum number of clusters. We 
convert it to the Minimum Vertex Cover (MVC) problem [12] 
as follows. In the first place, we abstract the clusters into a 
cluster-level topology as shown in Fig. 6, where each cluster-
level node represents a cluster. If there exists edges between 
two clusters as in Fig. 6.(a), we connect the two cluster-level 
nodes. Next, we set the weight of each node in the cluster-level 
topology. The border nodes in cluster c; are b; after Alg. 1, and 
we call all the other border nodes that have edge connections 
with cluster c; as ,/Ji- The nodes set bi U ,8; represents the 
maximum set of border nodes in Ci if re-categorizing the 
cluster-ID of ,/Ji- To concentrate more border nodes in fewer 
clusters using MVC, we set weight value to each cluster. If the 
number of all the possible border nodes I b; U ,8; I is high, we set 
a low weight value to the cluster c;. In the implementation, we 
set the weight of cluster Ci to 1 / ( I b; U ,8.; I). After that, we run 
the MVC algorithm on the cluster-level topology. If a border 
node belongs to a non-VC cluster, it changes its cluster-ID to 
the neighbor VC cluster. To differentiate with the notations 
before this step, Ci changes to ct after re-categorizing the 
border nodes, and bi changes to b;-". 
(ii) Name 5I" as the subset of c7/' - b'/', in which each node 
(a) 
(b) 
Fig. 6. 
(a) The network nodes are partitioned into clusters with different 
colors. (b) The clusters are abstracted into a cluster-level topology. The nodes 
in solid blue are vertex cover clusters. 
has at least a neighbor in bt. To simplify the analysis, we 
suppose there are not sink nodes at bt or 6r'. The nodes in 
b'/' and 6;-'' are not in cluster-contained-subnets. Name if>.; = 
bt U 6r'. Fig. 5(a) illustrates the example if> 1 of c1 . Then we 
calculate MVC on if>i as Ai- We use A; as alternative border 
nodes to b;-". Because each edge in if>.; has at least one endpoint 
in the MVC nodes Ai, so monitoring Ai can capture all the 
flows passing over if>.;. The number of Ai is not necessarily 
smaller than b;-". Therefore, we select Min { I b;-" I, I Ai I} as the 
new border nodes of c;-". If Ai are selected as the border nodes 
of cluster c;-", the non-VC nodes in b";{' do not need to monitor 
the flow, and their cluster-ID are set to the neighbor cluster. 
C. Protocol for Cluster based SD-WSN 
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
A. Benchmark Approaches 
To evaluate the performance of CluFlow, three benchmark 
approaches are implemented to calculate the communication 
flow among clusters. 
