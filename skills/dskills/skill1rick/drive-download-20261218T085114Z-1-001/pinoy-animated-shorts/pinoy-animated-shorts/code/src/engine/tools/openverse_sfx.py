#!/usr/bin/env python3
"""ENGINE tool: find and download a REAL sound effect (CC0 / CC BY only) from Openverse (openverse.org, mostly Freesound).
No account or key. Saves to public/<video>/sfx_sources/<name>.mp3 and adds a line to CREDITS.md beside it.

usage:
  python src/engine/tools/openverse_sfx.py <video_id> "<search words>" --list            # show the top 10 (title, length, licence)
  python src/engine/tools/openverse_sfx.py <video_id> "<search words>" <name> [--pick N]  # download result N (default 1)
example:
  python src/engine/tools/openverse_sfx.py 03_my_story "rooster crow" rooster-crowing --pick 2

Tips: name the sound concretely ("rooster crow", "crowd laughing", "page turn"), not "dramatic sound".
Titles lie: "newspaper rustle" once returned a paper-bin toss - read the title in --list before you pick.
CC BY sounds MUST be credited where you publish the video (copy CREDITS.md into your description)."""
import json, os, sys, urllib.parse, urllib.request

def search(q, n=10):
    url = 'https://api.openverse.org/v1/audio/?' + urllib.parse.urlencode({'q': q, 'license': 'cc0,by', 'page_size': 20})
    req = urllib.request.Request(url, headers={'User-Agent': 'animated-shorts-kit/1.2'})
    res = json.load(urllib.request.urlopen(req, timeout=30))['results']
    res = [r for r in res if r.get('license') in ('cc0', 'by') and r.get('url')]
    res.sort(key=lambda r: (0 if (r.get('duration') or 0) <= 15000 else 1))   # short clips first, keep relevance order
    return res[:n]

def main():
    a = sys.argv[1:]
    if len(a) < 2: sys.exit(__doc__)
    vid, q = a[0], a[1]
    root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
    res = search(q)
    if not res: sys.exit(f'no CC0/CC BY result for "{q}" - try other words')
    if '--list' in a or len(a) < 3:
        for i, r in enumerate(res, 1):
            print(f"{i:2d}. {r['title'][:50]:50s} {((r.get('duration') or 0) / 1000):5.1f}s  {r['license'].upper():4s} by {r.get('creator')}")
        return
    name = a[2]; pick = int(a[a.index('--pick') + 1]) if '--pick' in a else 1
    r = res[pick - 1]; ext = (r.get('filetype') or 'mp3').lower()
    out_dir = os.path.join(root, 'public', vid, 'sfx_sources'); os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, f'{name}.{ext}')
    req = urllib.request.Request(r['url'], headers={'User-Agent': 'animated-shorts-kit/1.2'})
    with urllib.request.urlopen(req, timeout=60) as src, open(out, 'wb') as f: f.write(src.read())
    lic = 'CC0 1.0 (no credit needed)' if r['license'] == 'cc0' else f"CC BY {r.get('license_version') or ''} (CREDIT REQUIRED)"
    line = f"- {name}.{ext}: \"{r['title']}\" by {r.get('creator')} - {lic} - {r.get('foreign_landing_url')}\n"
    cred = os.path.join(out_dir, 'CREDITS.md')
    if not os.path.exists(cred): open(cred, 'w', encoding='utf-8').write('# Sound credits (CC BY ones must be credited when you publish)\n\n')
    open(cred, 'a', encoding='utf-8').write(line)
    print('saved', out, '|', r['title'], '|', lic)

if __name__ == '__main__': main()
