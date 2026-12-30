from pathlib import Path
import json,csv,statistics,subprocess
d=Path('results/mv');d.mkdir(exist_ok=True)
src=Path('benchmark.sql').read_text()
def query(label):
 return src.split('q3_'+label+'_1.json')[1].split('FORMAT JSON) ')[1].split(';')[0]
a,b=map(query,['before','after'])
c='SELECT src,answers,comments,total FROM p2_rank ORDER BY total DESC,src LIMIT 20'
create='CREATE MATERIALIZED VIEW p2_rank AS '+b.split('ORDER BY')[0].strip()
idx='CREATE INDEX p2_order ON p2_rank(total DESC,src)'
refresh='REFRESH MATERIALIZED VIEW p2_rank'
sql=[ """BEGIN ISOLATION LEVEL REPEATABLE READ;
SET LOCAL jit=off;
SET LOCAL max_parallel_workers_per_gather=0;
SET LOCAL work_mem='64MB';
CREATE SCHEMA p2_trial;
SET LOCAL search_path=p2_trial,public;
CREATE TEMP TABLE costs(op text, ms numeric);
CREATE TEMP TABLE checks(label text,n bigint);"""]
def cost(op,cmd):
 sql.append(f"DO $$ DECLARE t timestamptz := clock_timestamp(); BEGIN {cmd}; INSERT INTO costs VALUES ('{op}',round(extract(epoch FROM clock_timestamp()-t)*1000,3)); END $$;")
def check(label,q):
 sql.append(f"INSERT INTO checks SELECT '{label}',({q});")
def stage(key,q):
 sql.append(f"\\copy ({q.replace(chr(10),' ')}) TO 'results/mv/{key}.csv' CSV HEADER")
 for i in range(8):
  sql.append(f"\\o results/mv/{key}_{i}.json\nEXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) {q};\n\\o")
for k,q in [('A',a),('B',b)]:stage(k,q)
cost('create',create)
sql.append('ANALYZE p2_rank;')
check('rows','select count(*) from p2_rank')
check('C_bytes',"select pg_total_relation_size('p2_rank')")
stage('C',c)
for _ in range(7):cost('refresh_C',refresh)
cost('index',idx)
sql.append('ANALYZE p2_rank;')
check('D_bytes',"select pg_total_relation_size('p2_rank')")
stage('D',c)
for _ in range(7):cost('refresh_D',refresh)
sql.append('SAVEPOINT simulate; INSERT INTO public.question_comments VALUES (83283,386511,1457261592);')
for l,q in [('live',b),('stale',c),('fresh',c)]:
 if l=='fresh':sql.append(refresh+';')
 sql.append(f"\\copy (SELECT total FROM ({q.replace(chr(10),' ')}) x WHERE src=83283) TO 'results/mv/{l}.txt'")
sql.append(r"""ROLLBACK TO simulate;
\copy checks TO 'results/mv/checks.csv' CSV HEADER
\copy costs TO 'results/mv/costs.csv' CSV HEADER
COMMIT;""".replace('COMMIT;','ROLLBACK;'))
Path('mv.sql').write_text('\n'.join(sql)+'\n')
subprocess.run(['./local.sh','sql','-qAtf','mv.sql'],check=True)
with (d/'times.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['case',*range(1,8),'median_ms'])
 for k in 'ABCD':
  assert (d/f'{k}.csv').read_bytes()==Path('results/q3_before.csv').read_bytes()
  t=[json.loads((d/f'{k}_{i}.json').read_text())[0]['Execution Time'] for i in range(1,8)]
  w.writerow([k,*t,statistics.median(t)])
assert [int((d/(k+'.txt')).read_text()) for k in ['live','stale','fresh']]==[26997,26996,26997]
