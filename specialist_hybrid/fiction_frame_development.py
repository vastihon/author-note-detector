"""Post-hoc fiction-frame flags, never delete/suppress raw proposals.

Heuristic hints only: do not infer intent or authorship from a single phrase.
Offsets are Python Unicode codepoint offsets on the unchanged source document.
"""
import re
INTRO=re.compile(r'''(?ix)
 (?:открыла?\s+[^\n]{0,100}(?:вкладку|фикбук)|нажала?\s+[^\n]{0,100}(?:добавить\s+фанфик|регистрац)|
 (?:решила?|начала?)\s+(?:написать|писать|фик)\b|(?:профиль|графа)[^\n]{0,100}(?:готов|заполнен)|
 после\s+заполнения[^\n]{0,100}(?:к\s+самому\s+тексту|текст)|перечитал[а-я]*\s+написанное)
''')
OUTRO=re.compile(r'(?i)(?:перечитал[а-я]*\s+написанное|выключив\s+компьютер|легла?\s+спать|нажала?\s+на\s+кнопку)')
FIC=re.compile(r'(?i)(?:название\s*:|автор\s*:|комментарий\s*:|фанфик|фикбук|проды|комментир|ставьте\s+лайки)')
def flag(t,spans):
 result=[]
 for a,b in sorted(spans):
  before=t[max(0,a-450):a];after=t[b:min(len(t),b+180)];body=t[a:b]
  markers=[m.group(0) for m in INTRO.finditer(before)]
  if FIC.search(body) and (markers or (OUTRO.search(after) and re.search(r'(?i)(?:фикбук|фанфик|клавиатур)',before))):
   result.append({'start':a,'end':b,'reason':'possible_fictional_document','evidence':markers[-1] if markers else OUTRO.search(after).group(0)})
 return result
