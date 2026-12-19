"""Local review-only CLI. Reads a UTF-8 file and writes a new JSON proposal file.

Usage: python propose_cli.py /path/input.txt /path/new-review.json [--experimental-continuation]
Offsets use Python Unicode code points, end exclusive. Never edits or deletes input.
"""
import argparse,hashlib,json,os
from pathlib import Path
from review_pipeline import ReviewPipeline
from continuation_posthoc import expand

def main():
 parser=argparse.ArgumentParser(description='Generate review-only author-note proposals; source text remains unchanged.')
 parser.add_argument('input',type=Path);parser.add_argument('output',type=Path);parser.add_argument('--experimental-continuation',action='store_true');parser.add_argument('--experimental-fiction-hints',action='store_true',help='Mark possible fictional documents; never suppress proposals');args=parser.parse_args()
 if args.input.resolve()==args.output.resolve():parser.error('input and output must be different files')
 if args.output.exists():parser.error('output exists; choose a new path')
 raw=args.input.read_bytes();text=raw.decode('utf-8');pipe=ReviewPipeline();r=pipe.run(text);spans={(x['start'],x['end']) for x in r}
 if args.experimental_continuation:spans=expand(text,spans)
 output={'input_sha256':hashlib.sha256(raw).hexdigest(),'input_utf8_bytes':len(raw),'input_unicode_codepoints':len(text),'offset_unit':'python_unicode_codepoints_end_exclusive','mode':'experimental_continuation' if args.experimental_continuation else 'baseline','proposals':[{'start':a,'end':b} for a,b in sorted(spans)],'warnings':['Proposals require review: false positives and missed notes occur.','Author notes, POV and footnotes may be useful; no automatic deletion.','Input file not modified.','Not a privacy filter or safety guarantee.']}
 if args.experimental_fiction_hints:
  from fiction_frame_development import flag
  # Omit matched text to preserve the CLI's offsets-only output contract.
  output['experimental_fiction_hints']=[{'start':x['start'],'end':x['end'],'reason':x['reason']} for x in flag(text,spans)]
  output['warnings'].append('Experimental fiction hints are post-hoc and unvalidated; they may flag real notes. All proposals remain visible.')
 # Exclusive creation protects existing files and input; JSON contains offsets, not copies of the text.
 with args.output.open('x',encoding='utf-8') as f:json.dump(output,f,ensure_ascii=False,indent=2);f.write('\n')
 print('Wrote',len(spans),'review proposals to',args.output)
if __name__=='__main__':main()
