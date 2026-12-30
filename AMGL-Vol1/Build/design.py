from pathlib import Path
import json
names=['Mixed Typeface','Punchline Impact','Magazine Cutout']
def q(x):return json.dumps(x)
def node(name,typ,fields,x,y,extra=''):
 lines=[]
 for k,v in fields.items():
  data=('Expression = '+q(v[1:])) if isinstance(v,str) and v.startswith('=') else ('SourceOp = '+q(v[1:])+', Source = "Output"') if isinstance(v,str) and v.startswith('@') else ('Value = '+str(v))
  if k=='EffectMask':data=data.replace('"Output"','"Mask"')
  lines.append('     '+k+' = Input { '+data+', },')
 nodes.append('  '+name+' = '+typ+' {\n   Inputs = {\n'+'\n'.join(lines)+'\n   },\n   ViewInfo = OperatorInfo { Pos = { '+str(x)+', '+str(y)+' } },\n'+extra+'  },\n')
def expose(op,key,name,default=None,group=None):
 j=len(public)+1
 prop=f'SourceOp = "{op}", Source = "{key}", Name = "{name}", '
 if default!=None:prop+='Default = '+str(default)+', '
 if group:prop+=f'ControlGroup = {group}, '
 public.append('    Input'+str(j)+' = InstanceInput { '+prop+'},')
 info.append(dict(input='Input'+str(j),node=op,key=key,label=name,default=default))
def ctrl(key,label,val,lo=0,hi=1,check=False):
 controls[key]=val
 widgets.append('    '+key+' = { LINKS_Name = '+q(label)+', LINKID_DataType = "Number", INPID_InputControl = "'+('CheckboxControl' if check else 'SliderControl')+'", INP_Default = '+str(val)+', INP_MinScale = '+str(lo)+', INP_MaxScale = '+str(hi)+', INP_MinAllowed = '+str(lo)+', INP_MaxAllowed = '+str(hi)+', ICS_ControlPage = "Controls", },')
 expose('Timing',key,label,val)
 info[-1].update(min=lo,max=hi)
def color(op,d,prefix,label,rgb):
 g=len(info)+1
 for c,v in zip(['Red','Green','Blue'],rgb):
  k=prefix+c+('1' if not prefix else '')
  d[k]=v;expose(op,k,label+' '+c,v,g)
def text(op,word,font,style,size,rgb,x,y):
 d=dict(UseFrameFormatSettings=1,StyledText=q(word),Font=q(font),Style=q(style),Size=size,HorizontalLeftCenterRight=0,CharacterSpacingClone=1)
 for k,label in [('StyledText','Word'),('Font','Font'),('Style','Style'),('Size','Scale'),('CharacterSpacingClone','Spacing'),('HorizontalLeftCenterRight','Alignment')]:
  expose(op,k,op+' '+label,d[k] if k not in ['StyledText','Font','Style'] else None)
 color(op,d,'',op,rgb);node(op,'TextPlus',d,x,y)
def merge(fg,name,center='Point(0.5,0.5)',scale='1',angle='0',opacity='1',x=0,y=0):
 global last
 node(name,'Merge',dict(Background='@'+last,Foreground='@'+fg,Center='='+center,Size='='+scale,Angle='='+angle,Blend='='+opacity),x,y)
 last=name
def paper(op,w,h,rgb,x,y,noise=False):
 node(op+'Mask','RectangleMask',dict(Width=w,Height='='+str(h)+'*'+aspect,Center='{ 0.5,0.5 }',SoftEdge=0),x-126,y-38)
 d=dict(UseFrameFormatSettings=1,EffectMask='@'+op+'Mask')
 if noise:d.update(XScale=179,Detail=6,Contrast=3,Color1Alpha=1,Color1Red=0,Color1Green=0,Color1Blue=0,Color2Alpha=1,Color2Red=1,Color2Green=1,Color2Blue=1)
 else:color(op,d,'TopLeft',op,rgb)
 node(op,'FastNoise' if noise else 'Background',d,x,y-38)
P='((time-comp.RenderStart)/max(1,comp.RenderEnd-comp.RenderStart))'
aspect='(comp:GetPrefs("Comp.FrameFormat.Width")/comp:GetPrefs("Comp.FrameFormat.Height"))'
def ramp(v):return 'min(1,max(0,'+v+'))'
def gate(delay='0'):
 return ramp('('+P+'-'+delay+')/Timing.Attack'),ramp('(1-'+P+')/Timing.Release')
iv=(1,.92,.73);ink=(.045,.038,.067);acid=(.83,1,.12); coral=(1,.24,.11)
for i,title in enumerate(names,1):
 nodes=[];public=[];widgets=[];controls={};info=[];last='Timing'
 ctrl('Attack','Entrance fraction',.16,.04,.32)
 ctrl('Release','Exit fraction',.13,.04,.32)
 ctrl('Force','Motion amount',.7,0,1)
 ctrl('Reduce','Reduced motion',0,0,1,True)
 if i!=2:ctrl('Gap','Stagger fraction',.062,0,.11)
 if i==3:
  ctrl('Tilt','Paper tilt',4,-9,9);ctrl('Grain','Show paper grain',1,0,1,True)
 node('Timing','Background',dict(UseFrameFormatSettings=1,TopLeftAlpha=0,**controls),-176,82,'   UserControls = ordered() {\n'+'\n'.join(widgets)+'\n   },\n')
 F='(Timing.Force*(1-Timing.Reduce))'
 a,b=gate()
 if i==1:
  for j,(op,word,face,style,size,col,xx,yy) in enumerate([('Lead','CREATE','Courier New','Bold',.058,acid,.398,.098),('Hero','AURA','Impact','Regular',.175,iv,.50,0),('Tail','purpose','Georgia','Italic',.075,coral,.572,-.102)]):
   x=j*173;text(op,word,face,style,size,col,x,-20)
   a,b=gate(str(j)+'*Timing.Gap')
   loc=f'Point({xx}+{(-1)**j*.127}*{F}*(({a}-1)^2-(1-{b})^2),0.5+({yy})*{aspect})'
   merge(op,'Place'+op,loc,'1','0',a+'*'+b,x,82)
 elif i==2:
  text('Hit','PURPOSE','Impact','Regular',.137,acid,230,-30)
  scale=f'(1+{F}*(-0.64*(1-{a})^3+0.21*sin(3.141593*{a}*{a})-0.24*(1-{b})))'
  for j,(op,w,h,col,v) in enumerate([('Offset',.595,.136,coral,-.015),('Bar',.595,.136,ink,0)]):
   x=-6+j*121;paper(op,w,h,col,x,0)
   merge(op,op+'Land',f'Point({.5-v},.5+({v})*{aspect})',scale,'0',a+'*'+b,x,82)
  merge('Hit','Land',scale=scale,opacity=a+'*'+b,x=230,y=82)
 else:
  for j,(op,word,face,style,size,col,pcol,xpos,ypos,w) in enumerate([('Top','CREATE','Impact','Regular',.111,ink,iv,.453,.059,.398),('Base','AURA','Georgia','Bold Italic',.101,iv,coral,.543,-.059,.385)]):
   a,b=gate(str(2*j)+'*Timing.Gap')
   x=j*475
   ang=f'({1-2*j}*Timing.Tilt+{12-24*j}*{F}*(1-{a}))'
   center=f'Point({xpos}+{.10-.2*j}*{F}*(1-{a}),.5+({ypos}+0.055*{F}*(1-{b}))*{aspect})'
   for m in range(2):
    obj=op+('Stock' if not m else 'Fibre')
    paper(obj,w,.119,pcol,x+145*m,0,m)
    merge(obj,obj+'Paste',center,'1',ang,a+'*'+b+('*Timing.Grain*0.19' if m else ''),x+145*m,82)
   text(op,word,face,style,size,col,x+290,-38)
   c,_=gate(str(2*j+1)+'*Timing.Gap')
   merge(op,op+'Press',center,'1+0.17*'+F+'*(1-'+c+')',ang,c+'*'+b,x+290,82)
 node('Layout','Transform',dict(Input='@'+last,Center='{0.5,0.5}',Size=1,Angle=0),1050 if i==3 else 540,82)
 for key,label,val in [('Center','Position',None),('Size','Overall scale',1),('Angle','Rotation',0)]:expose('Layout',key,label,val)
 body=''.join(nodes)
 key='AMGL%03d'%i
 macro='{\n Tools = ordered() {\n  '+key+' = MacroOperator {\n   Inputs = ordered() {\n'+'\n'.join(public)+'\n   },\n   Outputs = { MainOutput1 = InstanceOutput { SourceOp = "Layout", Source = "Output", }, },\n   Tools = ordered() {\n'+body+'   },\n   ViewInfo = GroupInfo { Pos = { 0, 0 } },\n  },\n },\n ActiveTool = "'+key+'",\n}\n'
 fn='AMGL-%03d '%i+title
 path=Path('Titles',fn+'.setting');path.write_text(macro)
 Path('Source',fn+'.setting').write_text('{\n Tools = ordered() {\n'+body+' },\n ActiveTool = "Layout",\n}\n')
 Path('Source',fn+'.json').write_text(json.dumps(info,indent=1))
