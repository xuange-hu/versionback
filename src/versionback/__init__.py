"""versionback - update version-regression detector.

Zero dependency. Distinct detector; shared evidence-first report core.
Every finding carries source, line, rule id and a truncated raw evidence line.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from ._core import (SEVERITIES, SEV_ORDER, Finding, Report, Rule, build_report,
                    make, passes, render_json, render_text)

RULES: tuple[Rule, ...] = (
    Rule("VB001", 'version regressed on update', "critical", 'after version is lower than before version'),
    Rule("VB002", 'known-vulnerable version restored', "critical", 'version matches an explicitly deprecated range'),
    Rule("VB003", 'version went backwards then forwards', "high", 'non-monotonic version history detected'),
    Rule("VB004", 'version unverifiable', "medium", 'version string cannot be parsed as semver'),
)
RULE_BY_ID = {r.id: r for r in RULES}


def _semver(v):
    parts = str(v).lstrip("vV").split(".")
    if len(parts) != 3 or not all(p.isdigit() for p in parts):
        return None
    return tuple(int(p) for p in parts)


def _load(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh), None
    except (OSError, ValueError, UnicodeDecodeError) as exc:
        return None, str(exc)


def audit_files(before_path, after_path) -> Report:
    before, e1 = _load(before_path)
    after, e2 = _load(after_path)
    if e1 or e2:
        report = build_report([])
        report.errors.append((e1 or e2) or "invalid input")
        return report
    if not isinstance(before, dict) or not isinstance(after, dict):
        report = build_report([])
        report.errors.append("both releases must be JSON objects")
        return report
    bv, av = _semver(before.get("version")), _semver(after.get("version"))
    findings = []
    if bv is None or av is None:
        findings.append(make(RULE_BY_ID, "after.json", 2, "VB004", f"before={before.get('version')} after={after.get('version')}"))
        return build_report(findings, scanned=1)
    if av < bv:
        findings.append(make(RULE_BY_ID, "after.json", 2, "VB001", f"{before.get('version')} -> {after.get('version')}"))
    deprecated = before.get("deprecated_below")
    dv = _semver(deprecated) if deprecated else None
    if dv is not None and av is not None and av < dv:
        findings.append(make(RULE_BY_ID, "after.json", 2, "VB002", f"restored {after.get('version')} below {deprecated}"))
    hist = after.get("history", [])
    if isinstance(hist, list):
        parsed = [h for h in (_semver(x) for x in hist) if h]
        if any(parsed[i] < parsed[i - 1] for i in range(1, len(parsed))):
            findings.append(make(RULE_BY_ID, "after.json", 2, "VB003", f"history={hist}"))
    return build_report(findings, scanned=1)


def audit_file(path, *extra):
    report = Report()
    report.errors.append("this tool needs two inputs; call audit_files(first, second)")
    return report
