import psycopg2


def manage_queries():
    from initsql import querywrapper

    while True:
        with querywrapper() as query:
            query.execute("""
                SELECT pid, backend_start, query_start, datname, usename,
                       clock_timestamp() - query_start, left(query, 180)
                FROM pg_stat_activity
                WHERE state = 'active' AND leader_pid IS NULL
                  AND pid <> pg_backend_pid()
                ORDER BY query_start, pid
            """)
            queries = query.fetchall()
        print()
        if not queries:
            print("No active queries.")
        for number, (pid, _, _, database, user, elapsed, statement) in enumerate(queries, 1):
            summary = " ".join(statement.split())
            print(f"{number:>3}. {elapsed.total_seconds():>7.1f}s  PID {pid}  {user}@{database}  {summary}")

        choice = input("Query number to cancel, Enter to refresh, or 0 to quit: ").strip()
        if not choice:
            continue
        try:
            number = int(choice)
        except ValueError:
            print("Enter a query number.")
            continue
        if number == 0:
            return
        if not 1 <= number <= len(queries):
            print("That query number is out of range.")
            continue

        pid, backend_start, query_start, *_ = queries[number - 1]
        try:
            with querywrapper() as query:
                query.execute("""
                    SELECT pg_cancel_backend(pid)
                    FROM pg_stat_activity
                    WHERE pid = %s AND backend_start = %s AND query_start = %s
                      AND state = 'active'
                """, (pid, backend_start, query_start))
                result = query.fetchone()
        except psycopg2.errors.InsufficientPrivilege:
            print(f"Permission denied for PID {pid}.")
            continue

        if result is None:
            print(f"The listed query on PID {pid} has already ended.")
        elif result[0]:
            print(f"Cancel signal sent to PID {pid}.")
        else:
            print(f"Could not send a cancel signal to PID {pid}.")


def main():
    try:
        manage_queries()
    except (EOFError, KeyboardInterrupt):
        print()
    except psycopg2.OperationalError as error:
        raise SystemExit(str(error).strip()) from None


if __name__ == "__main__":
    main()
