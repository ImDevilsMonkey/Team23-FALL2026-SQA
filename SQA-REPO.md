# SQA Project Report

**Team:** Team23
**Members:** Piyush Salve
## Activities

### 1. Setup

Unpacked `slikube.zip` and uploaded the project to GitHub [`Team23-FALL2026-SQA`](https://github.com/ImDevilsMonkey/Team23-FALL2026-SQA).

### 2. Fuzzing

`fuzz.py` fuzzes 10 methods with 200 random input on each irreration. The input are random values and YAML files from `TEST_ARTIFACTS` with one line inserted. Each time method raises a new kind of exception `fuzz.py`report it as bug. GitHub Actions runs `fuzz.py` on every push.

Fuzzed methods: `parser.checkIfWeirdYAML`, `parser.checkIfValidHelm`, `parser.keyMiner`, `parser.getKeyRecursively`, `parser.getSingleDict4MultiDocs`, `parser.find_json_path_keys`, `parser.loadMultiYAML`, `scanner.scanForSecrets`, `scanner.scanForHTTP`, `graphtaint.constructHelmString`.

Bugs found:

| Bug | Method | Exception | Cause |
|-----|--------|-----------|-------|
| 1 | `checkIfWeirdYAML` | `TypeError` | path that is not a string |
| 2 | `checkIfValidHelm` | `TypeError` | path that is not a string |
| 3 | `keyMiner` | `RecursionError` | very deeply nested dictionary |
| 4 | `getKeyRecursively` | `RecursionError` | very deeply nested dictionary |
| 5 | `getSingleDict4MultiDocs` | `IndexError` | YAML document which is empty list |
| 6 | `getSingleDict4MultiDocs` | `TypeError` | the same non-string key are in two documents |
| 7 | `find_json_path_keys` | `TypeError` | non-string key |
| 8 | `find_json_path_keys` | `RecursionError` | very deeply nested dictionary |
| 9 | `loadMultiYAML` | `TypeError` | date key such as `2026-12-01:` in YAML file |
| 10 | `scanForSecrets` | `RecursionError` | very deeply nested dictionary |
| 11 | `scanForHTTP` | `TypeError` | a `null:` key in  YAML file |
| 12 | `scanForHTTP` | `CalledProcessError` | a key with a space breaks the `yq` command |
| 13 | `scanForHTTP` | `KeyError` | an HTTP URL inside a list |
| 14 | `scanForHTTP` | `IndexError` | YAML document which is empty list |
| 15 | `constructHelmString` | `TypeError` | non-string keys |

### 3. Forensics

We added `forensics.py` which writes log `slikube_forensics.log` with the time and method name and also message. We added logging to these 10 methods:

| Method | What is logged |
|--------|----------------|
| `parser.checkIfValidK8SYaml` | whether file is a valid Kubernete manifest |
| `parser.checkParseError` | YAML parse errors |
| `parser.loadMultiYAML` | each file loaded and its no. of documents |
| `parser.show_line_for_paths` | each key looked up and the line number found |
| `scanner.runScanner` | scan start for each file analyzed and scan end |
| `scanner.scanForSecrets` | secret key names found |
| `scanner.scanSingleManifest` | hard-coded secret keys per file |
| `scanner.scanForOverPrivileges` | privileged containers |
| `scanner.scanForHTTP` | no. of HTTP URLs without TLS |
| `graphtaint.mineSecretGraph` | secret taint flows |

### 4. Continuous integration

`.github/workflows/python.build.yml` runs on every push and pull request to `main`. It install the dependencies and runs `TEST_PARSING.py` runs `fuzz.py` scans three test manifests and prints the forensic log.

### Evidence

- `evidence/fuzz_output.txt` and `evidence/screenshots/fuzzing.png`: fuzzing run
- `evidence/slikube_forensics.log` and `evidence/screenshots/forensics.png`: forensic log
- `evidence/screenshots/ci.png`: GitHub Actions run

## Lessons learned

- Fuzzing found 15 crashes that the existing tests did not because the tests only use hand-picked input files.
- Several crashes come from normal YAML which are date used for key or a URL inside a list. One bad file stops the whole scan.
- Many method assume every key and path has a string and never check it.
- Forensic logs make it easier to see what tools did and which file it was working on when something went wrong.
- With CI testing, fuzzing and forensics run automatically on every push so problems are found right away.
