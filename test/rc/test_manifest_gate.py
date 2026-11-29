#!/usr/bin/env python3
"""rc-build refuses an unknown manifest-version and only warns on a kernel-version.

usage: test/rc/test_manifest_gate.py [RC_BUILD]
"""
import os, subprocess, sys, tempfile
from pathlib import Path
root = Path(__file__).resolve().parents[2]
builder = Path(sys.argv[1] if len(sys.argv) > 1 else root / 'bin/rc-build').resolve()
cases = [([], True, False),
         (['manifest-version=3', 'kernel-version=43.4'], True, False),
         (['manifest-version=4', 'kernel-version=43.7'], True, False),
         (['manifest-version=2'], True, False),
         (['manifest-version=4', 'kernel-version=99.1'], True, True),
         (['manifest-version=5', 'kernel-version=43.7'], False, False),
         (['manifest-version='], False, False)]
with tempfile.TemporaryDirectory(prefix='shen-rc-gate.') as tmp:
    work = Path(tmp)
    for index, (lines, builds, warns) in enumerate(cases):
        source, output = work / ('in%d' % index), work / ('out%d' % index)
        source.mkdir()
        (source / 'kernel.kl').write_text('')
        (source / 'user.kl').write_text('(+ 1 2)\n')
        (source / 'yggdrasil.manifest.txt').write_text('\n'.join(lines + ['kernel=kernel.kl', 'user=user.kl']) + '\n')
        run = subprocess.run([str(builder), str(source), str(output)], env=dict(os.environ, SHEN_C_HOME=str(root)),
                             capture_output=True, text=True, timeout=120)
        assert (run.returncode == 0) == builds, (lines, run.returncode, run.stderr)
        assert ('is not certified' in run.stderr) == warns, (lines, run.stderr)
        assert ('unknown manifest-version' in run.stderr) == (not builds), (lines, run.stderr)
        assert (output / 'app').exists() == builds, lines
print('RC builder manifest gate: %d cases PASS' % len(cases))
