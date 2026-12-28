import subprocess,json,csv,statistics
from pathlib import Path
out=Path('results')
q1='SELECT src,dst,ts FROM answers WHERE src=8672'
q2='SELECT src,dst,ts FROM question_comments WHERE src=83283 ORDER BY ts DESC,dst LIMIT 20'
base="""WITH a AS (SELECT src,count(*) AS n FROM answers GROUP BY src),
c AS (SELECT src FROM question_comments UNION ALL SELECT src FROM answer_comments)
"""
q3=base+"""SELECT src,a.n AS answers,count(*) AS comments,a.n+count(*) AS total
FROM a JOIN c USING(src) GROUP BY src,a.n ORDER BY total DESC,src LIMIT 20"""
q4=base+"""SELECT src,a.n AS answers,b.n AS comments,a.n+b.n AS total
FROM a JOIN (SELECT src,count(*) AS n FROM c GROUP BY src) b USING(src)
ORDER BY total DESC,src LIMIT 20"""
sql=["""BEGIN;
SET LOCAL jit=off;
SET LOCAL max_parallel_workers_per_gather=0;
SET LOCAL work_mem='64MB';
DROP INDEX IF EXISTS p2_answers_src,p2_comments_recent;
"""]
cases=[(q1,q1,'CREATE INDEX p2_answers_src ON answers(src);'),(q2,q2,'CREATE INDEX p2_comments_recent ON question_comments(src,ts DESC,dst);'),(q3,q4,'')]
for i,(before,after,ddl) in enumerate(cases,1):
 for label,q in [('before',before),('after',after)]:
  name=f'q{i}_{label}'
  if label=='after':sql.append(ddl)
  sql.append(f"\\copy (SELECT * FROM ({q.replace(chr(10),' ')}) s ORDER BY 1,2,3) TO 'results/{name}.csv' CSV HEADER" if i==1 else f"\\copy ({q.replace(chr(10),' ')}) TO 'results/{name}.csv' CSV HEADER")
  for j in range(8):
   sql.append(f"\\o results/{name}_{j}.json\nEXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) {q};\n\\o")
sql.append("COMMIT;")
Path('benchmark.sql').write_text('\n'.join(sql)+'\n')
subprocess.run(['./local.sh','sql','-qAtf','benchmark.sql'],check=True)
rows=[]
for i in range(1,4):
 assert (out/f'q{i}_before.csv').read_bytes()==(out/f'q{i}_after.csv').read_bytes()
 for l in ['before','after']:
  name=f'q{i}_{l}'
  plans=[json.loads((out/f'{name}_{j}.json').read_text())[0] for j in range(1,8)]
  times=[p['Execution Time'] for p in plans]
  def tree(p):return p['Node Type']+'('+','.join(map(tree,p.get('Plans',[])))+')'
  rows.append([name,*times,statistics.median(times),tree(plans[0]['Plan'])])
  print(rows[-1])
 print('speedup',rows[-2][-2]/rows[-1][-2])
with (out/'timings.csv').open('w') as f:
 csv.writer(f).writerows([['case',*range(1,8),'median_ms','plan'],*rows])
