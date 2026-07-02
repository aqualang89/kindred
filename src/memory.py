import sqlite3
import time
from . import config

_db = None


def db():
    global _db
    if _db is None:
        _db = sqlite3.connect(config.DB_PATH, check_same_thread=False)
        _db.row_factory = sqlite3.Row
        _init()
    return _db


def _init():
    _db.executescript("""
    create table if not exists users (
        chat_id integer primary key,
        name text,
        contact_chat_id integer,
        contact_name text,
        checkin_hour integer,
        last_seen real,
        created real
    );
    create table if not exists facts (
        id integer primary key,
        chat_id integer,
        text text,
        anchor integer default 0,
        created real
    );
    create table if not exists messages (
        id integer primary key,
        chat_id integer,
        role text,
        text text,
        created real
    );
    """)
    # migrate older dbs that predate the anchor column
    cols = [r[1] for r in _db.execute("pragma table_info(facts)").fetchall()]
    if "anchor" not in cols:
        _db.execute("alter table facts add column anchor integer default 0")
    _db.commit()


def ensure_user(chat_id, name=None):
    u = db().execute("select * from users where chat_id=?", (chat_id,)).fetchone()
    if u:
        return u
    now = time.time()
    db().execute(
        "insert into users(chat_id, name, checkin_hour, last_seen, created) values(?,?,?,?,?)",
        (chat_id, name, config.CHECKIN_HOUR, now, now),
    )
    db().commit()
    return db().execute("select * from users where chat_id=?", (chat_id,)).fetchone()


def seen(chat_id):
    db().execute("update users set last_seen=? where chat_id=?", (time.time(), chat_id))
    db().commit()


def set_name(chat_id, name):
    db().execute("update users set name=? where chat_id=?", (name, chat_id))
    db().commit()


def set_contact(chat_id, contact_chat_id, contact_name):
    db().execute(
        "update users set contact_chat_id=?, contact_name=? where chat_id=?",
        (contact_chat_id, contact_name, chat_id),
    )
    db().commit()


def add_fact(chat_id, text, anchor=0):
    dup = db().execute(
        "select anchor from facts where chat_id=? and text=?", (chat_id, text)
    ).fetchone()
    if dup:
        # promote an existing fact to anchor if we now know it matters
        if anchor and not dup["anchor"]:
            db().execute(
                "update facts set anchor=1 where chat_id=? and text=?", (chat_id, text)
            )
            db().commit()
        return
    db().execute(
        "insert into facts(chat_id, text, anchor, created) values(?,?,?,?)",
        (chat_id, text, anchor, time.time()),
    )
    db().commit()


def facts(chat_id, limit=40):
    rows = db().execute(
        "select text from facts where chat_id=? and anchor=0 order by id desc limit ?",
        (chat_id, limit),
    ).fetchall()
    return [r["text"] for r in rows]


def anchors(chat_id):
    rows = db().execute(
        "select text from facts where chat_id=? and anchor=1 order by id", (chat_id,)
    ).fetchall()
    return [r["text"] for r in rows]


def log(chat_id, role, text):
    db().execute(
        "insert into messages(chat_id, role, text, created) values(?,?,?,?)",
        (chat_id, role, text, time.time()),
    )
    db().commit()


def history(chat_id, limit=12):
    rows = db().execute(
        "select role, text from messages where chat_id=? order by id desc limit ?",
        (chat_id, limit),
    ).fetchall()
    return [{"role": r["role"], "content": r["text"]} for r in reversed(rows)]


def all_users():
    return db().execute("select * from users").fetchall()


def gone_silent(days):
    cutoff = time.time() - days * 86400
    return db().execute(
        "select * from users where last_seen < ? and contact_chat_id is not null",
        (cutoff,),
    ).fetchall()