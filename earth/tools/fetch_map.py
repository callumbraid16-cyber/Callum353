import pyarrow.fs as fs, pyarrow.parquet as pq, pyarrow.compute as pc, sys, json, shapely, os
from concurrent.futures import ThreadPoolExecutor as P
W,S,E,N=-4.150,55.848,-4.070,55.884
s3=fs.S3FileSystem(anonymous=True,region='us-west-2',proxy_options=os.environ.get('HTTPS_PROXY'),tls_ca_file_path='/root/.ccr/ca-bundle.crt') if 'tls_ca_file_path' in fs.S3FileSystem.__init__.__doc__ else fs.S3FileSystem(anonymous=True,region='us-west-2',proxy_options=os.environ.get('HTTPS_PROXY'))
R='overturemaps-us-west-2/release/2026-12-16.0/'
def job(a):
    th,ty=a; fl=[f.path for f in s3.get_file_info(fs.FileSelector(f'{R}theme={th}/type={ty}')) if f.path.endswith('.parquet')]
    def one(p):
        f=pq.ParquetFile(s3.open_input_file(p)); m=f.metadata; ix={m.schema.column(i).path:i for i in range(m.num_columns)}; g=[]
        for r in range(m.num_row_groups):
            rg=m.row_group(r); s={k:rg.column(ix['bbox.'+k]).statistics for k in('xmin','xmax','ymin','ymax')}
            if s['xmin'].min<=E and s['xmax'].max>=W and s['ymin'].min<=N and s['ymax'].max>=S: g.append(r)
        if not g: return []
        t=f.read_row_groups(g); b=t['bbox'].combine_chunks(); c=lambda k:pc.struct_field(b,k)
        t=t.filter(pc.and_(pc.and_(pc.less_equal(c('xmin'),E),pc.greater_equal(c('xmax'),W)),pc.and_(pc.less_equal(c('ymin'),N),pc.greater_equal(c('ymax'),S))))
        return t.to_pylist()
    with P(16) as p: rows=[r for x in p.map(one,fl) for r in x]
    with open(f'data/{ty}.jsonl','w') as o:
        for r in rows:
            g=json.loads(shapely.to_geojson(shapely.from_wkb(r.pop('geometry')))); r.pop('bbox',None)
            o.write(json.dumps({'geometry':g,'properties':r},default=str)+'\n')
    print(ty,len(fl),'files',len(rows),'rows',flush=True)
for a in [('buildings','building'),('buildings','building_part'),('transportation','segment'),('base','water'),('base','land_use'),('base','land'),('base','infrastructure'),('places','place')]:
    try: job(a)
    except Exception as e: print(a,repr(e)[:400],flush=True)
