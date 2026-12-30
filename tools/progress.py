from batch import *
build=json.loads(Path('docs/build.json').read_text('utf8'))
report={}
for path in sorted((root/'OVR').glob('AREA*')):
    area=path.stem
    t=Path('work/translation/en/'+area.lower()+'.en.json')
    en=json.loads(t.read_text('utf8')) if t.exists() else {}
    rows=selected(area)
    ids={x['id'] for x in rows}
    missing=[x['id'] for x in rows if x['id'] not in en]
    installed=[k for k in en if k in build['dialogue']]
    report[area]=dict(identified=len(ids),english=len(en),installed=len(installed),pending=missing,unclassified=list(set(en)-ids))
    print(area,len(ids),len(en),len(installed),missing[:1])
print('Totals',*(sum(x[n] for x in report.values()) for n in ['identified','english','installed']))
import books
assets=dict(card=len(build['changes']),inventory_slots=97,inventory_strings=344,
            inventory_pointers=sum(m['refs'] for m in build['inventory'].values()),
            books={k:1+d.count('／'.encode('cp932')) for k,d in books.books()},
            field=len(build['field']),shared=len(build['shared']),system=len(build['system']),
            timed_scene_lines=len(build['scenes']),sample_choices=len(build['scene_samples']),
            textures={k:len(v) for k,v in build['ui'].items()},
            subtitles={k:v['cues'] for k,v in build['movies'].items()},
            installed_alternates=len(build['alternates']),unlinked_sources=len(json.loads(Path('work/translation/en/alternates.en.json').read_text('utf8'))))
print(assets)
if '--write' in sys.argv:dump('docs/progress.json',dict(build=build['version'],areas=report,assets=assets))
