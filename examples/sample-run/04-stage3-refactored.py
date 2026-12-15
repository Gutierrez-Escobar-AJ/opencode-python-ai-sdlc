#!/usr/bin/env python3
"""Redact high-risk credentials from .log/.jsonl files and optionally emails.

Usage:
    python secret_log_redactor.py --input sample.log --output out.log [--redact-emails]
"""

import json
import os
import re
import stat
import sys
import tempfile

PLACEHOLDER_BEARER = "[REDACTED:BEARER_TOKEN]"
PLACEHOLDER_OPENAI = "[REDACTED:OPENAI_KEY]"
PLACEHOLDER_GITHUB = "[REDACTED:GITHUB_TOKEN]"
PLACEHOLDER_AWS = "[REDACTED:AWS_ACCESS_KEY]"
PLACEHOLDER_SECRET = "[REDACTED:SECRET]"
PLACEHOLDER_EMAIL = "[REDACTED:EMAIL]"

_PLACEHOLDER_SPLIT_RE = re.compile(r"(\[REDACTED:[^\]]*\])")

_BEARER_RE = re.compile(
    r"(?<![A-Za-z0-9_])(?i:Bearer)\s+"
    r"(?P<token>[A-Za-z0-9._~+/-]+=*)(?![A-Za-z0-9._~+/-=])"
)

_OPENAI_RE = re.compile(
    r"(?<![A-Za-z0-9_-])sk-[A-Za-z0-9_-]{8,}(?![A-Za-z0-9_-])"
)

_GITHUB_RE = re.compile(
    r"(?<![A-Za-z0-9_])ghp_[A-Za-z0-9]{16,}(?![A-Za-z0-9_])"
)

_AWS_RE = re.compile(
    r"(?<![A-Za-z0-9])AKIA[A-Z0-9]{16}(?![A-Za-z0-9])"
)

_KEY_SUFFIX_PATTERN = (
    r"(?:password|passwd|pwd|secret(?:[_.-]key)?|token|api[_.-]?key)"
)
_KEY_PATTERN = (
    r"(?<![A-Za-z0-9_.-])"
    r"(?P<key>"
    r'"[^"\r\n]*' + _KEY_SUFFIX_PATTERN + r'"'
    r"|'[^'\r\n]*" + _KEY_SUFFIX_PATTERN + r"'"
    r"|[A-Za-z0-9_.-]*" + _KEY_SUFFIX_PATTERN +
    r")"
)
_ASSIGN_SEPARATOR = r"[^\S\r\n]*[:=][^\S\r\n]*"
_DOUBLE_QUOTED_VALUE = r'"(?P<dq>(?:\\.|[^"\\\r\n])*)"'
_SINGLE_QUOTED_VALUE = r"'(?P<sq>(?:\\.|[^'\\\r\n])*)'"
_LOG_UNQUOTED_VALUE = r'(?P<uq>(?!["\'])[^\s,;}\]]+)'
_JSON_UNQUOTED_VALUE = (
    r'(?P<uq>(?!["\'\[\{])(?:\\.|[^\s,;}\]"\'])+)'
)

_ASSIGN_LOG_RE = re.compile(
    _KEY_PATTERN + _ASSIGN_SEPARATOR + r"(?:"
    + _DOUBLE_QUOTED_VALUE + r"|"
    + _SINGLE_QUOTED_VALUE + r"|"
    + _LOG_UNQUOTED_VALUE + r")",
    re.IGNORECASE | re.ASCII,
)
_ASSIGN_JSON_RE = re.compile(
    _KEY_PATTERN + _ASSIGN_SEPARATOR + r"(?:"
    + _DOUBLE_QUOTED_VALUE + r"|"
    + _SINGLE_QUOTED_VALUE + r"|"
    + _JSON_UNQUOTED_VALUE + r")",
    re.IGNORECASE | re.ASCII,
)

_EMAIL_RE = re.compile(
    r"[A-Za-z0-9._%+-]+@"
    r"(?:[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?\.)+"
    r"[A-Za-z]{2,63}"
)

_KEY_SUFFIXES = (
    "password",
    "passwd",
    "pwd",
    "secret",
    "secret_key",
    "token",
    "api_key",
    "apikey",
)


class PipelineError(Exception):
    """Controlled, user-facing pipeline failure."""


def _write_error(message):
    """Write a single concise error line to stderr."""
    text = str(message).replace("\r", " ").replace("\n", " ")
    sys.stderr.write("error: " + text + "\n")


def _parse_args(argv):
    """Parse the three contract options deterministically."""
    input_arg = None
    output_arg = None
    redact_emails = False
    index = 0
    while index < len(argv):
        token = argv[index]
        if token == "--redact-emails":
            redact_emails = True
            index += 1
        elif token == "--input" or token.startswith("--input="):
            if token == "--input":
                if index + 1 >= len(argv):
                    raise PipelineError("missing value for --input")
                value = argv[index + 1]
                index += 2
            else:
                value = token[len("--input="):]
                index += 1
            if value == "":
                raise PipelineError("empty value for --input")
            if input_arg is not None:
                raise PipelineError("option --input specified more than once")
            input_arg = value
        elif token == "--output" or token.startswith("--output="):
            if token == "--output":
                if index + 1 >= len(argv):
                    raise PipelineError("missing value for --output")
                value = argv[index + 1]
                index += 2
            else:
                value = token[len("--output="):]
                index += 1
            if value == "":
                raise PipelineError("empty value for --output")
            if output_arg is not None:
                raise PipelineError("option --output specified more than once")
            output_arg = value
        else:
            if token.startswith("-"):
                raise PipelineError("unknown option")
            raise PipelineError("unexpected argument")
    if input_arg is None:
        raise PipelineError("--input is required")
    if output_arg is None:
        raise PipelineError("--output is required")
    return input_arg, output_arg, redact_emails


def _paths_refer_to_same_file(input_arg, output_arg):
    # FIX: [F-002] reject same file via hardlink/symlink/canonical equivalence
    """Check whether input and output paths resolve to the same file."""
    try:
        if os.path.exists(output_arg) and os.path.samefile(input_arg, output_arg):
            return True
    except OSError:
        pass
    try:
        if os.path.realpath(input_arg) == os.path.realpath(output_arg):
            return True
    except OSError:
        pass
    try:
        return os.path.abspath(input_arg) == os.path.abspath(output_arg)
    except OSError:
        return False


def _validate_paths(input_arg, output_arg):
    """Fail closed when input/output paths violate contract preconditions."""
    if not os.path.exists(input_arg):
        raise PipelineError("input path does not exist")
    try:
        input_stat = os.stat(input_arg)
    except OSError:
        raise PipelineError("input path cannot be accessed")
    if not stat.S_ISREG(input_stat.st_mode):
        raise PipelineError("input path is not a regular file")
    extension = os.path.splitext(input_arg)[1].lower()
    if extension not in (".log", ".jsonl"):
        raise PipelineError("unsupported input extension")
    if not os.access(input_arg, os.R_OK):
        raise PipelineError("input file is not readable")
    if os.path.isdir(output_arg):
        raise PipelineError("output path is a directory")
    if _paths_refer_to_same_file(input_arg, output_arg):
        raise PipelineError("input and output refer to the same file")
    output_directory = os.path.dirname(os.path.abspath(output_arg))
    if not os.path.isdir(output_directory):
        raise PipelineError("output parent directory does not exist")
    if not os.access(output_directory, os.W_OK | os.X_OK):
        raise PipelineError("output parent directory is not writable")


def _normalized_key_matches(key_text):
    """Return True when the normalized key equals or ends with a target suffix."""
    if (
        len(key_text) >= 2
        and key_text[0] in ('"', "'")
        and key_text[-1] == key_text[0]
    ):
        key_text = key_text[1:-1]
    normalized = key_text.lower().replace("-", "_").replace(".", "_")
    return any(
        normalized == suffix or normalized.endswith(suffix)
        for suffix in _KEY_SUFFIXES
    )


def _sub_protected(text, pattern, callback):
    """Apply a regex only outside existing [REDACTED:...] placeholder spans."""
    parts = _PLACEHOLDER_SPLIT_RE.split(text)
    total = 0
    for index in range(0, len(parts), 2):
        segment = parts[index]
        if not segment:
            continue
        local_count = 0

        def replace_match(match):
            nonlocal local_count
            replacement = callback(match)
            if replacement is None:
                return match.group(0)
            local_count += 1
            return replacement

        parts[index] = pattern.sub(replace_match, segment)
        total += local_count
    return "".join(parts), total


def _bearer_callback(match):
    token = match.group("token")
    if not token:
        return None
    prefix = match.group(0)[: match.start("token") - match.start()]
    return prefix + PLACEHOLDER_BEARER


def _constant_callback(placeholder):
    def callback(match):
        return placeholder
    return callback


_OPENAI_CALLBACK = _constant_callback(PLACEHOLDER_OPENAI)
_GITHUB_CALLBACK = _constant_callback(PLACEHOLDER_GITHUB)
_AWS_CALLBACK = _constant_callback(PLACEHOLDER_AWS)
_EMAIL_CALLBACK = _constant_callback(PLACEHOLDER_EMAIL)


def _make_assign_callback(json_mode):
    def callback(match):
        key_text = match.group("key")
        if not _normalized_key_matches(key_text):
            return None
        original = match.group(0)
        value = match.group("dq")
        if value is not None:
            if value == "" or value.startswith("[REDACTED:"):
                return None
            start = match.start("dq") - match.start()
            end = match.end("dq") - match.start()
            return original[:start] + PLACEHOLDER_SECRET + original[end:]
        value = match.group("sq")
        if value is not None:
            if value == "" or value.startswith("[REDACTED:"):
                return None
            start = match.start("sq") - match.start()
            end = match.end("sq") - match.start()
            return original[:start] + PLACEHOLDER_SECRET + original[end:]
        value = match.group("uq")
        if not value or value.startswith("[REDACTED:"):
            return None
        start = match.start("uq") - match.start()
        replacement = PLACEHOLDER_SECRET
        if json_mode and key_text.startswith('"'):
            replacement = '"' + PLACEHOLDER_SECRET + '"'
        return original[:start] + replacement
    return callback


_ASSIGN_LOG_CALLBACK = _make_assign_callback(False)
_ASSIGN_JSON_CALLBACK = _make_assign_callback(True)


def _redact_line(line, json_mode, redact_emails):
    """Apply all redaction rules to a single line in the forced order."""
    if json_mode:
        assign_re = _ASSIGN_JSON_RE
        assign_callback = _ASSIGN_JSON_CALLBACK
    else:
        assign_re = _ASSIGN_LOG_RE
        assign_callback = _ASSIGN_LOG_CALLBACK
    total = 0
    text = line
    text, count = _sub_protected(text, _BEARER_RE, _bearer_callback)
    total += count
    text, count = _sub_protected(text, _OPENAI_RE, _OPENAI_CALLBACK)
    total += count
    text, count = _sub_protected(text, _GITHUB_RE, _GITHUB_CALLBACK)
    total += count
    text, count = _sub_protected(text, _AWS_RE, _AWS_CALLBACK)
    total += count
    text, count = _sub_protected(text, assign_re, assign_callback)
    total += count
    if redact_emails:
        text, count = _sub_protected(text, _EMAIL_RE, _EMAIL_CALLBACK)
        total += count
    return text, total


def _process_file(input_path, output_stream, json_mode, redact_emails):
    """Stream input lines through redaction into the temporary output stream."""
    lines_processed = 0
    redactions = 0
    # FIX: [F-001] preserve exact input line terminators with newline=""
    with open(
        input_path, "r", encoding="utf-8", errors="strict", newline=""
    ) as input_file:
        for line_number, line in enumerate(input_file, 1):
            lines_processed += 1
            if json_mode and line.strip():
                try:
                    json.loads(line)
                except (ValueError, RecursionError):
                    raise PipelineError("invalid JSON on line " + str(line_number))
            redacted_line, count = _redact_line(line, json_mode, redact_emails)
            if json_mode and line.strip():
                try:
                    json.loads(redacted_line)
                except (ValueError, RecursionError):
                    raise PipelineError(
                        "redaction produced invalid JSON on line " + str(line_number)
                    )
            output_stream.write(redacted_line)
            redactions += count
    return lines_processed, redactions


def main(argv=None):
    """Run the CLI and return the process exit code."""
    if argv is None:
        argv = sys.argv[1:]
    temp_path = None
    try:
        input_arg, output_arg, redact_emails = _parse_args(argv)
        _validate_paths(input_arg, output_arg)
        json_mode = os.path.splitext(input_arg)[1].lower() == ".jsonl"
        output_directory = os.path.dirname(os.path.abspath(output_arg))
        fd, temp_path = tempfile.mkstemp(
            prefix=".secret_log_redactor.", dir=output_directory
        )
        fd_owned = True
        try:
            # FIX: [F-001] preserve exact output line terminators with newline=""
            output_file = os.fdopen(
                fd, "w", encoding="utf-8", errors="strict", newline=""
            )
            fd_owned = False
            with output_file:
                lines_processed, redactions = _process_file(
                    input_arg, output_file, json_mode, redact_emails
                )
            os.replace(temp_path, output_arg)
            temp_path = None
        finally:
            if fd_owned:
                try:
                    os.close(fd)
                except OSError:
                    pass
        summary = {
            "status": "ok",
            "lines_processed": lines_processed,
            "redactions_applied": redactions,
            "output": output_arg,
        }
        sys.stdout.write(json.dumps(summary, separators=(",", ":")) + "\n")
        return 0
    except PipelineError as exc:
        _write_error(str(exc))
        return 1
    except UnicodeDecodeError:
        _write_error("input is not valid UTF-8")
        return 1
    except OSError:
        _write_error("I/O error")
        return 1
    except Exception:
        _write_error("unexpected internal failure")
        return 1
    finally:
        if temp_path is not None:
            try:
                os.unlink(temp_path)
            except OSError:
                pass


if __name__ == "__main__":
    sys.exit(main())
