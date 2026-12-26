"""Clean Lean 4.33.1 build, independent signatures, axiom report and kernel replay."""
from collections import Counter
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

from study import HERE, require

NAMES = ("relative deletion paired sharp reviews square rounding aggregate convexCost "
         "obstruction tangent commonCap plane triangleCap rateBest donorLoss expansion dropHistory discriminant cells pass "
         "leastReview count edgeCaps oracleUpper feasiblePoint oracleLower").split()
MODULES = ["Opener", "OpenerData", "OpenerCases", "CheckOpener"]


def check_axioms(text):
    expected = []
    for name in NAMES:
        suffix = "depends on axioms: [propext, Classical.choice, Quot.sound]"
        if name == "cells":
            suffix = "depends on axioms: [propext, Quot.sound]"
        if name == "count":
            suffix = "does not depend on any axioms"
        expected.append(f"'Opener.{name}' {suffix}")
    require(text.strip().splitlines() == expected, "Wrong or incomplete Lean report")


def build(sdk, generated, fresh=False):
    sdk = Path(sdk).resolve()
    require(sdk.is_dir(), "Give the directory containing lean and leanchecker")
    require(generated == (HERE/"OpenerData.lean").read_text(), "Stale integer certificate")
    with TemporaryDirectory() as folder:
        root = Path(folder)
        env = {"HOME": folder, "LEAN_PATH": folder, "LEAN_NUM_THREADS": "1",
               "PATH": str(sdk) + os.pathsep + os.defpath}

        def call(name, *args):
            p = subprocess.run([str(sdk/name), *args], env=env, cwd=root, timeout=300,
                               text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            require(p.returncode == 0 and "PANIC" not in p.stdout and "sorryAx" not in p.stdout,
                    f"Lean failure in {args}\n{p.stdout[:1800]}")
            return p.stdout

        version = call("lean", "--version").strip()
        require(version.startswith("Lean (version 4.33.1,") and "819816b2e0a3" in version,
                "Lean release mismatch")
        found = []
        for name in MODULES:
            source = (HERE/(name + ".lean")).read_text()
            require(not re.search(r"\b(sorry|admit|axiom|native_decide|unsafe|implemented_by)\b", source),
                    "Unexpected Lean primitive")
            found.extend(re.findall(r"^theorem (\w+)", source, re.M))
            if name == "CheckOpener":
                examples = re.findall(r"^example .*?:=\s*Opener\.(\w+)\s*$", source, re.M | re.S)
                require(examples == NAMES, "Missing or duplicated signature check")
            (root/(name+".lean")).write_text(source)
            log = call("lean", "-j1", "-o", name+".olean", name+".lean")
            if name == "CheckOpener":
                check_axioms(log)
            else:
                require(not log.strip(), log)
        require(found == NAMES, "Named proof inventory changed")
        kernel = call("leanchecker", "-v", *MODULES)
        require(Counter(kernel.strip().splitlines()) == Counter("replaying "+n for n in MODULES),
                "Incomplete kernel replay")
        if fresh:
            clean = call("leanchecker", "-v", "--fresh", "CheckOpener")
            require(clean.strip() == "replaying CheckOpener with --fresh", "Fresh replay missing")
        return {"lean": version, "axioms": log.splitlines(), "replayed": MODULES, "fresh": fresh}
