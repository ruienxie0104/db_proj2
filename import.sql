BEGIN;
CREATE TABLE answers(src int NOT NULL,dst int NOT NULL,ts bigint NOT NULL);
\copy answers FROM PROGRAM 'gzip -dc raw/sx-superuser-a2q.txt.gz' WITH (DELIMITER ' ')
DO $$ BEGIN IF (SELECT count(*) FROM answers) <> 430033 THEN RAISE EXCEPTION 'unexpected count'; END IF; END $$;
ANALYZE answers;
CREATE TABLE question_comments(src int NOT NULL,dst int NOT NULL,ts bigint NOT NULL);
\copy question_comments FROM PROGRAM 'gzip -dc raw/sx-superuser-c2q.txt.gz' WITH (DELIMITER ' ')
DO $$ BEGIN IF (SELECT count(*) FROM question_comments) <> 479067 THEN RAISE EXCEPTION 'unexpected count'; END IF; END $$;
ANALYZE question_comments;
CREATE TABLE answer_comments(src int NOT NULL,dst int NOT NULL,ts bigint NOT NULL);
\copy answer_comments FROM PROGRAM 'gzip -dc raw/sx-superuser-c2a.txt.gz' WITH (DELIMITER ' ')
DO $$ BEGIN IF (SELECT count(*) FROM answer_comments) <> 534239 THEN RAISE EXCEPTION 'unexpected count'; END IF; END $$;
ANALYZE answer_comments;
COMMIT;
select 'answers',count(*), min(to_timestamp(ts)),max(to_timestamp(ts)) from answers; select src,count(*) from answers group by src order by 2 desc limit 3;
select 'question_comments',count(*), min(to_timestamp(ts)),max(to_timestamp(ts)) from question_comments; select src,count(*) from question_comments group by src order by 2 desc limit 3;
select 'answer_comments',count(*), min(to_timestamp(ts)),max(to_timestamp(ts)) from answer_comments; select src,count(*) from answer_comments group by src order by 2 desc limit 3;
