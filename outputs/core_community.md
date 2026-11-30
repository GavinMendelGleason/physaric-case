# Core and community stability

The max-core is the set of nodes in the highest k-core. Community overlap is the
size-weighted best Jaccard match between the pre and post Louvain partitions.
`max_core_size`'s `value` is the Jaccard overlap of the core sets. The 2000 row is
a calendar placebo.

| Year | Check | Before | After | Value |
|---:|---|---:|---:|---:|
| 2000 | max_core_size | 186.0000 | 58.0000 | 0.2020 |
| 2000 | community_count | 19.0000 | 21.0000 | 0.1712 |
| 2000 | modularity | 0.5665 | 0.5886 | nan |
| 2001 | max_core_size | 236.0000 | 137.0000 | 0.2862 |
| 2001 | community_count | 30.0000 | 27.0000 | 0.1574 |
| 2001 | modularity | 0.5592 | 0.5634 | nan |

Community detection is descriptive; modularity is not a proof of organization.
