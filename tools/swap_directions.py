"""Replace the 'Which way do I write' layer's content in marinelife.svg with the
current alphabet/directions.svg (Swan's compass). Backs the file up first."""
import os, re, shutil, time, subprocess, sys
DOC = os.path.expanduser('~/Documents/marinelife.svg')
out = subprocess.run(['osascript', '-e', 'tell application "System Events" to get name of every window of process "inkscape"'],
                     capture_output=True, text=True).stdout
assert 'marinelife' not in out, 'marinelife.svg is open in Inkscape: close it first'
def body(path):
    b = open(path, encoding='utf-8').read()
    b = re.sub(r'^.*?<svg[^>]*>', '', b, flags=re.S).rsplit('</svg>', 1)[0]
    return b.replace('id="ah"', 'id="ah-directions"').replace('url(#ah)', 'url(#ah-directions)')
old, new = body(sys.argv[1]), body(os.path.expanduser('~/claude-work/marine/alphabet/directions.svg'))
s = open(DOC, encoding='utf-8').read()
assert s.count(old) == 1, 'the page was changed in Inkscape; not touching it'
bak = f'{DOC}.bak-{time.strftime("%Y%m%d-%H%M%S")}-before-compass'
shutil.copy2(DOC, bak)
open(DOC, 'w', encoding='utf-8').write(s.replace(old, new))
print('backup', bak)
