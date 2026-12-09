from initsql import *
with querywrapper() as query:
    # query.execute(" SELECT * FROM pg_tablespace")
    # print(list(query.fetchall()))
    # query.execute("SELECT * FROM events WHERE victim_dropped_souls IS NOT NULL LIMIT 10")
    query.execute("SELECT match_id FROM match WHERE duration_s IS NOT NULL ORDER by duration_s DESC LIMIT 10")
    print(query.fetchall())