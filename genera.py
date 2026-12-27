# Autore: Fabio Tinelli
import json, pathlib, urllib.request, re, collections
from urllib.parse import quote
P=pathlib.Path
repo='sickn33/antigravity-awesome-skills'
# Legge solo dati pubblici e fissa i collegamenti alla revisione indicizzata.
def leggi(url):
    with urllib.request.urlopen(url,timeout=60) as f:
        return json.load(f)
sha=leggi('https://api.github.com/repos/'+repo+'/commits/main')['sha']
assert re.fullmatch('[a-f0-9]{40}',sha)
rows=leggi(f'https://raw.githubusercontent.com/{repo}/{sha}/skills_index.json')
assert isinstance(rows,list) and len(rows)>0
gruppi=collections.defaultdict(list)
for r in rows:
    cat=r['category']
    assert re.fullmatch('[a-zA-Z0-9_-]+',cat),cat
    assert r['path'].startswith('skills/') and '..' not in r['path']
    gruppi[cat].append(r)
# Genera pagine statiche, senza eseguire le competenze.
P('categorie').mkdir(exist_ok=True)
for old in P('categorie').glob('*.md'):
    old.unlink()
intro=f"""# AI Skills Italia

Catalogo di **{len(rows):,} competenze per agenti AI** in **{len(gruppi)} categorie**. Scegli un argomento e apri il nome della competenza per consultarne i file originali.

Le etichette di rischio provengono dalla fonte. Anche per le voci indicate come `safe`, verifica codice, permessi e licenza prima dell’uso.

A cura di [Fabio Tinelli](https://fabiotinelli.it/) · Fonte [Antigravity Awesome Skills](https://github.com/{repo}/tree/{sha}) · [Licenza della raccolta](LICENZA-FONTE)

## Esplora per categoria

""".replace(f'{len(rows):,}',f'{len(rows):,}'.replace(',','.'))
for cat,items in sorted(gruppi.items()):
    intro+=f'- [{cat}](categorie/{cat}.md) ({len(items)})\n'
    page=f'# {cat}\n\n[Tutte le categorie](../README.md)\n\n'
    for r in sorted(items,key=lambda x:x['id']):
        nome=re.sub('[^a-zA-Z0-9._ -]','-',r['id'])
        risk=re.sub('[^a-zA-Z0-9_-]','-',str(r.get('risk','unknown')))
        page+=f'- [{nome}](https://github.com/{repo}/tree/{sha}/'+quote(r['path'])+f') · `{risk}`\n'
    P('categorie/'+cat+'.md').write_text(page)
P('README.md').write_text(intro)
