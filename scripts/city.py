import os,re,json,urllib.request
U='walidettahri06-bit'
def get(url,data=None,h={}):
    return urllib.request.urlopen(urllib.request.Request(url,data,{'User-Agent':'city',**h}),timeout=30).read().decode()
def fetch():
    tok=os.environ.get('GITHUB_TOKEN')
    if tok:
        q='{user(login:"%s"){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{contributionLevel weekday}}}}}}'%U
        c=json.loads(get('https://api.github.com/graphql',json.dumps({'query':q}).encode(),{'Authorization':'bearer '+tok}))['data']['user']['contributionsCollection']['contributionCalendar']
        L=['NONE','FIRST_QUARTILE','SECOND_QUARTILE','THIRD_QUARTILE','FOURTH_QUARTILE']
        return c['totalContributions'],[(w,d['weekday'],L.index(d['contributionLevel'])) for w,k in enumerate(c['weeks']) for d in k['contributionDays']]
    s=get(f'https://github.com/users/{U}/contributions')
    total=int(re.search(r'([\d,]+)\s+contributions?\s+in',s).group(1).replace(',',''))
    days=[]
    for tag in re.findall(r'<td[^>]*data-date[^>]*>',s):
        a=dict(re.findall(r'([\w-]+)="([^"]*)"',tag));d,w=re.search(r'-(\d+)-(\d+)$',a['id']).groups()
        days.append((int(w),int(d),int(a['data-level'])))
    assert days,'no calendar found'
    return total,days
total,days=fetch()
C=[('#101a15','#0a110e','#070c0a'),('#0a6b43','#064a2e','#04331f'),('#00a85a','#00773f','#00532c'),('#00d970','#009c51','#006b38'),('#b8ffda','#00ff85','#00a85a')]
o=''
for w,d,l in sorted(days,key=lambda x:(x[0]+x[1],x[0])):
    x=70+(w-d)*12.6+60;y=120+(w+d)*6.3;h=3+l*l*5
    top=f"M{x} {y-h}l12 6-12 6-12-6z";left=f"M{x-12} {y-h+6}l12 6v{h}l-12-6z";right=f"M{x+12} {y-h+6}l-12 6v{h}l12-6z"
    g=f"<path d='{top}' fill='{C[l][0]}'/><path d='{left}' fill='{C[l][1]}'/><path d='{right}' fill='{C[l][2]}'/>"
    o+=f"<g class='r' style='animation-delay:{w*.05:.2f}s'>{g}</g>" if l else g
css=".r{animation:r 9s ease-in-out infinite both;transform-box:fill-box;transform-origin:bottom}@keyframes r{0%{transform:scaleY(.1)}18%,88%{transform:scaleY(1)}100%{transform:scaleY(.1)}}@media(prefers-reduced-motion:reduce){*{animation:none!important}}"
F="font-family='Impact,Arial Black,sans-serif'"
svg=f"""<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 860 600' width='860' height='600'><style>{css}</style><rect width='860' height='600' fill='#050505'/>
<text x='28' y='70' font-size='54' fill='#eaeaea' {F}>COMMIT CITY</text><text x='832' y='70' text-anchor='end' font-size='64' fill='#00ff85' {F}>{total}</text><text x='832' y='96' text-anchor='end' font-size='14' fill='#568b71' font-family='monospace'>CONTRIBUTIONS / LAST YEAR</text>
<g transform='translate(-10 30)'>{o}</g>
<path d='M0 0v470' stroke='#00ff85' stroke-width='2' opacity='.3'><animateTransform attributeName='transform' type='translate' values='0 110;860 110' dur='6s' repeatCount='indefinite'/></path></svg>"""
os.makedirs('assets',exist_ok=True);open('assets/commit-city.svg','w').write(svg);print(total,len(days),sum(1 for d in days if d[2]))
