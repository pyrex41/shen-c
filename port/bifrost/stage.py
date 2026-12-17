"""Prepare verified upstream inputs in the temporary Bifrost checkout."""
import os
from pathlib import Path

v = os.environ["SHEN_KERNEL"]
src = Path(os.environ["BIFROST_KERNEL"])
sha = os.environ["BIFROST_SHA256"]
if (src / "VERSION").read_text().strip() != v:
    raise SystemExit("kernel version mismatch")

import re
commit = os.environ["SHEN_RELEASE_COMMIT"]
if not re.fullmatch("[a-f0-9]{40}", commit):
    raise SystemExit("expected full upstream release commit")

import json
import shutil
import sys
sys.path.insert(0, "scripts")
from release_manifest import reports, inventory, load_release

release = Path("shen/releases") / v
suite = Path("shen/test") / v
manifest = release.parent / f"shenoskernel-{v}.json"
if manifest.exists():
    raise SystemExit("already registered")
baseline = json.loads(Path("bifrost-upgrade.json").read_text())["baseline"]
data = json.loads(Path(f"shen/releases/shenoskernel-{baseline}.json").read_text())
shutil.copytree(src / "klambda", release / "kl")
shutil.copy2(src / "LICENSE.txt", release / "kl")
shutil.copytree(src / "sources", release / "shen")
shutil.copytree(src / "tests", suite)
data["kernel_version"] = v
data["lineage"] = f"Community ShenOSKernel shen-{v} ({commit})"
data["kernel_directory"] = str(release / "kl")
data["suite_directory"] = str(suite)
data["reports"] = reports(suite / data["suite_test_source"])
data["expected_tests"] = sum(r["assertions"] for r in data["reports"])
for field, folder in [("kernel", release / "kl"), ("suite", suite), ("source", release / "shen")]:
    data[field + "_sha256"] = {str(folder / name): h for name,h in inventory(folder).items()}
repo = data["archive"]["repository"]
data["archive"] = dict(repository=repo, tag=f"shen-{v}", commit=commit, sha256=sha,
                       url=f"{repo}/releases/download/shen-{v}/ShenOSKernel-{v}.tar.gz")
manifest.write_text(json.dumps(data, indent=2) + "\n")
load_release(manifest)
