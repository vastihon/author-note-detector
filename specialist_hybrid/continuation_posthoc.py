"""Provisional post-hoc candidate expansion; never changes document, no deployment claim."""
import re
HEADER=re.compile(r'(?im)^\s*(?:от\s+автора|примечани[ея]\s+автора)\s*:?\s*$')
def expand(text,spans):
 spans=set(spans)
 # Whole parenthesized author note if already overlapped by explicit rule.
 for m in re.finditer(r'\((?:примечани[ея]\s+автора|от\s+автора)\s*:[^()\n]{1,600}\)',text,re.I):
  a,b=m.span();touch={(x,y) for x,y in spans if x<b and a<y}
  if touch and all(x>=a and y<=b for x,y in touch):spans-=touch;spans.add((a,b))
 # A standalone explicit author-note heading near the end: proposal expanded to end.
 for m in HEADER.finditer(text):
  a=m.start()
  while a<m.end() and text[a].isspace():a+=1
  b=len(text.rstrip());tail=text[m.end():b]
  if not tail or len(tail)>800 or tail.count('\n')>20:continue
  if re.search(r'(?m)^\s*[-—–]\s*',tail):continue
  touch={(x,y) for x,y in spans if x<b and a<y}
  if touch and any(x<=a<y for x,y in touch) and all(x>=a and y<=b for x,y in touch):spans-=touch;spans.add((a,b))
 return spans
