# AGEA at Scale 
**Examining effect of approximate search on AGEA results, plus graph clustering on mouse brain gene expression atlases**

Final project for Data Mining, CSCI E-108 (Harvard Extension School, Fall 2026). The project measures what approximate nearest-neighbour search and compression cost on the Allen mouse-brain ISH atlas (the data behind AGEA), then applies selected indexes and graph clustering to the MERFISH whole-brain cell atlas.

> The agea library included was written with AI assistance under the author's direction, as disclosed in the report.

For full results and deeper background, see the full report `agea_at_scale_JosephRoss.pdf`.  Proposal submitted for class is also included under `108_proposal_JosephRoss.ipynb`

## Background

The Allen Institute's AGEA tool (Ng et al. 2009) examines gene expression correlation and clustering across a mouse brain atlas.  This allows researchers to explore the structure of the brain based on comparing gene expression in different regions. See an example here.

![Allen AGEA Seed Selector](explore/images/AGEA_DEMO.png)
Image credit: Allen Institute. https://mouse.brain-map.org/agea

The team accomplished this by precomputing an all-pairs correlation matrix across the 62 thousand brain voxels of ISH expression data. This approach does not scale to the data created by modern experiments where gene expression is measured on the individual cell level (not aggregated into voxels).  

I have attempted to use approximate nearest neighbor search, and graph based clustering algorithms learned in my data mining course to make the concept of the AGEA tool scale to modern expression data sets.  I then adapted the best performing options to run against the 3.7 million cell MERFISH whole-brain expression dataset.

To accomplish my tasks I built a testing harness that cleans and caches the dataset, stores exact neighbors for seeds used in testing, and scores indexes under a timing protocol. Indexes are scored using recall@k and nDCG against exact answers, plus a biological measure using Wu-Palmer to test similarity across brain region and cell type ontologies.

##### Main Finding

HNSW index returns nearly the exact neighbor results about 90 times faster than a flat search on the ISH data.  Product quantization compresses the data best out our of the options tested with 190-fold compression at recall@100 of 0.79 while maintaining biological scores.  Graph based clustering relied on Louvain after other scalable methods failed.  

![Chosen Indexes Compared](figures/report_chosen.png)

This still allows expression to be plotted similar to AGEA for the limited selection of neighbors returned by the index (this could of course be tuned for better rendering)

![Similarity rendering](figures/ish_seed_similarity_maps.png)

Moving these approaches to MERFISH saw a significant drop in accuracy.  I explored the causes of this drop and determined that it is likely the large amount of similar cells to the seed being compared, and minimal differences in expression between a massive amount of neighbors that make this difficult.  Clustering grouped cell types better than spatial baselines, but struggled with anatomy where context greater than an individual cell is required.
![MERFISH index results](figures/merfish_indexes.png)

> For concrete measures and deeper comparison, please see the full report at `agea_at_scale_JosephRoss.pdf`

##### Limits
- While averaged across several batches, timings were computed only once, on a personal macbook.
- Clustering cell type on MERFISH data is circular as the cell type labels were derived from this data.  I am using it as a measure of index performance rather than a biological finding.
- MERFISH indexes need about 8 GB of memory each

## Setup

Python 3.12.

**Download requirements and run test suite to ensure library code is working.**
```
python3.12 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m unittest discover -s tests -v
```

**Running the report**
- ISH data is loaded into the explore folder on the library startup.  Requires about 1 GB of storage.
- MERFISH data is not auto installed. Run `python -m agea.prepare_merfish` to download the expression matrix and metadata from the Allen Institute (almost 10 GB).  ISH sections can be run without this data if you don't want to run the more heavyweight operations.
- Run the notebook `agea_at_scale_JosephRoss.ipynb` to duplicate the results from the report.  Any other operations can be performed against the library as desired.


### Agea Library Layout
The benchmark harness under the path `agea/`.  Used in the report for reusable data cleaning and prep, plus builds and scoring of indexes.

| Module | What it holds |
|---|---|
| `config` | every setting: grid, cleaning rules, query count, timing protocol |
| `cache` | on-disk cache, stamped with the settings that produced each entry |
| `allen_api` | downloads from the Allen Institute |
| `atlas` | structure labels and the structure tree |
| `ish` | the ISH expression matrix |
| `cleaning` | which experiments and voxels are kept, with an attrition table |
| `representation` | unit-length search vectors (log, z-score, centring) and PCA |
| `queries` | the fixed query set |
| `timing` | one timing protocol for every index |
| `baseline` | exact search and the cached exact answers |
| `metrics` | recall, nDCG, MRR |
| `anatomy` | Wu-Palmer scoring of neighbour lists against atlas labels |
| `indexes` | search-index adapters (FAISS factory strings, KD-tree) |
| `harness` | `IndexSpec`, `Benchmark` and the results table |
| `workspace` | `IshWorkspace`: one entry point that builds and caches all of the above |
| `merfish`, `merfish_plots` | the same pipeline for MERFISH cells (`MerfishWorkspace`) |
| `clustering` | neighbour graphs, Ward, HDBSCAN, greedy modularity, Louvain, and cluster scoring |
| `tradeoff`, `plots` | recall / speed / memory comparisons and the report's figures |
| `progress` | `agea.show_progress()` switches progress lines on |
| `build` | `python -m agea.build` builds and checks every cached ISH artifact |

## Data and credits

No Allen Institute data is stored in this repository apart from one screenshot of the AGEA web application, `explore/images/AGEA_DEMO.png`. Image credit: Allen Institute. https://mouse.brain-map.org/agea

- **ISH expression data.** Allen Institute (2004). Allen Mouse Brain Atlas [dataset]. Available from mouse.brain-map.org. Lein, E.S. et al. (2007). Genome-wide atlas of gene expression in the adult mouse brain. Nature 445, 168-176. Used under the Allen Institute Terms of Use (https://alleninstitute.org/terms-of-use/).
- **AGEA.** Ng, L. et al. (2009). An anatomic gene expression atlas of the adult mouse brain. Nature Neuroscience 12, 356-362.
- **Structure labels.** Allen Institute for Brain Science (2011). Allen Reference Atlas – Mouse Brain [brain atlas]. Available from atlas.brain-map.org.
- **MERFISH.** Allen Brain Cell Atlas, dataset MERFISH-C57BL6J-638850, shared under CC BY-NC 4.0. Yao, Z. et al. (2023). A high-resolution transcriptomic and spatial atlas of cell types in the whole mouse brain. Nature 624, 317-332. Downloaded with `abc_atlas_access` (Allen Institute Software License).

The MIT licence in this repository covers the code. The report, figures and result tables are derived from Allen Institute data and are shared for non-commercial use under the terms above.
