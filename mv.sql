BEGIN ISOLATION LEVEL REPEATABLE READ;
SET LOCAL jit=off;
SET LOCAL max_parallel_workers_per_gather=0;
SET LOCAL work_mem='64MB';
CREATE SCHEMA p2_trial;
SET LOCAL search_path=p2_trial,public;
CREATE TEMP TABLE costs(op text, ms numeric);
CREATE TEMP TABLE checks(label text,n bigint);
\copy (WITH a AS (SELECT src,count(*) AS n FROM answers GROUP BY src), c AS (SELECT src FROM question_comments UNION ALL SELECT src FROM answer_comments) SELECT src,a.n AS answers,count(*) AS comments,a.n+count(*) AS total FROM a JOIN c USING(src) GROUP BY src,a.n ORDER BY total DESC,src LIMIT 20) TO 'results/mv/A.csv' CSV HEADER
\o results/mv/A_0.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) WITH a AS (SELECT src,count(*) AS n FROM answers GROUP BY src),
c AS (SELECT src FROM question_comments UNION ALL SELECT src FROM answer_comments)
SELECT src,a.n AS answers,count(*) AS comments,a.n+count(*) AS total
FROM a JOIN c USING(src) GROUP BY src,a.n ORDER BY total DESC,src LIMIT 20;
\o
\o results/mv/A_1.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) WITH a AS (SELECT src,count(*) AS n FROM answers GROUP BY src),
c AS (SELECT src FROM question_comments UNION ALL SELECT src FROM answer_comments)
SELECT src,a.n AS answers,count(*) AS comments,a.n+count(*) AS total
FROM a JOIN c USING(src) GROUP BY src,a.n ORDER BY total DESC,src LIMIT 20;
\o
\o results/mv/A_2.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) WITH a AS (SELECT src,count(*) AS n FROM answers GROUP BY src),
c AS (SELECT src FROM question_comments UNION ALL SELECT src FROM answer_comments)
SELECT src,a.n AS answers,count(*) AS comments,a.n+count(*) AS total
FROM a JOIN c USING(src) GROUP BY src,a.n ORDER BY total DESC,src LIMIT 20;
\o
\o results/mv/A_3.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) WITH a AS (SELECT src,count(*) AS n FROM answers GROUP BY src),
c AS (SELECT src FROM question_comments UNION ALL SELECT src FROM answer_comments)
SELECT src,a.n AS answers,count(*) AS comments,a.n+count(*) AS total
FROM a JOIN c USING(src) GROUP BY src,a.n ORDER BY total DESC,src LIMIT 20;
\o
\o results/mv/A_4.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) WITH a AS (SELECT src,count(*) AS n FROM answers GROUP BY src),
c AS (SELECT src FROM question_comments UNION ALL SELECT src FROM answer_comments)
SELECT src,a.n AS answers,count(*) AS comments,a.n+count(*) AS total
FROM a JOIN c USING(src) GROUP BY src,a.n ORDER BY total DESC,src LIMIT 20;
\o
\o results/mv/A_5.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) WITH a AS (SELECT src,count(*) AS n FROM answers GROUP BY src),
c AS (SELECT src FROM question_comments UNION ALL SELECT src FROM answer_comments)
SELECT src,a.n AS answers,count(*) AS comments,a.n+count(*) AS total
FROM a JOIN c USING(src) GROUP BY src,a.n ORDER BY total DESC,src LIMIT 20;
\o
\o results/mv/A_6.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) WITH a AS (SELECT src,count(*) AS n FROM answers GROUP BY src),
c AS (SELECT src FROM question_comments UNION ALL SELECT src FROM answer_comments)
SELECT src,a.n AS answers,count(*) AS comments,a.n+count(*) AS total
FROM a JOIN c USING(src) GROUP BY src,a.n ORDER BY total DESC,src LIMIT 20;
\o
\o results/mv/A_7.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) WITH a AS (SELECT src,count(*) AS n FROM answers GROUP BY src),
c AS (SELECT src FROM question_comments UNION ALL SELECT src FROM answer_comments)
SELECT src,a.n AS answers,count(*) AS comments,a.n+count(*) AS total
FROM a JOIN c USING(src) GROUP BY src,a.n ORDER BY total DESC,src LIMIT 20;
\o
\copy (WITH a AS (SELECT src,count(*) AS n FROM answers GROUP BY src), c AS (SELECT src FROM question_comments UNION ALL SELECT src FROM answer_comments) SELECT src,a.n AS answers,b.n AS comments,a.n+b.n AS total FROM a JOIN (SELECT src,count(*) AS n FROM c GROUP BY src) b USING(src) ORDER BY total DESC,src LIMIT 20) TO 'results/mv/B.csv' CSV HEADER
\o results/mv/B_0.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) WITH a AS (SELECT src,count(*) AS n FROM answers GROUP BY src),
c AS (SELECT src FROM question_comments UNION ALL SELECT src FROM answer_comments)
SELECT src,a.n AS answers,b.n AS comments,a.n+b.n AS total
FROM a JOIN (SELECT src,count(*) AS n FROM c GROUP BY src) b USING(src)
ORDER BY total DESC,src LIMIT 20;
\o
\o results/mv/B_1.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) WITH a AS (SELECT src,count(*) AS n FROM answers GROUP BY src),
c AS (SELECT src FROM question_comments UNION ALL SELECT src FROM answer_comments)
SELECT src,a.n AS answers,b.n AS comments,a.n+b.n AS total
FROM a JOIN (SELECT src,count(*) AS n FROM c GROUP BY src) b USING(src)
ORDER BY total DESC,src LIMIT 20;
\o
\o results/mv/B_2.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) WITH a AS (SELECT src,count(*) AS n FROM answers GROUP BY src),
c AS (SELECT src FROM question_comments UNION ALL SELECT src FROM answer_comments)
SELECT src,a.n AS answers,b.n AS comments,a.n+b.n AS total
FROM a JOIN (SELECT src,count(*) AS n FROM c GROUP BY src) b USING(src)
ORDER BY total DESC,src LIMIT 20;
\o
\o results/mv/B_3.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) WITH a AS (SELECT src,count(*) AS n FROM answers GROUP BY src),
c AS (SELECT src FROM question_comments UNION ALL SELECT src FROM answer_comments)
SELECT src,a.n AS answers,b.n AS comments,a.n+b.n AS total
FROM a JOIN (SELECT src,count(*) AS n FROM c GROUP BY src) b USING(src)
ORDER BY total DESC,src LIMIT 20;
\o
\o results/mv/B_4.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) WITH a AS (SELECT src,count(*) AS n FROM answers GROUP BY src),
c AS (SELECT src FROM question_comments UNION ALL SELECT src FROM answer_comments)
SELECT src,a.n AS answers,b.n AS comments,a.n+b.n AS total
FROM a JOIN (SELECT src,count(*) AS n FROM c GROUP BY src) b USING(src)
ORDER BY total DESC,src LIMIT 20;
\o
\o results/mv/B_5.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) WITH a AS (SELECT src,count(*) AS n FROM answers GROUP BY src),
c AS (SELECT src FROM question_comments UNION ALL SELECT src FROM answer_comments)
SELECT src,a.n AS answers,b.n AS comments,a.n+b.n AS total
FROM a JOIN (SELECT src,count(*) AS n FROM c GROUP BY src) b USING(src)
ORDER BY total DESC,src LIMIT 20;
\o
\o results/mv/B_6.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) WITH a AS (SELECT src,count(*) AS n FROM answers GROUP BY src),
c AS (SELECT src FROM question_comments UNION ALL SELECT src FROM answer_comments)
SELECT src,a.n AS answers,b.n AS comments,a.n+b.n AS total
FROM a JOIN (SELECT src,count(*) AS n FROM c GROUP BY src) b USING(src)
ORDER BY total DESC,src LIMIT 20;
\o
\o results/mv/B_7.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) WITH a AS (SELECT src,count(*) AS n FROM answers GROUP BY src),
c AS (SELECT src FROM question_comments UNION ALL SELECT src FROM answer_comments)
SELECT src,a.n AS answers,b.n AS comments,a.n+b.n AS total
FROM a JOIN (SELECT src,count(*) AS n FROM c GROUP BY src) b USING(src)
ORDER BY total DESC,src LIMIT 20;
\o
DO $$ DECLARE t timestamptz := clock_timestamp(); BEGIN CREATE MATERIALIZED VIEW p2_rank AS WITH a AS (SELECT src,count(*) AS n FROM answers GROUP BY src),
c AS (SELECT src FROM question_comments UNION ALL SELECT src FROM answer_comments)
SELECT src,a.n AS answers,b.n AS comments,a.n+b.n AS total
FROM a JOIN (SELECT src,count(*) AS n FROM c GROUP BY src) b USING(src); INSERT INTO costs VALUES ('create',round(extract(epoch FROM clock_timestamp()-t)*1000,3)); END $$;
ANALYZE p2_rank;
INSERT INTO checks SELECT 'rows',(select count(*) from p2_rank);
INSERT INTO checks SELECT 'C_bytes',(select pg_total_relation_size('p2_rank'));
\copy (SELECT src,answers,comments,total FROM p2_rank ORDER BY total DESC,src LIMIT 20) TO 'results/mv/C.csv' CSV HEADER
\o results/mv/C_0.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) SELECT src,answers,comments,total FROM p2_rank ORDER BY total DESC,src LIMIT 20;
\o
\o results/mv/C_1.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) SELECT src,answers,comments,total FROM p2_rank ORDER BY total DESC,src LIMIT 20;
\o
\o results/mv/C_2.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) SELECT src,answers,comments,total FROM p2_rank ORDER BY total DESC,src LIMIT 20;
\o
\o results/mv/C_3.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) SELECT src,answers,comments,total FROM p2_rank ORDER BY total DESC,src LIMIT 20;
\o
\o results/mv/C_4.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) SELECT src,answers,comments,total FROM p2_rank ORDER BY total DESC,src LIMIT 20;
\o
\o results/mv/C_5.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) SELECT src,answers,comments,total FROM p2_rank ORDER BY total DESC,src LIMIT 20;
\o
\o results/mv/C_6.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) SELECT src,answers,comments,total FROM p2_rank ORDER BY total DESC,src LIMIT 20;
\o
\o results/mv/C_7.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) SELECT src,answers,comments,total FROM p2_rank ORDER BY total DESC,src LIMIT 20;
\o
DO $$ DECLARE t timestamptz := clock_timestamp(); BEGIN REFRESH MATERIALIZED VIEW p2_rank; INSERT INTO costs VALUES ('refresh_C',round(extract(epoch FROM clock_timestamp()-t)*1000,3)); END $$;
DO $$ DECLARE t timestamptz := clock_timestamp(); BEGIN REFRESH MATERIALIZED VIEW p2_rank; INSERT INTO costs VALUES ('refresh_C',round(extract(epoch FROM clock_timestamp()-t)*1000,3)); END $$;
DO $$ DECLARE t timestamptz := clock_timestamp(); BEGIN REFRESH MATERIALIZED VIEW p2_rank; INSERT INTO costs VALUES ('refresh_C',round(extract(epoch FROM clock_timestamp()-t)*1000,3)); END $$;
DO $$ DECLARE t timestamptz := clock_timestamp(); BEGIN REFRESH MATERIALIZED VIEW p2_rank; INSERT INTO costs VALUES ('refresh_C',round(extract(epoch FROM clock_timestamp()-t)*1000,3)); END $$;
DO $$ DECLARE t timestamptz := clock_timestamp(); BEGIN REFRESH MATERIALIZED VIEW p2_rank; INSERT INTO costs VALUES ('refresh_C',round(extract(epoch FROM clock_timestamp()-t)*1000,3)); END $$;
DO $$ DECLARE t timestamptz := clock_timestamp(); BEGIN REFRESH MATERIALIZED VIEW p2_rank; INSERT INTO costs VALUES ('refresh_C',round(extract(epoch FROM clock_timestamp()-t)*1000,3)); END $$;
DO $$ DECLARE t timestamptz := clock_timestamp(); BEGIN REFRESH MATERIALIZED VIEW p2_rank; INSERT INTO costs VALUES ('refresh_C',round(extract(epoch FROM clock_timestamp()-t)*1000,3)); END $$;
DO $$ DECLARE t timestamptz := clock_timestamp(); BEGIN CREATE INDEX p2_order ON p2_rank(total DESC,src); INSERT INTO costs VALUES ('index',round(extract(epoch FROM clock_timestamp()-t)*1000,3)); END $$;
ANALYZE p2_rank;
INSERT INTO checks SELECT 'D_bytes',(select pg_total_relation_size('p2_rank'));
\copy (SELECT src,answers,comments,total FROM p2_rank ORDER BY total DESC,src LIMIT 20) TO 'results/mv/D.csv' CSV HEADER
\o results/mv/D_0.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) SELECT src,answers,comments,total FROM p2_rank ORDER BY total DESC,src LIMIT 20;
\o
\o results/mv/D_1.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) SELECT src,answers,comments,total FROM p2_rank ORDER BY total DESC,src LIMIT 20;
\o
\o results/mv/D_2.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) SELECT src,answers,comments,total FROM p2_rank ORDER BY total DESC,src LIMIT 20;
\o
\o results/mv/D_3.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) SELECT src,answers,comments,total FROM p2_rank ORDER BY total DESC,src LIMIT 20;
\o
\o results/mv/D_4.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) SELECT src,answers,comments,total FROM p2_rank ORDER BY total DESC,src LIMIT 20;
\o
\o results/mv/D_5.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) SELECT src,answers,comments,total FROM p2_rank ORDER BY total DESC,src LIMIT 20;
\o
\o results/mv/D_6.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) SELECT src,answers,comments,total FROM p2_rank ORDER BY total DESC,src LIMIT 20;
\o
\o results/mv/D_7.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) SELECT src,answers,comments,total FROM p2_rank ORDER BY total DESC,src LIMIT 20;
\o
DO $$ DECLARE t timestamptz := clock_timestamp(); BEGIN REFRESH MATERIALIZED VIEW p2_rank; INSERT INTO costs VALUES ('refresh_D',round(extract(epoch FROM clock_timestamp()-t)*1000,3)); END $$;
DO $$ DECLARE t timestamptz := clock_timestamp(); BEGIN REFRESH MATERIALIZED VIEW p2_rank; INSERT INTO costs VALUES ('refresh_D',round(extract(epoch FROM clock_timestamp()-t)*1000,3)); END $$;
DO $$ DECLARE t timestamptz := clock_timestamp(); BEGIN REFRESH MATERIALIZED VIEW p2_rank; INSERT INTO costs VALUES ('refresh_D',round(extract(epoch FROM clock_timestamp()-t)*1000,3)); END $$;
DO $$ DECLARE t timestamptz := clock_timestamp(); BEGIN REFRESH MATERIALIZED VIEW p2_rank; INSERT INTO costs VALUES ('refresh_D',round(extract(epoch FROM clock_timestamp()-t)*1000,3)); END $$;
DO $$ DECLARE t timestamptz := clock_timestamp(); BEGIN REFRESH MATERIALIZED VIEW p2_rank; INSERT INTO costs VALUES ('refresh_D',round(extract(epoch FROM clock_timestamp()-t)*1000,3)); END $$;
DO $$ DECLARE t timestamptz := clock_timestamp(); BEGIN REFRESH MATERIALIZED VIEW p2_rank; INSERT INTO costs VALUES ('refresh_D',round(extract(epoch FROM clock_timestamp()-t)*1000,3)); END $$;
DO $$ DECLARE t timestamptz := clock_timestamp(); BEGIN REFRESH MATERIALIZED VIEW p2_rank; INSERT INTO costs VALUES ('refresh_D',round(extract(epoch FROM clock_timestamp()-t)*1000,3)); END $$;
SAVEPOINT simulate; INSERT INTO public.question_comments VALUES (83283,386511,1457261592);
\copy (SELECT total FROM (WITH a AS (SELECT src,count(*) AS n FROM answers GROUP BY src), c AS (SELECT src FROM question_comments UNION ALL SELECT src FROM answer_comments) SELECT src,a.n AS answers,b.n AS comments,a.n+b.n AS total FROM a JOIN (SELECT src,count(*) AS n FROM c GROUP BY src) b USING(src) ORDER BY total DESC,src LIMIT 20) x WHERE src=83283) TO 'results/mv/live.txt'
\copy (SELECT total FROM (SELECT src,answers,comments,total FROM p2_rank ORDER BY total DESC,src LIMIT 20) x WHERE src=83283) TO 'results/mv/stale.txt'
REFRESH MATERIALIZED VIEW p2_rank;
\copy (SELECT total FROM (SELECT src,answers,comments,total FROM p2_rank ORDER BY total DESC,src LIMIT 20) x WHERE src=83283) TO 'results/mv/fresh.txt'
ROLLBACK TO simulate;
\copy checks TO 'results/mv/checks.csv' CSV HEADER
\copy costs TO 'results/mv/costs.csv' CSV HEADER
ROLLBACK;
