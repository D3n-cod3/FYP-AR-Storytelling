from sqlalchemy import create_engine, func, select

from susuyan.extensions import db
from susuyan.models import Feedback, Quiz, User
from susuyan.services.quiz import grade_attempt
from susuyan.services.transfer import copy_database


def test_copy_database_copies_every_row(app, db_session, tmp_path, demo_story, make_teacher, make_class, make_pupil):
    teacher = make_teacher()
    pupil = make_pupil(make_class(teacher))
    grade_attempt(pupil, Quiz.query.filter_by(kind="checkpoint").one(), {})
    db_session.add(Feedback(user_id=pupil.id, type="comment", rating=5, message="It's great"))
    db_session.commit()

    target = create_engine(f"sqlite:///{tmp_path / 'target.db'}")
    counts = copy_database(db.engine, target)

    with target.connect() as conn:
        for table in db.metadata.sorted_tables:
            source_n = db.session.execute(select(func.count()).select_from(table)).scalar()
            target_n = conn.execute(select(func.count()).select_from(table)).scalar()
            assert target_n == source_n == counts[table.name], table.name
        # the pupil keeps their class (filled in after classes are copied)
        row = conn.execute(select(User.__table__.c.class_id).where(User.__table__.c.id == pupil.id)).one()
        assert row.class_id == pupil.class_id


def test_copy_database_refuses_non_empty_target(app, db_session, tmp_path, make_teacher):
    make_teacher()
    target = create_engine(f"sqlite:///{tmp_path / 'target.db'}")
    copy_database(db.engine, target)
    try:
        copy_database(db.engine, target)
    except ValueError as e:
        assert "not empty" in str(e)
    else:
        raise AssertionError("expected ValueError")


def test_password_from_separate_setting_is_inserted_safely():
    from susuyan.config import normalise_database_url

    url = "postgresql://postgres.abc:[YOUR-PASSWORD]@h:5432/postgres"
    assert normalise_database_url(url, "p@ss#1") == "postgresql+psycopg://postgres.abc:p%40ss%231@h:5432/postgres"
    # a password already in the address is left alone when no separate password is given
    assert normalise_database_url("postgresql://u:secret@h/db", "") == "postgresql+psycopg://u:secret@h/db"


def test_postgres_url_is_normalised():
    from susuyan.config import normalise_database_url

    assert normalise_database_url("postgres://u:p@h:5432/db") == "postgresql+psycopg://u:p@h:5432/db"
    assert normalise_database_url("postgresql://u:p@h/db") == "postgresql+psycopg://u:p@h/db"
    assert normalise_database_url("sqlite:///x.db") == "sqlite:///x.db"
