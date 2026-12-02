from initsql import *
with querywrapper() as query:
    query.execute("SELECT * FROM match WHERE parsedcorrectly=false LIMIT 1000")
    print(list(query.fetchall()))