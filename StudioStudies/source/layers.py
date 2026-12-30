from pathlib import Path
import studies as v
from studies import *
Path('layers').mkdir(exist_ok=True)
v.footage=lambda n:I.new('RGB',(W,H),'#555555')
v.layer='type'
for i,fn in [(2,blue),(3,cut),(4,wear)]:
 for j,n in enumerate(cuts[:-1]):
  f=fn(v.footage(n),n+4)
  f.save('layers/print%d_%s.png'%(i,chr(65+j)),compress_level=2)
