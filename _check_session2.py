import sys
sys.stdout.reconfigure(encoding='utf-8')

try:
    import MySQLdb
    conn = MySQLdb.connect(host='127.0.0.1', port=3306, user='root', passwd='4321', db='novelData', charset='utf8mb4')
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM django_session")
    rows = cur.fetchall()
    print(f"django_session: {rows[0][0]} rows")
    cur.execute("SELECT session_key, expire_date FROM django_session LIMIT 3")
    for r in cur.fetchall():
        print(f"  key={str(r[0])[:20]}... expire={r[1]}")
    conn.close()
except ImportError:
    print("MySQLdb not available")
    # Try pymysql
    try:
        import pymysql
        pymysql.install_as_MySQLdb()
        import MySQLdb as mdb
        conn = mdb.connect(host='127.0.0.1', port=3306, user='root', passwd='4321', db='novelData', charset='utf8mb4')
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM django_session")
        rows = cur.fetchall()
        print(f"django_session: {rows[0][0]} rows")
        conn.close()
    except Exception as e2:
        print(f"pymysql error: {e2}")
except Exception as e:
    print(f"MySQL error: {e}")
