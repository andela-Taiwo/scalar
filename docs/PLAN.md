# Plan

Scalar is built in sessions, each with a clear success test. Later sessions build on earlier
ones, and no layer starts until the one below passes its gates.

## How correctness is proven

- **The official YAML test suite is the referee** for parsing. Each of its cases gives the
  input, the expected parse events and, where it has one, the JSON it means, or says the input
  is an error. Scalar must produce the same events and JSON, and refuse every error case. The
  suite is pinned to a release; the cases Scalar skips are listed with a reason each.
- **PyYAML and ruamel.yaml read what Scalar writes.** Generated data is emitted by Scalar,
  loaded back by both, and must equal the original.
- **Round trips.** Generated documents with comments, blank lines and every quoting style are
  loaded and written back unchanged, byte for byte; a single edit changes only the bytes of
  the value edited.
- **Planted bugs.** Deliberately broken parsers and emitters that the checks must catch.

Every claim is stated with its bounds: "passes N of M cases of yaml-test-suite release X",
never "compliant".

## The numbers

- **Parsing:** every case of the pinned YAML test suite passing, with skipped cases listed
  (target: none skipped).
- **Emitting:** zero differences on 100,000 generated documents read back by PyYAML and
  ruamel.yaml.
- **Round trips:** byte-identical output on 100,000 generated documents, and single edits
  touching only their value.
- **Speed:** a 50 MB document parsed and written within a stated budget, with benchmarks that
  fail the build on regression.
- **Teeth:** at least 12 planted bugs, each caught:
  1. `no`, `yes`, `on` and `off` written plain, so YAML 1.1 readers get booleans;
  2. `0777` written plain, so YAML 1.1 readers get an octal number;
  3. floats written without a dot, so `1e+16` reads as a string in YAML 1.1;
  4. a block scalar's chomping indicator (`|-`, `|+`) ignored;
  5. tabs accepted as indentation;
  6. an alias expanded before its anchor is defined;
  7. a plain scalar ending at `#` with no space before it;
  8. duplicate mapping keys silently accepted;
  9. a flow sequence's trailing comma refused;
  10. the indentation indicator (`|2`) ignored;
  11. comments dropped on round trip;
  12. key order changed on round trip.

## Sessions

| # | Session | Success |
|---|---|---|
| 1 | The scanner: tokens for every YAML 1.2 construct, with line and column, and the test suite's error cases refused | The suite's error cases refused at the right place; bugs 5 and 7 caught |
| 2 | The parser: events for block and flow collections, every scalar style, anchors, aliases, tags and documents | The suite's expected events on every case; bugs 4, 6, 8, 9 and 10 caught |
| 3 | Construction: events to Python data, the core schema, merge keys refused or handled as decided | The suite's JSON on every case that has one |
| 4 | The emitter complete: flow and block styles, every scalar style chosen safely, anchors for shared values | Zero differences on 100,000 documents through PyYAML and ruamel.yaml; bugs 1 to 3 caught |
| 5 | Round trips: a document model that keeps comments, blank lines, order, indentation and quoting, and edits in place | Byte-identical round trips on 100,000 documents; bugs 11 and 12 caught |
| 6 | The command line: `get`, `set`, `delete`, `fmt`, and conversion to and from JSON | The same results through the command as through the library |
| 7 | Scale: the 50 MB document, profiling and benchmarks | Within budget; benchmarks fail the build on regression |

## Out of scope

YAML 1.1-only features beyond warning about them (sexagesimal numbers, `<<` merge keys
unless decided otherwise in session 3), custom Python object tags, and schema validation.
The hours go to exact parsing and faithful round trips.
