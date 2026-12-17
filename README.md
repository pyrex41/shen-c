# Shen-C

A [Shen](https://shenlanguage.org/) implementation in C17, based on
[otabat/shen-c](https://github.com/otabat/shen-c). Shen provides pattern
matching, macros, optional types, Prolog, and Shen-YACC.

**Kernel lineage.** The main branch embeds the community ShenOSKernel 43.7,
the official [Shen-Language/shen-sources](https://github.com/Shen-Language/shen-sources)
release `shen-43.7` (commit `7b1d130`), byte for byte. `(version)` is
`43.7`. This is the kernel of Shen/Scheme, Shen/CL and the other community
ports, including `dict`, `init` and the bundled extensions.
[Other kernels](#kernels) stay selectable. Releases up to
and including 0.4.0 embedded Mark Tarver's S43 kernel (the S-series lineage
from shenlanguage.org) and ran its 136-test suite. See the
[43.1 migration record](docs/kernel-43.1-migration.md), the
[ec16a9f record](docs/kernel-43.1-ec16a9f.md), the
[43.2 record](docs/kernel-43.2.md), the [43.4 record](docs/kernel-43.4.md) and
the [43.7 record](docs/kernel-43.7.md).

`bin/shen-c` and `bin/shen-rc` run the same standalone implementation. The
compiled kernel is embedded; the executable can run outside the source tree.
Like the other ports' images, it includes the Shen Standard Library (`sort`,
`for`, string, maths, tuple and file functions), the release's own
`klambda/stlib.kl`. `scripts/fetch-kernel.sh --check` verifies the vendored
kernel, sources and suite against the pinned release tarball.
`bin/rc-build` compiles KL input into native C applications.

CMake also defaults to the Boehm-free toolchain:

```sh
cmake -S . -B build
cmake --build build
ctest --test-dir build --output-on-failure
./build/shen-c eval -e '(+ 20 22)'
```

## Use Shen

```sh
./bin/shen-c                       # REPL; stdin EOF exits
./bin/shen-c eval -e EXPR
./bin/shen-c eval -l FILE
./bin/shen-c script FILE ARGUMENTS
```

The script receives `[FILE | ARGUMENTS]` in `*argv*`. As in other ports'
launchers, a script prints its program output without echoing each form's
return value or a run time; a `load` it calls prints as an ordinary load.
`eval -l` keeps its interactive load output. `eval -q` quiets language output to stdout while
retaining explicit file writes.

Commands run on a 1 GiB evaluator stack, so deep non-tail recursion works;
`SHEN_RC_STACK_SIZE` (for example `4G`) changes it. Exhausting the stack is a
`stack exhausted` error that `trap-error` can catch, not a crash.

## Kernels

The kernel is compiled into the executable, so it is chosen when building:

```sh
make                      # 43.7, the default
make SHEN_KERNEL=43.4     # or: SHEN_KERNEL=43.4 make
cmake -S . -B build -DSHEN_KERNEL=43.4
```

| `SHEN_KERNEL` | Kernel directory | Notes |
|---|---|---|
| `43.7` (default) | `shen/releases/43.7/kl` | certified |
| `43.4` | `shen/src/kl` | certified |
| `43.2` | `shen/releases/43.2/kl` | selectable |
| `43.1-ec16a9f` | `shen/releases/43.1-ec16a9f/kl` | selectable |
| `43.1` | `shen/releases/43.1/kl` | selectable |

An unknown value is an error that lists the supported ones. The same variable
selects the kernel for `scripts/certify-rc.sh`, the kernel tests and
`scripts/fetch-kernel.sh`; set it for those as for the build.
`scripts/compile-shen-rc.sh` uses the CLI's own kernel unless told otherwise.
`SHEN_RELEASE_MANIFEST` (scripts, CMake) and `RC_RELEASE_MANIFEST` (Make) take a
manifest path and override `SHEN_KERNEL`. A CMake build directory keeps the
value it was configured with.

### Adding a kernel

1. Add a case for the release to `scripts/fetch-kernel.sh` (tag, commit, archive
   SHA-256 and the `shen/releases/<version>/{kl,shen}` and
   `shen/test/<version>` directories), and run it with `--version <version>`.
2. Add `shen/releases/shenoskernel-<version>.json`, the manifest that pins every
   vendored file by hash and records the suite's reports. Its name is the list
   entry: `SHEN_KERNEL=<version>` now works. To make it the default, change
   `DEFAULT_KERNEL` in `scripts/release_manifest.py`, the default in
   `scripts/fetch-kernel.sh`, and the CI matrix.
3. Diff the new KLambda against the previous kernel's and check every native
   override and template in `src/rc` against the changed functions. Run
   `make certify`, `test/rc/test_kernel_overrides.py`,
   `test/rc/test_dictionary.py` and the guarded template tests.
4. To certify it for Yggdrasil slices, add it to `check_kernel_version` in
   `tools/rc-build.c`.

## Compile applications

See [the compiler guide](docs/RC-BACKEND.md) for Shen source compilation, KL
manifests, generated C, ownership controls, and standalone deployment. The
default runtime preserves mutable cycles and reclaims unreachable cycles.
An optional acyclic-only configuration rejects writes that would create
cycles; it is a restricted mode, not the default Shen semantics.

## Validate

```sh
make test
make sanitize
scripts/test-rc.sh --no-build bin/rc-build
scripts/certify-rc.sh
```

The certification command rebuilds a fresh Boehm-free compiler, compiles all
23 release KLambda files (kernel, standard library and extensions) and the
port boot module, runs the pinned community suite in a fresh writable
directory, and audits both the compiler and generated executable. Passing
requires every assertion of the selected suite to pass (**157 passed, 0 failed**
in 41 reports on 43.7; 154 in 40 on 43.4), all intermediate reports, successful
process exit, matching source hashes, and no Boehm dependencies.
Each run has bounded execution and a separate evidence directory.

The [validation record](docs/rc-validation.md) distinguishes the earlier
experimental checkpoint from the current compiler and ownership changes.
Historical Boehm results are described in
[LEGACY-BOEHM.md](docs/LEGACY-BOEHM.md).

## Learn Shen

- [Official website](https://shenlanguage.org/)
- [Shen OS Kernel manual](https://shenlanguage.org/learn-shen/index.html)
- [Community wiki](https://github.com/Shen-Language/wiki/wiki)

## License

Shen: Copyright 2010–2022 Mark Tarver, [BSD license](shen/src/kl/LICENSE.txt).
Shen-C: Copyright 2022 Tatsuya Tsuda and contributors,
[MIT license](LICENSE).

The [43.7 record](docs/kernel-43.7.md) lists the current kernel gates. The [43.1 continuation](docs/qualification/shen-43.1-continuation.md) records the current upgrade, matched comparator, and acceptance gates. Release manifests live in `shen/releases/`; select one with `SHEN_KERNEL` (see [Kernels](#kernels)) or `--manifest` for benchmarks. Historical S42 timings remain separate.

## Reviewing a kernel with Bifrost

Run these optional maintainer commands from the repository root with the
standard Bifrost CLI, shen-compose 0.4.0, and two verified upstream source
trees. Set PREVIOUS to the baseline (for example 43.7) and CANDIDATE
to the new release. No kernel version is encoded in the profile.

```sh
bifrost kernel review --previous "$PREVIOUS" --kernel "$CANDIDATE" .
out=$(mktemp -d)
bifrost kernel compose --kernel "$CANDIDATE" --out "$out" .
bifrost kernel check --kernel "$CANDIDATE" --out "$out" .
```

The [upgrade layer](port/bifrost/upgrade.shen)
anchors checks to **symbol?**, **boolean?**, **not**, **integer?**.
These checks cover the predicate table in `src/rc/primitives.c`. Review flagged definitions before accepting an upgrade.
The generated `$out/shen-c/sys.shen` contains only the added checks.
Load it in a fresh session of the rebuilt port and require a successful exit and
`BIFROST-PASS shen-c` followed by the expected runtime version.
To enforce both checks automatically, add `--runner ./shen --runner-arg script`
before the final dot in the check command for a launcher using `shen script FILE`.
Adjust the executable and arguments to match your launcher.
Composition alone does not switch the bundled kernel or certify the port.

## Bifrost upgrade adapter

Use a clean committed checkout and a Bifrost CLI with `kernel upgrade`.
The [adapter](bifrost-upgrade.json) runs in a separate clone.
Supply SHEN_RELEASE_COMMIT and the C toolchain. Staging generates the release manifest and hashes the source, KLambda and test trees. The checks run make test and make certify.

Set VERSION and SHA256 from the trusted upstream release. Commit values are
full upstream Git IDs. Suite counts are reviewed totals for the selected
release. SHEN_SUITE_COUNTS is a quoted pair of kernel and extension counts.

```sh
bifrost kernel upgrade "$VERSION" --sha256 "$SHA256" --execute \
  --out "$(mktemp -d)/candidate" .
```

Inspect the staged diff under the reported clone path. Only add `--pr`
when the local Git and gh accounts should publish the passing change.
