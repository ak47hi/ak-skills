# Runs the two-editor bank-row example on SQLite (no server) and prints real values.
import os, sqlite3, json
DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bank.db")
if os.path.exists(DB): os.remove(DB)

def conn():
    c = sqlite3.connect(DB, timeout=0, isolation_level=None)  # no waiting: report locks at once
    return c

setup = conn()
setup.execute("CREATE TABLE accounts (id TEXT PRIMARY KEY, balance INTEGER NOT NULL, version INTEGER NOT NULL)")
setup.execute("INSERT INTO accounts VALUES ('acc-1001', 500, 3)")

print("== Optimistic: version column, no lock held while reading ==")
alice, bob = conn(), conn()
a = alice.execute("SELECT balance, version FROM accounts WHERE id='acc-1001'").fetchone()
b = bob.execute("SELECT balance, version FROM accounts WHERE id='acc-1001'").fetchone()
print("alice reads", a, "| bob reads", b)
alice.execute("BEGIN")
r1 = alice.execute("UPDATE accounts SET balance=?, version=version+1 WHERE id='acc-1001' AND version=?", (a[0]-100, a[1])).rowcount
alice.execute("COMMIT")
print("alice writes balance 400 where version=3 -> rowcount", r1)
bob.execute("BEGIN")
r2 = bob.execute("UPDATE accounts SET balance=?, version=version+1 WHERE id='acc-1001' AND version=?", (b[0]-50, b[1])).rowcount
bob.execute("ROLLBACK")
print("bob writes balance 450 where version=3 -> rowcount", r2, "(0 = stale, bob must re-read and retry)")
print("row now:", conn().execute("SELECT balance, version FROM accounts WHERE id='acc-1001'").fetchone())
bob.execute("BEGIN")
b = bob.execute("SELECT balance, version FROM accounts WHERE id='acc-1001'").fetchone()
r3 = bob.execute("UPDATE accounts SET balance=?, version=version+1 WHERE id='acc-1001' AND version=?", (b[0]-50, b[1])).rowcount
bob.execute("COMMIT")
print("bob re-reads", b, "and writes balance", b[0]-50, "-> rowcount", r3)
print("final row:", conn().execute("SELECT balance, version FROM accounts WHERE id='acc-1001'").fetchone())

print()
print("== Pessimistic: take the write lock first, the other side waits ==")
setup.execute("UPDATE accounts SET balance=500, version=3 WHERE id='acc-1001'")
alice, bob = conn(), conn()
alice.execute("BEGIN IMMEDIATE")  # SQLite: takes the database write lock (no row locks exist)
print("alice: BEGIN IMMEDIATE ok, holds the write lock")
try:
    bob.execute("BEGIN IMMEDIATE")
    print("bob: got the lock")
except sqlite3.OperationalError as e:
    print("bob: BEGIN IMMEDIATE ->", repr(str(e)), "(timeout=0, so he is refused at once instead of waiting)")
alice.execute("UPDATE accounts SET balance=400, version=version+1 WHERE id='acc-1001'")
alice.execute("COMMIT")
print("alice commits balance 400")
bob.execute("BEGIN IMMEDIATE")
b = bob.execute("SELECT balance, version FROM accounts WHERE id='acc-1001'").fetchone()
bob.execute("UPDATE accounts SET balance=?, version=version+1 WHERE id='acc-1001'", (b[0]-50,))
bob.execute("COMMIT")
print("bob now reads", b, "and commits", b[0]-50)
print("final row:", conn().execute("SELECT balance, version FROM accounts WHERE id='acc-1001'").fetchone())
print("sqlite version", sqlite3.sqlite_version)
