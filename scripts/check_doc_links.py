"""Fail on missing relative Markdown link targets (external links excluded)."""
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit

root = Path(__file__).resolve().parents[1]
errors = []
for path in root.rglob('*.md'):
    if any(part.startswith('.') for part in path.relative_to(root).parts):
        continue
    text = re.sub(r'```.*?```', '', path.read_text(), flags=re.S)
    for link in re.findall(r'!?\[[^\]]*\]\(([^\s)]+)(?:\s+"[^"]*")?\)', text):
        url = urlsplit(link.strip('<>'))
        if url.scheme or url.netloc or not url.path:
            continue
        target = root / unquote(url.path).lstrip('/') if url.path.startswith('/') else path.parent / unquote(url.path)
        if not target.exists():
            errors.append(f'{path.relative_to(root)}: {link}')
if errors:
    raise SystemExit('\n'.join(errors))
print('All local documentation link targets exist')
