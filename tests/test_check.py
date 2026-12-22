"""tools/check.py must catch what it promises to catch."""
import check

LIMITS = {'lines': 3, 'line_length': 10, 'older_code': {'old.py': {'lines': 5, 'long_lines': 1}},
          'older_weight': {'site/data/old.js': 9}, 'weight_kb': {'site/data/': 3, 'site/': 1}}


def test_new_code_follows_the_limits_and_old_code_cannot_grow():
    assert list(check.check_code_size('new.py', 'a\nb\nc', LIMITS)) == []
    assert len(list(check.check_code_size('new.py', 'a\nb\nc\nd', LIMITS))) == 1
    assert list(check.check_code_size('old.py', 'a\nb\nc\nd\n' + 'x' * 11, LIMITS)) == []
    assert len(list(check.check_code_size('old.py', '\n'.join(['x' * 11] * 6), LIMITS))) == 2


def test_weight_uses_the_closest_folder():
    assert list(check.check_weight('site/data/a.json', 2500, LIMITS)) == []
    assert len(list(check.check_weight('site/data/a.json', 3500, LIMITS))) == 1
    assert list(check.check_weight('site/data/old.js', 8500, LIMITS)) == []


def test_pages_have_no_inline_code_and_no_outside_files():
    fine = '<script src="/a.js"></script><script type="application/ld+json">{}</script><a href="https://example.org">x</a>'
    assert list(check.check_page('site/a.html', fine, [])) == []
    wrong = '<script>x()</script><p onclick="x()">x</p><img src="https://example.org/a.png">'
    assert len(list(check.check_page('site/a.html', wrong, []))) == 3


def test_every_data_file_needs_a_contract():
    assert list(check.check_contract(['site/data/a.json'], '| `site/data/a.json` |')) == []
    assert len(list(check.check_contract(['site/data/a.json'], ''))) == 1
    assert list(check.check_contract(['site/data/previews/18306.json'], '`site/data/previews/<event_id>.json`')) == []


def test_keys_are_found():
    assert check.SECRETS.search('token = "ghp_' + 'a' * 36 + '"')
    assert not check.SECRETS.search('the secret INBOX_KEY, set by the owner in Cloudflare')
