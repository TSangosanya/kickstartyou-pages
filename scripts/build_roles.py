"""Writes the open roles into roles/index.html as plain HTML, so search engines and AI tools can read them.

    python scripts/build_roles.py

Run it whenever data/roles.json changes. It fills the part of the Roles page between
<!-- roles:start --> and <!-- roles:end --> and touches nothing else. Visitors see no difference:
assets/roles.js replaces these rows with the live table as soon as it loads, and assets/site.css
shows only the first page of them until then.

Same rules as assets/roles.js: closed roles are left out, Top picks come first, then the soonest
closing date. "Closes in X days" is left to roles.js, because it would be wrong by the next day here.
"""
import datetime
import html
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGE = ROOT / 'roles' / 'index.html'
START, END = '<!-- roles:start -->', '<!-- roles:end -->'

e = html.escape


def row(x, updated):
    top = '<span class="tag new">Top pick</span><br>' if x.get('added') and x['added'] >= updated else ''
    sector = f'<br><span class="tag">{e(x["sector"])}</span>' if x.get('sector') else ''
    note = f'<span class="rnote">{e(x["note"])}</span>' if x.get('note') else ''
    offers = ' <span class="tag offers">Advert offers sponsorship</span>' if x.get('offers') else ''
    if x.get('closing'):
        closing = f'<b>{datetime.date.fromisoformat(x["closing"]):%d %b %Y}</b>'
    else:
        closing = '<b>No closing date</b><br><span class="tag">Apply early</span>'
    return (f'<tr><td class="co">{top}<b>{e(x["company"])}</b></td>'
            f'<td>{e(x["role"])}{sector}{offers}{note}</td><td>{e(x["location"])}</td>'
            f'<td style="white-space:nowrap">{closing}</td>'
            f'<td class="ap"><a class="btn btn-purple btn-sm" target="_blank" rel="noopener" href="{e(x["link"])}"'
            f' data-apply data-company="{e(x["company"])}" data-role="{e(x["role"])}">Apply</a></td></tr>')


def main():
    data = json.loads((ROOT / 'data' / 'roles.json').read_text(encoding='utf-8'))
    updated = data['updated']
    today = datetime.date.today().isoformat()
    roles = [x for x in data['roles'] if not x.get('closed') and not (x.get('closing') and x['closing'] < today)]
    roles.sort(key=lambda x: (not (x.get('added') and x['added'] >= updated), x.get('closing') or '9999'))

    page = PAGE.read_text(encoding='utf-8')
    if page.count(START) != 1 or page.count(END) != 1:
        sys.exit('ERROR: the roles markers are missing from roles/index.html; nothing written')
    before, rest = page.split(START)
    after = rest.split(END)[1]
    rows = '\n'.join(row(x, updated) for x in roles)
    PAGE.write_text(f'{before}{START}\n{rows}\n{END}{after}', encoding='utf-8')
    print(f'ROLES PAGE: {len(roles)} open roles written into roles/index.html')


if __name__ == '__main__':
    main()
