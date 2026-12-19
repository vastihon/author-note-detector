"""V2 plus narrow attached-bracket expert, development on earlier Ficbook cases."""
import re,sys,json,hashlib,argparse
from pathlib import Path
from consilium_v2 import run as version_two
# Only the form missed by the older expert: opening bracket immediately follows a word.
OPEN=re.compile(r'(?i)(?<=\w)([\(\[])\s*(?:прим\.\s*)?(?:от\s+)?автор(?:а|ы)?\s*:')
def attached_brackets(text):
 out=[]
 for m in OPEN.finditer(text):
  stack=[]
  for i in range(m.start(),min(len(text),m.start()+301)):
   c=text[i]
   if c=='\n':break
   if c in '([':stack.append(c)
   elif c in ')]':
    if not stack or {'(':')','[':']'}[stack.pop()]!=c:break
    if not stack:out.append((m.start(),i+1));break
 return out

def run(text):
 out=version_two(text)
 for a,b in attached_brackets(text):
  out['suggestions'].append({'expert':'attached_author_bracket','start':a,'end':b,'category_hint':'explicit_author_aside','reason':'author label in brackets attached to a preceding word; can be a useful footnote, not a deletion decision','scope':'candidate_span','edge_warning':a==0 or b==len(text),'context_start':max(0,a-120),'context_end':min(len(text),b+120),'overlapping_experts':[]})
 for i,s in enumerate(out['suggestions']):s['overlapping_experts']=sorted({x['expert'] for j,x in enumerate(out['suggestions']) if i!=j and x['start']<s['end'] and s['start']<x['end']})
 out['version']='v3_attached_author_bracket_development';return out

def main():
 p=argparse.ArgumentParser();p.add_argument('input',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
 if a.output.exists() or a.input.resolve()==a.output.resolve():raise SystemExit('Refusing to overwrite')
 raw=a.input.read_bytes();rows=[json.loads(x) for x in raw.decode().splitlines() if x.strip()];out=[];seen=set()
 for x in rows:
  id=x.get('id',x.get('blind_id'));t=x.get('text')
  if not isinstance(id,str) or not id or id in seen or not isinstance(t,str) or not t.strip():raise ValueError('distinct id and nonempty text required')
  seen.add(id);out.append({'id':id,'text_sha256':hashlib.sha256(t.encode()).hexdigest(),**run(t)})
 if not out:raise ValueError('Empty input')
 with a.output.open('x',encoding='utf8') as f:json.dump({'input_sha256':hashlib.sha256(raw).hexdigest(),'auto_delete':False,'note':'unverified candidate labels and spans; no signal does not mean clean','rows':out},f,ensure_ascii=False,indent=2)
 print('windows',len(out),'candidates',sum(len(x['suggestions']) for x in out))
if __name__=='__main__':main()
