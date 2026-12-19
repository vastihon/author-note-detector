"""V4 plus conservative bracketed continuation line; review only, developed post-hoc."""
import re
from consilium_v4 import run as previous
MARKER=re.compile(r'(?im)^[ \t]*(?P<mark>\([ \t]*продолжение[ \t]+следует[.!…]*[ \t]*\)|\[[ \t]*продолжение[ \t]+следует[.!…]*[ \t]*\])(?=[ \t]*\r?$)')
def run(text):
 out=previous(text)
 for m in MARKER.finditer(text):
  a,b=m.span('mark');out['suggestions'].append({'expert':'bracketed_continuation_line','start':a,'end':b,'category_hint':'possible_continuation_or_heading','reason':'bracketed standalone continuation phrase; may be a title, quotation, or useful text','scope':'candidate_span','edge_warning':a==0 or b==len(text),'context_start':max(0,a-120),'context_end':min(len(text),b+120),'overlapping_experts':[]})
 for i,s in enumerate(out['suggestions']):s['overlapping_experts']=sorted({x['expert'] for j,x in enumerate(out['suggestions']) if i!=j and x['start']<s['end'] and s['start']<x['end']})
 out['version']='v5_bracketed_continuation_development';return out
