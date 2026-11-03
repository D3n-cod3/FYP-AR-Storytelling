"""Database tables for Susuyan (design document section 7).

Each class below is one table in the SQLite database.
"""
from datetime import datetime, timezone

from flask_login import UserMixin
from sqlalchemy import inspect, text
from sqlalchemy.orm import deferred
from werkzeug.security import check_password_hash, generate_password_hash

from .extensions import db


def utcnow():
    return datetime.now(timezone.utc).replace(tzinfo=None)


# One-to-many "owned" data that must disappear when a user is deleted.
_OWNED = dict(cascade="all, delete-orphan", passive_deletes=True)


# ---------------------------------------------------------------- Module 1: users and classes
class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    role = db.Column(db.String(10), nullable=False)  # "pupil" or "teacher"
    display_name = db.Column(db.String(60), nullable=False)
    username = db.Column(db.String(20), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True)  # teachers only
    password_hash = db.Column(db.String(255), nullable=False)
    avatar = db.Column(db.String(10), nullable=False, default="a1")
    # use_alter marks the users <-> classes foreign-key cycle so tables can be created and dropped.
    class_id = db.Column(db.Integer, db.ForeignKey("classes.id", ondelete="CASCADE", use_alter=True))
    consent_status = db.Column(db.String(10))  # "pending" / "confirmed" for pupils, None for teachers
    reader_lang = db.Column(db.String(2), nullable=False, default="en")
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)
    last_active_at = db.Column(db.DateTime)

    school_class = db.relationship("SchoolClass", back_populates="pupils", foreign_keys=[class_id])
    reading_progress = db.relationship("ReadingProgress", backref="user", **_OWNED)
    collected_terms = db.relationship("CollectedTerm", backref="user", **_OWNED)
    # Not passive: the ORM must delete each attempt so its answers are deleted too.
    attempts = db.relationship("QuizAttempt", backref="user", cascade="all, delete-orphan")
    user_badges = db.relationship("UserBadge", backref="user", **_OWNED)
    feedback = db.relationship("Feedback", backref="user", **_OWNED)
    sus_responses = db.relationship("SusResponse", backref="user", **_OWNED)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    @property
    def is_teacher(self):
        return self.role == "teacher"

    @property
    def is_pupil(self):
        return self.role == "pupil"

    @property
    def can_be_tracked(self):
        """Only pupils whose parental consent is confirmed have activity recorded."""
        return self.is_pupil and self.consent_status == "confirmed"


class SchoolClass(db.Model):
    __tablename__ = "classes"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(60), nullable=False)
    join_code = db.Column(db.String(6), unique=True, nullable=False)
    teacher_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)

    teacher = db.relationship("User", foreign_keys=[teacher_id], backref="classes")
    pupils = db.relationship(
        "User", back_populates="school_class", foreign_keys=[User.class_id],
        order_by="User.display_name",
    )


# ---------------------------------------------------------------- Module 2: stories
class Story(db.Model):
    __tablename__ = "stories"

    id = db.Column(db.Integer, primary_key=True)
    slug = db.Column(db.String(40), unique=True, nullable=False)
    title_en = db.Column(db.String(120), nullable=False)
    title_ms = db.Column(db.String(120), nullable=False)
    title_kd = db.Column(db.String(120), nullable=False)
    summary_en = db.Column(db.Text, default="")
    summary_ms = db.Column(db.Text, default="")
    cover = db.Column(db.String(200))
    page_count = db.Column(db.Integer, nullable=False, default=0)
    position = db.Column(db.Integer, nullable=False, default=0)

    pages = db.relationship("Page", backref="story", order_by="Page.number")

    def title(self, lang="en"):
        return getattr(self, f"title_{lang}", None) or self.title_en

    def page(self, number):
        return Page.query.filter_by(story_id=self.id, number=number).first()


class Page(db.Model):
    __tablename__ = "pages"
    __table_args__ = (db.UniqueConstraint("story_id", "number"),)

    id = db.Column(db.Integer, primary_key=True)
    story_id = db.Column(db.Integer, db.ForeignKey("stories.id"), nullable=False)
    number = db.Column(db.Integer, nullable=False)
    image = db.Column(db.String(200))
    text_en = db.Column(db.Text, nullable=False, default="")
    text_ms = db.Column(db.Text, nullable=False, default="")
    text_kd = db.Column(db.Text, nullable=False, default="")
    ar_scene = db.Column(db.String(60))

    terms = db.relationship("Term", secondary="page_terms", order_by="Term.word")

    def text(self, lang="en"):
        return getattr(self, f"text_{lang}", None) or self.text_en


class Term(db.Model):
    __tablename__ = "terms"

    id = db.Column(db.Integer, primary_key=True)
    slug = db.Column(db.String(40), unique=True, nullable=False)
    word = db.Column(db.String(60), nullable=False)
    pronunciation = db.Column(db.String(80), default="")
    meaning_en = db.Column(db.Text, default="")
    meaning_ms = db.Column(db.Text, default="")
    explanation = db.Column(db.Text, default="")
    category = db.Column(db.String(20), nullable=False)
    image = db.Column(db.String(200))
    audio = db.Column(db.String(200))
    story_id = db.Column(db.Integer, db.ForeignKey("stories.id"))
    page_number = db.Column(db.Integer)

    story = db.relationship("Story")


class PageTerm(db.Model):
    __tablename__ = "page_terms"

    page_id = db.Column(db.Integer, db.ForeignKey("pages.id"), primary_key=True)
    term_id = db.Column(db.Integer, db.ForeignKey("terms.id"), primary_key=True)


# ---------------------------------------------------------------- Module 8: narration
class AudioTrack(db.Model):
    __tablename__ = "audio_tracks"
    __table_args__ = (db.UniqueConstraint("page_id", "language"),)

    id = db.Column(db.Integer, primary_key=True)
    page_id = db.Column(db.Integer, db.ForeignKey("pages.id"), nullable=False)
    language = db.Column(db.String(2), nullable=False)
    file_path = db.Column(db.String(200), nullable=False)  # the name the recording is served under
    # The recording itself (at most 10 MB). Vercel's disk is wiped, so it is kept in the database;
    # deferred so that listing tracks doesn't download every recording.
    audio = deferred(db.Column(db.LargeBinary, nullable=False))
    uploaded_by = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"))
    uploaded_at = db.Column(db.DateTime, nullable=False, default=utcnow)

    page = db.relationship("Page")


def add_missing_columns(engine):
    """Add columns that are newer than an existing local SQLite file (create_all only makes new tables).

    Supabase is changed by hand instead: see tools/supabase/schema.sql.
    """
    columns = {c["name"] for c in inspect(engine).get_columns("audio_tracks")}
    if "audio" not in columns:
        with engine.begin() as conn:
            conn.execute(text("ALTER TABLE audio_tracks ADD COLUMN audio BLOB"))


# ---------------------------------------------------------------- Module 4: quizzes
class Quiz(db.Model):
    __tablename__ = "quizzes"

    id = db.Column(db.Integer, primary_key=True)
    kind = db.Column(db.String(10), nullable=False)  # "checkpoint" or "teacher"
    title = db.Column(db.String(120), nullable=False)
    instructions = db.Column(db.Text, default="")
    story_id = db.Column(db.Integer, db.ForeignKey("stories.id"))  # checkpoint only
    after_page = db.Column(db.Integer)  # checkpoint only
    created_by = db.Column(db.Integer, db.ForeignKey("users.id"))  # teacher quizzes
    allow_retake = db.Column(db.Boolean, nullable=False, default=False)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)

    story = db.relationship("Story")
    questions = db.relationship(
        "Question", backref="quiz", order_by="Question.position", cascade="all, delete-orphan"
    )
    assignments = db.relationship("QuizAssignment", backref="quiz", cascade="all, delete-orphan")
    attempts = db.relationship("QuizAttempt", backref="quiz", cascade="all, delete-orphan")


class Question(db.Model):
    __tablename__ = "questions"

    id = db.Column(db.Integer, primary_key=True)
    quiz_id = db.Column(db.Integer, db.ForeignKey("quizzes.id"), nullable=False)
    external_id = db.Column(db.String(40), unique=True)  # the JSON "id" of checkpoint questions
    type = db.Column(db.String(10), nullable=False, default="mcq")  # "mcq" or "truefalse"
    prompt = db.Column(db.Text, nullable=False)
    prompt_ms = db.Column(db.Text, default="")
    explanation = db.Column(db.Text, default="")
    explanation_ms = db.Column(db.Text, default="")
    position = db.Column(db.Integer, nullable=False, default=0)

    choices = db.relationship(
        "Choice", backref="question", order_by="Choice.position", cascade="all, delete-orphan"
    )

    def correct_choice(self):
        return next((c for c in self.choices if c.is_correct), None)


class Choice(db.Model):
    __tablename__ = "choices"

    id = db.Column(db.Integer, primary_key=True)
    question_id = db.Column(db.Integer, db.ForeignKey("questions.id"), nullable=False)
    text = db.Column(db.String(200), nullable=False)
    text_ms = db.Column(db.String(200), default="")
    is_correct = db.Column(db.Boolean, nullable=False, default=False)
    position = db.Column(db.Integer, nullable=False, default=0)


class QuizAssignment(db.Model):
    __tablename__ = "quiz_assignments"
    __table_args__ = (db.UniqueConstraint("quiz_id", "class_id"),)

    id = db.Column(db.Integer, primary_key=True)
    quiz_id = db.Column(db.Integer, db.ForeignKey("quizzes.id"), nullable=False)
    class_id = db.Column(db.Integer, db.ForeignKey("classes.id", ondelete="CASCADE"), nullable=False)
    due_date = db.Column(db.Date)
    assigned_at = db.Column(db.DateTime, nullable=False, default=utcnow)

    school_class = db.relationship("SchoolClass")


class QuizAttempt(db.Model):
    __tablename__ = "quiz_attempts"

    id = db.Column(db.Integer, primary_key=True)
    quiz_id = db.Column(db.Integer, db.ForeignKey("quizzes.id"), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    score = db.Column(db.Integer, nullable=False, default=0)
    max_score = db.Column(db.Integer, nullable=False, default=0)
    stars = db.Column(db.Integer, nullable=False, default=0)
    started_at = db.Column(db.DateTime, nullable=False, default=utcnow)
    finished_at = db.Column(db.DateTime)

    answers = db.relationship("AttemptAnswer", backref="attempt", cascade="all, delete-orphan")

    @property
    def percent(self):
        return round(100 * self.score / self.max_score, 1) if self.max_score else 0.0


class AttemptAnswer(db.Model):
    __tablename__ = "attempt_answers"

    id = db.Column(db.Integer, primary_key=True)
    attempt_id = db.Column(db.Integer, db.ForeignKey("quiz_attempts.id", ondelete="CASCADE"), nullable=False)
    question_id = db.Column(db.Integer, db.ForeignKey("questions.id"), nullable=False)
    choice_id = db.Column(db.Integer, db.ForeignKey("choices.id"))  # None = not answered
    is_correct = db.Column(db.Boolean, nullable=False, default=False)

    question = db.relationship("Question")
    choice = db.relationship("Choice")


# ---------------------------------------------------------------- Module 5: progress and badges
class ReadingProgress(db.Model):
    __tablename__ = "reading_progress"

    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    story_id = db.Column(db.Integer, db.ForeignKey("stories.id"), primary_key=True)
    furthest_page = db.Column(db.Integer, nullable=False, default=0)
    checkpoints_passed = db.Column(db.String(100), nullable=False, default="")
    completed_at = db.Column(db.DateTime)
    last_read_at = db.Column(db.DateTime, default=utcnow)

    story = db.relationship("Story")

    def _passed_set(self):
        return {int(p) for p in self.checkpoints_passed.split(",") if p}

    def passed(self, page_number):
        return page_number in self._passed_set()

    def mark_passed(self, page_number):
        pages = self._passed_set() | {page_number}
        self.checkpoints_passed = ",".join(str(p) for p in sorted(pages))


class CollectedTerm(db.Model):
    __tablename__ = "collected_terms"

    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    term_id = db.Column(db.Integer, db.ForeignKey("terms.id"), primary_key=True)
    collected_at = db.Column(db.DateTime, nullable=False, default=utcnow)

    term = db.relationship("Term")


class Badge(db.Model):
    __tablename__ = "badges"

    id = db.Column(db.Integer, primary_key=True)
    slug = db.Column(db.String(40), unique=True, nullable=False)
    name = db.Column(db.String(60), nullable=False)
    description = db.Column(db.String(200), nullable=False)
    icon = db.Column(db.String(60), nullable=False)
    position = db.Column(db.Integer, nullable=False, default=0)


class UserBadge(db.Model):
    __tablename__ = "user_badges"

    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    badge_id = db.Column(db.Integer, db.ForeignKey("badges.id"), primary_key=True)
    earned_at = db.Column(db.DateTime, nullable=False, default=utcnow)

    badge = db.relationship("Badge")


# ---------------------------------------------------------------- Module 9: feedback and SUS
class Feedback(db.Model):
    __tablename__ = "feedback"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    type = db.Column(db.String(12), nullable=False)  # comment / suggestion / technical / content
    rating = db.Column(db.Integer)  # 1–5
    message = db.Column(db.Text, default="")
    story_id = db.Column(db.Integer, db.ForeignKey("stories.id"))
    page_number = db.Column(db.Integer)
    status = db.Column(db.String(10), nullable=False, default="new")  # new / reviewed / resolved
    response = db.Column(db.Text, default="")
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)

    story = db.relationship("Story")


class SusResponse(db.Model):
    __tablename__ = "sus_responses"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    audience = db.Column(db.String(10), nullable=False)  # "pupil" or "teacher"
    answers = db.Column(db.String(30), nullable=False)  # ten values 1–5, comma separated
    score = db.Column(db.Float, nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)

    def answer_list(self):
        return [int(a) for a in self.answers.split(",")]
