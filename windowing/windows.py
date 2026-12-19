"""Lossless paragraph-aware window proposals; no text changes, no automatic deletions."""
from dataclasses import dataclass
import re
from bisect import bisect_left, bisect_right
@dataclass(frozen=True)
class Window:
    core_start:int
    core_end:int
    context_start:int
    context_end:int
    text:str
    clipped_left:bool
    clipped_right:bool

def windows(text:str, target:int=1100, maximum:int=1600, context:int=250)->list[Window]:
    if not isinstance(text,str):raise TypeError('text must be string')
    if not (1<=target<=maximum) or context<0:raise ValueError('invalid sizing')
    if not text:return []
    # boundaries retain all bytes/codepoints, including line endings and whitespace
    para=sorted(m.end() for m in re.finditer(r'\n(?:[ \t]*\r?\n)+',text))
    line=sorted(m.end() for m in re.finditer(r'\n',text))
    sentence=sorted(m.end() for m in re.finditer(r'[.!?…]+["»”\')\]]*(?:[ \t]+|\r?\n)',text))
    word=sorted(m.end() for m in re.finditer(r'\s+',text))
    starts=0;out=[];n=len(text)
    while starts<n:
        limit=min(n,starts+maximum);ideal=min(n,starts+target)
        if limit==n:end=n
        else:
            end=None
            for cuts in (para,line,sentence,word):
                lo=bisect_left(cuts,max(starts+1,starts+target//2)); hi=bisect_right(cuts,limit)
                if lo<hi:
                    pos=bisect_left(cuts,ideal,lo,hi)
                    candidates=[cuts[k] for k in (pos-1,pos) if lo<=k<hi]
                    end=min(candidates,key=lambda k:(abs(k-ideal),-k));break
            if end is None:end=limit
        left=max(0,starts-context);right=min(n,end+context)
        out.append(Window(starts,end,left,right,text[left:right],left>0,right<n));starts=end
    return out

def local_to_document(w:Window,start:int,end:int)->tuple[int,int]:
    if type(start)!=int or type(end)!=int or not 0<=start<end<=len(w.text):raise ValueError('invalid local span')
    return w.context_start+start,w.context_start+end
