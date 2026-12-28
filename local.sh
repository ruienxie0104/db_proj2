#!/bin/bash
set -eu
cd "$(dirname "$0")"
export PATH="/opt/homebrew/opt/postgresql@15/bin:$PATH"
export PGHOST="$PWD/.pg" PGPORT=55432 PGDATABASE=project2 PGUSER="$(id -un)"
case "${1:-}" in
init)
 initdb -D .pg --no-locale -E UTF8 --auth-local=trust --auth-host=reject
 echo "listen_addresses = ''" >> .pg/postgresql.conf
 echo "unix_socket_directories = '$PGHOST'" >> .pg/postgresql.conf
 echo "port = $PGPORT" >> .pg/postgresql.conf
 pg_ctl -D .pg -l .pg/server.log -w start
 createdb project2;;
start) pg_ctl -D .pg -l .pg/server.log -w start;;
stop) pg_ctl -D .pg -w stop;;
sql) shift; exec psql -X -v ON_ERROR_STOP=1 "$@";;
*) echo 'init | start | stop | sql';;
esac
