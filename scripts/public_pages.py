"""Generate crawlable device records, a directory and discovery links from one catalogue."""
from html import escape as esc
from collections import Counter
import json
from urllib.parse import quote

from search_metadata import add_search_metadata

FEATURES = [
    ('2ABCB-RPI5', 'See the Pi 5 board', 'Match the internal photos to the installation guide.'),
    ('BKEBEE001', 'Inside a Switch 2', 'Compare the console with its separately filed controllers.'),
    ('L6ARGY180LW', 'Remember the BlackBerry Passport?', 'Find the label and open the handset photos.'),
    ('NOIKBN367', 'Explore a Kobo Clara Colour', 'Match the e-reader model to its filing under the hardware supplier.'),
    ('SWX-UDM', 'Open a UniFi Dream Machine', 'Compare the router enclosure with the internal photos.'),
    ('A3LSMS948U', 'Which Galaxy S26 Ultra?', 'Compare the U and B model filings before choosing a photo set.'),
    ('BCGA1288', 'Revisit the iPod touch', 'Browse the 2008 filing alongside later models.'),
    ('WR91881541520', 'Look inside an ecobee sensor', 'See how a room sensor gets its own filing alongside the thermostat.'),
]

def group_links(devices):
    return ''.join(f'<a class="chip" href="#category={quote(cat)}">{esc(cat)} <b>{count}</b></a>'
                   for cat,count in sorted(Counter(d['category'] for d in devices).items()))


def featured(by_id):
    return ''.join(f'<a class="pick" href="#{key}"><small>{esc(by_id[key]["category"])}</small>'
                   f'<strong>{esc(title)}</strong><span>{esc(prompt)}</span></a>' for key,title,prompt in FEATURES)


def exhibits(device):
    rows=[]
    for e in device['exhibits']:
        rows.append(f'<li><strong>{esc(e["kind"])}</strong> · {esc(e["title"])}'
                    f'<p class="meta">Exhibit {e["id"]} · available {esc(e["available"])}</p>'
                    f'<a href="{esc(e["mirror"])}">View on FCC ID</a> · '
                    f'<a href="{esc(e["official"])}">FCC original</a></li>')
    return '<ul class="files">'+''.join(rows)+'</ul>'


def device_link(d):
    return f'<li><a href="./{d["page"]}">{esc(d["name"])}</a> <small>{d["id"]} · {len(d["exhibits"])} exhibits</small></li>'


def publish_pages(stage, page, tool, data):
    devices=data['devices']
    by_id={d['id']:d for d in devices}
    cases={c['value']:c for c in json.loads((stage/'use-cases.json').read_text())}
    for d in devices:
        d['page']=cases.get(d['id'],{}).get('slug','fcc-'+d['id'].lower())+'.html'
    paths=['']
    template=(stage/'record.html').read_text()
    (stage/'record.html').unlink()

    def write(filename,title,description,body):
        if filename in paths:
            raise ValueError(f'Duplicate page {filename}')
        paths.append(filename)
        html=template.replace('TITLE_HERE',esc(title)).replace('DESCRIPTION_HERE',esc(description)).replace('BODY_HERE',body)
        meta={**tool,'title':title,'description':description,'url':tool['url']+filename}
        (stage/filename).write_text(add_search_metadata(html,meta,page_type="CollectionPage" if filename=="browse.html" else "WebPage"))

    groups=[]
    for category in sorted({d['category'] for d in devices}):
        members=sorted((d for d in devices if d['category']==category),key=lambda d:d['name'].lower())
        groups.append(f'<section class="panel detail"><h2>{esc(category)}</h2><ul>'+''.join(device_link(d) for d in members)+'</ul></section>')
        for d in members:
            key=d['id']
            title=cases.get(key,{}).get('title',d['name']+' · FCC ID '+key)
            kinds=', '.join(dict.fromkeys(e['kind'].lower() for e in d['exhibits']))
            description=cases.get(key,{}).get('description',f'Find {kinds} for {d["name"]}, FCC ID {key}. Check filing dates, exhibit numbers and original FCC links.')
            related=''.join(device_link(other) for other in members if other!=d)
            guide=f' · <a href="{esc(d["modelGuide"])}">Check Kobo model numbers</a>' if d.get('modelGuide') else ''
            if d.get("alternate"):
                guide+=f' · <a href="{esc(d["alternate"])}">Additional Pi documents on Device.report</a>'
            body=f'''<p class="tool-name">GEAR AUTOPSY / {esc(category)}</p><h1>{esc(title)}</h1>
<p>{esc(description)}</p><p><a class="chip" href="./#{key}">Explore this filing in the search tool →</a> <a href="./browse.html">All devices</a></p>
<div class="workspace record-page"><article class="panel detail"><h2>Public exhibits</h2>
<p>If an FCC original is unavailable, try the independent FCC ID page for the same document number.</p>{exhibits(d)}</article>
<aside class="panel detail"><h2>Check the match</h2><p>Look for <strong>{key}</strong> on the device or its electronic label. Accessories and regional versions can have separate filings.</p>
<dl><dt>Applicant</dt><dd>{esc(d['maker'])}</dd><dt>Filing description</dt><dd>{esc(d['deviceClass'])}</dd>
<dt>Latest application in source</dt><dd>{d['date']}</dd><dt>Index reviewed</dt><dd>{d['reviewed']}</dd></dl>
<p><a href="{d['index']}">Full independent index</a> · <a href="https://www.fcc.gov/oet/ea/fccid">FCC lookup</a>{guide}</p>
<h2>Other filings in this category</h2><ul>{related}</ul></aside></div>'''
            write(d['page'],title,description,body)
    total=sum(len(d['exhibits']) for d in devices)
    summary=f'{len(devices)} FCC IDs · {total} selected exhibits · latest additions {data["reviewed"]}'
    write('browse.html','Browse FCC filings by device and model',
          'Browse internal photos, labels, manuals and radio tests by device. Compare phones, routers, e-readers, consoles, computers and more by FCC ID.',
          '<h1>Browse every device</h1><p>'+summary+'</p><p>Choose a model for its source links. Match the printed or electronic FCC ID before using an exhibit. Each page covers a selection of public documents.</p><div class="directory">'+''.join(groups)+'</div>')
    page=page.replace('<!-- featured -->',featured(by_id)).replace('<!-- groups -->',group_links(devices)).replace('<!-- coverage -->',summary)
    (stage/'index.html').write_text(add_search_metadata(page,tool))
    urls=''.join(f'<url><loc>https://coolcode.ca{tool["url"]}{path}</loc></url>\n' for path in paths)
    (stage/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+urls+'</urlset>\n')
