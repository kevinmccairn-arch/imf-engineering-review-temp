"""Usage: python -B check_onset.py ONSET_ROOT WVN_ROOT [--release ASSETS] [--unpack]

The optional full pass imports the pinned WVN decoder and keeps one pack in memory.
"""
import csv
import gzip
import hashlib
import io
import lzma
import struct
import sys
from collections import Counter
from pathlib import Path


def require(ok, message):
    if not ok:
        raise ValueError(message)


def manifest(path):
    result = {}
    for line in path.read_text().splitlines():
        if line.strip() and not line.startswith("#"):
            digest, name = line.split()
            require(name not in result, name)
            result[name] = digest
    return result


def census(root):
    sizes = Counter()
    files = set()
    for line in (root / "data/records_index.tsv").read_text().splitlines():
        if line and not line.startswith("#"):
            family, _, name, rows, *_ = line.split("\t")
            require(name not in files, name)
            files.add(name)
            sizes[family] += int(rows) - 1
    total = missing = 0
    for family, size in sorted(sizes.items()):
        path = root / "results" / f"hist_onset_{family}.csv"
        bins = {}
        with path.open() as f:
            for row in csv.DictReader(line for line in f if not line.startswith("#")):
                key = row["onset"]
                require(key not in bins and int(row["count"]) >= 0, family)
                bins[key] = int(row["count"])
        require(sum(bins.values()) == size, family)
        na = bins.pop("na", 0)
        high = max((int(k) for k,v in bins.items() if v), default=None)
        print(family, size, "na", na, "largest numeric", high)
        total += size
        missing += na
    print("families, files, rows, numeric, na:", len(sizes), len(files),
          total, total - missing, missing)
    require((len(sizes), len(files), total) == (27, 80, 127853860), "index")


def release(root, assets):
    def records(path):
        for line in path.read_text().splitlines():
            if line and not line.startswith("#"):
                yield line.split("\t")

    index = {r[2]: (r[3], r[7]) for r in records(root / "data/records_index.tsv")}
    published = list(records(assets / "records_index_release.tsv"))
    require(len(published) == len(index) == 80, "release size")
    require({r[0]: (r[1], r[4]) for r in published} == index, "release index")
    print("All 80 release entries match the pinned index by name, rows and raw hash")
    checked = 0
    for name, rows, size, digest, raw_hash in published:
        if name not in {f"data/n2_k{k}.c000.csv.gz" for k in range(1, 5)}:
            continue
        data = (assets / Path(name).name).read_bytes()
        require(len(data) == int(size) and hashlib.sha256(data).hexdigest() == digest, name)
        raw = gzip.decompress(data)
        require(hashlib.sha256(raw).hexdigest() == raw_hash, name)
        observed = Counter()
        for i, row in enumerate(csv.DictReader(io.StringIO(raw.decode()))):
            require(int(row["cfg"]) == i and row["status"] == "0", name)
            observed[row["s"]] += 1
        family = Path(name).name.split(".")[0]
        with (root / "results" / f"hist_onset_{family}.csv").open() as f:
            expected = {r["onset"]: int(r["count"]) for r in
                        csv.DictReader(line for line in f if not line.startswith("#"))}
        require(observed == expected and sum(observed.values()) == int(rows) - 1, name)
        checked += sum(observed.values())
    require(checked == 66066, "small census")
    print("Four release assets verified and histograms rebuilt:", checked, "records")


def sample(root, wvn, unpack):
    folder = wvn / "data/k6_100M_compressed"
    expected = manifest(root / "results/k6_chunk_hashes.txt")
    require(expected == manifest(folder / "chunks_000_499.sha256"), "manifest mismatch")
    require(set(expected) == {f"c{i:03d}_onsets.txt" for i in range(500)}, "chunk names")
    print("Both manifests agree on all 500 chunk names and digests", flush=True)
    if not unpack:
        return
    sys.path.insert(0, str(wvn / "scripts"))
    import k6_archive
    seen = set()
    counts = Counter()
    statuses = Counter()
    for pack in sorted(folder.glob("*.k6pack.xz")):
        buf = memoryview(lzma.decompress(pack.read_bytes()))
        require(bytes(buf[:8]) == k6_archive.MAGIC, pack)
        start, count = struct.unpack_from("<II", buf, 8)
        offset = 16
        for i in range(start, start + count):
            name = f"c{i:03d}_onsets.txt"
            raw, offset = k6_archive.decode_chunk(buf, offset)
            require(name not in seen and hashlib.sha256(raw).hexdigest() == expected[name], name)
            seen.add(name)
            rows = raw.splitlines()
            require(len(rows) == 200000, name)
            for line in rows:
                fields = line.split()
                counts[int(fields[3])] += 1
                statuses[int(fields[5])] += 1
        require(offset == len(buf), pack)
        print(pack.name, len(seen), "verified", flush=True)
    require(seen == set(expected), "missing chunks")
    print("statuses", statuses, "largest", max(counts),
          "above 233232", sum(n for k,n in counts.items() if k > 233232))
    cumulative = 0
    ranks = [25000000, 50000000, 90000000, 99000000]
    for k,n in sorted(counts.items()):
        cumulative += n
        while ranks and cumulative >= ranks[0]:
            print("rank", ranks.pop(0), "onset", k)


if __name__ == "__main__":
    onset, source = map(Path, sys.argv[1:3])
    census(onset)
    if "--release" in sys.argv:
        release(onset, Path(sys.argv[sys.argv.index("--release") + 1]))
    sample(onset, source, "--unpack" in sys.argv)
