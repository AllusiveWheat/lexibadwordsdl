from initsql import *
with querywrapper() as query:
    query.execute(" SELECT * FROM pg_tablespace")
    print(list(query.fetchall()))