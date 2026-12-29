"""CHG-MW-033: the ten shared watch-site privacy rules (owner GO t1311u, 15 Dec 2026)
appear word for word, in order, in a numbered list on the privacy page and in the
method page's privacy section.

The expected texts below are copied from the approved rules file (lines 3-12).
"""
import hashlib
import html
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent

RULES = [
    "Politicians, officials and very public figures are named in their public role, with sources, even when they're accused or caught up in a scandal over public funds. The same rule applies on every site.",
    'People convicted by a court may be named.',
    'Private people who are accused, arrested or out on bail get initials or a description, like "a man, 34". Junior police officers count as private people here.',
    "Children are never named and their school is never given, whether they're a victim, a witness or accused, living or dead. We only link the article.",
    'Dead adults may be named the way the source names them.',
    'Places stay at town or police-station level, with no suburb, village, street, farm name or mall.',
    'Private people are never doxxed. That means no home address, phone, email, ID number, account details or family members.',
    "Source links are always kept and never dropped. If a link's address or headline breaks these rules, only our link text changes, to the outlet and date.",
    "Claims stay marked Alleged until they're proven or a court rules, and every fact has a source.",
    "Anything naming a private person gets a privacy review before it's published. Corrections and removal requests go to privacy@grokforum.site.",
]


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    out = tmp_path_factory.mktemp("privacy_rules") / "_site"
    subprocess.run([sys.executable, str(ROOT / "scripts" / "build_site.py"), "--out", str(out)],
                   check=True, cwd=ROOT, capture_output=True)
    return out


def rules_list(page_html):
    sections = re.findall(r'<section id="privacy-rules">(.*?)</section>', page_html, re.S)
    assert len(sections) == 1, "expected exactly one privacy-rules section"
    ols = re.findall(r"<ol>(.*?)</ol>", sections[0], re.S)
    assert len(ols) == 1, "expected exactly one <ol> in the privacy-rules section"
    return re.findall(r"<li>(.*?)</li>", ols[0], re.S)


def test_rules_constant_matches_approved_text():
    sys.path.insert(0, str(ROOT / "scripts"))
    import build_site
    assert build_site.WATCH_PRIVACY_RULES == RULES


@pytest.mark.parametrize("rel", ["privacy/index.html", "method/index.html"])
def test_ten_rules_verbatim_in_order_in_numbered_list(built, rel):
    page = (built / rel).read_text(encoding="utf-8")
    items = rules_list(page)
    assert len(items) == 10
    # As the builder emits it: html.escape(..., quote=True).
    assert items == [html.escape(r, quote=True) for r in RULES]
    # And the decoded text is the approved wording itself.
    assert [html.unescape(i) for i in items] == RULES
    # The numbered list is the one rendered for these rules, introduced by the lead-in.
    assert "<p>These rules apply on every Watch site:</p><ol>" in page


def test_privacy_page_keeps_noindex_and_existing_notice(built):
    page = (built / "privacy" / "index.html").read_text(encoding="utf-8")
    assert '<meta name="robots" content="noindex, nofollow">' in page
    assert (built / "robots.txt").read_text(encoding="utf-8") == "User-agent: *\nDisallow: /\n"
    assert '<div class="draft" role="note"><strong>DRAFT.</strong> This site is an unfinished draft' in page
    for kept in ("<h1>Privacy</h1>", "<h2>What is published</h2>", "<h2>What is not published</h2>",
                 "<h2>Corrections and removal</h2>", "<h2>Who is responsible</h2>",
                 'Report errors to <a href="mailto:privacy@grokforum.site">privacy@grokforum.site</a>'):
        assert kept in page, kept


OLD_CONTRADICTIONS = ("are never named", "described by role, never named",
                      "private individuals who appear in a story are never named")


def _without_rules(page_html):
    return re.sub(r'<section id="privacy-rules">.*?</section>', " ", page_html, flags=re.S)


@pytest.mark.parametrize("rel", ["privacy/index.html", "method/index.html"])
def test_old_never_named_wording_gone_outside_rule_4(built, rel):
    page = (built / rel).read_text(encoding="utf-8")
    rest = html.unescape(_without_rules(page)).lower()
    for phrase in OLD_CONTRADICTIONS:
        assert phrase not in rest, phrase
    # Rule 4 itself still says children are never named, inside the rules section only.
    rules = html.unescape(page).lower()
    assert "children are never named and their school is never given" in rules


def test_no_built_page_keeps_old_never_named_wording(built):
    bad = []
    for path in sorted(built.rglob("*.html")):
        rest = html.unescape(_without_rules(path.read_text(encoding="utf-8"))).lower()
        if any(p in rest for p in OLD_CONTRADICTIONS):
            bad.append(str(path.relative_to(built)))
    assert not bad, bad


def test_privacy_page_explains_naming_by_the_rules(built):
    vis = html.unescape(re.sub(r"<[^>]+>", " ",
                               (built / "privacy" / "index.html").read_text(encoding="utf-8")))
    assert ('Private people who appear in a story are named only as the privacy rules below allow: '
            'for example, people convicted by a court (rule 2) and dead adults as the source names '
            'them (rule 5). Other private people are described by role, initials or a description '
            'such as "a man, 34".') in re.sub(r"\s+", " ", vis)


def test_method_page_rules_come_after_the_privacy_sentence(built):
    page = (built / "method" / "index.html").read_text(encoding="utf-8")
    sentence = "Whether a private person may be named is set by the privacy rules below"
    assert sentence in page
    assert page.index(sentence) < page.index('<section id="privacy-rules">')


# Reviewer A, finding 1: pin the rules to the shared rules file by its sha256.
# The file is rebuilt from the builder's constant: heading line, blank line, then
# "1. " to "10. " plus each rule, each line ending in a newline.
SHARED_RULES_HEADING = ("# Watch sites: privacy rules (owner GO 15 Dec 2026, t1311u) - apply on every "
                        "watch site and publish in each privacy notice")
SHARED_RULES_SHA256 = "f6cde1ea89012d262997dcc350015ed3be709dc9c6bcbbdab8e1f24f19bda85c"


def rebuild_shared_rules_file(rules):
    text = SHARED_RULES_HEADING + "\n\n" + "".join(
        f"{i}. {rule}\n" for i, rule in enumerate(rules, 1))
    return text.encode("utf-8")


def test_builder_rules_rebuild_the_shared_rules_file():
    sys.path.insert(0, str(ROOT / "scripts"))
    import build_site
    assert hashlib.sha256(rebuild_shared_rules_file(build_site.WATCH_PRIVACY_RULES)).hexdigest() \
        == SHARED_RULES_SHA256


def test_expected_rules_in_this_file_rebuild_the_shared_rules_file():
    assert hashlib.sha256(rebuild_shared_rules_file(RULES)).hexdigest() == SHARED_RULES_SHA256


@pytest.mark.parametrize("rel", ["privacy/index.html", "method/index.html"])
def test_privacy_rule_interpretation_notes_present(built, rel):
    """Owner 29 Dec 2026 interpretation notes for rules 1 and 4 appear without altering the ten rules."""
    vis = html.unescape(re.sub(r"<[^>]+>", " ", (built / rel).read_text(encoding="utf-8")))
    vis = re.sub(r"\s+", " ", vis)
    assert 'Rule 1 ("officials"): means people in the public eye with public functions.' in vis
    assert "Junior staff are not automatically named." in vis
    assert "Rule 4 (children): items about children are handled tactfully." in vis
    assert "A neutral heading with no child's name (or school) is allowed." in vis
    assert "Rule 3 is unchanged: junior police officers stay private people and get initials or a description by default, and any exception needs a case-by-case owner decision on the exact context." in vis


def test_methodology_keeps_rule_3_for_junior_police():
    text = (ROOT / "docs" / "METHODOLOGY.md").read_text(encoding="utf-8")
    assert "Rule 3 is unchanged: junior police officers stay private people and get initials or a description by default, and any exception needs a case-by-case owner decision on the exact context." in text
