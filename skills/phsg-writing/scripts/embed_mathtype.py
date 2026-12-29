"""Replace identified Word display equations with objects created by new_mathtype_bank.ps1.
Works only with a local, trusted bank made for this document. Does not launch OLE or Word.
Paragraph selectors are 1-based body paragraphs, ignoring paragraphs inside tables.
"""
from pathlib import Path
import argparse, copy, re, io, sys, zipfile
from lxml import etree as ET

W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
M = '{http://schemas.openxmlformats.org/officeDocument/2006/math}'
V = '{urn:schemas-microsoft-com:vml}'
O = '{urn:schemas-microsoft-com:office:office}'
R = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'
REL = '{http://schemas.openxmlformats.org/package/2006/relationships}'
CT = '{http://schemas.openxmlformats.org/package/2006/content-types}'
PART = 'word/document.xml'
RELS = 'word/_rels/document.xml.rels'
TYPES = '[Content_Types].xml'
def xml(b):
    return ET.fromstring(b,ET.XMLParser(resolve_entities=False,load_dtd=False,no_network=True))
def emit(el):
    return ET.tostring(el,encoding='UTF-8',xml_declaration=True,standalone=True)
def require(cond,reason):
    if not cond: raise ValueError(reason)

def targets(document,style='Equation',paragraphs=None):
    ps=document.find(W+'body').findall(W+'p')
    if paragraphs is not None:
        require(len(set(paragraphs))==len(paragraphs) and all(1<=n<=len(ps) for n in paragraphs),'Invalid or duplicate paragraph selector')
    result=[]
    for n in (paragraphs if paragraphs is not None else range(1,len(ps)+1)):
        p=ps[n-1]
        sid=p.find(W+'pPr/'+W+'pStyle')
        if paragraphs is None and (sid is None or sid.get(W+'val')!=style):
            continue
        maths=[x for x in p if x.tag in (M+'oMath',M+'oMathPara')]
        if paragraphs is None and not maths:continue
        require(len(maths)==1 and len(list(p.iter(M+'oMath')))==1,'Expected exactly one direct equation in paragraph %d'%n)
        other=''.join(x.text or '' for x in p.iter(W+'t')).strip()
        if paragraphs is None:
            require(not other or re.fullmatch(r'[\s()\[\]（）\dA-Za-z.－–\-]+',other),'Review the text in paragraph %d, then pass --paragraphs explicitly'%n)
        result.append((n,p,maths[0]))
    return result

def mt_objects(z):
    main=xml(z.read(PART))
    lookup={x.get('Id'):x for x in xml(z.read(RELS))}
    entries=[]
    for obj in main.iter(W+'object'):
        formula=obj.find(O+'OLEObject')
        shape=obj.find(V+'shape')
        require(formula is not None and shape is not None and formula.get('ProgID')=='Equation.DSMT4' and formula.get('Type')=='Embed','Only embedded MathType objects are accepted')
        require(obj.getparent().tag==W+'r','Unexpected bank format')
        picture=shape.find(V+'imagedata')
        require(picture is not None,'Missing preview')
        pair=[]
        for node,role,subdir,e in ((picture,'image','media','wmf'),(formula,'oleObject','embeddings','bin')):
            rel=lookup[node.get(R+'id')]
            loc=rel.get('Target')
            require(not rel.get('TargetMode') and rel.get('Type','').endswith('/'+role) and re.fullmatch(subdir+r'/[\w.-]+\.'+e,loc,re.I),'Unsupported or linked bank part')
            pair.append(z.read('word/'+loc))
        require(pair[1].startswith(bytes.fromhex('D0CF11E0A1B11AE1')) and b'Equation.DSMT4' in pair[1] and 'Equation Native'.encode('utf-16-le') in pair[1],'Missing native equation data')
        require(len(pair[0])>200,'Empty preview')
        entries.append((obj,pair))
    return entries

def merge(source,bank,dest,style='Equation',paragraphs=None,scale=1.0,select=None):
    require(Path(dest).suffix.lower()=='.docx' and not Path(dest).exists(),'Use an unused .docx destination')
    require(Path(source).suffix.lower()=='.docx' and Path(bank).suffix.lower()=='.docx','Inputs must be .docx')
    require(.25<=scale<=3.0,'Invalid object scale')
    with zipfile.ZipFile(source) as z,zipfile.ZipFile(bank) as b:
        doc=xml(z.read(PART)); rels=xml(z.read(RELS)); types=xml(z.read(TYPES))
        expressions=targets(doc,style,paragraphs)
        objects=mt_objects(b)
        tpl=next((a for obj,_ in objects for a in obj if a.tag==V+'shapetype' and a.get('id')=='_x0000_t75'),None)
        if select is not None:
            require(all(1<=k<=len(objects) for k in select),'Invalid bank object index')
            objects=[objects[k-1] for k in select]
        require(expressions and len(expressions)==len(objects),f'{len(expressions)} display equations but {len(objects)} objects')
        require(len(set(id(t[0]) for t in objects))==len(objects),'Bank object reused. Supply an individual object for each equation.')
        files={}; existing=set(z.namelist())
        ids={x.get('Id') for x in rels}
        shape_ids={x.get('id') for x in doc.iter(V+'shape')}
        oids={x.get('ObjectID') for x in doc.iter(O+'OLEObject')}
        has_template=any(el.get('id')=='_x0000_t75' for el in doc.iter(V+'shapetype'))
        for number,((idx,p,old),(obj,pair)) in enumerate(zip(expressions,objects),1):
            run=ET.Element(W+'r')
            rpr=ET.SubElement(run,W+'rPr')
            hpos=obj.getparent().find(W+'rPr/'+W+'position')
            if hpos is not None:
                ET.SubElement(rpr,W+'position',{W+'val':str(round(int(hpos.get(W+'val'))*scale))})
            ET.SubElement(rpr,W+'sz',{W+'val':'20'})
            clone=copy.deepcopy(obj)
            for child in list(clone):
                if child.tag==V+'shapetype':clone.remove(child)
            if not has_template:
                require(tpl is not None,'No VML equation template')
                clone.insert(0,copy.deepcopy(tpl));has_template=True
            shape=clone.find(V+'shape'); pic=shape.find(V+'imagedata'); ole=clone.find(O+'OLEObject')
            require(shape.get('type')=='#_x0000_t75','Unexpected drawing template')
            s=9000+number
            while '_x0000_i%d'%s in shape_ids: s+=1
            sid='_x0000_i%d'%s;shape_ids.add(sid)
            shape.set('id',sid);ole.set('ShapeID',sid)
            oid=ole.get('ObjectID')
            require(oid and oid not in oids,'Object ID collision, regenerate bank')
            oids.add(oid)
            shape.set('alt','Equation '+str(number))
            st=re.sub(r'(width|height):([\d.]+)pt',lambda m:f'{m[1]}:{float(m[2])*scale:.2f}pt',shape.get('style',''))
            require('width:' in st and 'height:' in st,'Missing equation size')
            shape.set('style',st)
            for node,data,role,where,ext,ctype in [(pic,pair[0],'image','media','wmf','image/x-wmf'),(ole,pair[1],'oleObject','embeddings','bin','application/vnd.openxmlformats-officedocument.oleObject')]:
                rid='rIdMT%d%s'%(number,ext)
                while rid in ids:rid+='x'
                ids.add(rid);node.set(R+'id',rid)
                target=where+'/mathtype'+str(number)+'.'+ext
                while 'word/'+target in existing:target=target.replace('.'+ext,'x.'+ext)
                ET.SubElement(rels,REL+'Relationship',{'Id':rid,'Type':R[1:-1]+'/'+role,'Target':target})
                name='word/'+target;files[name]=data;existing.add(name)
                ET.SubElement(types,CT+'Override',{'PartName':'/'+name,'ContentType':ctype})
            run.append(clone)
            p.replace(old,run)
            print(f'Paragraph {idx} <- MathType {number} ({st})')
        files.update({PART:emit(doc),RELS:emit(rels),TYPES:emit(types)})
        buf=io.BytesIO()
        with zipfile.ZipFile(buf,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as out:
            for k in z.namelist():
                out.writestr(k,files.pop(k) if k in files else z.read(k))
            for k,data in files.items():out.writestr(k,data)
        with zipfile.ZipFile(buf) as check:
            require(check.testzip() is None,'Invalid output package')
        with open(dest,'xb') as f:f.write(buf.getbuffer())

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('source',type=Path)
    cli.add_argument('bank',type=Path)
    cli.add_argument('output',type=Path)
    cli.add_argument('--style',default='Equation',help='Paragraph style ID to match if --paragraphs is omitted')
    cli.add_argument('--paragraphs',type=int,nargs='+',help='Explicit 1-based body paragraph indices in bank order')
    cli.add_argument('--select',type=int,nargs='+',help='Optional 1-based bank object indices in document order')
    cli.add_argument('--scale',type=float,default=1.)
    args=cli.parse_args()
    merge(args.source,args.bank,args.output,args.style,args.paragraphs,args.scale,args.select)
