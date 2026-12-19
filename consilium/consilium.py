#!/usr/bin/env python3
"""Narrow review-only experts. Output records individual hypotheses, never deletion."""
import argparse,hashlib,json,re,sys
from pathlib import Path
P=Path(__file__).resolve().parents[1];sys.path.insert(0,str(P/'boundary_study/more_labels'))
from specialists import explicit_bracket
# Anchored isolated line. Quotes and dialogue are intentionally not matched.
MARKER=re.compile(r'(?im)^[ \t]*(?P<marker>продолжение\s+следует[.!…]*)(?=[ \t]*\r?$)')
# Label is detected even in content where its nature cannot be determined.
NOTE_LABEL=re.compile(r'(?i)\bпримечание\s+автора\s*[.:]')
def run(text):
 suggestions=[]
 for m in MARKER.finditer(text):
  a,b=m.span('marker');suggestions.append({'expert':'standalone_continuation','start':a,'end':b,'category_hint':'continuation_marker','reason':'standalone line, exact phrase; not a removal decision'})
 for a,b in explicit_bracket(text):suggestions.append({'expert':'explicit_bracket','start':a,'end':b,'category_hint':'explicit_author_aside','reason':'bracketed author label; may be useful content'})
 for m in NOTE_LABEL.finditer(text):suggestions.append({'expert':'author_footnote_label','start':m.start(),'end':m.end(),'category_hint':'possible_content_footnote','reason':'label only, not the boundaries of the note; may be useful content'})
 for s in suggestions:
  a,b=s['start'],s['end'];s['scope']='label_only' if s['expert']=='author_footnote_label' else 'candidate_span';s['edge_warning']=a==0 or b==len(text);s['context_start']=max(0,a-120);s['context_end']=min(len(text),b+120)
 for i,s in enumerate(suggestions):s['overlapping_experts']=sorted({x['expert'] for j,x in enumerate(suggestions) if i!=j and x['start']<s['end'] and s['start']<x['end']})
 return {'suggestions':suggestions,'action':'review_only','auto_delete':False,'unreviewed_is_not_clean':True}

def main():
 ap=argparse.ArgumentParser();ap.add_argument('input',type=Path);ap.add_argument('output',type=Path);args=ap.parse_args()
 if args.input.resolve()==args.output.resolve() or args.output.exists():raise SystemExit('Refusing to overwrite source or output')
 raw=args.input.read_bytes();rows=[json.loads(line) for line in raw.decode('utf8').splitlines() if line.strip()];seen=set();out=[]
 for row in rows:
  id=row.get('id',row.get('blind_id'));text=row.get('text')
  if not isinstance(id,str) or not id or id in seen or not isinstance(text,str) or not text.strip():raise ValueError('Each item needs a distinct nonempty id and text')
  seen.add(id);out.append({'id':id,'text_sha256':hashlib.sha256(text.encode()).hexdigest(),**run(text)})
 if not out:raise ValueError('Empty input')
 payload={'input_sha256':hashlib.sha256(raw).hexdigest(),'note':'Candidates are not verified classifications or deletion commands. No neural inference, no automatic actions. No-hit does not mean clean. Offsets are Python Unicode indices, end exclusive.','rows':out}
 with args.output.open('x',encoding='utf8') as f:json.dump(payload,f,ensure_ascii=False,indent=2)
 print('windows:',len(out),'suggestions:',sum(len(x['suggestions']) for x in out))
if __name__=='__main__':main()
