from __future__ import annotations

import unicodedata

from src.processing.normalize import (
    CRITICAL_UNICODE_ISSUES,
    find_unicode_issues,
    is_unicode_valid,
    normalize_text,
)
from tests.conftest import BURMESE_SAMPLE


def test_normalize_text_nfc_and_collapse_whitespace():
    raw = "  " + BURMESE_SAMPLE.replace(" ", "\t") + "\n"
    normalized = normalize_text(raw)
    assert normalized == BURMESE_SAMPLE
    assert unicodedata.is_normalized("NFC", normalized)


def test_valid_burmese_sample_has_no_critical_issues():
    issues = find_unicode_issues(BURMESE_SAMPLE)
    assert not (set(issues) & CRITICAL_UNICODE_ISSUES)
    assert is_unicode_valid(BURMESE_SAMPLE)


def test_non_nfc_is_informational_only():
    composed = BURMESE_SAMPLE + " \u00e9"
    decomposed = unicodedata.normalize("NFD", composed)
    assert decomposed != composed
    issues = find_unicode_issues(decomposed)
    assert "not_nfc" in issues
    assert not (set(issues) & CRITICAL_UNICODE_ISSUES)


def test_unicode_issue_detection():
    assert "replacement_character" in find_unicode_issues("abc \ufffd")
    assert "control_character" in find_unicode_issues("abc \x01")
    assert "format_character" in find_unicode_issues("abc\u200b")
    assert "unexpected_whitespace" in find_unicode_issues(" abc")
    assert "unexpected_whitespace" in find_unicode_issues("abc  def")
    assert "missing_myanmar_script" in find_unicode_issues("hello world")
    assert "leading_combining_mark" in find_unicode_issues("\u0301" + BURMESE_SAMPLE)


def test_surrogate_detection():
    assert "surrogate" in find_unicode_issues("abc \ud800")
