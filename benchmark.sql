BEGIN;
SET LOCAL jit=off;
SET LOCAL max_parallel_workers_per_gather=0;
SET LOCAL work_mem='64MB';
DROP INDEX IF EXISTS p2_answers_src,p2_comments_recent;

\copy (SELECT * FROM (SELECT src,dst,ts FROM answers WHERE src=8672) s ORDER BY 1,2,3) TO 'results/q1_before.csv' CSV HEADER
\o results/q1_before_0.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) SELECT src,dst,ts FROM answers WHERE src=8672;
\o
\o results/q1_before_1.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) SELECT src,dst,ts FROM answers WHERE src=8672;
\o
\o results/q1_before_2.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) SELECT src,dst,ts FROM answers WHERE src=8672;
\o
\o results/q1_before_3.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) SELECT src,dst,ts FROM answers WHERE src=8672;
\o
\o results/q1_before_4.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) SELECT src,dst,ts FROM answers WHERE src=8672;
\o
\o results/q1_before_5.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) SELECT src,dst,ts FROM answers WHERE src=8672;
\o
\o results/q1_before_6.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) SELECT src,dst,ts FROM answers WHERE src=8672;
\o
\o results/q1_before_7.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) SELECT src,dst,ts FROM answers WHERE src=8672;
\o
CREATE INDEX p2_answers_src ON answers(src);
\copy (SELECT * FROM (SELECT src,dst,ts FROM answers WHERE src=8672) s ORDER BY 1,2,3) TO 'results/q1_after.csv' CSV HEADER
\o results/q1_after_0.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) SELECT src,dst,ts FROM answers WHERE src=8672;
\o
\o results/q1_after_1.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) SELECT src,dst,ts FROM answers WHERE src=8672;
\o
\o results/q1_after_2.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) SELECT src,dst,ts FROM answers WHERE src=8672;
\o
\o results/q1_after_3.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) SELECT src,dst,ts FROM answers WHERE src=8672;
\o
\o results/q1_after_4.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) SELECT src,dst,ts FROM answers WHERE src=8672;
\o
\o results/q1_after_5.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) SELECT src,dst,ts FROM answers WHERE src=8672;
\o
\o results/q1_after_6.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) SELECT src,dst,ts FROM answers WHERE src=8672;
\o
\o results/q1_after_7.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) SELECT src,dst,ts FROM answers WHERE src=8672;
\o
\copy (SELECT src,dst,ts FROM question_comments WHERE src=83283 ORDER BY ts DESC,dst LIMIT 20) TO 'results/q2_before.csv' CSV HEADER
\o results/q2_before_0.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) SELECT src,dst,ts FROM question_comments WHERE src=83283 ORDER BY ts DESC,dst LIMIT 20;
\o
\o results/q2_before_1.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) SELECT src,dst,ts FROM question_comments WHERE src=83283 ORDER BY ts DESC,dst LIMIT 20;
\o
\o results/q2_before_2.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) SELECT src,dst,ts FROM question_comments WHERE src=83283 ORDER BY ts DESC,dst LIMIT 20;
\o
\o results/q2_before_3.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) SELECT src,dst,ts FROM question_comments WHERE src=83283 ORDER BY ts DESC,dst LIMIT 20;
\o
\o results/q2_before_4.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) SELECT src,dst,ts FROM question_comments WHERE src=83283 ORDER BY ts DESC,dst LIMIT 20;
\o
\o results/q2_before_5.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) SELECT src,dst,ts FROM question_comments WHERE src=83283 ORDER BY ts DESC,dst LIMIT 20;
\o
\o results/q2_before_6.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) SELECT src,dst,ts FROM question_comments WHERE src=83283 ORDER BY ts DESC,dst LIMIT 20;
\o
\o results/q2_before_7.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) SELECT src,dst,ts FROM question_comments WHERE src=83283 ORDER BY ts DESC,dst LIMIT 20;
\o
CREATE INDEX p2_comments_recent ON question_comments(src,ts DESC,dst);
\copy (SELECT src,dst,ts FROM question_comments WHERE src=83283 ORDER BY ts DESC,dst LIMIT 20) TO 'results/q2_after.csv' CSV HEADER
\o results/q2_after_0.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) SELECT src,dst,ts FROM question_comments WHERE src=83283 ORDER BY ts DESC,dst LIMIT 20;
\o
\o results/q2_after_1.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) SELECT src,dst,ts FROM question_comments WHERE src=83283 ORDER BY ts DESC,dst LIMIT 20;
\o
\o results/q2_after_2.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) SELECT src,dst,ts FROM question_comments WHERE src=83283 ORDER BY ts DESC,dst LIMIT 20;
\o
\o results/q2_after_3.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) SELECT src,dst,ts FROM question_comments WHERE src=83283 ORDER BY ts DESC,dst LIMIT 20;
\o
\o results/q2_after_4.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) SELECT src,dst,ts FROM question_comments WHERE src=83283 ORDER BY ts DESC,dst LIMIT 20;
\o
\o results/q2_after_5.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) SELECT src,dst,ts FROM question_comments WHERE src=83283 ORDER BY ts DESC,dst LIMIT 20;
\o
\o results/q2_after_6.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) SELECT src,dst,ts FROM question_comments WHERE src=83283 ORDER BY ts DESC,dst LIMIT 20;
\o
\o results/q2_after_7.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) SELECT src,dst,ts FROM question_comments WHERE src=83283 ORDER BY ts DESC,dst LIMIT 20;
\o
\copy (WITH a AS (SELECT src,count(*) AS n FROM answers GROUP BY src), c AS (SELECT src FROM question_comments UNION ALL SELECT src FROM answer_comments) SELECT src,a.n AS answers,count(*) AS comments,a.n+count(*) AS total FROM a JOIN c USING(src) GROUP BY src,a.n ORDER BY total DESC,src LIMIT 20) TO 'results/q3_before.csv' CSV HEADER
\o results/q3_before_0.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) WITH a AS (SELECT src,count(*) AS n FROM answers GROUP BY src),
c AS (SELECT src FROM question_comments UNION ALL SELECT src FROM answer_comments)
SELECT src,a.n AS answers,count(*) AS comments,a.n+count(*) AS total
FROM a JOIN c USING(src) GROUP BY src,a.n ORDER BY total DESC,src LIMIT 20;
\o
\o results/q3_before_1.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) WITH a AS (SELECT src,count(*) AS n FROM answers GROUP BY src),
c AS (SELECT src FROM question_comments UNION ALL SELECT src FROM answer_comments)
SELECT src,a.n AS answers,count(*) AS comments,a.n+count(*) AS total
FROM a JOIN c USING(src) GROUP BY src,a.n ORDER BY total DESC,src LIMIT 20;
\o
\o results/q3_before_2.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) WITH a AS (SELECT src,count(*) AS n FROM answers GROUP BY src),
c AS (SELECT src FROM question_comments UNION ALL SELECT src FROM answer_comments)
SELECT src,a.n AS answers,count(*) AS comments,a.n+count(*) AS total
FROM a JOIN c USING(src) GROUP BY src,a.n ORDER BY total DESC,src LIMIT 20;
\o
\o results/q3_before_3.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) WITH a AS (SELECT src,count(*) AS n FROM answers GROUP BY src),
c AS (SELECT src FROM question_comments UNION ALL SELECT src FROM answer_comments)
SELECT src,a.n AS answers,count(*) AS comments,a.n+count(*) AS total
FROM a JOIN c USING(src) GROUP BY src,a.n ORDER BY total DESC,src LIMIT 20;
\o
\o results/q3_before_4.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) WITH a AS (SELECT src,count(*) AS n FROM answers GROUP BY src),
c AS (SELECT src FROM question_comments UNION ALL SELECT src FROM answer_comments)
SELECT src,a.n AS answers,count(*) AS comments,a.n+count(*) AS total
FROM a JOIN c USING(src) GROUP BY src,a.n ORDER BY total DESC,src LIMIT 20;
\o
\o results/q3_before_5.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) WITH a AS (SELECT src,count(*) AS n FROM answers GROUP BY src),
c AS (SELECT src FROM question_comments UNION ALL SELECT src FROM answer_comments)
SELECT src,a.n AS answers,count(*) AS comments,a.n+count(*) AS total
FROM a JOIN c USING(src) GROUP BY src,a.n ORDER BY total DESC,src LIMIT 20;
\o
\o results/q3_before_6.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) WITH a AS (SELECT src,count(*) AS n FROM answers GROUP BY src),
c AS (SELECT src FROM question_comments UNION ALL SELECT src FROM answer_comments)
SELECT src,a.n AS answers,count(*) AS comments,a.n+count(*) AS total
FROM a JOIN c USING(src) GROUP BY src,a.n ORDER BY total DESC,src LIMIT 20;
\o
\o results/q3_before_7.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) WITH a AS (SELECT src,count(*) AS n FROM answers GROUP BY src),
c AS (SELECT src FROM question_comments UNION ALL SELECT src FROM answer_comments)
SELECT src,a.n AS answers,count(*) AS comments,a.n+count(*) AS total
FROM a JOIN c USING(src) GROUP BY src,a.n ORDER BY total DESC,src LIMIT 20;
\o

\copy (WITH a AS (SELECT src,count(*) AS n FROM answers GROUP BY src), c AS (SELECT src FROM question_comments UNION ALL SELECT src FROM answer_comments) SELECT src,a.n AS answers,b.n AS comments,a.n+b.n AS total FROM a JOIN (SELECT src,count(*) AS n FROM c GROUP BY src) b USING(src) ORDER BY total DESC,src LIMIT 20) TO 'results/q3_after.csv' CSV HEADER
\o results/q3_after_0.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) WITH a AS (SELECT src,count(*) AS n FROM answers GROUP BY src),
c AS (SELECT src FROM question_comments UNION ALL SELECT src FROM answer_comments)
SELECT src,a.n AS answers,b.n AS comments,a.n+b.n AS total
FROM a JOIN (SELECT src,count(*) AS n FROM c GROUP BY src) b USING(src)
ORDER BY total DESC,src LIMIT 20;
\o
\o results/q3_after_1.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) WITH a AS (SELECT src,count(*) AS n FROM answers GROUP BY src),
c AS (SELECT src FROM question_comments UNION ALL SELECT src FROM answer_comments)
SELECT src,a.n AS answers,b.n AS comments,a.n+b.n AS total
FROM a JOIN (SELECT src,count(*) AS n FROM c GROUP BY src) b USING(src)
ORDER BY total DESC,src LIMIT 20;
\o
\o results/q3_after_2.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) WITH a AS (SELECT src,count(*) AS n FROM answers GROUP BY src),
c AS (SELECT src FROM question_comments UNION ALL SELECT src FROM answer_comments)
SELECT src,a.n AS answers,b.n AS comments,a.n+b.n AS total
FROM a JOIN (SELECT src,count(*) AS n FROM c GROUP BY src) b USING(src)
ORDER BY total DESC,src LIMIT 20;
\o
\o results/q3_after_3.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) WITH a AS (SELECT src,count(*) AS n FROM answers GROUP BY src),
c AS (SELECT src FROM question_comments UNION ALL SELECT src FROM answer_comments)
SELECT src,a.n AS answers,b.n AS comments,a.n+b.n AS total
FROM a JOIN (SELECT src,count(*) AS n FROM c GROUP BY src) b USING(src)
ORDER BY total DESC,src LIMIT 20;
\o
\o results/q3_after_4.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) WITH a AS (SELECT src,count(*) AS n FROM answers GROUP BY src),
c AS (SELECT src FROM question_comments UNION ALL SELECT src FROM answer_comments)
SELECT src,a.n AS answers,b.n AS comments,a.n+b.n AS total
FROM a JOIN (SELECT src,count(*) AS n FROM c GROUP BY src) b USING(src)
ORDER BY total DESC,src LIMIT 20;
\o
\o results/q3_after_5.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) WITH a AS (SELECT src,count(*) AS n FROM answers GROUP BY src),
c AS (SELECT src FROM question_comments UNION ALL SELECT src FROM answer_comments)
SELECT src,a.n AS answers,b.n AS comments,a.n+b.n AS total
FROM a JOIN (SELECT src,count(*) AS n FROM c GROUP BY src) b USING(src)
ORDER BY total DESC,src LIMIT 20;
\o
\o results/q3_after_6.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) WITH a AS (SELECT src,count(*) AS n FROM answers GROUP BY src),
c AS (SELECT src FROM question_comments UNION ALL SELECT src FROM answer_comments)
SELECT src,a.n AS answers,b.n AS comments,a.n+b.n AS total
FROM a JOIN (SELECT src,count(*) AS n FROM c GROUP BY src) b USING(src)
ORDER BY total DESC,src LIMIT 20;
\o
\o results/q3_after_7.json
EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) WITH a AS (SELECT src,count(*) AS n FROM answers GROUP BY src),
c AS (SELECT src FROM question_comments UNION ALL SELECT src FROM answer_comments)
SELECT src,a.n AS answers,b.n AS comments,a.n+b.n AS total
FROM a JOIN (SELECT src,count(*) AS n FROM c GROUP BY src) b USING(src)
ORDER BY total DESC,src LIMIT 20;
\o
COMMIT;
