"""Daily copy of the HATZOL public feeds into data/*.json (the pages' backup copy) and fresh sitemap dates.

The pages already load the live feed in the browser. This keeps the backup copy and the sitemap's lastmod
current, so a visitor never sees week-old numbers when the live feed is slow, and Google sees a fresh date.
Safety: a feed is only taken when it parses, has a data_to date not older than the copy we hold, and is at
least half the size of that copy. Anything else keeps the last good file. Run by .github/workflows/daily-data.yml.
"""
import json, re, sys, urllib.request
from datetime import datetime, timezone, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FEED = 'https://dxblookup.hatzol.com/api/public/community-feed.php?c='
# feed slug -> pages that use it (the home page and Nad Al Sheba also use the market feed)
SLUGS = {
    'dubai-market': ['', 'nad-al-sheba-gardens'],
    'nad-al-sheba-gardens': ['nad-al-sheba-gardens'], 'the-acres': ['the-acres'], 'opal-gardens': ['opal-gardens'],
    'tilal-al-ghaf': ['tilal-al-ghaf'], 'the-valley': ['the-valley'], 'dubai-hills': ['dubai-hills'],
    'dubai-hills-villas': ['dubai-hills-villas'], 'jvc': ['jvc'], 'arabian-ranches': ['arabian-ranches'],
    'arabian-ranches-2': ['arabian-ranches-2'], 'arabian-ranches-3': ['arabian-ranches-3'],
}

def fetch(slug):
    req = urllib.request.Request(FEED + slug, headers={'User-Agent': 'asktalha-daily-sync'})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()

def main():
    today = datetime.now(timezone(timedelta(hours=4))).strftime('%Y-%m-%d')
    changed_pages, problems = set(), []
    for slug, pages in SLUGS.items():
        path = ROOT / 'data' / f'{slug}.json'
        old_raw = path.read_bytes() if path.exists() else b''
        old = json.loads(old_raw) if old_raw else {}
        try:
            raw = fetch(slug)
            new = json.loads(raw)
        except Exception as e:  # network or bad JSON: keep the last good copy
            problems.append(f'{slug}: {e}')
            continue
        if not new.get('data_to') or new['data_to'] < old.get('data_to', ''):
            problems.append(f"{slug}: data_to {new.get('data_to')} older than {old.get('data_to')}")
            continue
        if old_raw and len(raw) < len(old_raw) // 2:
            problems.append(f'{slug}: {len(raw)} bytes, less than half of {len(old_raw)}')
            continue
        if new.get('data_to') != old.get('data_to') or new.get('generated_at') != old.get('generated_at'):
            path.write_bytes(raw)
            changed_pages.update(pages)
            print(f"{slug}: updated, data to {new['data_to']}")
    if changed_pages:
        sm = ROOT / 'sitemap.xml'
        xml = sm.read_bytes().decode('utf-8')
        for page in changed_pages:
            loc = re.escape(f'https://asktalha.com/{page}/' if page else 'https://asktalha.com/')
            xml = re.sub(rf'(<loc>{loc}</loc>\s*<lastmod>)[^<]*', rf'\g<1>{today}', xml)
        sm.write_bytes(xml.encode('utf-8'))  # keep the file's own line endings
    for p in problems:
        print('KEPT OLD COPY ->', p)
    # fail the run (GitHub emails the owner) only when every feed failed: the feed server is down
    if len(problems) == len(SLUGS):
        sys.exit(1)

if __name__ == '__main__':
    main()
