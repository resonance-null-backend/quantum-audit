"""Check the frozen report, a baseline file, or all five native runs."""
import csv
import json
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


def require(ok, message):
    if not ok:
        raise SystemExit(message)


BUILDS = ("base", "weights", "spectator", "whole", "joint")


def check_run(rows, build, path):
    expected = {r["group"]: f"{r[build]}/{r['cases']}" for r in rows}
    measured = {}
    for line in path.read_text().splitlines():
        fields = line.split()
        require(len(fields) == 2, f"{build}: malformed row {line!r}")
        group, value = fields
        require(group in expected and group not in measured, f"{build}: unexpected or repeated {group}")
        require(value == expected[group], f"{build}/{group}: got {value}, expected {expected[group]}")
        measured[group] = tuple(map(int, value.split("/")))
    missing = expected.keys() - measured.keys()
    require(not missing, f"{build}: missing {sorted(missing)}")
    return measured


def check_grid(rows, source):
    runs = {b: check_run(rows, b, source / f"{b}.txt") for b in BUILDS}
    # Emit only complete results, taking counts and denominators from the probes.
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(("group", "cases", *BUILDS))
    for row in rows:
        group = row["group"]
        out.writerow([group, runs["base"][group][1], *(runs[b][group][0] for b in BUILDS)])
    print("All 35 measurements match evidence/aer.csv.", file=sys.stderr)


def main():
    report = json.loads(read("evidence/github.json"))
    records = report["records"]
    urls = {r["url"] for r in records}
    require(len(records) == len(urls) == 18, "expected 18 unique submissions")
    require(len(report["source_revisions"]) == 6, "expected six libraries")
    for repo, sha in report["source_revisions"].items():
        require(re.fullmatch(r"[a-f0-9]{40}", sha), repo)
        require(sum(x["repo"] == repo for x in records) == 3, repo)
    for r in records:
        path = {"pr": "pull", "issue": "issues"}[r["type"]]
        expected = f"https://github.com/{r['repo']}/{path}/{r['number']}"
        require(r["url"] == expected and r["user"] == "resonance-null", expected)
        require(r["state"] == "open", expected)
        if path == "pull":
            require(r["base"] == report["source_revisions"][r["repo"]], expected)
    require(sum(bool(r.get("draft")) for r in records) == 6, "draft count")
    for name in ("README.md", "README.en.md"):
        links = re.findall(r'\]\((https://github.com/[^)]+/(?:pull|issues)/\d+)\)', read(name))
        require(len(links) == len(urls) and set(links) == urls, name)
    for doc in ("README.md", "README.en.md", "reproduce/README.md", "evidence/README.md"):
        for link in re.findall(r'\]\(([^)]+)\)', read(doc)):
            if not link.startswith("https://"):
                require((ROOT / doc).parent.joinpath(link).is_file(), link)
    issues = {str(r["number"]) for r in records if r["type"] == "issue"}
    examples = json.loads(read("evidence/observed.json"))
    require(len(issues) == 9 and set(examples) == issues, "issue examples")
    values = examples["2556"]
    require(values["matrix_product_state"] == [0, 0, 0, 0, 1, 0, 0, 1], "MPS")
    require(values["statevector"] == [0, 0, 0, 0, 0.64, 0, 0, 0.36], "statevector")
    chart = ET.fromstring(read("assets/aer-2556.svg"))
    labels = [node.text for node in chart.iter("{http://www.w3.org/2000/svg}text")]
    require(labels[-6:] == ["0.64", "0.36", "1.00", "1.00", "1.00", "2.00"], "chart")

    rows = list(csv.DictReader(read("evidence/aer.csv").splitlines()))
    sizes = dict(weights=96, spectator=32, full=192, fullTwice=192,
                 controlProduct=32, controlAdjacent=32, controlSorted=192)
    require(len(rows) == len(sizes) and {r["group"] for r in rows} == sizes.keys(), "groups")
    for r in rows:
        key = r["group"]
        require(int(r["cases"]) == sizes[key], key)
        for build in BUILDS:
            fixed = build == "joint" or key == build or (build == "whole" and key.startswith("full"))
            expected = 0 if fixed or key.startswith("control") else sizes[key]
            require(int(r[build]) == expected, f"{key} / {build}")
    totals = [sum(int(r[col]) for r in rows)
              for col in ("cases", *BUILDS)]
    require(totals == [768, 512, 416, 480, 128, 0], "grid totals")
    require(len(sys.argv) <= 2, "Usage: check.py [BASELINE_FILE | RUN_DIRECTORY]")
    source = Path(sys.argv[1]) if len(sys.argv) == 2 else None
    if source and source.is_dir():
        check_grid(rows, source)
        return
    print("Snapshot OK: 6 libraries, 9 issues, 9 PRs, 768 grid cases.")
    if source:
        check_run(rows, "base", source)
        print("Native baseline matches all seven rows.")


if __name__ == "__main__":
    main()
