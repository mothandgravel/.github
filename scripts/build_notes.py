#!/usr/bin/env python3
"""Generate editorial slots from the public catalog. --check rejects stale output."""
from pathlib import Path
from html import escape
import argparse
import json
import re
from datetime import date
from email.utils import format_datetime
from datetime import datetime, timezone
import xml.etree.ElementTree as ET
from build_discovery import build as build_discovery
from build_home_styles import build as build_home_styles
from build_kajo_downloads import build as build_kajo_downloads
from build_wayfinding import build as build_wayfinding
from build_audio import build as build_audio
from urllib.parse import urlsplit, urljoin

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "docs/assets/notes.json"


def specimen_for(note, specimens):
    """Resolve an authored relationship; an investigation is not a specimen."""
    href = note.get('specimen', {}).get('href')
    if not href:
        return None
    target = urlsplit(urljoin('https://mothandgravel.com/notes/', href))
    if target.scheme != 'https' or target.netloc != 'mothandgravel.com':
        return None
    for item in specimens:
        family = urlsplit(item['href'])
        if (family.path != '/' and target.path.startswith(family.path)) or (
            family.path == '/' and target.path == '/' and target.fragment == family.fragment
        ):
            return item
    return None


def archive_route(note, specimens):
    item = specimen_for(note, specimens)
    relation = note.get('specimen', {})
    target = urlsplit(urljoin('https://mothandgravel.com/notes/', relation.get('href', '')))
    if item:
        kind, kicker = 'specimen', 'SPECIMEN ' + item['id']
    elif target.scheme == 'https' and target.netloc == 'mothandgravel.com' and target.path.startswith('/investigations/'):
        kind, kicker = 'investigation', 'INVESTIGATION'
    else:
        return ''
    label = re.sub(r'^Return to ', 'Open ', relation['label'])
    return f'<a class="archive-relation archive-{kind}" href="{escape(relation["href"], quote=True)}"><span class="mono">{kicker}</span><span>{escape(label)} <span aria-hidden="true">↗</span></span></a>'


def load_notes():
    notes = json.loads(CATALOG.read_text(encoding='utf-8'))
    ids = {n["id"] for n in notes}
    assert len(ids) == len(notes), "Duplicate note identifier"
    for n in notes:
        for key in ("related", "supersedes"):
            n.setdefault(key, [])
        n.setdefault("topics", [])
        n.setdefault("thread", "")
        n.setdefault("project", "")
        n.setdefault("featured", False)
        assert re.fullmatch(r"\d{3,}", n["id"])
        assert re.fullmatch(r"\d{3,}-[a-z0-9-]+\.html", n["slug"])
        assert (ROOT / "docs/notes" / n["slug"]).is_file(), n["slug"]
        if n.get('socialImage'):
            image = (ROOT / 'docs' / n['socialImage']).resolve()
            assert image.is_relative_to((ROOT / 'docs/assets').resolve()) and image.is_file()
        if n.get('cover'):
            for key in ('small', 'large'):
                assert re.fullmatch(r'[a-z0-9-]+\.webp', n['cover'][key])
                assert (ROOT / 'docs/assets/notes' / n['cover'][key]).is_file()
        if n.get('archivePreview'):
            preview = n['archivePreview']
            image = (ROOT / 'docs' / preview['image']).resolve()
            assert image.is_relative_to((ROOT / 'docs/assets').resolve()) and image.is_file()
            assert preview['alt'].strip() and preview['boundary'].strip()
            assert preview['width'] > 0 and preview['height'] > 0
        date.fromisoformat(n["date"])
        assert n["title"] and n["summary"]
        assert n["visual"] in ("foundations", "themes", "forms")
        assert all(i in ids and i != n["id"] for i in n["related"] + n["supersedes"])
        if n.get('nextReading'):
            assert n['nextReading']['id'] in n['related'], 'Next reading must be a related published note'
            assert n['nextReading']['bridge'].strip(), 'Next reading needs an editorial connection'
    return sorted(notes, key=lambda n: int(n["id"]), reverse=True)


def visual(n, asset_prefix):
    if n.get('cover'):
        cover = n['cover']
        return f'<div class="editorial-art editorial-cover" aria-hidden="true"><picture><source srcset="{asset_prefix}{cover["small"]} 800w, {asset_prefix}{cover["large"]} 1600w" sizes="(max-width: 760px) 100vw, 65vw"><img src="{asset_prefix}{cover["large"]}" alt="" width="{cover["width"]}" height="{cover["height"]}" loading="lazy" decoding="async"></picture></div>'

    if n["visual"] == "themes":
        return '<div class="editorial-art theme-art" aria-hidden="true"><span class="art-paper"><small>AFTERLIGHT</small><b>Aa</b><i></i></span><span class="art-stone"><small>NIGHTFALL</small><b>Aa</b><i></i></span></div>'
    if n["visual"] == "forms":
        return '<div class="editorial-art form-art" aria-hidden="true">\n          <div class="form-art-specimen"><small>RIVER</small><svg viewBox="0 0 240 170" focusable="false"><path class="diagram-river" d="M20 135 C30 45 70 135 92 70 S160 130 180 58 S216 45 220 18"/><path class="diagram-current" d="M20 135 C30 45 70 135 92 70 S160 130 180 58 S216 45 220 18"/><circle class="diagram-marker" cx="91" cy="72" r="9"/></svg></div>\n          <div class="form-art-specimen"><small>CIRCLE</small><svg viewBox="0 0 240 170" focusable="false"><ellipse class="diagram-table" cx="120" cy="85" rx="61" ry="46"/><g class="diagram-seats"><circle cx="120" cy="24" r="13"/><circle cx="187" cy="54" r="13"/><circle cx="187" cy="116" r="13"/><circle cx="53" cy="116" r="13"/><circle cx="53" cy="54" r="13"/></g><circle class="diagram-selected" cx="120" cy="146" r="15"/></svg></div>\n          <div class="form-art-specimen"><small>FOCUS</small><svg viewBox="0 0 240 170" focusable="false"><rect class="diagram-paper" x="65" y="16" width="110" height="138" rx="3"/><g class="diagram-copy"><path d="M82 43 h45 M82 63 h76 M82 78 h62 M82 93 h69"/></g><path class="diagram-current" d="M82 127 h41 M137 121 l8 6 -8 6"/></svg></div>\n          <small>FORM / PURPOSE</small>\n        </div>'
    return '<div class="editorial-art foundation-art" aria-hidden="true"><span>?</span><small>AN IDEA NEEDS A REASON</small></div>'


def feature(n, prefix, heading):
    return f'''<article class="note-feature">
      {visual(n, '../assets/notes/' if prefix == './' else './assets/notes/')}
      <div class="note-feature-copy">
        <p class="editorial-meta mono">FEATURED / {n['id']} · {escape(n['type'].upper())}</p>
        <h{heading}><a href="{prefix}{n['slug']}">{escape(n['title'])}</a></h{heading}>
        <p>{escape(n['summary'])}</p>
        <a class="editorial-link" href="{prefix}{n['slug']}">Read field note {n['id']} <span aria-hidden="true">↗</span></a>
      </div>
    </article>'''


def row(n, prefix, heading=3, specimens=None):
    return f'''<article class="archive-entry notes-index-entry" data-note-id="{n['id']}">
      <div class="editorial-meta mono">{n['id']} / {escape(n['type'].upper())}</div>
      <div><h{heading}><a href="{prefix}{n['slug']}">{escape(n['title'])} <span aria-hidden="true">↗</span></a></h{heading}><p>{escape(n['summary'])}</p><p class="archive-topics mono">{' · '.join(map(escape, n['topics']))}</p>{archive_route(n, specimens) if specimens is not None else ''}</div>
    </article>'''


def stack(notes, prefix, specimens=None):
    count = len(notes)
    if not count:
        return ''
    return f'''<details class="editorial-stack">
      <summary><span class="mono">RECENT WRITING / {count:02d}</span><strong>Lift the stack.</strong><span class="stack-hint">Open {count} {'note' if count == 1 else 'notes'} <span aria-hidden="true">↓</span></span></summary>
      <div class="stack-entries">{''.join(row(n, prefix, specimens=specimens) for n in notes)}</div>
    </details>'''


def archive_feature(note, specimens):
    return f'''<article class="note-feature archive-feature">
      <div class="note-feature-copy">
        <p class="editorial-meta mono">FEATURED / FIELD NOTE {note['id']}</p>
        <h2><a href="./{note['slug']}">{escape(note['title'])}</a></h2>
        <p>{escape(note['summary'])}</p>
        <a class="editorial-link" href="./{note['slug']}">Read field note {note['id']} <span aria-hidden="true">↗</span></a>
        {archive_route(note, specimens)}
      </div>
      <div class="archive-feature-art">{visual(note, '../assets/notes/')}</div>
    </article>'''


def archive_connections(notes, featured, specimens):
    seen = {specimen_for(featured, specimens)['id']} if specimen_for(featured, specimens) else set()
    pairs = []
    for note in notes:
        item = specimen_for(note, specimens)
        if not item or item['id'] in seen or not item.get('image'):
            continue
        seen.add(item['id'])
        image = note.get('archivePreview', item)
        pairs.append(f'''<article class="note-pair">
          <figure><img src="../{image['image']}" alt="{escape(image['alt'], quote=True)}" width="{image['width']}" height="{image['height']}" loading="lazy" decoding="async"><figcaption>{escape(image['boundary'])}</figcaption></figure>
          <div class="note-pair-copy"><p class="mono">FIELD NOTE {note['id']} / SPECIMEN {item['id']}</p>
          <h3><a href="./{note['slug']}">{escape(note['title'])} <span aria-hidden="true">↗</span></a></h3>
          <p>{escape(note['summary'])}</p>
          <a class="pair-specimen" href="{escape(note['specimen']['href'], quote=True)}"><span>Open specimen {item['id']} / {escape(item['name'])}</span><span aria-hidden="true">↗</span></a></div>
        </article>''')
        if len(pairs) == 2:
            break
    if not pairs:
        return ''
    return '<section class="notes-connections" aria-labelledby="notes-connections-title"><div class="notes-section-heading"><div><p class="eyebrow">FROM THE SAME WORK</p><h2 id="notes-connections-title">Read it. <em>Then try it.</em></h2></div><p>A field note follows a question. A specimen gives you something to look into. Here, the two meet.</p></div><div class="note-pairs">' + ''.join(pairs) + '</div></section>'


def replace_slot(path, name, content, check):
    old = path.read_text(encoding='utf-8')
    pattern = rf"(<!-- {name}:start -->).*?(<!-- {name}:end -->)"
    new, count = re.subn(pattern, lambda m: m[1] + '\n' + content + '\n' + m[2], old, flags=re.S)
    assert count == 1, f"Missing/duplicate slot {name} in {path}"
    if check:
        assert new == old, f"Stale editorial output: run python3 scripts/build_notes.py ({path})"
    elif new != old:
        path.write_text(new, encoding='utf-8', newline='\n')


def reading_exit(n, notes):
    """One editorial continuation, followed by distinct alternatives. No reading script."""
    by_id = {other['id']: other for other in notes}
    next_reading = n.get('nextReading')
    next_id = next_reading['id'] if next_reading else next(iter(n['related']), None)
    seen = {n['id'], next_id}
    groups = []
    candidates = (
        # Keep the most specific relationship when one destination belongs to
        # several groups. Deduplication must not erase the fact of a revision.
        ('Revisited in', [other for other in notes if n['id'] in other['supersedes']]),
        ('Continue the thread', [other for other in notes if n['thread'] and other['thread'] == n['thread']]),
        ('Other connections', [by_id[i] for i in n['related']]),
    )
    for label, entries in candidates:
        links = []
        for other in entries:
            if other['id'] in seen:
                continue
            seen.add(other['id'])
            links.append(f'<a href="./{other["slug"]}">{escape(other["title"])} <span aria-hidden="true">↗</span></a>')
        if links:
            heading = 3 if next_id else 2
            groups.append(f'<div class="reading-connections"><h{heading} class="mono">{label}</h{heading}>{"".join(links)}</div>')
    continuation = ''
    if next_id:
        other = by_id[next_id]
        bridge = next_reading['bridge'] if next_reading else other['summary']
        relation = 'REVISITED IN' if n['id'] in other['supersedes'] else 'FOLLOW THE QUESTION'
        continuation = f'''<a class="reading-next" href="./{other['slug']}">
          <span class="mono">{relation} / {other['id']}</span>
          <h2 id="next-reading-title">{escape(other['title'])}</h2>
          <p id="next-reading-bridge">{escape(bridge)}</p>
          <span class="reading-next-action">Read Field Note {other['id']} <span aria-hidden="true">↗</span></span>
        </a>'''
    specimen = ''
    if n.get('specimen'):
        specimen = f'<a href="{escape(n["specimen"]["href"], quote=True)}">{escape(n["specimen"]["label"])} <span aria-hidden="true">↗</span></a>'
    return f'''<section class="note-end note-related reading-exit" aria-label="After Field Note {n['id']}">
      <p class="reading-end-mark mono">END OF FIELD NOTE / {n['id']}</p>
      <div class="reading-exit-grid{' reading-exit-solo' if not continuation else ''}">{continuation}<nav class="reading-alternatives" aria-label="More from the workbench">{''.join(groups)}
        <div class="reading-routes"><a href="./">All Field Notes <span aria-hidden="true">↗</span></a>{specimen}<a href="../specimens/">Working specimens <span aria-hidden="true">↗</span></a></div>
      </nav></div>
      <div class="reading-invitation"><div><h2>Something here feels familiar?</h2><p>A rough edge, an unfinished idea, a question that keeps returning.</p></div><a class="editorial-link" href="../questions/">Bring your version <span aria-hidden="true">↗</span></a></div>
    </section>'''


def build(check=False):
    notes = load_notes()
    specimens = json.loads((ROOT / 'docs/assets/specimens.json').read_text(encoding='utf-8'))
    # The published catalog is also the feed: unpublished research never enters it.
    ET.register_namespace('atom', 'http://www.w3.org/2005/Atom')
    rss = ET.Element('rss', version='2.0')
    channel = ET.SubElement(rss, 'channel')
    for tag, value in (
        ('title', 'Moth & Gravel — Field Notes'),
        ('link', 'https://mothandgravel.com/notes/'),
        ('description', 'Curious questions, working answers. Notes from an independent software workbench.'),
        ('language', 'en'),
    ):
        ET.SubElement(channel, tag).text = value
    ET.SubElement(channel, '{http://www.w3.org/2005/Atom}link',
                  href='https://mothandgravel.com/notes/feed.xml', rel='self', type='application/rss+xml')
    for note in notes:
        item = ET.SubElement(channel, 'item')
        url = 'https://mothandgravel.com/notes/' + note['slug']
        for tag, value in (('title', note['title']), ('link', url), ('description', note['summary'])):
            ET.SubElement(item, tag).text = value
        ET.SubElement(item, 'guid', isPermaLink='true').text = url
        ET.SubElement(item, 'pubDate').text = format_datetime(
            datetime.combine(date.fromisoformat(note['date']), datetime.min.time(), tzinfo=timezone.utc),
            usegmt=True)
        for topic in note['topics']:
            ET.SubElement(item, 'category').text = topic
    ET.indent(rss)
    feed = ET.tostring(rss, encoding='unicode', xml_declaration=True) + '\n'
    feed_path = ROOT / 'docs/notes/feed.xml'
    if check:
        assert feed_path.read_text() == feed, 'Stale RSS feed: run python3 scripts/build_notes.py'
    else:
        feed_path.write_text(feed)
    featured = next((n for n in notes if n['featured']), notes[0])
    recent = [n for n in notes if n['id'] != featured['id']][:3]
    replace_slot(ROOT / 'docs/index.html', 'home-notes', '<div class="editorial-selection">' + feature(featured, './notes/', 3) + stack(recent, './notes/') + '</div>', check)
    index = ROOT / 'docs/notes/index.html'
    replace_slot(index, 'collection-notes', archive_feature(featured, specimens) + stack(recent, './', specimens), check)
    replace_slot(index, 'notes-connections', archive_connections(notes, featured, specimens), check)
    replace_slot(index, 'archive', ''.join(row(n, './', specimens=specimens) for n in notes), check)
    replace_slot(index, 'note-count', f'<span>{len(notes)} published {"note" if len(notes) == 1 else "notes"}</span>', check)
    for n in notes:
        replace_slot(ROOT / 'docs/notes' / n['slug'], 'related-notes', reading_exit(n, notes), check)
    build_audio(check, ROOT)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--check', action='store_true')
    check = parser.parse_args().check
    build(check)
    build_kajo_downloads(check)
    build_wayfinding(check)
    build_discovery(check)
    build_home_styles(check)
