#!/usr/bin/env python3
"""Context flags around v1 proposals; no suppression and no deletion."""
import re,sys,json,hashlib,argparse
from pathlib import Path
from consilium import run as version_one
# Warning-only cues: chapter headings can also follow genuine markers.
CHAPTER=re.compile(r'(?im)^\s*(?:глава|часть|пролог)\s*(?:[0-9ivх]+|первая|вторая|третья)?\s*[.\-:—]*\s*$')
TITLE_SITE=re.compile(r'(?i)(?:ваша оценка|название произведения|аннотация|содержание)')
NOTE_BANG=re.compile(r'(?i)\bпримечание\s+автора\s*!')
def run(text):
 out=version_one(text)
 for s in out['suggestions']:
  if s['expert']!='standalone_continuation':continue
  a,b=s['start'],s['end'];before=text[max(0,a-200):a];after=text[b:min(len(text),b+500)];flags=[]
  if TITLE_SITE.search(before):flags.append('publication_header_or_title_context')
  if CHAPTER.search(after):flags.append('chapter_heading_follows')
  if s['edge_warning']:flags.append('window_edge_context_incomplete')
  s['ambiguity_flags']=flags
  if flags:s['category_hint']='possible_continuation_or_heading';s['reason']+='; possible title/heading or insufficient context: verify manually'
 # Mark only the label, never guess the span of an explanatory note.
 for m in NOTE_BANG.finditer(text):
  a,b=m.span();out['suggestions'].append({'expert':'author_footnote_exclamation','start':a,'end':b,'category_hint':'possible_content_footnote','reason':'label only, not note boundaries; potentially useful','scope':'label_only','edge_warning':a==0 or b==len(text),'context_start':max(0,a-120),'context_end':min(len(text),b+120),'overlapping_experts':[]})
 # Recompute provenance; signals are never merged or silently discarded.
 for i,s in enumerate(out['suggestions']):s['overlapping_experts']=sorted({x['expert'] for j,x in enumerate(out['suggestions']) if i!=j and x['start']<s['end'] and s['start']<x['end']})
 out['version']='v2_warning_flags_exploratory';return out

def main():
 p=argparse.ArgumentParser();p.add_argument('input',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
 if a.output.exists() or a.input.resolve()==a.output.resolve():raise SystemExit('Refusing to overwrite')
 raw=a.input.read_bytes();rows=[json.loads(x) for x in raw.decode().splitlines() if x.strip()];out=[];seen=set()
 for x in rows:
  id=x.get('id',x.get('blind_id'));text=x.get('text')
  if not isinstance(id,str) or not id or id in seen or not isinstance(text,str) or not text.strip():raise ValueError('distinct id and nonempty text required')
  seen.add(id);out.append({'id':id,'text_sha256':hashlib.sha256(text.encode()).hexdigest(),**run(text)})
 if not out:raise ValueError('Empty input')
 with a.output.open('x',encoding='utf8') as f:json.dump({'input_sha256':hashlib.sha256(raw).hexdigest(),'auto_delete':False,'note':'unverified candidates; no-hit is not clean; rules v1 and v2 share code dependencies','rows':out},f,ensure_ascii=False,indent=2)
 print('windows',len(out),'candidates',sum(len(x['suggestions']) for x in out))
if __name__=='__main__':main()
