"""Render the single release.json version into crawlable static public content."""
import argparse,json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SOURCES=['index.html','tr.html','ja.html','ko.html','es.html','pt-br.html','guides.html','support.html','ad-free-offline-video-player.html','local-video-files.html','srt-subtitles-sync.html','search-video-folders.html','resume-video-playback.html','playback-speed-sleep-timer.html','llms.txt']
VERSION=r'\d+\.\d+\.\d+'
RULES=[
 r'("softwareVersion":")'+VERSION+r'(")',
 r'(<p class="document-meta">Kinest )'+VERSION+r'( ·)',
 r'(KINEST )'+VERSION+r'( FEATURES)',
 r'(<h2>Kinest )'+VERSION+r'( features</h2>)',
 r'(Current release: )'+VERSION+r'(\.)',
]
def render(check=False,version=None):
    version=version or json.loads((ROOT/'release.json').read_text())['version']
    if not re.fullmatch(VERSION,version): raise SystemExit('Invalid release.json version (expected MAJOR.MINOR.PATCH)')
    changed=[]
    for name in SOURCES:
        path=ROOT/name; old=path.read_text(); new=old
        for rule in RULES:
            new=re.sub(rule,lambda m: m.group(1)+version+m.group(2),new)
        if not any(re.search(rule,old) for rule in RULES):raise SystemExit(f'Missing version field: {name}')
        if new!=old:
            changed.append(name)
            if not check:path.write_text(new)
    if check and changed:raise SystemExit('Stale release metadata: '+', '.join(changed)+'; run python3 scripts/sync_release.py')
    print(f'Release {version}: {len(SOURCES)} static files synchronized'+(f' ({len(changed)} changed)' if not check else ''))
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true');args=p.parse_args();render(check=args.check)
