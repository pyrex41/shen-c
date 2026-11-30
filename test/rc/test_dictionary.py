#!/usr/bin/env python3
"""The portable dictionary under the native hash, against the kernel's own hash.

usage: SHEN_KERNEL=<version> test/rc/test_dictionary.py [SHEN_C_BINARY]

Shen-C replaces the kernel's hash with a native port, and every dictionary and
property-vector access picks its bucket with it. Which bucket that is depends
on the loaded kernel: 43.5 added shen.dict-index. The kernel's own hash is
installed as kernel.hash and used to place and find keys; entries written
through the kernel's dict functions (and so through native hash) must be found
there, and entries written there must be read back by them.
"""
import os, subprocess, sys, tempfile
from pathlib import Path
root = Path(__file__).resolve().parents[2]
binary = Path(sys.argv[1] if len(sys.argv) > 1 else root / 'bin/shen-c').resolve()
sys.path.insert(0, str(root / 'scripts'))
from release_manifest import load_release, kernel_files
release = load_release()
text = ''.join((root / f).read_text() for f in kernel_files(release))

def defun(name):
    start = text.index('(defun ' + name + ' ')
    return text[start:text.index('\n\n', start)]

indexed = '(defun shen.dict-index ' in text
definitions = [defun('hash').replace('(defun hash ', '(defun kernel.hash ', 1)]
# The kernel's bucket rule, computed with the kernel's hash.
if indexed:
    definitions.append(defun('shen.dict-index').replace('(defun shen.dict-index ', '(defun kernel.index ', 1)
                       .replace('(hash ', '(kernel.hash '))
    assert '(kernel.hash ' in definitions[-1]
else:
    definitions.append('(defun kernel.index (D K) (kernel.hash K (shen.dict-capacity D)))')
keys = ['alpha', 'beta', 'gamma', 'delta', 'epsilon', 'zeta', 'eta', 'theta', '"alpha"', '""', '0', '1', '-7',
        '1234567890123', '2.0', '1.5', '[a b]', '(@p 1 2)',
        '"The quick brown fox jumps over the lazy dog, repeatedly, until the product passes ten billion."']
# 43.4's dictionary reaches past its end at size 1.
sizes = ([1] if indexed else []) + [2, 5, 97, 20000]
program = '''
(define kdict.write D K V -> (let N (kernel.index D K)
                                  B (shen.<-dict-bucket D N)
                                  C (shen.assoc-set K V B)
                                  W (shen.dict-bucket-> D N C)
                                  U (shen.dict-update-count D B C)
                                  V))
(define kdict.read D K -> (let E (assoc K (shen.<-dict-bucket D (kernel.index D K)))
                               (if (empty? E) missing (tl E))))
(define native.read D K -> (trap-error (shen.<-dict D K) (/. E missing)))
(define check Label true -> counted
  Label false -> (output "BAD ~A~%%" Label))
(define roundtrip
  Size Keys -> (let A (shen.dict Size)
                    B (shen.dict Size)
                    W (map (/. K (do (shen.dict-> A K [native K]) (kdict.write B K [kernel K]))) Keys)
                    R (map (/. K (do (check [kernel-reads Size K] (= (kdict.read A K) [native K]))
                                     (check [native-reads Size K] (= (native.read B K) [kernel K])))) Keys)
                    C (check [count Size] (and (= (shen.dict-count A) (length Keys)) (= (shen.dict-count B) (length Keys))))
                    D (map (/. K (shen.dict-rm B K)) Keys)
                    E (check [removed Size] (= (shen.dict-count B) 0))
                    (output "SIZE ~A~%%" Size)))
(define properties
  Keys -> (do (map (/. K (put K kdict.property [value K])) Keys)
              (map (/. K (do (check [get K] (= (get K kdict.property) [value K]))
                             (check [property-bucket K]
                                    (cons? (kdict.read (value *property-vector*) K))))) Keys)
              (check [arity] (= (arity properties) 1))
              (unput (head Keys) kdict.property)
              (check [unput] (= (trap-error (get (head Keys) kdict.property) (/. E gone)) gone))
              (output "PROPERTIES~%%")))
'''
program += ''.join('(roundtrip %d [%s])\n' % (n, ' '.join(keys)) for n in sizes)
program += '(properties [alpha beta gamma delta epsilon zeta eta theta])\n'
with tempfile.TemporaryDirectory(prefix='shen-rc-dict.') as tmp:
    work = Path(tmp)
    (work / 'kernel.kl').write_text('\n'.join(definitions) + '\n')
    (work / 'checks.shen').write_text(program.replace('%%', '%'))
    load = ('(do (map (/. F (do (eval-kl F) (update-lambda-table (hd (tl F)) (length (hd (tl (tl F)))))))'
            ' (read-file "kernel.kl")) (do (load "checks.shen") (version)))')
    env = dict(os.environ, SHEN_RC_NATIVE_CACHE=os.environ.get('SHEN_RC_NATIVE_CACHE', str(work / 'cache')))
    run = subprocess.run([str(binary), 'eval', '-e', load], cwd=work, env=env, capture_output=True, text=True, timeout=600)
out = run.stdout
assert run.returncode == 0, (run.returncode, out[-2000:], run.stderr[-2000:])
assert out.strip().splitlines()[-1].strip('"') == release['kernel_version'], ('binary is another kernel', out[-200:])
assert 'BAD ' not in out, out[-4000:]
assert [l for l in out.splitlines() if l.startswith('SIZE ')] == ['SIZE %d' % n for n in sizes], out[-2000:]
assert 'PROPERTIES' in out, out[-2000:]
print('RC dictionary: native hash and the pinned %s kernel agree for sizes %s and the property vector%s PASS'
      % (release['kernel_version'], sizes, ' (shen.dict-index)' if indexed else ''))
