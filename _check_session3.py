import sys
sys.stdout.reconfigure(encoding='utf-8')

try:
    import pymysql
    pymysql.install_as_MySQLdb()
except:
    pass

import MySQLdb

conn = MySQLdb.connect(host='127.0.0.1', port=3306, user='root', passwd='4321', db='novelData', charset='utf8mb4')
cur = conn.cursor()

# Get session data for all sessions
cur.execute("SELECT session_key, session_data, expire_date FROM django_session ORDER BY expire_date DESC")
for row in cur.fetchall():
    key, data, expire = row
    print(f"\n=== Session: {key[:30]}... ===")
    print(f"Expire: {expire}")
    print(f"Data (raw): {data[:200]}")
    # Decode the session data (Django signs it with SECRET_KEY, but let's try base64)
    try:
        import base64, json
        # Django session data is: base64(pickle( session_data_dict ))
        # It may have a signature prefix, try to decode
        parts = data.split(':')
        if len(parts) >= 2:
            print(f"Parts: {parts[:3]}")
    except Exception as e:
        print(f"Parse error: {e}")

conn.close()
