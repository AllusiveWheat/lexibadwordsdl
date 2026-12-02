from initsql import *
import time
with querywrapper() as query:
    now = time.time()
    print("eee",now)
    query.execute("SELECT match_id FROM match WHERE parsedcorrectly = false AND (unix IS NULL OR unix < %s) ORDER BY match_id DESC LIMIT 1",(int(time.time())-3600*6,))
    e = query.fetchall()
    print(time.time()-now)