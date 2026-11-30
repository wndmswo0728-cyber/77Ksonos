import sys, re, html
s = open(sys.argv[1], errors='ignore').read()
parts = re.findall(r'<text[^>]*>(.*?)</text>', s, flags=re.S)
open(sys.argv[2], 'w').write(''.join(html.unescape(p) for p in parts))
