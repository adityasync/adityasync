"""Render the current README as a local full-profile preview."""
from pathlib import Path
from markdown_it import MarkdownIt

root = Path(__file__).resolve().parents[1]
source = (root / 'README.md').read_text()
body = MarkdownIt('commonmark', {'html': True}).render(source)
body = body.replace('src="./', f'src="{root.as_uri()}/')
page = '''<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Aditya — full profile preview</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#0d1117;color:#e6edf3;font:16px/1.6 system-ui,sans-serif}
main{max-width:1100px;margin:24px auto;padding:32px;border:1px solid #30363d;border-radius:8px}
img{max-width:100%;vertical-align:middle}h2{border-bottom:1px solid #30363d;padding-bottom:8px;margin-top:32px}
a{color:#ffc300;text-decoration:none}a:hover{text-decoration:underline}p img[height]{margin:4px}
@media(max-width:600px){main{margin:0;padding:16px;border:0}body{font-size:14px}}
</style></head><body><main>''' + body + '</main></body></html>'
output = Path('/tmp/profile-preview.html')
output.write_text(page)
print(output)
