DeepSAGE eQTL Mapping

Table 6. Number of detected cis-eQTLs in transcript-wise analysis of three harmonized RNA NGS datasets.

|  | Number of unique genes with | cis-eQTLs |
|---|---|---|
|  | Without principal component | With principal component |
|  | correction | correction |
| Montgomery et a/. (paired-end RNA-seq) | 94 | 145 |
| Pickrell et a/. (single-end RNA-seq) | 199 | 438 |
| NTR-NESDA transcript-wise (DeepSAGE) | 292 | 579 |
| Meta-analysis | 651 | 1,207 |

doi:10.1371/journal.pgen.1003594.t006

and environmental effects. As such, compensating for these non-
genetic effects would increase the power to detect czs-eQTL effects.
To mitigate the effects of non-genetic sources of variability, we first
logs transformed the data and centered and scaled each tag, and
subsequently applied PCA on the sample correlation matrix. We
then used the first PCs as covariates, and re-did the non-
parametric cis-eQTL mapping on the residual expression data
(using the procedure described by [6]).

## Validation of genotype-dependent alternative polyadenylation in RNA-seq datasets

The genomic coordinates of the 3’-UTR, obtained from Refseq
Genes, were split into two separate regions (distal and proximal 3’-
UTRs) according to the position of the DeepSAGE tags with opposite
directions, the position of LongSAGE tags from CGAP, and the
position of reported and predicted polyadenylation sites from
polyA_DB database. To calculate the coverage in proximal and distal
regions in RNA-seq datasets, we created a coverage histogram from
each .bam alignment file using coverageBed tool from BEDTools
package (version 2.17.0) [39]. Subsequently, a custom Python script
was used to convert the histogram in number of nucleotides mapped
per region, normalized by the length of the region. The ratio between
the number of counts in the proximal region and the distal region was
then calculated.

## qPCR validation of alternative polyadenylation

Expression of short and long variants of HPS] and IRF5 was
quantified by qRT-PCR, which was performed on a subset of
RNA samples used for the DeepSAGE sequencing. cDNA was
synthesized from 400 ng of total RNA using BioScript MMLV

Table 7. Trait-associated SNPs detected in the sequencing-based transcript-wise meta-analysis, but not detected in array-based
eQTL dataset of 1,469 peripheral blood samples.

| SNP name | Chr. | Transcript position (midpoint) | Cisregulated gene | Associated trait |
|---|---|---|---|---|
| 151052501 | 3 | 41963564 | ULK4 | Multiple myeloma |
| 18347685 | 3 | 141782879 | TFDP2 | Chronic kidney disease |
| 184580814 | 5 | 1081324 | SLCI2A7 | Hematological and biochemical traits |
| 184947339 | 6 | 28911984 | C6orf100 | Platelet aggregation |
| 182517532 | 6 | 31024818 | HCG22 | Hypothyroidism |
| 182844665 | 6 | 31024818 | HCG22 | Stevens-Johnson syndrome and toxic epidermal necrolysis (SJS-TEN) |
| 186457327 | 6 | 31024818 | HCG22 | Follicular lymphoma |
| 183130501 | 6 | 31324124 | HLA-B | Stevens-Johnson syndrome and toxic epidermal necrolysis (SJS-TEN) |
| 182858870 | 6 | 32434437 | HLA-DRB9 | Nodular sclerosis Hodgkin lymphoma |
| 153129889 | 6 | 32434437 | HLA-DRB9 | Multiple sclerosis |
| 183135388 | 6 | 32434437 | HLA-DRB9 | Multiple sclerosis |
| 18477515 | 6 | 32434437 | HLA-DRB9 | Inflammatory bowel disease |
| 189271100 | 6 | 32524134 | HLA-DRB6 | Systemic lupus erythematosus |
| 189273349 | 6 | 32632106 | HLA-DQB1 | Asthma |
| 183807989 | 7 | 116183034 | CAVI | PR interval |
| 1812680655 | 8 | 135604552 | ZFAT | Height |
| 154929923 | 11 | 8642408 | TRIM66 | Menarche (age at onset) |
| 1512785878 | 11 | 71161461 | RP11-660L16.2 | Vitamin D insufficiency |
| 1812580100 | 12 | 56436876 | RPS26 | Psoriasis |
| 154924410 | 15 | 40329664 | SRP14 | Ewing sarcoma |
| 187364180 | 22 | 42184613 | MEIT | Alzheimer's disease biomarkers |

doi:10.1371/journal.pgen.1003594.t007

PLOS Genetics | www.plosgenetics.org

12 June 2013 | Volume 9 | Issue 6 | e1003594
