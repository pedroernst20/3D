import importlib.util
from PIL import Image, ImageDraw, ImageFont
spec=importlib.util.spec_from_file_location('r','/home/pedro/3D/nutrinatvet/llaveros/scripts/03_render_preview.py'); r=importlib.util.module_from_spec(spec); spec.loader.exec_module(r)
D=(31,42,68); W=(242,239,230); INF=1e9
P='/home/pedro/3D/nutrinatvet/llaveros/'
cuerpoC=r.load_stl(P+'stl/1_pieza_con_tapa/cuerpo.stl'); tapa_ens=r.load_stl(P+'build/preview_tapa_ensamblada.stl')
tapa=r.load_stl(P+'stl/1_pieza_con_tapa/tapa_numero.stl'); uno=r.load_stl(P+'stl/1_pieza/llavero_1pieza.stl')
r.render_bands([(cuerpoC,[(0.8,D),(3.0,W),(INF,D)])],'top',P+'previews/tapa_lado_logo.png')
r.render_bands([(cuerpoC,[(0.8,D),(3.0,W),(INF,D)]),(tapa_ens,[(0.8,W),(INF,D)])],'bottom',P+'previews/tapa_lado_telefono_armado.png')
r.render_bands([(cuerpoC,[(0.8,D),(3.0,W),(INF,D)])],'bottom',P+'previews/tapa_cuerpo_sin_tapa.png')
r.render_bands([(tapa,[(0.8,D),(INF,W)])],'top',P+'previews/tapa_sola.png')
r.render_bands([(uno,[(0.6,D),(3.0,W),(INF,D)])],'bottom',P+'previews/1pieza_telefono_truco_color.png')
names=[('tapa_lado_logo.png','Lado logo'),('tapa_lado_telefono_armado.png','Lado telefono (tapa pegada)'),('tapa_cuerpo_sin_tapa.png','Cuerpo sin tapa (bolsillo)'),('tapa_sola.png','Tapa (asi se imprime)')]
ims=[Image.open(P+'previews/'+n).convert('RGB') for n,_ in names]
sc=0.5; H=int(max(i.height for i in ims)*sc); x=10
sheet=Image.new('RGB',(sum(int(i.width*sc)+20 for i in ims),H+60),(245,245,245)); d=ImageDraw.Draw(sheet)
f=ImageFont.truetype(P+'build/LiberationSans-Bold.ttf',22)
for im,(n,t) in zip(ims,names):
    sheet.paste(im.resize((int(im.width*sc),int(im.height*sc))),(x,50+(H-int(im.height*sc))//2)); d.text((x,15),t,fill=(30,30,30),font=f); x+=int(im.width*sc)+20
sheet.save(P+'previews/resumen_con_tapa.png'); print('ok sheet')
