#!/usr/bin/env python3
"""Keep studio, collection and article identities in the initial HTML."""
from pathlib import Path
import json
import re

ROOT = Path(__file__).resolve().parents[1]
DOMAIN = 'https://mothandgravel.com/'


def build(check=False):
    notes = sorted(json.loads((ROOT / 'docs/assets/notes.json').read_text()),
                   key=lambda n: int(n['id']), reverse=True)
    # TODO(owner): the city (address) and Finnish business ID (Y-tunnus, as 'vatID' or
    # 'identifier') once the Oy registration is confirmed.
    organization = {
        '@type': 'Organization', '@id': DOMAIN + '#studio',
        'name': 'Moth & Gravel', 'url': DOMAIN,
        'description': 'An independent software studio in Finland building Kajo Lab and inspectable software for connected hardware, telemetry, and developer tools.',
        'logo': DOMAIN + 'assets/nav-mark.svg',
        'image': DOMAIN + 'assets/social-cover.png',
        'email': 'hello@mothandgravel.com',
        'contactPoint': {'@type': 'ContactPoint', 'contactType': 'new enquiries',
                         'email': 'hello@mothandgravel.com', 'availableLanguage': ['en', 'fi'],
                         'url': DOMAIN + '#contact'},
        'knowsAbout': ['Software & systems architecture', 'Cloud platforms',
                       'Distributed systems', 'Full-stack & mobile applications',
                       'Hardware capture', 'Deterministic replay',
                       'Interface design', 'Connected devices', 'Telemetry'],
        'location': {'@type': 'Place', 'name': 'Finland'},
        'founder': {'@type': 'Person', '@id': DOMAIN + '#founder', 'name': 'Perttu Sliden',
                    'alternateName': 'slideep', 'jobTitle': 'Software & Systems Architect',
                    'url': DOMAIN + 'services/',
                    'sameAs': ['https://fi.linkedin.com/in/perttusliden']},
        'sameAs': ['https://github.com/mothandgravel', 'https://www.youtube.com/@mothandgravel'],
    }
    website = {'@type': 'WebSite', '@id': DOMAIN + '#website', 'url': DOMAIN,
               'name': 'Moth & Gravel', 'inLanguage': 'en',
               'publisher': {'@id': organization['@id']}}
    services = DOMAIN + 'services/'
    services_fi = services + 'fi/'
    telemetry_service = services + 'telemetry-interface-design/'
    kajo = DOMAIN + 'kajo/'
    pages = [(ROOT / 'docs/index.html', DOMAIN, 'Moth & Gravel — Independent Software & Kajo Lab', None),
             (ROOT / 'docs/kajo/index.html', kajo, 'Kajo Lab — Hardware Capture & Offline Replay | Moth & Gravel', None),
             (ROOT / 'docs/kajo/downloads/index.html', kajo + 'downloads/', 'Downloads & Releases', None),
             (ROOT / 'docs/kajo/learn/first-replay/index.html', kajo + 'learn/first-replay/', 'Your first replay in Kajo Lab', None),
             (ROOT / 'docs/kajo/learn/light-sensor-to-forth/index.html', kajo + 'learn/light-sensor-to-forth/', 'From light sensor to Forth replay', None),
             (ROOT / 'docs/kajo/learn/foundations/index.html', kajo + 'learn/foundations/', 'Kajo Lab Foundations', None),
             (ROOT / 'docs/kajo/learn/first-forth-word/index.html', kajo + 'learn/first-forth-word/', 'Write your first Forth word', None),
             (ROOT / 'docs/kajo/learn/forth-vm-101/index.html', kajo + 'learn/forth-vm-101/', 'Forth VM 101', None),
             (ROOT / 'docs/kajo/learn/same-rule-rust-guest/index.html', kajo + 'learn/same-rule-rust-guest/', 'Run the same rule as a Rust guest', None),
             (ROOT / 'docs/kajo/learn/rust-source-to-kaf1/index.html', kajo + 'learn/rust-source-to-kaf1/', 'From Rust Source to KAF1', None),
             (ROOT / 'docs/live-bench/index.html', DOMAIN + 'live-bench/', 'Live Bench | Moth & Gravel', None),
             (ROOT / 'docs/editions/index.html', DOMAIN + 'editions/', 'Studio Editions & Brand Assets | Moth & Gravel', None),
             (ROOT / 'docs/services/index.html', services, 'Software & Systems Architecture — Perttu Sliden | Moth & Gravel', None),
             (ROOT / 'docs/services/fi/index.html', services_fi, 'Ohjelmisto- ja järjestelmäarkkitehtuuri — Perttu Sliden | Moth & Gravel', None),
             (ROOT / 'docs/services/telemetry-interface-design/index.html', telemetry_service,
              'Operator Interface & Telemetry Dashboard Design | Moth & Gravel', None),
             (ROOT / 'docs/specimens/index.html', DOMAIN + 'specimens/', 'Specimens — Moth & Gravel', None),
             (ROOT / 'docs/specimens/ajo/index.html', DOMAIN + 'specimens/ajo/', 'An answer is missing. What now?', None),
             (ROOT / 'docs/specimens/skystack/index.html', DOMAIN + 'specimens/skystack/', 'The thing you just tried.', None),
             (ROOT / 'docs/threads/something-happened/index.html', DOMAIN + 'threads/something-happened/', 'Something happened. I can’t tell what.', None),
             (ROOT / 'docs/notes/index.html', DOMAIN + 'notes/', 'Field Notes — Moth & Gravel', None),
             (ROOT / 'docs/questions/index.html', DOMAIN + 'questions/', 'Shape a brief — Moth & Gravel', None),
             (ROOT / 'docs/specimens/connected-to-what/index.html', DOMAIN + 'specimens/connected-to-what/', 'The connection came back. Did the picture?', None),
             (ROOT / 'docs/specimens/whose-map/index.html', DOMAIN + 'specimens/whose-map/', 'Where are we, according to whom?', None),
             (ROOT / 'docs/specimens/coastal-watch/two-stations/index.html', DOMAIN + 'specimens/coastal-watch/two-stations/', 'Two shores. Different pictures.', None),
             (ROOT / 'docs/specimens/coastal-watch/shadow-inquiry/index.html', DOMAIN + 'specimens/coastal-watch/shadow-inquiry/', 'The second witness.', None),
             (ROOT / 'docs/specimens/coastal-watch/identity-ledger/index.html', DOMAIN + 'specimens/coastal-watch/identity-ledger/', 'The same ship?', None),
             (ROOT / 'docs/specimens/coastal-watch/radar-replay/index.html', DOMAIN + 'specimens/coastal-watch/radar-replay/', 'The water, twice recorded.', None),
             (ROOT / 'docs/specimens/coastal-watch/source-notebook/index.html', DOMAIN + 'specimens/coastal-watch/source-notebook/', 'The day, as recorded.', None),
             (ROOT / 'docs/specimens/coastal-watch/source-notebook/21-november/index.html', DOMAIN + 'specimens/coastal-watch/source-notebook/21-november/', 'The day is still arriving.', None),
             (ROOT / 'docs/specimens/coastal-watch/source-notebook/21-november/sparta-ii/index.html', DOMAIN + 'specimens/coastal-watch/source-notebook/21-november/sparta-ii/', 'Sparta II. A point and a fire.', None),
             (ROOT / 'docs/specimens/data-center/index.html', DOMAIN + 'specimens/data-center/', 'Where the power goes.', None),
             (ROOT / 'docs/specimens/field-power/index.html', DOMAIN + 'specimens/field-power/', 'What stays on.', None),
             (ROOT / 'docs/specimens/maintenance-acceptance/index.html', DOMAIN + 'specimens/maintenance-acceptance/', 'The action may already have happened.', None),
             (ROOT / 'docs/specimens/maintenance-acceptance/tnt/index.html', DOMAIN + 'specimens/maintenance-acceptance/tnt/', 'The other end is waiting.', None),
             (ROOT / 'docs/specimens/coastal-watch/index.html', DOMAIN + 'specimens/coastal-watch/', 'The water between updates.', None),
             (ROOT / 'docs/specimens/maritime-study/index.html', DOMAIN + 'specimens/maritime-study/', 'The crossing, held still.', None),
             (ROOT / 'docs/specimens/sohva/index.html', DOMAIN + 'specimens/sohva/', 'A little less to do.', None),
             (ROOT / 'docs/investigations/index.html', DOMAIN + 'investigations/', 'Three questions. Still open.', None),
             (ROOT / 'docs/investigations/how-old/index.html', DOMAIN + 'investigations/how-old/', 'How old is what I’m seeing?', None),
             (ROOT / 'docs/investigations/take-it-back/index.html', DOMAIN + 'investigations/take-it-back/', 'Did it happen, and can I take it back?', None),
             (ROOT / 'docs/investigations/green-light/index.html', DOMAIN + 'investigations/green-light/', 'What does a green light promise?', None),
             (ROOT / 'docs/workbench/playground/index.html', DOMAIN + 'workbench/playground/', 'The playground', None)]
    pages += [(ROOT / 'docs/notes' / n['slug'], DOMAIN + 'notes/' + n['slug'], n['title'], n) for n in notes]
    for path, url, title, note in pages:
        page = {'@type': 'CollectionPage' if url.endswith(('notes/', 'specimens/', 'editions/')) else 'WebPage',
                '@id': url + '#page', 'url': url, 'name': title, 'inLanguage': 'fi' if url.endswith('/fi/') else 'en',
                'isPartOf': {'@id': website['@id']}}
        graph = [organization, website, page]
        if note:
            graph += [{
                '@type': 'BlogPosting', '@id': url + '#article', 'url': url,
                'headline': note['title'], 'description': note['summary'],
                'inLanguage': 'en', 'mainEntityOfPage': {'@id': page['@id']},
                'author': {'@id': organization['@id']}, 'publisher': {'@id': organization['@id']},
                'image': DOMAIN + note.get('socialImage', 'assets/notes/' + note['id'] + '-cover-social.jpg' if note.get('cover') else 'assets/social-cover.png'),
                'keywords': note['topics'],
            }]
            page['mainEntity'] = {'@id': url + '#article'}
            crumbs = [('Moth & Gravel', DOMAIN), ('Field Notes', DOMAIN + 'notes/'), (note['title'], url)]
        else:
            crumbs = [('Moth & Gravel', DOMAIN)]
            if url.endswith('notes/'):
                crumbs.append(('Field Notes', url))
                graph += [{'@type': 'ItemList', '@id': url + '#entries',
                           'itemListElement': [{'@type': 'ListItem', 'position': i + 1,
                                                'name': n['title'], 'url': DOMAIN + 'notes/' + n['slug']}
                                               for i, n in enumerate(notes)]}]
                page['mainEntity'] = {'@id': url + '#entries'}
            elif url.startswith(kajo):
                crumbs.append(('Kajo Lab', kajo))
                if url == kajo:
                    manifest = json.loads((ROOT / 'docs/kajo/downloads/releases.json').read_text(encoding='utf-8'))
                    desktop = manifest['desktop']
                    app = {
                        '@type': 'SoftwareApplication', '@id': kajo + '#app', 'url': kajo,
                        'name': 'Kajo Lab', 'applicationCategory': 'DeveloperApplication',
                        'operatingSystem': 'Windows',
                        'softwareVersion': desktop['version'] if desktop.get('status') == 'available' else 'Preview (in preparation)',
                        'description': 'Offline hardware capture, 3D circuit workbench, and deterministic rule-replay instrument.',
                        'image': kajo + 'images/kajo-social-cover.png',
                        'author': {'@id': organization['@id']}, 'publisher': {'@id': organization['@id']},
                    }
                    if desktop.get('status') == 'available' and desktop.get('downloadUrl'):
                        app['downloadUrl'] = desktop['downloadUrl']
                    clip = {
                        '@type': 'VideoObject', '@id': kajo + '#clip',
                        'name': 'Finding the first mismatch in Kajo Lab (16-second silent clip)',
                        'description': 'Open a saved Raspberry Pi Pico recording of 1,751 observations, edit the threshold from 92 to 80, jump to the first mismatch at observation 425, and step through the comparison on the stack.',
                        'thumbnailUrl': kajo + 'media/kajo-first-mismatch-poster.webp',
                        'contentUrl': kajo + 'media/kajo-first-mismatch.mp4',
                        'uploadDate': '2026-12-06T00:00:00Z',
                        'duration': 'PT16S',
                        'encodingFormat': 'video/mp4',
                        'publisher': {'@id': organization['@id']},
                    }
                    f411re_clip = {
                        '@type': 'VideoObject', '@id': kajo + '#f411re-clip',
                        'name': 'NUCLEO-F411RE ordinary C Modbus retry capture and offline replay (60-second silent showcase)',
                        'description': 'Two physical 60-second UART captures on STM32 NUCLEO-F411RE exposing an early Modbus retry at 8.65 ms vs. a corrected 250.0 ms deadline recovering on attempt three.',
                        'thumbnailUrl': kajo + 'media/kajo-f411re-showcase-poster.webp',
                        'contentUrl': kajo + 'media/kajo-f411re-showcase.mp4',
                        'uploadDate': '2026-12-07T00:00:00Z',
                        'duration': 'PT60S',
                        'encodingFormat': 'video/mp4',
                        'publisher': {'@id': organization['@id']},
                    }
                    page['mainEntity'] = {'@id': app['@id']}
                    graph.extend([app, clip, f411re_clip])
                else:
                    crumbs.append((title, url))
            elif url.endswith('live-bench/'):
                crumbs.append(('Live Bench', url))
            elif url.endswith('editions/'):
                crumbs.append(('Editions & brand assets', url))
                work = {
                    '@type': 'CreativeWork', '@id': url + '#collection', 'url': url,
                    'name': 'Moth & Gravel Studio Editions & Brand Assets',
                    'description': 'Physical identity concept studies and official vector marks, colour palette, and typography for Moth & Gravel. Concept studies only; not for sale.',
                    'creator': {'@id': organization['@id']},
                    'publisher': {'@id': organization['@id']},
                }
                page['mainEntity'] = {'@id': work['@id']}
                graph.append(work)
            elif url.endswith('questions/'):
                crumbs.append(('Shape a brief', url))
            elif url.startswith(services):
                crumbs.append(('Services', services))
                if url == services:
                    service = {
                        '@type': 'Service', '@id': services + '#service', 'url': services,
                        'name': 'Software & Systems Architecture',
                        'serviceType': 'Software & Systems Architecture',
                        'description': 'Failure reviews, cloud and backend architecture (.NET, Python, TypeScript/React, Flutter, Google Cloud, Azure), and connected-device telemetry interfaces.',
                        'provider': {'@id': organization['@id']},
                        'areaServed': [
                            {'@type': 'Country', 'name': 'Finland'},
                            {'@type': 'Place', 'name': 'Europe'},
                        ],
                        'availableLanguage': ['en', 'fi'],
                        'hasOfferCatalog': {
                            '@type': 'OfferCatalog',
                            'name': 'Architecture Engagements',
                            'itemListElement': [
                                {'@type': 'Offer', 'itemOffered': {
                                    '@type': 'Service',
                                    'name': 'Investigate one failure (1–2 week fixed-scope review)',
                                    'url': services + '#first-engagement',
                                }},
                                {'@type': 'Offer', 'itemOffered': {
                                    '@type': 'Service',
                                    'name': 'Bring an architect into your team (B2B)',
                                    'url': services + '#join-team',
                                }},
                            ],
                        },
                    }
                    page['mainEntity'] = {'@id': service['@id']}
                    graph.append(service)
                elif url == services_fi:
                    crumbs.append(('Suomeksi', services_fi))
                    service = {
                        '@type': 'Service', '@id': services_fi + '#service', 'url': services_fi,
                        'name': 'Ohjelmisto- ja järjestelmäarkkitehtuuri',
                        'serviceType': 'Ohjelmisto- ja järjestelmäarkkitehtuuri',
                        'description': 'Vikojen juurisyyanalyysit, pilvi- ja taustajärjestelmien arkkitehtuuri (.NET, Python, TypeScript/React, Flutter, Google Cloud, Azure) sekä kytkettyjen laitteiden telemetriakäyttöliittymät.',
                        'provider': {'@id': organization['@id']},
                        'areaServed': [
                            {'@type': 'Country', 'name': 'Finland'},
                            {'@type': 'Place', 'name': 'Europe'},
                        ],
                        'availableLanguage': ['fi', 'en'],
                        'hasOfferCatalog': {
                            '@type': 'OfferCatalog',
                            'name': 'Arkkitehtuuripalvelut',
                            'itemListElement': [
                                {'@type': 'Offer', 'itemOffered': {
                                    '@type': 'Service',
                                    'name': 'Selvitä yksi vika (1–2 viikon kiinteärajainen vikaselvitys)',
                                    'url': services_fi + '#first-engagement',
                                }},
                                {'@type': 'Offer', 'itemOffered': {
                                    '@type': 'Service',
                                    'name': 'Arkkitehti osaksi tiimiänne (B2B)',
                                    'url': services_fi + '#join-team',
                                }},
                            ],
                        },
                    }
                    page['mainEntity'] = {'@id': service['@id']}
                    graph.append(service)
                elif url == telemetry_service:
                    name = 'Operator interface and telemetry dashboard design'
                    crumbs.append((name, url))
                    service = {'@type': 'Service', '@id': url + '#service', 'url': url, 'name': name,
                               'serviceType': name, 'provider': {'@id': organization['@id']}}
                    page['mainEntity'] = {'@id': service['@id']}
                    graph.append(service)
            elif '/threads/' in url:
                crumbs.append((title, url))
            elif '/investigations/' in url:
                crumbs.append(('Standing investigations', DOMAIN + 'investigations/'))
                if not url.endswith('investigations/'):
                    crumbs.append((title, url))
            elif url.endswith('workbench/playground/'):
                crumbs.append((title, url))
            elif url.endswith('specimens/'):
                crumbs.append(('Specimens', url))
                items = json.loads((ROOT / 'docs/assets/specimens.json').read_text(encoding='utf-8'))
                graph += [{'@type': 'ItemList', '@id': url + '#entries', 'itemListElement':
                           [{'@type':'ListItem', 'position':i + 1, 'name':n['name'], 'url': DOMAIN.rstrip('/') + n['href']}
                            for i, n in enumerate(items)]}]
                page['mainEntity'] = {'@id': url + '#entries'}
            elif '/specimens/' in url:
                crumbs += [('Specimens', DOMAIN + 'specimens/')]
                if '/source-notebook/21-november/' in url:
                    crumbs += [('Coastal watch', DOMAIN + 'specimens/coastal-watch/')]
                if url.endswith('/21-november/sparta-ii/'):
                    crumbs += [('The day is still arriving.', DOMAIN + 'specimens/coastal-watch/source-notebook/21-november/')]
                crumbs += [(title, url)]
        if len(crumbs) > 1:
            graph += [{'@type': 'BreadcrumbList', 'itemListElement':
                       [{'@type': 'ListItem', 'position': i + 1, 'name': label, 'item': link}
                        for i, (label, link) in enumerate(crumbs)]}]
        payload = json.dumps({'@context': 'https://schema.org', '@graph': graph},
                             ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')
        generated = '<!-- discovery:start -->\n<script type="application/ld+json">' + payload + '</script>\n<!-- discovery:end -->'
        old = path.read_text()
        if '<!-- discovery:start -->' in old:
            new, count = re.subn(r'<!-- discovery:start -->.*?<!-- discovery:end -->',
                                 lambda _: generated, old, flags=re.S)
            assert count == 1, path
        else:
            new = old.replace('</head>', generated + '\n</head>')
        if check:
            assert new == old, f'Stale discovery metadata: run scripts/build_notes.py ({path})'
        else:
            path.write_text(new)
