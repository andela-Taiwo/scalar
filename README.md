# Scalar

A YAML parser and emitter, written from scratch in Python, for editing configuration files
without wrecking them. Read a file, change one value, and write it back with every comment,
blank line, key order and quoting style left as it was:

```bash
scalar get deploy.yaml services.web.replicas
scalar set deploy.yaml services.web.replicas 4      # only that value changes
scalar fmt --check config/*.yaml
```

> **Status: foundation only.** The project layout, tooling, YAML 1.2 core-schema scalar
> resolution (which plain words are null, booleans, integers, floats or strings), and an
> emitter that writes JSON-compatible data as block YAML that both YAML 1.2 and YAML 1.1
> readers read back unchanged exist and are tested, the emitter against PyYAML. The parser,
> round-tripping with comments, and the command line are not built yet. See
> [the plan](docs/PLAN.md).

## What it will do

- **Parse** YAML 1.2: block and flow collections, every scalar style, anchors and aliases,
  tags, multiple documents, with errors that name the line and column.
- **Round-trip:** load a file, change it, and write it back with comments, blank lines,
  order, indentation and quoting kept.
- **Avoid the classic traps:** `no` read as false, `0777` read as an octal number, `1:30`
  read as sixty-based, or `1e3` read as a string, by being exact about YAML 1.2 and warning
  where YAML 1.1 readers would disagree.
- **Command line:** `get`, `set`, `delete`, `fmt`, and conversion to and from JSON.

## How it is proven

- **The official YAML test suite is the referee** for the parser: every case's expected
  parse events and JSON must match, with the skipped cases listed and the reason for each.
- **PyYAML and ruamel.yaml** read whatever Scalar writes, and must get back the same data.
- **Round trips** over generated documents: load, change nothing, dump, and the bytes are
  identical.
- **Planted bugs.** Deliberately broken parsers and emitters that the checks must catch.

## What exists today

| Module | What it does |
|---|---|
| `scalar.resolve` | YAML 1.2 core-schema resolution of plain scalars, and whether a word can be written unquoted and read back as the same text by YAML 1.1 and 1.2 readers alike |
| `scalar.emit` | Writes JSON-compatible data as block YAML, quoting any string a YAML 1.1 or 1.2 reader would take for something else, and escaping anything not printable |

## Quickstart

Requires [uv](https://docs.astral.sh/uv/) and Python 3.12.

```bash
make setup   # install locked dependencies
make check   # lint, format check, type check and tests
make help    # list every target
```

## Layout

```
src/scalar/   # the library and command
tests/        # unit tests, and round trips through PyYAML
docs/PLAN.md  # what is being built, in order, and the numbers it is held to
docs/adr/     # architecture decision records
```

## Licence

MIT. See [LICENSE](LICENSE).
