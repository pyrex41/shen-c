# Kernel: ShenOSKernel 43.7

The default kernel is the official Shen-Language/shen-sources release
**shen-43.7** (tag object `4112f674`, commit
`7b1d1305a4acab575cffda344c6048b14b0e37c7`); `(version)` is `"43.7"`. Asset
`ShenOSKernel-43.7.tar.gz` has sha256
`55911dd95b719aa0eaeff8fbd926fcbbb9cfafab04dc01f6e283750b9461e487`.
43.4 stays supported and certified.

- `shen/releases/43.7/{kl,shen}` and `shen/test/43.7` hold 43.7. 43.4 stays in
  `shen/src/{kl,shen}` and `shen/test/43.4`.
- Select a kernel with `SHEN_KERNEL=<version>` (README, "Kernels").
  `scripts/fetch-kernel.sh --version <version> --check` verifies each.
- The suite is 157 assertions in 41 reports (43.4: 154 in 40). The new report,
  "StLib package syntax", runs only when the standard library is loaded, as it
  is here. 43.7 also adds `regressions/long-forms.shen`, loaded by
  `runme.shen`.

## Changed definitions, 43.4 to 43.7

Compared up to renaming of generated variables: 34 added, 1 removed, 39
changed.

| File | Added | Changed or removed |
|---|---|---|
| `dict.kl` | `shen.dict-index` | `shen.<-dict`, `shen.dict->`, `shen.dict-rm` |
| `extension-namespaces.kl` | export, import, shadow and registration functions | `body-forms`, `expand`, `header`, `initialise`, `qualify`; `import-name` removed |
| `extension-programmable-pattern-matching.kl` | `surface-argument` | `apply-pattern-handlers`, `initialise`, `surface-application` |
| `macros.kl` | | the right-associated macros, `shen.macros` and related |
| `stlib.kl` | `read-data`, `eval-data` and helpers | maths and vector macros, initialisers |
| `init.kl`, `extension-features.kl`, `extension-launcher.kl` | | initialisers, `eval-command-h` |

No function that `src/rc` replaces or recognises changed: the primitives and
overwrites, `hash` and the 37 functions native hash depends on, `shen.hashkey`,
`assoc`, `shen.pvar?`, `shen.lazyderef`, and the reader capture hooks.

- Shen-C has no native dictionary, `get` or `put`. The new bucket rule is KL:
  `shen.dict-index` calls `hash`, which is native here, with the capacity plus
  one. `test/rc/test_dictionary.py` places and reads entries with the kernel's
  own hash on either kernel, including the property vector.
- One port change was needed. `shen.x.namespaces.publish` stores a namespace's
  export interface, a list of `(public . internal)` pairs, on the property
  vector while the source is read. `compile-kl` replays that property and
  refused the dotted pairs. See the `escaped-v1` entry in the changelog.
- Namespace syntax annotators are closures kept in globals. One registered while
  a source file is being read is subject to the existing rule that
  `compile-kl` cannot persist closures.

## Gates

macOS arm64. Certification and the toolchain run at commit `870d3de`; the other
gates ran on the same `src`, `tools` and build files.

| Gate | 43.7 | 43.4 |
|---|---|---|
| `certify-rc.sh` | 157 passed, 0 failed | 154 passed, 0 failed |
| kernel overrides, dictionary, builder gate | pass | pass |
| guarded assoc (22), guarded Prolog (38), reader capture (14) | pass | pass |
| source compilation | pass | pass |
| CMake/Ninja | build, 27 of 27 tests | build, `(version)` |
| Yggdrasil `c` parity | 10 of 10 fixtures | 11 of 11 fixtures |

Default kernel only: `make test`, `make counters`, `test-compile-cache.py`,
`test-compile-fallback.py`, `test-compile-first.py` (interpret, native cold and warm),
`test-rc-toolchain.sh` with the canonical receipt, `nix build .#shen-c`,
Yggdrasil's `shen_c` Go tests, and the Bifrost corpus at `def3047` (70 pass, 2
kernel skips, and the two `43.1` version cases, which now report `43.7`).

The sanitizer job was not run. The first 43.7 certification spent 485 s in the
suite and a repeat 6 s, probably because the native compile cache was then warm;
`RC_SUITE_TIMEOUT=1500` leaves room for a cold run here.
