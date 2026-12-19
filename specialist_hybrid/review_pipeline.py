"""Review-only proposals, from a fixed post-hoc-developed experimental hybrid.
Offsets are Python Unicode codepoints; no input is modified or removed.
Predictions are *not* safety guarantees. Use only on local data.
"""
import re,sys
from pathlib import Path
P=Path(__file__).resolve().parent.parent;sys.path.insert(0,str(P/'consilium'));from consilium_v8 import run as council
sys.path.insert(0,str(P/'windowing'));from windows import windows
BRACKET=re.compile(r'\([^()\n]{2,600}\)')
CUE=re.compile(r'(?i)(?:\bавтор\w*\b|\bредактор\w*\b|\bприм\.|\bфото\s*:|https?://|\bя\b|\bмне\b|\bмой\b|\bтипа\b|(?:ха){2}|\bсор(?:ри|ян)\b)')
def lines(text):
 for m in re.finditer(r'[^\n]+',text):
  raw=m.group();a=m.start()+len(raw)-len(raw.lstrip());b=m.start()+len(raw.rstrip())
  if a<b:yield a,b,text[a:b][:1400]
def _subtract(a,b,spans):
 out=[(a,b)]
 for x,y in sorted(spans):out=[(p,q) for l,r in out for p,q in ((l,min(r,x)),(max(l,y),r)) if p<q]
 return out
def propose(text,line_scores,inline_scores,rule_spans):
 if not isinstance(text,str):raise TypeError('text must be a string')
 rows=list(lines(text));ms=list(BRACKET.finditer(text));line_scores=list(line_scores);inline_scores=list(inline_scores);base=set()
 if len(line_scores)!=len(rows) or len(inline_scores)!=len(ms):raise ValueError('score count does not match candidates')
 for a,b in rule_spans:
  if type(a)!=int or type(b)!=int or not 0<=a<b<=len(text):raise ValueError('invalid rule offsets')
  base.add((a,b))
 out={(a,b,'explicit_rule') for a,b in base};merge=[]
 for (a,b,_),score in zip(rows,line_scores):
  if not 0<=score<=1:raise ValueError('invalid probability')
  if score<.3:continue
  if merge and re.fullmatch(r'\s*\n\s*',text[merge[-1][1]:a]) and text[merge[-1][1]:a].count('\n')==1:merge[-1]=(merge[-1][0],b)
  else:merge.append((a,b))
 for a,b in merge:
  for x,y in _subtract(a,b,base):
   while x<y and text[x].isspace():x+=1
   while y>x and text[y-1].isspace():y-=1
   if x<y:out.add((x,y,'line_model'))
 for m,score in zip(ms,inline_scores):
  if not 0<=score<=1:raise ValueError('invalid probability')
  a,b=m.span();gate=score>=.6 or bool(CUE.search(m.group()))
  if score>=.2 and gate and not any(x<b and a<y for x,y,_ in out):out.add((a,b,'inline_model'))
 return [{'start':a,'end':b,'source':source} for a,b,source in sorted(out)]
class ReviewPipeline:
 def __init__(self):
  import joblib
  self.line=joblib.load(P/'specialist_expanded2/model.joblib');self.inline=joblib.load(P/'specialist_hybrid/inline_model.joblib')
 def run(self,text):
  if not isinstance(text,str):raise TypeError('text must be a string')
  ls=list(lines(text));ms=list(BRACKET.finditer(text));line_scores=self.line.predict_proba([t for _,_,t in ls])[:,1] if ls else []
  inline_scores=self.inline.predict_proba([m.group() for m in ms])[:,1] if ms else []
  spans={(w.context_start+s['start'],w.context_start+s['end']) for w in windows(text,650,850,180) for s in council(w.text)['suggestions']};return propose(text,line_scores,inline_scores,spans)
