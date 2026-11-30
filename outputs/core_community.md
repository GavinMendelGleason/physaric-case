# Core and community stability

The max-core is the set of nodes in the highest k-core. Community overlap is the
size-weighted best Jaccard match between the pre and post Louvain
partitions. `max_core_size`'s `value` is the Jaccard overlap of the core sets.

| Check | Before | After | Value |
|---|---:|---:|---:|
| max_core_size | 236.0000 | 137.0000 | 0.2862 |
| community_count | 30.0000 | 27.0000 | 0.1574 |
| modularity | 0.5592 | 0.5634 | nan |

Community detection is descriptive; modularity is not a proof of organization.
