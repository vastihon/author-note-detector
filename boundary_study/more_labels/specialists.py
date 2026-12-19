"""Narrow explicit author-aside specialist. Review only; not a deletion instruction."""
import re
OPEN=re.compile(r'(?i)(?<!\w)([\(\[])\s*(?:прим\.\s*)?(?:от\s+)?автор(?:а|ы)?\s*:')
def explicit_bracket(text):
 out=[]
 for m in OPEN.finditer(text):
  stack=[];end=None;ok=True
  for i in range(m.start(), min(len(text),m.start()+301)):
   c=text[i]
   if c=='\n':ok=False;break
   if c in '([':stack.append(c)
   elif c in ')]':
    if not stack or {'(':')','[':']'}[stack.pop()]!=c:ok=False;break
    if not stack:end=i+1;break
  if ok and end is not None:out.append((m.start(),end))
 return out
