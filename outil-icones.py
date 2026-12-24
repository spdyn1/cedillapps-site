"""Convertit les icônes adaptatives Android des applis en SVG (zone visible 72/108)."""
import re, xml.etree.ElementTree as E, pathlib
A='{http://schemas.android.com/apk/res/android}'; R=pathlib.Path(__file__).resolve().parent.parent
DEG='<linearGradient id="d" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#CBA6F7"/><stop offset="1" stop-color="#F38BA8"/></linearGradient>'
def coul(c):
    if c and c.startswith('#') and len(c)==9: return '#'+c[3:], int(c[1:3],16)/255
    return c,1
def noeud(n):
    t=n.tag; g=lambda k,d=None:n.get(A+k,d)
    if t=='path':
        a=f'd="{g("pathData")}"'; f,o=coul(g('fillColor')); s,so=coul(g('strokeColor'))
        a+=f' fill="{f or "none"}"'+(f' fill-opacity="{o*float(g("fillAlpha","1")):.2f}"' if f else '')
        if g('fillType')=='evenOdd': a+=' fill-rule="evenodd"'
        if s: a+=f' stroke="{s}" stroke-width="{g("strokeWidth","1")}" stroke-linecap="{g("strokeLineCap","butt")}" stroke-linejoin="{g("strokeLineJoin","miter")}"'
        return f'<path {a}/>'
    if t=='group':
        px,py=float(g('pivotX',0)),float(g('pivotY',0))
        tr=f'translate({float(g("translateX",0))+px} {float(g("translateY",0))+py}) rotate({g("rotation",0)}) scale({g("scaleX",1)} {g("scaleY",1)}) translate({-px} {-py})'
        return f'<g transform="{tr}">'+''.join(map(noeud,n))+'</g>'
    return ''
for app,src,fond in (('cairn','cairn/app/src/main/res/drawable/ic_cairn.xml','#11111B'),('calame','calame/app/src/main/res/drawable/ic_calame.xml','url(#d)'),
                     ('camelo','camelo/app/src/main/res/drawable/ic_launcher_avant.xml',None),('coucou','coucou-android/app/src/main/res/drawable/ic_coucou.xml','#11111B')):
    r=E.parse(R/src).getroot(); w=float(r.get(A+'viewportWidth'))
    if fond is None:
        t=''.join(p.read_text() for p in (R/'camelo/app/src/main/res/values').glob('*.xml')); fond=re.search(r'name="fond_icone">(#\w+)',t)[1]; fond=coul(fond)[0]
    m=w/6; v=w-2*m
    s=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{m:g} {m:g} {v:g} {v:g}"><defs>{DEG if "url" in fond else ""}</defs><rect x="{m:g}" y="{m:g}" width="{v:g}" height="{v:g}" fill="{fond}"/>'+''.join(map(noeud,r))+'</svg>'
    (R/'cedillapps-site/icones'/f'{app}.svg').write_text(s); print(app,fond,w,len(s))
