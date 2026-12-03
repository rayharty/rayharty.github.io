#!/usr/bin/env python3
"""Add new Ray Harty releases to the website.

Run by .github/workflows/releases.yml every hour.

- New releases are found in the Apple Music catalogue (the official, keyless
  iTunes Lookup API). The distributor delivers a release to every store on the
  same day, so Apple Music is a reliable signal for Spotify too.
- The Spotify link is the matching track in the artist's Spotify embed player
  (the public Web API needs a Premium developer account). An EP or album, or a
  single Spotify does not show yet, links to the artist profile instead.
- The YouTube link is a matching video in the channel's RSS feed.

Links that are missing (no video yet, Spotify not live in the US yet) are
retried on later runs for RELINK_DAYS after the release. Values entered by
hand are never overwritten. Apple Music IDs that were already handled are
kept in releases-seen.json, so a release deleted from the site by hand does
not come back.

Usage: update_releases.py [--root DIR] [--message-file FILE] [--check]
Exits 0 with or without changes; writes a commit message to --message-file
only when something changed.
"""

import argparse
import datetime as dt
import json
import re
import sys
import unicodedata
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from zoneinfo import ZoneInfo

APPLE_ARTIST_ID = '1692380132'
APPLE_COUNTRY = 'cz'
SPOTIFY_ARTIST_ID = '3stYsX85nZlBSV6mfdntzS'
YOUTUBE_CHANNEL_ID = 'UCE-bDPjXQlhTRYInM_Saq5g'

SPOTIFY_ARTIST_URL = f'https://open.spotify.com/artist/{SPOTIFY_ARTIST_ID}'
RELINK_DAYS = 60
# A video counts only if published at most this many days before the release
# (premieres and pre-release videos), so an older song's video never matches.
VIDEO_LEAD_DAYS = 30
VIDEO_WORDS = {'official', 'video', 'audio', 'visualizer', 'visualiser', 'lyric', 'lyrics', 'klip', 'videoklip'}
VIDEO_SKIP_WORDS = {'teaser', 'trailer', 'snippet', 'preview', 'shorts'}

RELEASES_JS = 'assets/js/releases.js'
COVERS_DIR = 'assets/img/covers'
SEEN_FILE = '.github/scripts/releases-seen.json'
HTML_PAGES = ('index.html', 'en/index.html')

RELEASES_HEADER = """\
// =====================================================================
//  Vydané nahrávky, nejnovější první (ta se ukáže i nahoře na úvodu).
//
//  Nová vydání sem doplňuje automaticky .github/workflows/releases.yml
//  (každou hodinu se podívá na Apple Music, Spotify a YouTube).
//  Ručně se dá cokoli upravit nebo smazat – automatika vyplněné údaje
//  nepřepisuje a smazané vydání znovu nepřidá. Musí ale zůstat platný
//  JSON: texty v uvozovkách "…", žádná čárka za posledním prvkem.
//
//  type: "single" | "ep" | "album"
//  cover: obal (čtverec 1000×1000 px) v assets/img/covers
//  spotify / appleMusic / youtube: odkazy na ikonách (prázdné se nezobrazí)
// =====================================================================

SITE.releases = """

USER_AGENT = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'


def log(message):
    print(message, flush=True)


def fetch(url):
    request = urllib.request.Request(url, headers={'User-Agent': USER_AGENT, 'Accept-Language': 'en'})
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read()


# --- text matching ------------------------------------------------------


def words(text):
    """Lowercase ASCII words: 'The World Is Spinning (Demo)' -> 'the world is spinning demo'."""
    text = unicodedata.normalize('NFKD', text.lower())
    text = ''.join(c for c in text if not unicodedata.combining(c))
    return ' '.join(re.findall(r'[a-z0-9]+', text))


def core(title):
    """Title without qualifiers: 'the world is spinning (demo)' -> 'the world is spinning'."""
    stripped = re.sub(r'\s*[\(\[][^\)\]]*[\)\]]', '', title)
    stripped = re.split(r'\s+[-–—]\s+', stripped)[0]
    return words(stripped) or words(title)


def contains(haystack, needle):
    return f' {needle} ' in f' {haystack} '


def slugify(text):
    return words(text).replace(' ', '-') or 'release'


# --- sources --------------------------------------------------------------


def apple_releases():
    url = f'https://itunes.apple.com/lookup?id={APPLE_ARTIST_ID}&entity=album&country={APPLE_COUNTRY}&limit=200'
    results = json.loads(fetch(url))['results']
    releases = []
    for item in results:
        if item.get('wrapperType') != 'collection':
            continue
        name = item['collectionName']
        suffix = re.search(r'\s+-\s+(Single|EP)$', name)
        releases.append(
            {
                'id': str(item['collectionId']),
                'title': name[: suffix.start()] if suffix else name,
                'type': {'Single': 'single', 'EP': 'ep'}.get(suffix.group(1)) if suffix else 'album',
                'date': item['releaseDate'][:10],
                'url': item['collectionViewUrl'].split('?')[0],
                'artwork': item['artworkUrl100'].replace('100x100bb', '1000x1000bb'),
            }
        )
    log(f'Apple Music: {len(releases)} releases')
    return releases


def spotify_tracks():
    """Tracks shown in the artist's embed player: [{'title', 'url'}]."""
    try:
        page = fetch(f'https://open.spotify.com/embed/artist/{SPOTIFY_ARTIST_ID}').decode('utf-8')
        data = re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', page, re.S).group(1)
        entity = json.loads(data)['props']['pageProps']['state']['data']['entity']
        tracks = [
            {'title': t['title'], 'url': f"https://open.spotify.com/track/{t['uri'].split(':')[-1]}"}
            for t in entity.get('trackList', [])
            if t.get('uri', '').startswith('spotify:track:')
        ]
    except Exception as error:  # Unofficial page: a change there must not stop the rest.
        log(f'Spotify: could not read the embed player ({error!r})')
        return None
    log(f'Spotify: {len(tracks)} tracks ({", ".join(t["title"] for t in tracks)})')
    return tracks


def youtube_videos():
    """Latest channel videos: [{'title', 'url', 'date'}]."""
    ns = {'atom': 'http://www.w3.org/2005/Atom', 'yt': 'http://www.youtube.com/xml/schemas/2015'}
    try:
        feed = ET.fromstring(fetch(f'https://www.youtube.com/feeds/videos.xml?channel_id={YOUTUBE_CHANNEL_ID}'))
        videos = [
            {
                'title': entry.findtext('atom:title', '', ns),
                'url': f"https://www.youtube.com/watch?v={entry.findtext('yt:videoId', '', ns)}",
                'date': entry.findtext('atom:published', '', ns)[:10],
            }
            for entry in feed.findall('atom:entry', ns)
        ]
    except Exception as error:
        log(f'YouTube: could not read the channel feed ({error!r})')
        return None
    log(f'YouTube: {len(videos)} videos')
    return videos


def find_spotify(release, tracks):
    if release['type'] != 'single' or not tracks:
        return None
    title = words(release['title'])
    return next((t['url'] for t in tracks if words(t['title']) == title), None)


def find_youtube(release, videos):
    if not videos:
        return None
    earliest = (dt.date.fromisoformat(release['date']) - dt.timedelta(days=VIDEO_LEAD_DAYS)).isoformat()
    candidates = []
    for video in videos:
        title = words(video['title'])
        if video['date'] < earliest or set(title.split()) & VIDEO_SKIP_WORDS:
            continue
        if not set(title.split()) & VIDEO_WORDS:
            continue
        if contains(title, words(release['title'])):
            rank = 0
        elif contains(title, core(release['title'])):
            rank = 1
        else:
            continue
        candidates.append((rank, 'official' not in title.split(), video['url']))
    return min(candidates)[2] if candidates else None


# --- site files -------------------------------------------------------------


def read_releases(path):
    text = path.read_text(encoding='utf-8')
    start = text.index('[', text.index('SITE.releases'))
    return json.JSONDecoder().raw_decode(text, start)[0]


def write_releases(path, releases):
    path.write_text(RELEASES_HEADER + json.dumps(releases, indent=2, ensure_ascii=False) + ';\n', encoding='utf-8')


def apple_id(entry):
    match = re.search(r'/(\d+)(?:[?#]|$)', entry.get('appleMusic') or '')
    return match.group(1) if match else None


def save_cover(root, release):
    covers = root / COVERS_DIR
    name = f"{slugify(release['title'])}.jpg"
    if (covers / name).exists():
        name = f"{slugify(release['title'])}-{release['id']}.jpg"
    image = fetch(release['artwork'])
    if not image.startswith(b'\xff\xd8'):
        raise ValueError(f"cover of {release['title']} is not a JPEG")
    (covers / name).write_bytes(image)
    return f'{COVERS_DIR}/{name}'


def bump_script_version(root):
    """Cache-bust releases.js so visitors get the new list right away."""
    version = dt.datetime.now(dt.timezone.utc).strftime('%Y%m%d%H%M')
    for page in HTML_PAGES:
        path = root / page
        text = path.read_text(encoding='utf-8')
        path.write_text(re.sub(r'(releases\.js)\?v=\w+', rf'\1?v={version}', text), encoding='utf-8')


# --- main ---------------------------------------------------------------------


def main():
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument('--message-file', type=Path)
    parser.add_argument('--check', action='store_true', help='read Spotify and YouTube even with nothing to do')
    args = parser.parse_args()
    root = args.root

    releases_path = root / RELEASES_JS
    seen_path = root / SEEN_FILE
    entries = read_releases(releases_path)
    seen = set(json.loads(seen_path.read_text())) if seen_path.exists() else None

    # Released in the Czech Republic by now (Apple dates releases 08:00 UTC,
    # though they go live at local midnight).
    today = dt.datetime.now(ZoneInfo('Europe/Prague')).date().isoformat()
    available = [r for r in apple_releases() if r['date'] <= today]

    changes = []
    if seen is None:  # First run: everything already out counts as handled.
        seen = {r['id'] for r in available}
        changes.append('Remember the releases already out')

    by_id = {apple_id(e): e for e in entries if apple_id(e)}
    by_title = {words(e.get('title', '')): e for e in entries}
    new = []
    for release in available:
        entry = by_id.get(release['id']) or by_title.get(words(release['title']))
        if entry is None:
            if release['id'] not in seen:
                new.append(release)
            continue
        if release['id'] not in seen:  # On the site already, entered by hand.
            seen.add(release['id'])
            changes.append(f"Remember release {release['title']}")
        if not entry.get('appleMusic'):
            entry['appleMusic'] = release['url']
            changes.append(f"Add Apple Music link to {release['title']}")

    recent = [
        r for r in available
        if r not in new
        and r['date'] >= (dt.date.fromisoformat(today) - dt.timedelta(days=RELINK_DAYS)).isoformat()
    ]
    needs_links = [
        (r, e) for r in recent
        if (e := by_id.get(r['id']) or by_title.get(words(r['title'])))
        and (not e.get('youtube') or e.get('spotify') in ('', None, SPOTIFY_ARTIST_URL))
    ]

    tracks = videos = None
    if new or needs_links or args.check:
        tracks = spotify_tracks()
        videos = youtube_videos()

    # Oldest first, each one on top: the newest release ends up first.
    for release in sorted(new, key=lambda r: r['date']):
        entry = {
            'title': release['title'],
            'type': release['type'],
            'year': int(release['date'][:4]),
            'cover': save_cover(root, release),
            'spotify': find_spotify(release, tracks) or SPOTIFY_ARTIST_URL,
            'appleMusic': release['url'],
            'youtube': find_youtube(release, videos) or '',
        }
        entries.insert(0, entry)
        seen.add(release['id'])
        changes.append(f"Add release: {release['title']}")
        log(f"Added {release['title']}: {json.dumps(entry, ensure_ascii=False)}")

    for release, entry in needs_links:
        filled = []
        if entry.get('spotify') in ('', None, SPOTIFY_ARTIST_URL):
            url = find_spotify(release, tracks)
            if url:
                entry['spotify'] = url
                filled.append('Spotify')
        if not entry.get('youtube'):
            url = find_youtube(release, videos)
            if url:
                entry['youtube'] = url
                filled.append('YouTube')
        if filled:
            changes.append(f"Add {' and '.join(filled)} link to {release['title']}")

    if not changes:
        log('Nothing new.')
        return

    write_releases(releases_path, entries)
    seen_path.write_text(json.dumps(sorted(seen), indent=2) + '\n')
    bump_script_version(root)
    for change in changes:
        log(change)
    if args.message_file:
        args.message_file.write_text('\n'.join(changes) + '\n', encoding='utf-8')


if __name__ == '__main__':
    sys.exit(main())
