"""SQLite persistence for student profiles."""
import os, sqlite3, uuid
from contextlib import contextmanager
from .models import Student
from ..services.data_loader import ROOT

def default_path():
    return os.environ.get("ADVISOR_DB", str(ROOT / "database" / "academic_advisor.db"))

class Database:
    def __init__(self, path=None):
        self.path = path or default_path()
        os.makedirs(os.path.dirname(os.path.abspath(self.path)), exist_ok=True)
        with self.connect() as c:
            c.execute("""CREATE TABLE IF NOT EXISTS students(student_id TEXT PRIMARY KEY, name TEXT NOT NULL,
                program TEXT NOT NULL, semester INTEGER NOT NULL CHECK(semester>=1),
                gpa REAL CHECK(gpa IS NULL OR (gpa>=0 AND gpa<=4)), preferences TEXT NOT NULL DEFAULT '')""")
            c.execute("""CREATE TABLE IF NOT EXISTS records(student_id TEXT NOT NULL REFERENCES students ON DELETE CASCADE,
                course TEXT NOT NULL, status TEXT NOT NULL CHECK(status IN ('completed','failed')),
                PRIMARY KEY(student_id, course))""")

    @contextmanager
    def connect(self):
        conn = sqlite3.connect(self.path)
        conn.execute("PRAGMA foreign_keys=ON")
        try:
            with conn:
                yield conn
        finally:
            conn.close()

    @staticmethod
    def new_id():
        return "LOC-" + uuid.uuid4().hex[:8].upper()

    def save(self, student):
        s = student.to_dict() if isinstance(student, Student) else dict(student)
        if not s["student_id"].strip() or not s["name"].strip():
            raise ValueError("Student ID and name are required.")
        done = set(s.get("completed", []))
        failed = set(s.get("failed", [])) - done
        with self.connect() as c:
            c.execute("""INSERT INTO students VALUES(?,?,?,?,?,?) ON CONFLICT(student_id) DO UPDATE SET
                name=excluded.name, program=excluded.program, semester=excluded.semester,
                gpa=excluded.gpa, preferences=excluded.preferences""",
                      (s["student_id"], s["name"], s["program"], s["semester"], s.get("gpa"), s.get("preferences", "")))
            c.execute("DELETE FROM records WHERE student_id=?", (s["student_id"],))
            c.executemany("INSERT INTO records VALUES(?,?,?)",
                          [(s["student_id"], x, "completed") for x in done] + [(s["student_id"], x, "failed") for x in failed])

    def get(self, student_id):
        with self.connect() as c:
            row = c.execute("SELECT * FROM students WHERE student_id=?", (student_id,)).fetchone()
            if not row:
                return None
            recs = c.execute("SELECT course,status FROM records WHERE student_id=? ORDER BY course", (student_id,)).fetchall()
        return Student(row[0], row[1], row[2], row[3], [a for a, b in recs if b == "completed"],
                       [a for a, b in recs if b == "failed"], row[4], row[5]).to_dict()

    def list(self):
        with self.connect() as c:
            return c.execute("SELECT student_id,name FROM students ORDER BY name").fetchall()

    def reset(self, student_id):
        with self.connect() as c:
            c.execute("DELETE FROM records WHERE student_id=?", (student_id,))
            c.execute("UPDATE students SET gpa=NULL, semester=1, preferences='' WHERE student_id=?", (student_id,))

    def delete(self, student_id):
        with self.connect() as c:
            c.execute("DELETE FROM students WHERE student_id=?", (student_id,))
