# DESIGN PATTERN 3 (bonus): SINGLETON (creational)
# "Ensure a class only has one instance, and provide a global point of access to it." (Gamma et al., 1995)
# Problem: every repository needs the database. Opening new connections in each one would
# waste resources and make access hard to control.
# Solution (as in the course's DatabaseConnection example): ONE instance stored in a class attribute,
# and a class method get_instance() that is the single access point.
# The instance keeps a small pool of up to 10 reusable MySQL connections.

import queue                             # thread-safe queue: the pool of free connections
import threading

import pymysql                           # the MySQL library (pure Python, installed with pip)
import pymysql.cursors

import config


class Database:
    _instance = None                     # the single instance (class attribute = shared by the class)
    _creating = False                    # True only while get_instance() is creating the instance
    _lock = threading.Lock()             # two requests at the same time cannot create 2 instances
    POOL_SIZE = 10

    def __init__(self):                  # Python has no private constructors, so we protect it ourselves
        if not Database._creating:       # someone wrote Database() directly...
            raise RuntimeError("Database is a Singleton: use Database.get_instance()")  # ...so we refuse
        self._free = queue.LifoQueue()   # connections that are not used right now
        self._count = 0                  # how many connections were opened
        self._count_lock = threading.Lock()

    @classmethod
    def get_instance(cls):               # the global access point
        with cls._lock:
            if cls._instance is None:    # first call: the instance does not exist yet
                cls._creating = True     # allow the constructor for this one time
                cls._instance = Database()  # create the only instance
                cls._creating = False    # block the constructor again
        return cls._instance             # every call returns the SAME object

    def _connect(self):                  # opens one new connection to MySQL
        return pymysql.connect(**config.DB, charset="utf8mb4", autocommit=True,
                               cursorclass=pymysql.cursors.DictCursor)  # rows come back as dicts

    def _acquire(self):                  # takes a free connection, or opens a new one (max POOL_SIZE)
        try:
            conn = self._free.get_nowait()
        except queue.Empty:
            with self._count_lock:
                can_open = self._count < self.POOL_SIZE
                if can_open:
                    self._count += 1
            if not can_open:
                conn = self._free.get()  # all 10 are busy: wait for one
            else:
                try:
                    return self._connect()
                except Exception:
                    with self._count_lock:
                        self._count -= 1
                    raise
        conn.ping(reconnect=True)        # reconnects if MySQL closed an old connection
        return conn

    def query(self, sql, params=()):     # SELECT: returns the list of rows (each row is a dict)
        conn = self._acquire()
        try:
            with conn.cursor() as cursor:
                cursor.execute(sql, params)  # "%s" in the SQL are replaced safely by params (no SQL injection)
                return cursor.fetchall()
        finally:
            self._free.put(conn)         # gives the connection back to the pool

    def execute(self, sql, params=()):   # INSERT / UPDATE / DELETE: returns the new id (0 if none)
        conn = self._acquire()
        try:
            with conn.cursor() as cursor:
                cursor.execute(sql, params)
                return cursor.lastrowid
        finally:
            self._free.put(conn)
