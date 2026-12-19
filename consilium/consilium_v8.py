"""Development: extend v7 viewpoint markers with standalone end/bare variants.
Drafted after cue_holdout gold; never use as evidence of held-out performance."""
import re
from consilium_v7 import run as previous
END_OR_PUNCT=re.compile(r'(?im)^[ \t]*(?P<label>(?:(?:конец|end(?:[ \t]+of)?)[ \t]+pov(?:[ .:]+[^\r\n]{1,48})?|pov\.(?:[ \t]+[^\r\n]{1,48})?|pov))[ \t]*(?=\r?$)')
def run(text):
 out=previous(text)
 for m in END_OR_PUNCT.finditer(text):
  a,b=m.span('label');
  if any(s['expert']=='standalone_pov_heading' and s['start']==a and s['end']==b for s in out['suggestions']):continue
  out['suggestions'].append({'expert':'pov_end_or_variant','start':a,'end':b,'category_hint':'possible_viewpoint_heading','reason':'viewpoint structure can be important context; do not delete automatically','scope':'candidate_span','edge_warning':a==0 or b==len(text),'context_start':max(0,a-120),'context_end':min(len(text),b+120),'overlapping_experts':[]})
 for i,s in enumerate(out['suggestions']):s['overlapping_experts']=sorted({x['expert'] for j,x in enumerate(out['suggestions']) if i!=j and x['start']<s['end'] and s['start']<x['end']})
 out['version']='v8_pov_variants_posthoc';return out
