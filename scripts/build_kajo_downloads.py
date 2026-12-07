#!/usr/bin/env python3
"""Render Kajo Lab downloads & release verification slots from releases.json."""
from __future__ import annotations

from html import escape
from pathlib import Path
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / 'docs/kajo/downloads/releases.json'
PAGE = ROOT / 'docs/kajo/downloads/index.html'


def format_size(num_bytes: int) -> str:
    if num_bytes >= 1024 * 1024:
        return f'{num_bytes / (1024 * 1024):.1f} MiB ({num_bytes:,} bytes)'
    return f'{num_bytes / 1024:.1f} KiB ({num_bytes:,} bytes)'


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def load_manifest() -> dict:
    data = json.loads(MANIFEST.read_text(encoding='utf-8'))
    desktop = data['desktop']
    require(desktop['status'] in ('in_preparation', 'available'), f'Unknown desktop status: {desktop["status"]}')
    if desktop['status'] == 'available':
        for field in ('version', 'releasedAt', 'downloadUrl', 'filename', 'bytes', 'sha256'):
            require(bool(desktop.get(field)), f'Available desktop release missing {field}')
        require(desktop['downloadUrl'].startswith('https://'), 'Desktop downloadUrl must use https://')
        if desktop.get('checksumsUrl'):
            require(desktop['checksumsUrl'].startswith('https://'), 'Desktop checksumsUrl must use https://')
        require(bool(re.fullmatch(r'[0-9a-f]{64}', desktop['sha256'])), 'Invalid desktop sha256')
    for item in data['artifacts']:
        rel = item['href'].removeprefix('./')
        asset = MANIFEST.parent / rel
        require(asset.is_file(), f'Missing Kajo download artifact: {asset}')
        actual_bytes = asset.stat().st_size
        actual_sha = hashlib.sha256(asset.read_bytes()).hexdigest()
        require(actual_bytes == item['bytes'], f'{item["name"]} size drift: {actual_bytes} != {item["bytes"]}')
        require(actual_sha == item['sha256'], f'{item["name"]} sha256 drift: {actual_sha} != {item["sha256"]}')
    return data


def render_desktop_card(desktop: dict) -> str:
    available = desktop['status'] == 'available'
    if available:
        chip = f'<span class="kajo-dl-chip kajo-dl-chip-live">{escape(desktop["version"])} · Windows x64</span>'
        heading = f'Kajo Lab {escape(desktop["version"])}'
        action = (
            f'<div class="kajo-dl-actions">'
            f'<a class="kajo-button" href="{escape(desktop["downloadUrl"], quote=True)}">'
            f'Download {escape(desktop["filename"])} <span aria-hidden="true">↓</span></a>'
            + (
                f'<a class="kajo-dl-link" href="{escape(desktop["checksumsUrl"], quote=True)}">'
                f'SHA256SUMS.txt <span aria-hidden="true">↗</span></a>'
                if desktop.get('checksumsUrl') else ''
            )
            + '</div>'
        )
        size_row = f'<div><dt>Archive size</dt><dd>{escape(format_size(desktop["bytes"]))}</dd></div>'
        sha_block = (
            f'<div class="kajo-hash-row">'
            f'<span class="kajo-hash-label">SHA-256</span>'
            f'<code class="kajo-hash-value kajo-hash-hex">{escape(desktop["sha256"])}</code>'
            f'<button class="kajo-copy-btn" type="button" data-copy-text="{escape(desktop["sha256"], quote=True)}" data-copy-label="desktop SHA-256" hidden>Copy</button>'
            f'</div>'
        )
        verify_filename = desktop['filename']
        verify_win_label = 'Verify archive on Windows (PowerShell)'
        verify_nix_label = 'Verify archive on Linux / macOS / WSL'
    else:
        chip = '<span class="kajo-dl-chip kajo-dl-chip-prep">Windows preview · In preparation</span>'
        heading = 'Kajo Lab Desktop (Windows x64)'
        action = (
            '<div class="kajo-dl-actions">'
            '<a class="kajo-button" href="#preview-access">Request preview access <span aria-hidden="true">→</span></a>'
            '<a class="kajo-dl-link" href="../learn/first-replay/">Try browser replay today <span aria-hidden="true">→</span></a>'
            '</div>'
        )
        size_row = f'<div><dt>Current build</dt><dd><code>{escape(desktop["buildCommit"])}</code> (portable ZIP in preparation)</dd></div>'
        sha_block = (
            '<div class="kajo-hash-row">'
            '<span class="kajo-hash-label">SHA-256</span>'
            '<span class="kajo-hash-pending">Published here once the first Windows x64 preview archive is hosted.</span>'
            '</div>'
        )
        verify_filename = 'Kajo_F411RE_Raw_Logs.zip'
        verify_win_label = 'Verify a sample download on Windows (PowerShell)'
        verify_nix_label = 'Verify a sample download on Linux / macOS / WSL'

    ps_cmd = f'Get-FileHash .\\{verify_filename} -Algorithm SHA256'
    sh_cmd = f'sha256sum {verify_filename}'

    return f'''<div class="kajo-dl-grid">
  <article class="kajo-dl-card">
    <div class="kajo-dl-card-head">
      {chip}
      <span class="kajo-dl-channel">PORTABLE ZIP · OFFLINE</span>
    </div>
    <div class="kajo-dl-card-body">
      <h3>{heading}</h3>
      <p>Self-contained desktop instrument for offline hardware capture inspection, Compare mismatch diffing, Forth/Rust-subset stepping, and 3D circuit workbench.</p>
      {action}
      <dl class="kajo-dl-meta">
        <div><dt>Platform</dt><dd>{escape(desktop['platform'])}</dd></div>
        <div><dt>Packaging</dt><dd>{escape(desktop['packaging'])}</dd></div>
        {size_row}
        <div><dt>Code signing</dt><dd>{escape(desktop['signing'])}</dd></div>
        <div><dt>Other OS</dt><dd>{escape(desktop['otherPlatforms'])}</dd></div>
      </dl>
      {sha_block}
    </div>
  </article>
  <aside class="kajo-dl-verify" aria-labelledby="kajo-verify-title">
    <h3 id="kajo-verify-title">Verification &amp; offline contract</h3>
    <ul class="kajo-dl-guarantees">
      <li><strong>No network dependency:</strong> no account, no license check, and zero background telemetry.</li>
      <li><strong>Read-only captures:</strong> original <code>.capture</code> and raw bench logs stay untouched on disk.</li>
      <li><strong>Portable footprint:</strong> unpack to any folder; delete the folder to remove cleanly.</li>
      <li><strong>Windows SmartScreen:</strong> early preview builds are unsigned—compare the SHA-256 digest before running.</li>
    </ul>
    <div class="kajo-verify-cmd">
      <div class="kajo-verify-cmd-head">
        <span>{verify_win_label}</span>
        <button class="kajo-copy-btn" type="button" data-copy-text="{escape(ps_cmd, quote=True)}" data-copy-label="PowerShell hash command" hidden>Copy</button>
      </div>
      <pre><code>{escape(ps_cmd)}</code></pre>
    </div>
    <div class="kajo-verify-cmd">
      <div class="kajo-verify-cmd-head">
        <span>{verify_nix_label}</span>
        <button class="kajo-copy-btn" type="button" data-copy-text="{escape(sh_cmd, quote=True)}" data-copy-label="sha256sum command" hidden>Copy</button>
      </div>
      <pre><code>{escape(sh_cmd)}</code></pre>
    </div>
  </aside>
</div>'''


def render_artifacts(artifacts: list[dict]) -> str:
    rows = []
    for item in artifacts:
        rows.append(f'''<article class="kajo-artifact-card" id="{escape(item['id'], quote=True)}">
  <div class="kajo-artifact-top">
    <div>
      <p class="kajo-artifact-meta">{escape(item['format'])} · {escape(format_size(item['bytes']))} · {escape(item['version'])}</p>
      <h3>{escape(item['name'])}</h3>
      <p>{escape(item['summary'])}</p>
      <p class="kajo-artifact-lesson"><a class="kajo-link" href="{escape(item['lessonHref'], quote=True)}">{escape(item['lessonLabel'])} <span aria-hidden="true">→</span></a></p>
    </div>
    <div class="kajo-artifact-actions">
      <a class="kajo-button" href="{escape(item['href'], quote=True)}" download>Download <span aria-hidden="true">↓</span></a>
    </div>
  </div>
  <div class="kajo-hash-row kajo-hash-row-surface">
    <span class="kajo-hash-label">SHA-256</span>
    <code class="kajo-hash-value kajo-hash-hex">{escape(item['sha256'])}</code>
    <button class="kajo-copy-btn kajo-copy-btn-surface" type="button" data-copy-text="{escape(item['sha256'], quote=True)}" data-copy-label="{escape(item['name'], quote=True)} SHA-256" hidden>Copy</button>
  </div>
</article>''')
    return '<div class="kajo-artifact-list">\n' + '\n'.join(rows) + '\n</div>'


def render_changelog(releases: list[dict]) -> str:
    entries = []
    for rel in releases:
        entries.append(
            f'<li>'
            f'<div class="kajo-ledger-meta"><span class="kajo-ledger-ver">{escape(rel["version"])}</span>'
            f'<span class="kajo-ledger-date">{escape(rel["date"])} · <code>{escape(rel["build"])}</code></span></div>'
            f'<p>{escape(rel["scope"])}</p>'
            f'</li>'
        )
    return '<ol class="kajo-ledger" role="list">\n' + '\n'.join(entries) + '\n</ol>'


def replace_slot(text: str, name: str, content: str) -> str:
    pattern = rf'(<!-- {name}:start -->).*?(<!-- {name}:end -->)'
    new, count = re.subn(pattern, lambda m: m[1] + '\n' + content + '\n' + m[2], text, flags=re.S)
    require(count == 1, f'Missing or duplicate slot {name} in {PAGE}')
    return new


def build(check: bool = False) -> None:
    data = load_manifest()
    if not PAGE.is_file():
        raise FileNotFoundError(f'Missing {PAGE}')
    old = PAGE.read_text(encoding='utf-8')
    new = replace_slot(old, 'kajo-desktop-release', render_desktop_card(data['desktop']))
    new = replace_slot(new, 'kajo-artifacts', render_artifacts(data['artifacts']))
    new = replace_slot(new, 'kajo-changelog', render_changelog(data['releases']))
    if check:
        if new != old:
            raise ValueError(f'Stale Kajo downloads output: run python3 scripts/build_notes.py ({PAGE})')
    elif new != old:
        PAGE.write_text(new, encoding='utf-8', newline='\n')


if __name__ == '__main__':
    build()
