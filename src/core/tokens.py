"""Build-time access to core/tokens.css, so Python generators use the same
values as the CSS (one source of truth).

  TOKENS['accent']      -> '#2EC4B6'   (raw value, for SVG attributes / files)
  var('accent')         -> 'var(--cf-accent)'
  tokenize_styles(html) -> every hex colour inside style="..." and <style>
                           blocks that matches a token becomes var(--cf-…)
"""
import os, re

_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tokens.css')
TOKENS = dict(re.findall(r'--cf-([\w-]+):\s*([^;]+?);', open(_PATH).read()))

HEX = re.compile(r'#[0-9a-fA-F]{3,8}\b')


def norm(h):
    """'#FFF' -> '#ffffff', '#0007' -> '#00000077'."""
    h = h.lower().lstrip('#')
    if len(h) in (3, 4):
        h = ''.join(c * 2 for c in h)
    return '#' + h


def var(name):
    assert name in TOKENS, 'unknown token --cf-' + name
    return f'var(--cf-{name})'


# hex value -> token name (first definition wins; only plain colour tokens)
_BY_HEX = {}
for _n, _v in TOKENS.items():
    if HEX.fullmatch(_v.strip()):
        _BY_HEX.setdefault(norm(_v.strip()), _n)


def _hex_to_var(m):
    h = norm(m.group(0))
    if h in _BY_HEX:
        return var(_BY_HEX[h])
    if len(h) == 9 and h[:7] in _BY_HEX:   # token colour + alpha
        pct = round(int(h[7:], 16) / 255 * 100)
        return f'color-mix(in srgb,{var(_BY_HEX[h[:7]])} {pct}%,transparent)'
    return m.group(0)


def tokenize_styles(s):
    """Swap token-valued hex colours for var(--cf-…) inside CSS only
    (style attributes and <style> blocks). SVG presentation attributes and
    script are left alone: var() does not work there."""
    s = re.sub(r'style="[^"]*"', lambda m: HEX.sub(_hex_to_var, m.group(0)), s)
    s = re.sub(r'(<style[^>]*>)(.*?)(</style>)', lambda m: m.group(1) + HEX.sub(_hex_to_var, m.group(2)) + m.group(3), s, flags=re.S)
    return s
