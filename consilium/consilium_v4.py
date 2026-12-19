"""V3 plus note-label hints for print scans; boundaries not inferred."""
import re
from consilium_v3 import run as previous
# Abbreviations explicitly seen in historical printed material; not learned from a holdout.
LABEL=re.compile(r'(?i)\bприм[.,]\s*(?:авт(?:ора)?|ред(?:актора)?|перев(?:одчика)?)\.?')
def run(text):
 out=previous(text)
 for m in LABEL.finditer(text):
  a,b=m.span();out['suggestions'].append({'expert':'print_note_label','start':a,'end':b,'category_hint':'possible_editorial_footnote','reason':'possible printed footnote attribution label only; OCR and punctuation can mislead; keep context','scope':'label_only','edge_warning':a==0 or b==len(text),'context_start':max(0,a-120),'context_end':min(len(text),b+120),'overlapping_experts':[]})
 for i,s in enumerate(out['suggestions']):s['overlapping_experts']=sorted({x['expert'] for j,x in enumerate(out['suggestions']) if i!=j and x['start']<s['end'] and s['start']<x['end']})
 out['version']='v4_print_note_label_development';return out
