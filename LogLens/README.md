# LogLens

A small, dependency-free command-line utility for searching and summarizing text logs.

## Features

- Search log files by severity (`DEBUG`, `INFO`, `WARNING`, `ERROR`, or `CRITICAL`).
- Filter by a literal phrase or regular expression.
- Read from a file or standard input.
- Print matching line numbers, counts, or machine-readable JSON.
- Gracefully handle unknown log formats: lines without a recognized severity are classified as `UNKNOWN`.

## Requirements

- Python 3.10 or newer

## Install

```bash
python -m pip install .
```

For development, install the project in editable mode:

```bash
python -m pip install -e .
```

## Usage

```bash
loglens examples/sample.log
loglens examples/sample.log --level ERROR
loglens examples/sample.log --contains "connection refused"
loglens examples/sample.log --regex "timeout|refused" --ignore-case
loglens examples/sample.log --level WARNING --json
cat examples/sample.log | loglens - --count
```

Use `python -m loglens` instead of `loglens` when running from a source checkout without installing the console entry point.

## Severity matching

Severity matching is exact after normalizing `WARN` to `WARNING` and `FATAL` to `CRITICAL`. A line with no recognized severity is `UNKNOWN`.

## Development and tests

```bash
python -m unittest discover -s tests -v
```

## License

MIT. See [LICENSE](LICENSE).
