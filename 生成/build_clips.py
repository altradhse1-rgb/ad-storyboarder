# Group the script's shots into <=30 s Seedance 2.5 clips (one location per video) and write the prompts.
import json, re
S=json.load(open('脚本/shots.json'))
M=json.load(open('素材库/角色/higgsfield_media.json'))
C=M['colourways']
REFS=[M['main_front.png'],M['main_side.png'],M['main_back.png'],M['altrad_logo.png'],
      C['Scaffolder1_blue']['front'],C['Scaffolder1_blue']['side'],
      C['Scaffolder2_orange']['front'],C['Scaffolder2_orange']['side'],
      C['NewEmployee_yellow']['front'],C['NewEmployee_yellow']['side']]
CAST=("CHARACTERS: every crew member is the exact mascot design shown in @image1, @image2 and @image3, never altered: "
"round navy head with a large blue glass visor and NO face, white hard hat with the red ALTRAD badge exactly as @image4 on the front, "
"white ear defenders, metal neck, silver shoulder pads, two silver reflective bands on each sleeve and each lower leg, white circle chest badge, "
"black gloves, black-and-grey safety boots, stylised chunky proportions. Only the coverall colour changes: "
"Supervisor = red coverall (@image1-@image3); Scaffolder 1 = blue coverall (@image5, @image6); Scaffolder 2 = orange coverall (@image7, @image8); "
"New Employee = yellow coverall (@image9, @image10) plus two thin green stripes across the top of his hard hat. "
"These colours never change, whatever any other wording says. Nobody has a human face. Speaking is shown by head and hand gestures only.")
LOC={1:"LOCATION, identical in every shot: one galvanised tube-and-fitting access scaffold, four lifts high, with timber boards, built against a process unit of a Qatar gas-to-liquids plant: pipe racks, distillation columns, a flare stack far behind; warm low sunrise light from the left, hazy desert sky.",
2:"LOCATION, identical in every shot: one tall independent tube-and-fitting scaffold tower with five fully boarded lifts inside a refinery pipe rack in Qatar, a red internal ladder on one side, a guarded hand-balling bay on the other, a gin wheel at the top lift, red-and-white barricade tape at the base; bright clear morning light.",
3:"LOCATION, identical in every shot: a gas-to-liquids plant in Qatar, a scaffold beside a site walkway of compacted ground with painted edge lines, scaffold base plates and sole boards, galvanised tubes and timber boards; bright late-morning light, crisp shadows.",
4:"LOCATION, identical in every shot: a tall access scaffold on a process unit in a Qatar gas-to-liquids plant, an internal red ladder with a self-closing ladder gate and a boarded ladder landing, the escape route down to a muster point marked by a green sign; late afternoon light.",
5:"LOCATION: a Qatar gas-to-liquids plant at dawn: site gate, a clean locker room, a shaded supervisor station at the site entry point, and a tube-and-fitting scaffold with a gin wheel; consistent warm dawn-to-morning light."}
STYLE=("STYLE: high-end 3D animated feature film render, physically based realistic materials: galvanised steel tubes and fittings, weathered timber boards, real metal sheen; "
"realistic scale, cinematic depth of field, smooth natural motion. No text, no subtitles, no captions, no watermark, no extra logos.")
NAMES={'@Supervisor':'the Supervisor (red)','@Scaffolder1':'Scaffolder 1 (blue)','@Scaffolder2':'Scaffolder 2 (orange)','@NewEmployee':'the New Employee (yellow, green helmet stripes)'}
def clean(t):
    for k,v in NAMES.items(): t=t.replace(k+"'s",v+"'s").replace(k,v)
    t=t.replace('**','').replace('LIP-SYNC. ','')
    t=re.sub(r'\bred (FR )?coverall','coverall',t)
    t=re.sub(r'(?i)\b(labels?|dotted [a-z ]+ line) (is|are) added in the edit\.?','',t)
    t=re.sub(r'(?i)add (the )?ALTRAD logo and sign-off( text)? in the edit\.?','',t)
    return t.strip()
out=[]
for v in range(1,6):
    sh=[x for x in S if x['video']==v and not x['reuse'] and x['dur']>0]
    groups=[];cur=[]
    for x in sh:
        if cur and sum(y['dur'] for y in cur)+x['dur']>30: groups.append(cur);cur=[]
        cur.append(x)
    if cur: groups.append(cur)
    for i,g in enumerate(groups,1):
        dur=max(4,min(30,sum(x['dur'] for x in g)))
        cast=sorted({c for x in g for c in x['cast']})
        body=[]
        for k,x in enumerate(g,1):
            body.append(f"Shot {k} ({x['dur']} s): {clean(x['image_prompt'])} Action: {clean(x['motion_prompt'])}")
        prompt=(f"A {dur}-second sequence of {len(g)} shots with hard cuts, from a safety training film.\n"
                +"\n".join(body)+"\n\n"+(CAST+"\n" if cast else "No people in frame unless a shot names them.\n")+LOC[v]+"\n"+STYLE+
                "\nSOUND: realistic sound effects only, matched to the action (metal clinks, footsteps on boards, wind, plant hum, impacts). No speech, no music.")
        out.append({'clip':f'V{v}_C{i:02d}','video':v,'shots':[x['shot'] for x in g],'at':g[0]['at'],'dur':dur,'cast':cast,'prompt':prompt,
                    'medias':[{'role':'image_references','value':r} for r in (REFS if cast else REFS[3:4])]})
json.dump(out,open('生成/clips/plan.json','w'),ensure_ascii=False,indent=1)
from collections import Counter
print(len(out),Counter(c['video'] for c in out),sum(c['dur'] for c in out),'s; max prompt',max(len(c['prompt']) for c in out))
