"""V4 plus metadata and source-footnote hints; drafted after seeing windowing study.
Development only; proposals are not instructions to delete."""
import re
from consilium_v4 import run as previous
HEADER=re.compile(r'(?im)^Название:[^\n]*\n(?:(?:Автор|Авторы|Бета|Рейтинг|Действующие лица|Жанр|Дисклеймер|Комментарии и критика|Статус):[^\n]*(?:\n|$)){3,}')
AUTHORS=re.compile(r'(?im)^Авторы:[^\n]{1,200}(?=\n|$)')
FOOT=re.compile(r'(?im)^Примечания:[ \t]*\n(?:\*{1,3}[^\n]+(?:\n|$)){1,8}')
TRANS=re.compile(r'(?i)\([ \t]*с[ \t]+яп\.[^()\n]{1,120}\)')
def run(text):
 out=previous(text);proposals=[]
 for rx,name,hint in [(HEADER,'metadata_header','possible_metadata_header'),(AUTHORS,'authors_line','possible_author_attribution'),(FOOT,'footnote_block','possible_useful_footnotes'),(TRANS,'inline_translation','possible_useful_translation')]:
  for m in rx.finditer(text):
   a,b=m.span();
   if name in ('metadata_header','footnote_block'):
    while b>a and text[b-1] in '\r\n':b-=1
   if name=='authors_line' and any(x['start']<=a and b<=x['end'] and x['expert']=='metadata_header' for x in proposals):continue
   proposals.append({'expert':name,'start':a,'end':b,'category_hint':hint,'reason':'development cue; may be useful text, quotation, or speaker; manual review required','scope':'candidate_span','edge_warning':a==0 or b==len(text),'context_start':max(0,a-120),'context_end':min(len(text),b+120),'overlapping_experts':[]})
 out['suggestions'].extend(proposals)
 for i,s in enumerate(out['suggestions']):s['overlapping_experts']=sorted({x['expert'] for j,x in enumerate(out['suggestions']) if i!=j and x['start']<s['end'] and s['start']<x['end']})
 out['version']='v6_metadata_footnote_posthoc';return out
