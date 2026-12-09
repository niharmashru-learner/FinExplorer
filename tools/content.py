"""finexplorer content model: Sheet row <-> render item, SEO, and the first 30-day batch."""
import os, sys, re, json, datetime as dt
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..')); sys.path.insert(0, os.path.join(ROOT, 'content'))

COLUMNS = ['ID', 'Date', 'Day', 'Slot', 'Publish At', 'Topic', 'Title', 'Hook', 'Script', 'Visuals', 'Takeaway', 'Source',
           'Thumbnail Text', 'YT Title', 'YT Description', 'YT Tags', 'IG Caption', 'IG Hashtags',
           'Status', 'Video Link', 'Video File ID', 'Thumbnail Link', 'Cover Link', 'Subtitles Link',
           'YouTube ID', 'YouTube Status', 'IG Posted', 'Last Error', 'Updated At', 'Notes']
START = os.environ.get('FX_START', '2026-12-12')
SLOT = '19:30'
plain = lambda s: re.sub(r'[{}]', '', s)


def row_to_item(r):
    g = lambda k: str(r.get(k, '') or '').strip()
    lines = [x.strip() for x in g('Script').split('\n') if x.strip()]
    vis = [x.strip() for x in g('Visuals').split('\n')]
    if len(lines) < 6: raise ValueError('Script needs at least 6 lines (one sentence per line)')
    if not g('Hook') or not g('Takeaway') or not g('Title'): raise ValueError('Title, Hook and Takeaway are needed')
    for k in ('Hook', 'Script', 'Takeaway'):
        if g(k).count('{') != g(k).count('}'): raise ValueError(f'{k}: every {{ needs a matching }}')
    vis = (vis + [''] * len(lines))[:len(lines)]
    vis = [v or ('text:' + plain(re.findall(r'\{([^}]*)\}', l)[0]) if re.findall(r'\{([^}]*)\}', l) else 'network') for v, l in zip(vis, lines)]
    return dict(id=g('ID'), title=g('Title'), hook=g('Hook'), lines=list(zip(vis, lines)), takeaway=g('Takeaway'),
                source=g('Source') or 'finexplorer research', topic=g('Topic'), thumb=g('Thumbnail Text') or g('Title').upper(),
                seo={'yt_title': g('YT Title'), 'yt_description': g('YT Description')})


BASE_TAGS = ['crypto', 'cryptocurrency', 'crypto for beginners', 'bitcoin', 'ethereum', 'blockchain', 'crypto explained', 'learn crypto', 'shorts']
HASH = '#crypto #bitcoin #cryptoforbeginners #blockchain #shorts'


def seo(it):
    names = []
    for _, s in it['lines']:
        for m in re.findall(r'\{([^}]*)\}', s):
            if 2 < len(m) <= 30 and m.lower() not in [n.lower() for n in names] and not re.match(r'^[\d,. ]+$', m): names.append(m)
    title = f"{it['title']} | Crypto Explained Simply #shorts"
    if len(title) > 100: title = it['title'][:88] + ' #shorts'
    desc = (f"{plain(it['hook'])}\n\nKey takeaway: {plain(it['takeaway'])}\n\n"
            f"One crypto concept every day on finexplorer. Explained simply, with animated charts.\n\n"
            f"Source: {it['source']}\n\nThis video is for education only and is not financial advice. Crypto is risky; "
            f"do your own research.\n\n{HASH}")
    tags = list(dict.fromkeys([it['title'].lower()] + [n.lower() for n in names[:8]] + BASE_TAGS))
    cap = (f"{it['title']} 📊\n\n{plain(it['hook'])}\n\nKey takeaway: {plain(it['takeaway'])}\n\nSave this for later. Not financial advice.")
    return dict(yt_title=title, yt_description=desc, yt_tags=', '.join(tags)[:480], ig_caption=cap,
                ig_hashtags='#crypto #bitcoin #cryptoeducation #blockchain #investing #reels')


def bank_items():
    import bank
    d0 = dt.date.fromisoformat(START); out = []
    for i, t in enumerate(bank.T):
        it = dict(t); it['id'] = f'FX-{i + 1:03d}'; it['date'] = (d0 + dt.timedelta(days=i)).isoformat(); it['slot'] = SLOT; it['seo'] = seo(it)
        out.append(it)
    return out


def item_to_row(it):
    d = dt.date.fromisoformat(it['date']); r = {c: '' for c in COLUMNS}
    r.update({'ID': it['id'], 'Date': it['date'], 'Day': d.strftime('%a'), 'Slot': it['slot'], 'Publish At': f"{it['date']}T{it['slot']}:00+05:30",
              'Topic': it['topic'], 'Title': it['title'], 'Hook': it['hook'], 'Script': '\n'.join(s for _, s in it['lines']),
              'Visuals': '\n'.join(v for v, _ in it['lines']), 'Takeaway': it['takeaway'], 'Source': it['source'], 'Thumbnail Text': it['thumb'],
              'YT Title': it['seo']['yt_title'], 'YT Description': it['seo']['yt_description'], 'YT Tags': it['seo']['yt_tags'],
              'IG Caption': it['seo']['ig_caption'], 'IG Hashtags': it['seo']['ig_hashtags'], 'Status': 'PENDING', 'IG Posted': 'FALSE'})
    return r


def local_rows():
    p = os.path.join(ROOT, 'data', 'content.json')
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else [item_to_row(i) for i in bank_items()]


def local_item(sid):
    return row_to_item(next(r for r in local_rows() if r['ID'] == sid))


if __name__ == '__main__':
    rows = [item_to_row(i) for i in bank_items()]
    for r in rows: row_to_item(r)
    os.makedirs(os.path.join(ROOT, 'data'), exist_ok=True)
    json.dump(rows, open(os.path.join(ROOT, 'data', 'content.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(len(rows), 'rows; longest title', max(len(r['YT Title']) for r in rows))
