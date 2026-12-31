# Checking the Rev3D Lean proofs

The [Lean companion](M8_Lean_Companion_Rev3D.pdf) maps the mathematical arguments to the Lean declarations. Sections VI and VII list the principal modules and the hypotheses of the numerical results.

Use a fresh local copy of this repository. Keep [M8_Lean_Proofs_Rev3D.zip](M8_Lean_Proofs_Rev3D.zip) intact in the same directory as [build.py](build.py). Run all commands from that directory. The driver extracts the Lean files and preserves their module paths.

## 1. Check the source files

This step needs Python 3 with assertions enabled. It works offline.

```bash
python3 build.py M8_Lean_Proofs_Rev3D.zip --verify-only
```

The expected message is `Source digests and import graph checked 1126 modules`. The script compares each file against [sources.sha256](sources.sha256), checks that local imports resolve and extracts readable sources into `source/`. This step does not run Lean.

## 2. Compile all 1,126 modules

Use a Bash shell with Python 3, Git, the Lean toolchain manager Elan, and Lake. The first run needs network access to fetch the specified dependencies and the Mathlib cache.

| Component | Pinned version | Configuration |
| --- | --- | --- |
| Lean | 4.37.0 | [lean-toolchain](lean-toolchain) |
| Mathlib | v4.37.0 at `b19a33db3379b26e9dd8e640ee93c4f0548fca0a` | [lakefile.toml](lakefile.toml) |
| Transitive dependencies | Exact revisions recorded for Rev3D | [lake-manifest.json](lake-manifest.json) |

```bash
lean --version
lake exe cache get
JOBS=1 lake env python3 build.py M8_Lean_Proofs_Rev3D.zip
```

Check that the version includes `4.37.0`. The build repeats the source checks, then compiles the project files in dependency order. This Lake configuration has no default project targets, so use the Python driver for compilation. A successful run ends with `BUILT 1126`.

The driver records results in `build.log` and individual diagnostics in `compile-logs/`. It writes compiled modules to `build/` and requires that directory to be absent at the start of a fresh build. For a repeat run, use another clean copy of the repository. Keep the supplied dependency manifest unchanged.

## 3. Locate the principal results

After extraction, open the following files under `source/`. The [source manifest](sources.sha256) lists every module path and its checksum.

| Mathematical step | File | Declaration |
| --- | --- | --- |
| Jacobi representation | `SJFV01/Operator.lean` | `SJFV.Continuum.actsByJacobi_one` |
| Spectral counting with multiplicity | `SJFV01/Operator.lean` | `SJFV.Continuum.finrank_specT_opA` |
| Jones–Yazdi limit for the four-dimensional diamond | `Weyl/Phase.lean` | `SJFV.Weyl.jones_yazdi` |
| Interior Hadamard result | `Micro/Hadamard.lean` | `SJFV.Micro.hadamard` |

Lean checks the formal statements with their stated assumptions. The ten off-axis interval results in Table VI retain numerical hypotheses in Rev3D. The separate numerical supplement contains the data and scripts for those calculations.

**Source archive SHA-256**

```text
7cbd10ab11c5098c686b6a598e9f9768c0642360ef8569f9962fd182341961a1
```
