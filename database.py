import sqlite3

try:
	conn = sqlite3.connect("bpp.db")
	cur = conn.cursor()
	cur.execute("DELETE FROM users where userName = 'Микаелян Максим'")
	conn.commit()
	conn.close()
except:
	print("Error")

# try:
# 	conn = sqlite3.connect("bpp.db")
# 	cur = conn.cursor()
# 	cur.execute("SELECT * FROM users")
# 	data = cur.fetchall()
# 	conn.commit()
# 	conn.close()
# 	print(data)
# except:
# 	print("Error")
