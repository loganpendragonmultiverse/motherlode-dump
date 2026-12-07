"""Summarize native CSV captures. Does not infer a GPU/CPU bottleneck or visual pass."""
import argparse,csv,gzip,json,math
from pathlib import Path
def percentile(values,q):
    values=sorted(values);index=(len(values)-1)*q;low=int(index);fraction=index-low
    return values[low]*(1-fraction)+values[min(low+1,len(values)-1)]*fraction
def summarize(path):
    opener=gzip.open if path.suffix=='.gz' else open
    with opener(path,'rt',encoding='utf-8-sig',newline='') as stream:
        rows=list(csv.reader(stream))
    if not rows:raise ValueError('Empty capture')
    # Unreal appends the complete header after adding counters during capture.
    headers=[row for row in rows if row and row[0]=='EVENTS' and 'FrameTime' in row]
    if not headers:raise ValueError('Missing native CSV header: '+str(path))
    header=headers[-1];columns={}
    for index,name in enumerate(header):
        if name in ('FrameTime','GameThreadTime','RenderThreadTime','RHIThreadTime','GPUTime') or name.startswith('GPU/') and ('Frame' in name or 'Cloud' in name or 'Water' in name):
            values=[]
            for row in rows[1:]:
                if len(row)<=index or len(row)>len(header) or row[0]=='EVENTS' or row[0].startswith('['):continue
                try:value=float(row[index])
                except ValueError:continue
                if math.isfinite(value) and value>0:values.append(value)
            if values:columns[name]={'samples':len(values),'median_ms':percentile(values,.5),'p95_ms':percentile(values,.95),'p99_ms':percentile(values,.99),'maximum_ms':max(values)}
    if 'FrameTime' not in columns or columns['FrameTime']['samples']<100:raise ValueError('No complete usable frame sample set: '+str(path))
    return {'capture':str(path),'metrics':columns,'scope':'Summarizes the supplied capture only. No cross-machine performance or visual acceptance implied.'}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('root',type=Path);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    files=sorted([*a.root.rglob('*.csv'),*a.root.rglob('*.csv.gz')]);results=[summarize(f) for f in files]
    if not results:raise SystemExit('No CSV captures found')
    a.output.write_text(json.dumps(results,indent=2),encoding='utf-8');print(json.dumps(results,indent=2))
