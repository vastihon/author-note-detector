"""Post-hoc experiment: v6 plus standalone POV heading; context preservation only."""
import re
from consilium_v6 import run as previous
POV=re.compile(r"(?im)^[ \t]*(?P<label>(?:pov[ \t]+[^\r\n]{1,60}|[a-z][a-z0-9 _-]{0,35}['’]s[ \t]+pov))[ \t]*(?=\r?$)")
def run(text):
 out=previous(text)
 for m in POV.finditer(text):
  a,b=m.span('label');out['suggestions'].append({'expert':'standalone_pov_heading','start':a,'end':b,'category_hint':'possible_viewpoint_heading','reason':'may be meaningful scene viewpoint marker; retain unless explicitly reviewed','scope':'candidate_span','edge_warning':a==0 or b==len(text),'context_start':max(0,a-120),'context_end':min(len(text),b+120),'overlapping_experts':[]})
 for i,s in enumerate(out['suggestions']):s['overlapping_experts']=sorted({x['expert'] for j,x in enumerate(out['suggestions']) if i!=j and x['start']<s['end'] and s['start']<x['end']})
 out['version']='v7_pov_posthoc';return out
