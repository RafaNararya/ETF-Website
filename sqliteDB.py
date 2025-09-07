import sqlite3
from APIStarter import tickersToBeEvaluated


con = sqlite3.connect("sqlAPIStarter.db")
tickersToBeEvaluated.to_sql("Etfs", con, index=False, if_exists="replace")
con.close()