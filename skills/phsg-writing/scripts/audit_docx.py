"""Read-only PHSG checks for DOCX. No Word, add-in or external package is required."""
import argparse,collections,json,posixpath,re,sys,zipfile
from pathlib import Path
from xml.etree import ElementTree as ET
W='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
M='{http://schemas.openxmlformats.org/officeDocument/2006/math}'
O='{urn:schemas-microsoft-com:office:office}'
V='{urn:schemas-microsoft-com:vml}'
R='{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'
STORIES=re.compile(r'word/(?:document|header\d+|footer\d+|footnotes|endnotes|comments)\.xml$')
FAKE=re.compile(r'[\u00a0\u00ad\u1680\u180e\u2000-\u200d\u2011\u202f\u205f\u2060\u3000\ufeff]')
SUSPECT=re.compile(r'[□○◯◦␣▢■\ufffd]')
SCRIPT=re.compile(r'[⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁽⁾⁼ⁿᵢ₀-₉₊₋₌₍₎ₐ-ₜ]')
# Latin/SI tokens only; handwritten extensions go in --units. Mark symbols for review.
UNITS=('°C °F ℃ ℉ ° % ％ ‰ Pa mmHg bar atm torr mol min sec rpm s h d day week '
       'm g kg L l M Hz rad sr N J cd F Bq Gy V Vpp W A K C T lx kat lm H Ω ohm '
       'eV S Sv U Da pH ppm ppb CFU dpi fps px bit byte bp nt molar').split()
PREFIXES=r'(?:da|[QRYZEPTGMkhdcmuμµnpfazyrq])?'
def number_unit(extra=()):
    base='|'.join(re.escape(x) for x in sorted(set(UNITS),key=len,reverse=True))
    extra_part='|'.join(re.escape(x) for x in sorted(set(extra),key=len,reverse=True) if x)
    names=PREFIXES+'(?:'+base+')'
    if extra_part:names='(?:'+extra_part+'|'+names+')'
    return re.compile(r'(?P<digit>[0-9])(?P<sep>[ \t\u00a0\u202f\u3000\u2000-\u200d]*)(?P<unit>'+names+r')(?![A-Za-zμµ])')
# The caller passes the displayed paragraph, not Word field instructions.
# Positions refer to the unmodified string, including spaces at run boundaries.
HAN=r'\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff'
CJK=re.compile('['+HAN+'，。！？、；：（）「」《》【】‘’“”]')
INLINE_SIGNS='×=≈≠≤≥±−∓∶<>'
def chinese_space_spans(text,extra=()):
    """Yield suspect ordinary spaces as (start, stop, reason). Read only.

    Keep English phrases, a true number-unit boundary, field punctuation
    and run-in English model names. Tabs and manual breaks stay structural.
    """
    if not re.search('['+HAN+']',text):
        return
    allow=tuple(u for u in extra if u)
    for m in re.finditer(' +',text):
        a,b=m.span()
        if not a or b==len(text):continue
        x,y=text[a-1],text[b]
        if x.isspace() or y.isspace():continue
        if x.isdigit() and allow and text.startswith(allow,b):
            continue  # number_unit handles custom unit spacing.
        if CJK.fullmatch(x) or CJK.fullmatch(y):
            yield a,b,'中文与相邻文字、数字、单位或标点之间'
        elif x in INLINE_SIGNS or y in INLINE_SIGNS:
            yield a,b,'中文行内算式的运算符旁'
        elif y=='[' and re.match(r'\[\d+\]',text[b:]) and x not in ',;':
            yield a,b,'中文正文与文献序号之间'
        elif x.isdigit() and y.isdigit() and re.match(r'\d{3}(?!\d)',text[b:]):
            yield a,b,'疑似数字内部分组，核对表列或编号'
def text_of(p):
    pieces=[]
    def add(el):
        if el.tag in (W+'del',W+'moveFrom',W+'instrText',W+'delText'):return
        if el.tag==W+'t':pieces.append(el.text or '')
        elif el.tag==W+'tab':pieces.append('\t')
        elif el.tag in (W+'br',W+'cr'):pieces.append('\n')
        elif el.tag in (W+'drawing',W+'object',M+'oMath',W+'p'):pieces.append('\ufffc')
        else:
            for c in el:add(c)
    for c in p:add(c)
    return ''.join(pieces)
def report(filename,extra=(),expected=None):
    counter=collections.Counter({k:0 for k in ('special_spaces','suspect_glyphs','unicode_scripts','unit_spacing','chinese_spacing','inline_omml','display_omml','mathtype','invalid_mathtype','other_ole','native_subscript','native_superscript','citations','bookmarks','figures','tables','comments','yellow_runs')})
    rows=[];rx=number_unit(extra)
    def problem(kind,part,line,sample,detail=''):
        counter[kind]+=1
        rows.append(dict(check=kind,part=part,paragraph=line,excerpt=sample,detail=detail))
    with zipfile.ZipFile(filename) as z:
        if z.testzip() is not None:raise ValueError('Invalid ZIP member')
        for part in z.namelist():
            if not STORIES.fullmatch(part):continue
            tree=ET.fromstring(z.read(part))
            if part=='word/document.xml':
                for k,tag in [('figures','drawing'),('tables','tbl'),('bookmarks','bookmarkStart')]:
                    counter[k]=len(list(tree.iter(W+tag)))
                counter['citations']=sum('ZOTERO_ITEM' in (e.text or '') for e in tree.iter(W+'instrText'))
            if part=='word/comments.xml':counter['comments']=len(list(tree.iter(W+'comment')))
            relpart=posixpath.join(posixpath.dirname(part),'_rels',posixpath.basename(part)+'.rels')
            rels={el.get('Id'):el for el in ET.fromstring(z.read(relpart))} if relpart in z.namelist() else {}
            def data(node,role):
                if node is None:return b''
                rel=rels.get(node.get(R+'id'))
                if rel is None or rel.get('TargetMode')=='External' or not rel.get('Type','').endswith('/'+role):return b''
                name=posixpath.normpath(posixpath.join(posixpath.dirname(part),rel.get('Target',''))).lstrip('/')
                return z.read(name) if name in z.namelist() else b''
            for j,p in enumerate(tree.iter(W+'p'),1):
                text=text_of(p)
                def excerpt(a,b):return text[max(0,a-13):b+13].replace('\ufffc','')
                for kind,pattern in [('special_spaces',FAKE),('suspect_glyphs',SUSPECT),('unicode_scripts',SCRIPT)]:
                    for m in pattern.finditer(text):problem(kind,part,j,excerpt(*m.span()),'U+%04X'%ord(m[0]))
                for start,stop,why in chinese_space_spans(text,extra):
                    problem('chinese_spacing',part,j,excerpt(start,stop),why)
                for m in rx.finditer(text):
                    if m['sep']==' ':continue
                    token=text[:m.start()+1].rsplit(' ',1)[-1].lower()
                    if any(key in token for key in ('doi.org/','http:','https:','urn:')) or re.search(r'10\.\d{4,9}/\S*$',token):continue
                    problem('unit_spacing',part,j,excerpt(*m.span()),m['unit'])
                for k in ('noBreakHyphen','softHyphen'):
                    for node in p.iter(W+k):problem('special_spaces',part,j,text[:58],k)
                for a in p.iter(W+'vertAlign'):
                    if a.get(W+'val') in ('subscript','superscript'):counter['native_'+a.get(W+'val')]+=1
                counter['yellow_runs']+=sum(a.get(W+'val')=='yellow' for a in p.iter(W+'highlight'))
                pst=p.find(W+'pPr/'+W+'pStyle')
                display=p.find(M+'oMathPara') is not None or (pst is not None and 'equation' in pst.get(W+'val','').lower()) or not text.replace('\ufffc','').strip()
                for eqn in p.iter(M+'oMath'):
                    problem('display_omml' if display else 'inline_omml',part,j,''.join(e.text or '' for e in eqn.iter(M+'t'))[:72])
                for obj in p.iter(W+'object'):
                    ole=obj.find(O+'OLEObject')
                    if ole is None:continue
                    if not ole.get('ProgID','').startswith('Equation.DSMT'):
                        counter['other_ole']+=1
                        continue
                    native=data(ole,'oleObject')
                    preview=data(obj.find('.//'+V+'imagedata'),'image')
                    if (ole.get('Type')=='Embed' and native.startswith(bytes.fromhex('D0CF11E0A1B11AE1'))
                        and 'Equation Native'.encode('utf-16-le') in native and len(preview)>200):
                        counter['mathtype']+=1
                    else:problem('invalid_mathtype',part,j,text[:64],'Non-embedded, missing native equation or missing preview')
    if expected is not None and counter['mathtype']!=expected:
        problem('mathtype_count','document',0,str(counter['mathtype']),f'Expected {expected}')
    return dict(name=Path(filename).name,summary=dict(counter),review_count=len(rows),review=rows)
def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('document',type=Path)
    cli.add_argument('--expect-mathtype',type=int)
    cli.add_argument('--units',nargs='*',default=[],help='Extra unit symbols such as 帧 mmHg')
    cli.add_argument('--json',action='store_true',help='Print a machine-readable report to stdout')
    cli.add_argument('--strict',action='store_true',help='Exit 1 if any item needs review')
    cli.add_argument('--limit',type=int,default=24)
    a=cli.parse_args()
    z=report(a.document,a.units,a.expect_mathtype)
    if a.json:print(json.dumps(z,ensure_ascii=False,indent=2))
    else:
        print(z['name'],z['summary'])
        for rec in z['review'][:max(0,a.limit)]:print(rec['check'],rec['part'],rec['paragraph'],rec['detail'],repr(rec['excerpt']))
        print('Items for review:',z['review_count'])
    return int(a.strict and z['review_count']>0)
if __name__=='__main__':sys.exit(main())
