"""Map numbered callouts and author-year citations to their actual PDF pages."""
from extract import *
from collections import defaultdict
def contexts(k):
    pages=raw(k,'').split('\f')
    cites=defaultdict(list)
    for page,t in enumerate(pages,1):
        if k=='N' and page==10:continue
        if k=='N' and page==11:t=t.split('Prompt templates')[-1]
        if k=='L' and page>=13:
            if page==13:t=t.split('Figures')[-1]
            if page==14:continue # Figure 1 citation starts on page 13
        t=re.split(r'(?mi)^[ \t]*references[ \t]*$',t)[0]
        t=' '.join(t.replace('-\n','').replace('\u200c','').split())
        if k=='G':t=re.sub(r'\[(?:S1 Table|Fig 1|Table 1); ', '[',t)
        if k=='L':
            year_names=['Adeyi','Brozinski','Cleuvers','Eggen','Ejeikwu','Fatta-Kassinos','Joss','Kjeldsen','Kümmerer','Lonappan','Nnodum and Yusuf','Nnodum et al. 2022','Nnodum et al. 2023','OECD','Oluwatosin','Santos','World Health Organization']
            pat=r'(?:'+'|'.join(year_names).replace('et al. 202','et al. \\(?202').replace('et al. \\(?2023',r'et al. \(?(?:2022, )?2023')+r')(?:(?: et al\.| and \w+)? \(?\d{4})?'
        elif k=='P':pat=r'\(\d{1,2}(?:\s*[,\-–]\s*\d{1,2})*\)'
        else:pat=r'\[\d+(?:\s*[,\-–−;]\s*\d+)*\](?:\s*[-–]\s*\[\d+\])?'
        for m in re.finditer(pat,t):
            if k=='L':
                a=m[0]
                if a.startswith('World') and '2017' not in a:continue
                if a.startswith('Nnodum et al.'):ids=[12,13] if ', 2023' in a else [13 if '2023' in a else 12]
                else:ids=[i+1 for i,x in enumerate(year_names) if a.startswith(x)]
            else:
                if k=='P' and ('false negatives' in t[max(0,m.start()-17):m.start()] or t[:m.start()].endswith('3.0 ')):continue
                parts=re.split('[,;]',m[0])
                ids=[]
                for part in parts:
                    nums=list(map(int,re.findall(r'\d+',part)))
                    if 1<=nums[0]<=nums[-1]<=sizes[k]:ids.extend(range(nums[0],nums[-1]+1))
            for i in ids:
                if k=='P' and m[0] in ['(18 – 24)','(18–24)']:continue
                left=t[max(0,m.start()-300):m.start()]
                right=t[m.end():m.end()+130]
                cites[k+str(i)].append(dict(page=page,token=m[0],before=left,after=right))
        if re.search(r'(?mi)^[ \t]*references[ \t]*$',pages[page-1]):
            if k in 'NL':continue
            break
    return cites
if __name__=='__main__':
    cs={}
    for k in sizes:
        c=contexts(k)
        print(k,len(c),sum(len(t) for t in c.values()),'missing',[n for n in range(1,sizes[k]+1) if not c.get(k+str(n))])
        cs.update(c)
    (work/'contexts.json').write_text(json.dumps(cs,ensure_ascii=False,indent=1))

