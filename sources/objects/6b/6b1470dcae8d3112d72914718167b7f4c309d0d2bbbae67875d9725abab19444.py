#!/usr/bin/env python3
"""Apply only frozenM146 recordedcode masks to exact priorcuratedimages."""
import argparse,json,hashlib,io
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
p=argparse.ArgumentParser();p.add_argument('--input',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();receipt=json.loads(Path(__file__).with_name('identifier-redaction.json').read_text());a.output.mkdir(parents=True,exist_ok=True);assert not list(a.output.iterdir()),'Emptyoutput required';sha=lambda b:hashlib.sha256(b).hexdigest()
for r in receipt['images']:
 source=a.input/Path(r['file']).name;b=source.read_bytes();assert sha(b)==r['beforeSha256'];im=Image.open(io.BytesIO(b)).convert('RGBA');before=np.array(im);after=before.copy();union=np.zeros(before.shape[:2],dtype=bool)
 for s in r['polygons']:
  mask=Image.new('L',im.size,0);ImageDraw.Draw(mask).polygon([tuple(p)for p in s['polygonPx']],fill=255);selected=np.array(mask)>0;after[selected,:3]=s['fillRgb'];union|=selected
 assert np.array_equal(after[~union],before[~union]);out=io.BytesIO();options=dict(lossless=True,method=6);icc=Image.open(io.BytesIO(b)).info.get('icc_profile')
 if icc:options['icc_profile']=icc
 Image.fromarray(after).save(out,format='WEBP',**options);assert sha(out.getvalue())==r['afterSha256'];(a.output/source.name).write_bytes(out.getvalue())
print('FourM146 sourceimages exactsafeRGBA regeneration; no outsidepixelchanged')
