"""Module 4b: quizzes that teachers write and assign to their classes."""
from datetime import date

from flask import Blueprint, abort, flash, redirect, render_template, request, session, url_for
from flask_login import current_user

from ..decorators import role_required
from ..extensions import db
from ..models import Choice, Question, Quiz, QuizAssignment, QuizAttempt, SchoolClass
from ..services.badges import celebration, check_badges
from ..services.quiz import best_attempt, grade_attempt, parse_answers, pupil_assigned_quizzes

bp = Blueprint("quizzes", __name__)

# Limits for the quiz editor (also stop someone sending a huge form).
MAX_QUESTIONS = 30
MAX_CHOICES = 4


# ------------------------------------------------------------------ reading the editor form
def parse_quiz_form(form):
    """Turn the editor's form fields into quiz data. Returns (data, errors).

    Field names: title, instructions, questions-<n>-type ('mcq' or 'truefalse'), questions-<n>-prompt,
    questions-<n>-explanation, questions-<n>-choice-<m>, questions-<n>-correct (choice index, or 'true'/'false').
    """
    errors = []
    data = {"title": form.get("title", "").strip(), "instructions": form.get("instructions", "").strip(), "questions": []}
    if not data["title"]:
        errors.append("Give the quiz a title.")

    # The editor numbers questions 0, 1, 2...; a deleted question just leaves a gap, which is skipped.
    for n in range(MAX_QUESTIONS):
        prefix = f"questions-{n}-"
        if prefix + "prompt" not in form:
            continue
        number = len(data["questions"]) + 1
        qtype = form.get(prefix + "type", "mcq")
        prompt = form.get(prefix + "prompt", "").strip()
        question = {"type": qtype, "prompt": prompt, "explanation": form.get(prefix + "explanation", "").strip()}
        if not prompt:
            errors.append(f"Question {number}: write the question.")

        if qtype == "truefalse":
            question["choices"] = ["True", "False"]
            correct = form.get(prefix + "correct", "")
            question["correct"] = {"true": 0, "false": 1}.get(correct)
            if question["correct"] is None:
                errors.append(f"Question {number}: Choose which answer is correct.")
        else:
            # Empty answer boxes are dropped; `correct` is then converted to the answer's new position.
            raw = [form.get(f"{prefix}choice-{m}", "").strip() for m in range(MAX_CHOICES)]
            filled = [(m, text) for m, text in enumerate(raw) if text]
            question["type"] = "mcq"
            question["choices"] = [text for _, text in filled]
            if len(filled) < 2:
                errors.append(f"Question {number}: write at least 2 answers.")
            correct = form.get(prefix + "correct", "")
            positions = [m for m, _ in filled]
            if not correct.isdigit() or int(correct) not in positions:
                errors.append(f"Question {number}: Choose which answer is correct.")
                question["correct"] = None
            else:
                question["correct"] = positions.index(int(correct))
        data["questions"].append(question)

    if not data["questions"]:
        errors.append("Add at least one question.")
    return data, errors


def save_quiz(quiz, data):
    """Replace the quiz's title, instructions and questions with `data`."""
    quiz.title = data["title"]
    quiz.instructions = data["instructions"]
    # Simplest way to apply edits: remove the old questions and add the new ones.
    # (Editing is only allowed before anyone has answered the quiz, so no answers are lost.)
    quiz.questions.clear()
    db.session.flush()
    for position, q in enumerate(data["questions"]):
        question = Question(type=q["type"], prompt=q["prompt"], explanation=q["explanation"], position=position)
        for i, text in enumerate(q["choices"]):
            question.choices.append(Choice(text=text, is_correct=(i == q["correct"]), position=i))
        quiz.questions.append(question)
    db.session.commit()


def quiz_to_form_data(quiz):
    """The opposite of parse_quiz_form, used to fill the editor when editing."""
    questions = []
    for q in quiz.questions:
        correct = next((i for i, c in enumerate(q.choices) if c.is_correct), None)
        questions.append({"type": q.type, "prompt": q.prompt, "explanation": q.explanation,
                          "choices": [c.text for c in q.choices], "correct": correct})
    return {"title": quiz.title, "instructions": quiz.instructions, "questions": questions}


def own_quiz_or_404(quiz_id):
    """A quiz this teacher wrote, or a 404 page (teachers can't touch each other's quizzes)."""
    quiz = db.session.get(Quiz, quiz_id)
    if quiz is None or quiz.kind != "teacher" or quiz.created_by != current_user.id:
        abort(404)
    return quiz


# ------------------------------------------------------------------ teacher pages
@bp.route("/teach/quizzes")
@role_required("teacher")
def teacher_list():
    """The teacher's own quizzes, newest first."""
    quizzes = Quiz.query.filter_by(kind="teacher", created_by=current_user.id).order_by(Quiz.created_at.desc()).all()
    return render_template("quizzes/teacher_list.html", quizzes=quizzes)


@bp.route("/teach/quizzes/new", methods=["GET", "POST"])
@role_required("teacher")
def new():
    """Write a new quiz. If the form has mistakes, show it again with the teacher's work kept."""
    if request.method == "POST":
        data, errors = parse_quiz_form(request.form)
        if not errors:
            quiz = Quiz(kind="teacher", created_by=current_user.id, title=data["title"])
            db.session.add(quiz)
            save_quiz(quiz, data)
            flash("Quiz saved. Now assign it to a class.", "success")
            return redirect(url_for("quizzes.assign", quiz_id=quiz.id))
        return render_template("quizzes/edit.html", data=data, errors=errors, quiz=None)
    return render_template("quizzes/edit.html", data=None, errors=[], quiz=None)


@bp.route("/teach/quizzes/<int:quiz_id>/edit", methods=["GET", "POST"])
@role_required("teacher")
def edit(quiz_id):
    """Change a quiz's questions."""
    quiz = own_quiz_or_404(quiz_id)
    # Changing questions after pupils have answered would make their saved results wrong.
    if quiz.attempts:
        flash("This quiz already has answers; duplicate it to change questions.", "error")
        return redirect(url_for("quizzes.teacher_list"))
    if request.method == "POST":
        data, errors = parse_quiz_form(request.form)
        if not errors:
            save_quiz(quiz, data)
            flash("Quiz updated.", "success")
            return redirect(url_for("quizzes.teacher_list"))
        return render_template("quizzes/edit.html", data=data, errors=errors, quiz=quiz)
    return render_template("quizzes/edit.html", data=quiz_to_form_data(quiz), errors=[], quiz=quiz)


@bp.route("/teach/quizzes/<int:quiz_id>/duplicate", methods=["POST"])
@role_required("teacher")
def duplicate(quiz_id):
    """Copy a quiz, so a quiz that already has answers can be changed as a new one."""
    original = own_quiz_or_404(quiz_id)
    data = quiz_to_form_data(original)
    data["title"] = f"{original.title} (copy)"
    copy = Quiz(kind="teacher", created_by=current_user.id, title=data["title"])
    db.session.add(copy)
    save_quiz(copy, data)
    flash("Copy created. You can edit it now.", "success")
    return redirect(url_for("quizzes.edit", quiz_id=copy.id))


@bp.route("/teach/quizzes/<int:quiz_id>/delete", methods=["POST"])
@role_required("teacher")
def delete(quiz_id):
    """Delete a quiz, with its questions, assignments and pupils' attempts."""
    quiz = own_quiz_or_404(quiz_id)
    db.session.delete(quiz)
    db.session.commit()
    flash("Quiz deleted.", "success")
    return redirect(url_for("quizzes.teacher_list"))


@bp.route("/teach/quizzes/<int:quiz_id>/assign", methods=["GET", "POST"])
@role_required("teacher")
def assign(quiz_id):
    """Give a quiz to one of the teacher's classes, with an optional due date."""
    quiz = own_quiz_or_404(quiz_id)
    classes = SchoolClass.query.filter_by(teacher_id=current_user.id).order_by(SchoolClass.name).all()
    if request.method == "POST":
        # Only accept one of this teacher's own classes, whatever id the form sends.
        school_class = next((c for c in classes if str(c.id) == request.form.get("class_id")), None)
        if school_class is None:
            flash("Choose one of your classes.", "error")
        else:
            due = request.form.get("due_date", "").strip()
            try:
                due_date = date.fromisoformat(due) if due else None
            except ValueError:
                due_date = None  # a date that can't be read is treated as no due date
            assignment = QuizAssignment.query.filter_by(quiz_id=quiz.id, class_id=school_class.id).first()
            # Assigning again to the same class just updates the due date.
            if assignment is None:
                assignment = QuizAssignment(quiz_id=quiz.id, class_id=school_class.id)
                db.session.add(assignment)
            assignment.due_date = due_date
            quiz.allow_retake = bool(request.form.get("allow_retake"))
            db.session.commit()
            flash(f"Assigned to {school_class.name}.", "success")
            return redirect(url_for("quizzes.teacher_list"))
    return render_template("quizzes/assign.html", quiz=quiz, classes=classes)


# ------------------------------------------------------------------ pupil pages
def assigned_quiz_or_404(quiz_id):
    """A teacher quiz assigned to this pupil's class, or a 404 page."""
    quiz = db.session.get(Quiz, quiz_id)
    if quiz is None or quiz.kind != "teacher":
        abort(404)
    assignment = QuizAssignment.query.filter_by(quiz_id=quiz.id, class_id=current_user.class_id).first()
    if assignment is None:
        abort(404)
    return quiz, assignment


@bp.route("/quizzes")
@role_required("pupil")
def pupil_list():
    """The quizzes the pupil's teacher has set them."""
    rows = pupil_assigned_quizzes(current_user)
    return render_template("quizzes/pupil_list.html", rows=rows, today=date.today())


@bp.route("/quizzes/<int:quiz_id>", methods=["GET", "POST"])
@role_required("pupil")
def take(quiz_id):
    """Answer a quiz, then see the result."""
    quiz, assignment = assigned_quiz_or_404(quiz_id)
    previous = best_attempt(current_user, quiz) if current_user.can_be_tracked else None
    if previous and not quiz.allow_retake:
        flash("You have already done this quiz. Here are your results.", "info")
        return redirect(url_for("quizzes.result", quiz_id=quiz.id, attempt_id=previous.id))

    if request.method == "POST":
        attempt = grade_attempt(current_user, quiz, parse_answers(request.form, quiz))
        if current_user.can_be_tracked:
            # Kept in the session for the result page, which shows the celebration pop-up.
            session["celebrate"] = celebration(check_badges(current_user))
            return redirect(url_for("quizzes.result", quiz_id=quiz.id, attempt_id=attempt.id))
        # Pupils without consent: nothing was saved, so show the result directly.
        return render_template("quizzes/result.html", quiz=quiz, attempt=attempt, best=attempt)
    return render_template("quizzes/take.html", quiz=quiz, assignment=assignment, today=date.today())


@bp.route("/quizzes/<int:quiz_id>/result/<int:attempt_id>")
@role_required("pupil")
def result(quiz_id, attempt_id):
    """A pupil's result for one attempt, with explanations for each question."""
    quiz, _ = assigned_quiz_or_404(quiz_id)
    attempt = db.session.get(QuizAttempt, attempt_id)
    # Pupils can only see their own attempts.
    if attempt is None or attempt.user_id != current_user.id or attempt.quiz_id != quiz.id:
        abort(404)
    return render_template("quizzes/result.html", quiz=quiz, attempt=attempt,
                           best=best_attempt(current_user, quiz), celebrate=session.pop("celebrate", None))
