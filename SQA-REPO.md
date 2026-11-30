# SQA Project Report

**Team:** TEAMNAME
**Members:** MEMBER_1_NAME, MEMBER_2_NAME

## Activities

### 1. Setup

We unpacked `slikube.zip`, uploaded the project to GitHub as `TEAMNAME-FALL2026-SQA`, and added `README.md` with our team name and members.

### 2. Fuzzing

`fuzz.py` fuzzes 10 methods with 200 random inputs each. The inputs are random values and dictionaries, very deeply nested dictionaries, and YAML files from `TEST_ARTIFACTS` with one random line inserted. Each time a method raises a new kind of exception, `fuzz.py` reports it as a bug. GitHub Actions runs `fuzz.py` on every push.

Fuzzed methods: `parser.checkIfWeirdYAML`, `parser.checkIfValidHelm`, `parser.keyMiner`, `parser.getKeyRecursively`, `parser.getSingleDict4MultiDocs`, `parser.find_json_path_keys`, `parser.loadMultiYAML`, `scanner.scanForSecrets`, `scanner.scanForHTTP`, `graphtaint.constructHelmString`.

Bugs found:

| Bug | Method | Exception | Cause |
|-----|--------|-----------|-------|
| 1 | `checkIfWeirdYAML` | `TypeError` | path that is not a string |
| 2 | `checkIfValidHelm` | `TypeError` | path that is not a string |
| 3 | `keyMiner` | `RecursionError` | very deeply nested dictionary |
| 4 | `getKeyRecursively` | `RecursionError` | very deeply nested dictionary |
| 5 | `getSingleDict4MultiDocs` | `IndexError` | a YAML document that is an empty list |
| 6 | `getSingleDict4MultiDocs` | `TypeError` | the same non-string key in two documents |
| 7 | `find_json_path_keys` | `TypeError` | non-string key (for example `1.5` or `null`) |
| 8 | `find_json_path_keys` | `RecursionError` | very deeply nested dictionary |
| 9 | `loadMultiYAML` | `TypeError` | a date key such as `2026-12-01:` in a YAML file (bug 7) |
| 10 | `scanForSecrets` | `RecursionError` | very deeply nested dictionary |
| 11 | `scanForHTTP` | `TypeError` | a `null:` key in a YAML file (bug 7) |
| 12 | `scanForHTTP` | `CalledProcessError` | a key with a space breaks the `yq` command |
| 13 | `scanForHTTP` | `KeyError` | an HTTP URL inside a list; `show_line_for_paths` does not check that the key exists |
| 14 | `scanForHTTP` | `IndexError` | a YAML document that is an empty list (bug 5) |
| 15 | `constructHelmString` | `TypeError` | non-string keys |

### 3. Forensics

We added `forensics.py`, which writes a log to `slikube_forensics.log` with the time, the method name and a message. We added logging to these 10 methods:

| Method | What is logged |
|--------|----------------|
| `parser.checkIfValidK8SYaml` | whether a file is a valid Kubernetes manifest |
| `parser.checkParseError` | YAML parse errors |
| `parser.loadMultiYAML` | each file loaded and its number of documents |
| `parser.show_line_for_paths` | each key looked up and the line numbers found |
| `scanner.runScanner` | scan start, each file analyzed, scan end |
| `scanner.scanForSecrets` | secret key names found |
| `scanner.scanSingleManifest` | hard-coded secret keys per file |
| `scanner.scanForOverPrivileges` | privileged containers |
| `scanner.scanForHTTP` | number of HTTP URLs without TLS |
| `graphtaint.mineSecretGraph` | secret taint flows |

### 4. Continuous integration

`.github/workflows/python.build.yml` runs on every push and pull request to `main`. It installs the dependencies, runs `TEST_PARSING.py`, runs `fuzz.py`, scans three test manifests and prints the forensic log.

### Evidence

- `evidence/fuzz_output.txt` and `evidence/screenshots/fuzzing.png`: fuzzing run
- `evidence/slikube_forensics.log` and `evidence/screenshots/forensics.png`: forensic log
- `evidence/screenshots/ci.png`: GitHub Actions run

## Lessons learned

- Fuzzing found 15 crashes that the existing tests did not, because the tests only use hand-picked input files.
- Several crashes come from normal YAML, such as a date used as a key or a URL inside a list. One bad file stops the whole scan.
- Many methods assume every key and path is a string and never check it.
- Forensic logs make it easy to see what the tool did and which file it was working on when something went wrong.
- With CI, the tests, fuzzing and forensics run automatically on every push, so problems are found right away.
