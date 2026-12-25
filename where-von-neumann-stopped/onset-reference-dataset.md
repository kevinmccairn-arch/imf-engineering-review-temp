# Onset Reference Dataset — companion review

[WVN review](README.md) · [Reproduction code](check_onset.py) · [Onset source at 98b3912](https://github.com/Stratum-Research-Group/onset-reference-dataset/blob/98b39125dd7db84ece0e8e72a28f03d48f45ad36/README.md) · [Published records](https://github.com/Stratum-Research-Group/onset-reference-dataset/releases/tag/records-20261221-2017)

**Use the existing census release as the reference for WVN's highway results.** My initial recommendation to publish a standalone dataset overlooked this repository. The next useful change is to link the paper's tables to the exact release, family, convention and analysis command. The sampled 6×6 records still live in [WVN's packs](https://github.com/Stratum-Research-Group/where-von-neumann-stopped/tree/f456c428f229c00f4e993c365936d70a950e2fd3/data/k6_100M_compressed). The companion publishes their summary and hashes separately from its exhaustive census.

## What I checked

| Evidence | Result | Limit |
|---|---|---|
| [Census index](https://github.com/Stratum-Research-Group/onset-reference-dataset/blob/98b39125dd7db84ece0e8e72a28f03d48f45ad36/data/records_index.tsv) against onset histograms | All 27 family totals match, after subtracting one header per file | Counts alone cannot prove configuration uniqueness |
| Release manifest against pinned index | All 80 filenames, row counts and uncompressed SHA-256 values match | This compares inventories |
| Four downloaded binary census files, k=1 through 4 | Both hashes, sequential configuration IDs, status and every histogram bin matched for 66,066 rows | I did not download the other 76 files or rerun the full C verification |
| [Sample manifest](https://github.com/Stratum-Research-Group/onset-reference-dataset/blob/98b39125dd7db84ece0e8e72a28f03d48f45ad36/results/k6_chunk_hashes.txt) against WVN | All 500 names and digests match | Both publications refer to the same experiment, so agreement is provenance evidence |
| Decoded WVN sample | All 500 reconstructed raw chunk hashes match both manifests, 200,000 rows each | Reconstruction uses WVN's decoder. No ant trajectories were regenerated for the sample |

### Enumerated configurations and observed onsets

Of **127,853,860** indexed configuration records, **124,705,358** have numeric onset bins and **3,148,502** fall in `na` bins. All of the latter are in four-colour families. A checked record can accurately report that an onset was unavailable. The badge “certified” is easy to read as a count of highways. Show both counts and split missing outcomes by detector status and cap wherever possible.

The largest numeric onset in the binary 5×5 histogram is 233,232. For the three-colour 4×4 histograms I recover 9,032 for RRL and 8,439 for LLR. These are maxima within the stated finite families under the [published conventions](https://github.com/Stratum-Research-Group/onset-reference-dataset/blob/98b39125dd7db84ece0e8e72a28f03d48f45ad36/CONVENTIONS.md). Keep the starting orientation, box anchoring, turn lag and escape test alongside each comparison. The distinction between a finite certificate and an infinite-time claim matters.

### The separate 6×6 sample

I recomputed the following from all 100,000,000 decoded records. Every record had status 0. The nearest-rank 25th percentile was 964, the median rank was 2,257, the 90th percentile was 10,960 and the 99th percentile was 30,705. The largest observed onset was **273,547**, with **five draws above 233,232**. These figures agree with the companion table.

The [published summary](https://github.com/Stratum-Research-Group/onset-reference-dataset/blob/98b39125dd7db84ece0e8e72a28f03d48f45ad36/results/k6_sampled.txt) correctly labels this as sampled. Five draws exceeding the 5×5 maximum show how little the central quantiles say about the far tail. The largest observed 6×6 value is a lower bound on the maximum across all 6×6 boards under the same convention. It provides no upper bound. Record the seed, chunk, draw index and recoverable board for each exceptional draw so others can replay just those cases.

## Three changes to make first

1. **Make the Python verifier report its field coverage.** [The Python parser](https://github.com/Stratum-Research-Group/onset-reference-dataset/blob/98b39125dd7db84ece0e8e72a28f03d48f45ad36/code/verify_cert.py) uses the first twelve columns. I gave it the first published binary k=1 record, then changed only `pdisp` from 104 to 105. It accepted both with “every field” matched. Changing the turn onset from 9,977 to 9,978 was rejected. [The C verifier](https://github.com/Stratum-Research-Group/onset-reference-dataset/blob/98b39125dd7db84ece0e8e72a28f03d48f45ad36/code/verify_c.c) explicitly checks `pdisp` and `sdisp`. This finding is specific to the Python utility. Either label it a legacy subset check or parse the full current schema, including nullable boxes, and test each field with one mutation.
2. **Pin and verify the download path.** [The fetch script](https://github.com/Stratum-Research-Group/onset-reference-dataset/blob/98b39125dd7db84ece0e8e72a28f03d48f45ad36/code/fetch_records.sh) selects a tag by matching `records-` against the first field of formatted CLI output. In my run the first field was `Record` and the actual tag was in another column. Use structured `tagName` output or pass the tag explicitly. The script takes both expected hashes from the downloaded manifest. Compare that manifest with the checked-out index as well, enforcing complete filename coverage. That independent comparison passed for this release.
3. **Generate a paper-to-data index.** Give each WVN result a family key, source commit, release tag, cap, observable, aggregation command and output hash. Use [the current record index](https://github.com/Stratum-Research-Group/onset-reference-dataset/blob/98b39125dd7db84ece0e8e72a28f03d48f45ad36/data/records_index.tsv). The [older JSON manifest](https://github.com/Stratum-Research-Group/onset-reference-dataset/blob/98b39125dd7db84ece0e8e72a28f03d48f45ad36/results/dataset_manifest.json) flags superseded hashes. Keep the 27 released families distinct from broader WVN experiment counts until a mapping explains the difference.

The split between enumerators, a separate verifier, explicit conventions and reproducible release hashes is worth carrying over to constructor tests. For a constructor, the equivalent of replaying one configuration is running an initial grid through an independent transition engine and comparing the emitted child state by state.

## Reproduce the checks

From this review directory, with Git, Python 3 and GitHub CLI available, use fresh directories. The full pass imports code from the pinned WVN checkout and reads all ten packs one at a time. Omit `--unpack` for a quick comparison. Omit `--release assets` to skip the downloaded files.

```sh
git clone https://github.com/Stratum-Research-Group/onset-reference-dataset.git onset
git -C onset checkout --detach 98b39125dd7db84ece0e8e72a28f03d48f45ad36
git clone https://github.com/Stratum-Research-Group/where-von-neumann-stopped.git wvn
git -C wvn checkout --detach f456c428f229c00f4e993c365936d70a950e2fd3
gh release download records-20261221-2017 -R Stratum-Research-Group/onset-reference-dataset -D assets -p records_index_release.tsv -p n2_k1.c000.csv.gz -p n2_k2.c000.csv.gz -p n2_k3.c000.csv.gz -p n2_k4.c000.csv.gz
python -B check_onset.py onset wvn --release assets --unpack
```

To reproduce the Python coverage gap, run the command below. The record carries the deliberately altered displacement period 105. Restore 104 for the positive control.

```sh
python onset/code/verify_cert.py --ncol 2 --k 1 --rule RL --period 104 --cap 5000000 --cert "0,0,9977,12336,-2,-2,-60,-42,-19,-22,29,22,105,10079,highway"
```
