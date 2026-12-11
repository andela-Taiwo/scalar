# 0001: The YAML test suite is the referee

## Status

Accepted

## Context

YAML's specification is long, and its edge cases are where real configuration files break:
indentation rules, block scalars and their indicators, comments next to values, and plain
words that mean different things in YAML 1.1 and 1.2 (`no`, `on`, `0777`, `1:30`). Parsers
disagree with each other, so no single library can be the referee for parsing. The YAML
project publishes a test suite with the expected parse events and data for each case.

## Decision

- The official YAML test suite, pinned to a release, is the referee for parsing: expected
  events and JSON for valid cases, refusal for error cases.
- PyYAML and ruamel.yaml are the referees for emitting: whatever Scalar writes must load back
  as the same data in both, so files Scalar writes are safe for readers of either YAML
  version.
- Scalar never imports either library; only the tests do.
- Generated documents use a fixed seed, and every difference is shrunk and kept as a test.

## Consequences

- Parsing claims rest on cases written by the people who maintain the specification.
- PyYAML implements YAML 1.1, so emitted strings are quoted whenever 1.1 and 1.2 readers
  would disagree, which is the behaviour a configuration tool wants anyway.
- Round-trip fidelity has no outside referee; it is checked by byte comparison on generated
  documents.
