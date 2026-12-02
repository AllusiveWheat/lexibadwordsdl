from initsql import *
with querywrapper() as query:
    query.execute("SELECT COUNT(*) FROM match LIMIT 1000")
    print(list(query.fetchall()))