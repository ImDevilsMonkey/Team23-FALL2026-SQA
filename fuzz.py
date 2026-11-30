import contextlib
import io
import os
import random
import reprlib
import string
import tempfile

import graphtaint
import parser
import scanner


ITERATIONS = 200
SEED_FILES = sorted(os.path.join("TEST_ARTIFACTS", name) for name in os.listdir("TEST_ARTIFACTS") if name.endswith((".yaml", ".yml")))
YAML_LINES = [
    "null: value",
    "1.5: value",
    "2026-12-01: value",
    "url: http://example.com",
    "args: ['http://example.com', '--verbose']",
    "upstream url: http://example.com",
    "privileged: true",
    "- item",
    "key: [",
    "[]",
]


def random_string():
    return "".join(random.choice(string.printable) for _ in range(random.randint(0, 20)))


def random_key():
    return random.choice([random_string(), random_string(), random.randint(0, 3), None, 1.5])


def random_value(depth=0):
    choice = random.randint(0, 6 if depth < 3 else 4)
    if choice == 0:
        return random.randint(-1000, 1000)
    if choice == 1:
        return random.choice([None, True, 1.5])
    if choice == 2:
        return random_string()
    if choice == 3:
        return []
    if choice == 4:
        return {}
    if choice == 5:
        return [random_value(depth + 1) for _ in range(random.randint(1, 3))]
    return {random_key(): random_value(depth + 1) for _ in range(random.randint(1, 3))}


def random_dict():
    if random.random() < 0.1:
        value = "leaf"
        for _ in range(2000):
            value = {"key": value}
        return value
    return {random_key(): random_value() for _ in range(random.randint(1, 4))}


def random_yaml_file():
    with open(random.choice(SEED_FILES), encoding="utf-8", errors="replace") as handle:
        lines = handle.read().splitlines()
    lines.insert(random.randint(0, len(lines)), random.choice(YAML_LINES))
    handle, path = tempfile.mkstemp(suffix=".yaml")
    with os.fdopen(handle, "w", encoding="utf-8") as output:
        output.write("\n".join(lines) + "\n")
    return path


TARGETS = {
    "parser.checkIfWeirdYAML": lambda: (parser.checkIfWeirdYAML, (random_value(),)),
    "parser.checkIfValidHelm": lambda: (parser.checkIfValidHelm, (random_value(),)),
    "parser.keyMiner": lambda: (parser.keyMiner, (random_dict(), random_value())),
    "parser.getKeyRecursively": lambda: (parser.getKeyRecursively, (random_dict(), [])),
    "parser.getSingleDict4MultiDocs": lambda: (parser.getSingleDict4MultiDocs, ([random_value() for _ in range(random.randint(1, 4))],)),
    "parser.find_json_path_keys": lambda: (parser.find_json_path_keys, (random_dict(),)),
    "parser.loadMultiYAML": lambda: (parser.loadMultiYAML, (random_yaml_file(),)),
    "scanner.scanForSecrets": lambda: (scanner.scanForSecrets, (random_dict(),)),
    "scanner.scanForHTTP": lambda: (scanner.scanForHTTP, (random_yaml_file(),)),
    "graphtaint.constructHelmString": lambda: (graphtaint.constructHelmString, ((random_key(), random_key(), random_value()),)),
}


def main():
    random.seed(2026)
    bugs = []
    for name, make_case in TARGETS.items():
        seen = set()
        for _ in range(ITERATIONS):
            method, args = make_case()
            parser.key_jsonpath_mapping.clear()
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    method(*args)
            except Exception as error:
                if type(error).__name__ not in seen:
                    seen.add(type(error).__name__)
                    bugs.append((name, type(error).__name__, str(error)[:100], reprlib.repr(args)))
    for number, (name, error_type, message, args) in enumerate(bugs, start=1):
        print("BUG %d: %s raised %s: %s" % (number, name, error_type, message))
        print("       input: %s" % args)
    print("Fuzzed %d methods with %d inputs each, found %d bugs" % (len(TARGETS), ITERATIONS, len(bugs)))


if __name__ == "__main__":
    main()
