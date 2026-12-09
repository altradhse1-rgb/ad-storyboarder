# usage: python3 vo_step.py IDX=URL ... [--next N]
# downloads finished narration, rough-transcribes, updates vo_jobs.json, prints next N lines to submit.
import sys, json, subprocess, os
from pocketsphinx import AudioFile
L=json.load(open('../脚本/台词.json')); J=json.load(open('vo_jobs.json'))
J.setdefault('done',{}); J.setdefault('submitted',{})
n=2
args=sys.argv[1:]
if '--next' in args: i=args.index('--next'); n=int(args[i+1]); del args[i:i+2]
S='/tmp/claude-0/s/153117109848/scratchpad/'
for a in args:
    k,u=a.split('=',1); k=int(k); v=L[k]['video']
    vi=sum(1 for x in L[:k] if x['video']==v)
    f=f'vo_v{v}_L{vi:02d}.wav'
    subprocess.run(['curl','-s','-o',f,u],check=True)
    subprocess.run(['ffmpeg','-loglevel','error','-y','-i',f,'-ar','16000','-ac','1',S+'t.wav'],check=True)
    print(k,f,'|',' '.join(str(p) for p in AudioFile(audio_file=S+'t.wav')))
    J['done'][str(k)]='剪辑/'+f; J['submitted'].pop(str(k),None)
busy=set(int(x) for x in J['submitted'])
todo=[i for i in range(len(L)) if str(i) not in J['done'] and i not in busy]
J['todo']=todo; J.pop('todo_video1',None)
json.dump(J,open('vo_jobs.json','w'),ensure_ascii=False,indent=1)
print('running',sorted(busy),'| left',len(todo))
for i in todo[:max(0,n-len(busy))]: print('NEXT',i,json.dumps(L[i]['text']))
