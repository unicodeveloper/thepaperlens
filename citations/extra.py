from records import *
from pathlib import Path
probes={
'D14':'10.1136/bmj.c332','P1':'10.1016/s1474-4422(17)30299-5','P2':'10.1016/s1474-4422(18)30295-3','P15':'10.1001/archneur.56.1.33','P24':'10.1002/mds.25945','H26':'10.2147/TCRM.S16415','L11':'10.18535/ijsrm/v10i5.c1','N24':'10.48550/arxiv.2303.08774','N2':'10.48550/arxiv.2502.17955','N6':'10.48550/arxiv.2602.14080','N9':'10.48550/arxiv.2511.10459','N29':'10.48550/arxiv.2411.04368'}
def urls():
    orig=build()
    more=list(probes.values())+[d[0]['doi'] for k,d in orig.items() if d and d[0]['score']>=80 and not ref[k]['doi']]+[r['doi'] for k,r in ref.items() if r['doi'] and not any(v['doi']==r['doi'] and v.get('ab') for v in orig[k])]
    more=list(dict.fromkeys(d.lower() for d in more if d))
    return [*oa_batch(more),*batches([{'doi':d} for d in more],'doi')]
if __name__=='__main__':
    extra=urls()
    (work/'extra.json').write_text(json.dumps(extra))
    run(extra,3)

