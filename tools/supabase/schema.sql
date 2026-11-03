-- Susuyan schema for Supabase (PostgreSQL), generated from susuyan/models.py

CREATE TABLE badges (
	id SERIAL NOT NULL, 
	slug VARCHAR(40) NOT NULL, 
	name VARCHAR(60) NOT NULL, 
	description VARCHAR(200) NOT NULL, 
	icon VARCHAR(60) NOT NULL, 
	position INTEGER NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (slug)
);

CREATE TABLE stories (
	id SERIAL NOT NULL, 
	slug VARCHAR(40) NOT NULL, 
	title_en VARCHAR(120) NOT NULL, 
	title_ms VARCHAR(120) NOT NULL, 
	title_kd VARCHAR(120) NOT NULL, 
	summary_en TEXT, 
	summary_ms TEXT, 
	cover VARCHAR(200), 
	page_count INTEGER NOT NULL, 
	position INTEGER NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (slug)
);

CREATE TABLE users (
	id SERIAL NOT NULL, 
	role VARCHAR(10) NOT NULL, 
	display_name VARCHAR(60) NOT NULL, 
	username VARCHAR(20) NOT NULL, 
	email VARCHAR(120), 
	password_hash VARCHAR(255) NOT NULL, 
	avatar VARCHAR(10) NOT NULL, 
	class_id INTEGER, 
	consent_status VARCHAR(10), 
	reader_lang VARCHAR(2) NOT NULL, 
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	last_active_at TIMESTAMP WITHOUT TIME ZONE, 
	PRIMARY KEY (id), 
	UNIQUE (username), 
	UNIQUE (email)
);

CREATE TABLE classes (
	id SERIAL NOT NULL, 
	name VARCHAR(60) NOT NULL, 
	join_code VARCHAR(6) NOT NULL, 
	teacher_id INTEGER NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (join_code), 
	FOREIGN KEY(teacher_id) REFERENCES users (id)
);

CREATE TABLE feedback (
	id SERIAL NOT NULL, 
	user_id INTEGER NOT NULL, 
	type VARCHAR(12) NOT NULL, 
	rating INTEGER, 
	message TEXT, 
	story_id INTEGER, 
	page_number INTEGER, 
	status VARCHAR(10) NOT NULL, 
	response TEXT, 
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(user_id) REFERENCES users (id) ON DELETE CASCADE, 
	FOREIGN KEY(story_id) REFERENCES stories (id)
);

CREATE TABLE pages (
	id SERIAL NOT NULL, 
	story_id INTEGER NOT NULL, 
	number INTEGER NOT NULL, 
	image VARCHAR(200), 
	text_en TEXT NOT NULL, 
	text_ms TEXT NOT NULL, 
	text_kd TEXT NOT NULL, 
	ar_scene VARCHAR(60), 
	PRIMARY KEY (id), 
	UNIQUE (story_id, number), 
	FOREIGN KEY(story_id) REFERENCES stories (id)
);

CREATE TABLE quizzes (
	id SERIAL NOT NULL, 
	kind VARCHAR(10) NOT NULL, 
	title VARCHAR(120) NOT NULL, 
	instructions TEXT, 
	story_id INTEGER, 
	after_page INTEGER, 
	created_by INTEGER, 
	allow_retake BOOLEAN NOT NULL, 
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(story_id) REFERENCES stories (id), 
	FOREIGN KEY(created_by) REFERENCES users (id)
);

CREATE TABLE reading_progress (
	user_id INTEGER NOT NULL, 
	story_id INTEGER NOT NULL, 
	furthest_page INTEGER NOT NULL, 
	checkpoints_passed VARCHAR(100) NOT NULL, 
	completed_at TIMESTAMP WITHOUT TIME ZONE, 
	last_read_at TIMESTAMP WITHOUT TIME ZONE, 
	PRIMARY KEY (user_id, story_id), 
	FOREIGN KEY(user_id) REFERENCES users (id) ON DELETE CASCADE, 
	FOREIGN KEY(story_id) REFERENCES stories (id)
);

CREATE TABLE sus_responses (
	id SERIAL NOT NULL, 
	user_id INTEGER NOT NULL, 
	audience VARCHAR(10) NOT NULL, 
	answers VARCHAR(30) NOT NULL, 
	score FLOAT NOT NULL, 
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(user_id) REFERENCES users (id) ON DELETE CASCADE
);

CREATE TABLE terms (
	id SERIAL NOT NULL, 
	slug VARCHAR(40) NOT NULL, 
	word VARCHAR(60) NOT NULL, 
	pronunciation VARCHAR(80), 
	meaning_en TEXT, 
	meaning_ms TEXT, 
	explanation TEXT, 
	category VARCHAR(20) NOT NULL, 
	image VARCHAR(200), 
	audio VARCHAR(200), 
	story_id INTEGER, 
	page_number INTEGER, 
	PRIMARY KEY (id), 
	UNIQUE (slug), 
	FOREIGN KEY(story_id) REFERENCES stories (id)
);

CREATE TABLE user_badges (
	user_id INTEGER NOT NULL, 
	badge_id INTEGER NOT NULL, 
	earned_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	PRIMARY KEY (user_id, badge_id), 
	FOREIGN KEY(user_id) REFERENCES users (id) ON DELETE CASCADE, 
	FOREIGN KEY(badge_id) REFERENCES badges (id)
);

CREATE TABLE audio_tracks (
	id SERIAL NOT NULL, 
	page_id INTEGER NOT NULL, 
	language VARCHAR(2) NOT NULL, 
	file_path VARCHAR(200) NOT NULL, 
	audio BYTEA NOT NULL, 
	uploaded_by INTEGER, 
	uploaded_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (page_id, language), 
	FOREIGN KEY(page_id) REFERENCES pages (id), 
	FOREIGN KEY(uploaded_by) REFERENCES users (id) ON DELETE SET NULL
);

CREATE TABLE collected_terms (
	user_id INTEGER NOT NULL, 
	term_id INTEGER NOT NULL, 
	collected_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	PRIMARY KEY (user_id, term_id), 
	FOREIGN KEY(user_id) REFERENCES users (id) ON DELETE CASCADE, 
	FOREIGN KEY(term_id) REFERENCES terms (id)
);

CREATE TABLE page_terms (
	page_id INTEGER NOT NULL, 
	term_id INTEGER NOT NULL, 
	PRIMARY KEY (page_id, term_id), 
	FOREIGN KEY(page_id) REFERENCES pages (id), 
	FOREIGN KEY(term_id) REFERENCES terms (id)
);

CREATE TABLE questions (
	id SERIAL NOT NULL, 
	quiz_id INTEGER NOT NULL, 
	external_id VARCHAR(40), 
	type VARCHAR(10) NOT NULL, 
	prompt TEXT NOT NULL, 
	prompt_ms TEXT, 
	explanation TEXT, 
	explanation_ms TEXT, 
	position INTEGER NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(quiz_id) REFERENCES quizzes (id), 
	UNIQUE (external_id)
);

CREATE TABLE quiz_assignments (
	id SERIAL NOT NULL, 
	quiz_id INTEGER NOT NULL, 
	class_id INTEGER NOT NULL, 
	due_date DATE, 
	assigned_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (quiz_id, class_id), 
	FOREIGN KEY(quiz_id) REFERENCES quizzes (id), 
	FOREIGN KEY(class_id) REFERENCES classes (id) ON DELETE CASCADE
);

CREATE TABLE quiz_attempts (
	id SERIAL NOT NULL, 
	quiz_id INTEGER NOT NULL, 
	user_id INTEGER NOT NULL, 
	score INTEGER NOT NULL, 
	max_score INTEGER NOT NULL, 
	stars INTEGER NOT NULL, 
	started_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	finished_at TIMESTAMP WITHOUT TIME ZONE, 
	PRIMARY KEY (id), 
	FOREIGN KEY(quiz_id) REFERENCES quizzes (id), 
	FOREIGN KEY(user_id) REFERENCES users (id) ON DELETE CASCADE
);

CREATE TABLE choices (
	id SERIAL NOT NULL, 
	question_id INTEGER NOT NULL, 
	text VARCHAR(200) NOT NULL, 
	text_ms VARCHAR(200), 
	is_correct BOOLEAN NOT NULL, 
	position INTEGER NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(question_id) REFERENCES questions (id)
);

CREATE TABLE attempt_answers (
	id SERIAL NOT NULL, 
	attempt_id INTEGER NOT NULL, 
	question_id INTEGER NOT NULL, 
	choice_id INTEGER, 
	is_correct BOOLEAN NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(attempt_id) REFERENCES quiz_attempts (id) ON DELETE CASCADE, 
	FOREIGN KEY(question_id) REFERENCES questions (id), 
	FOREIGN KEY(choice_id) REFERENCES choices (id)
);

-- users.class_id -> classes.id is a circular link (classes.teacher_id -> users.id), so it is added last
ALTER TABLE users ADD CONSTRAINT users_class_id_fkey FOREIGN KEY (class_id) REFERENCES classes (id) ON DELETE CASCADE;

-- Row Level Security on, with no policies: the public Supabase API cannot read or change these tables.
-- The website connects directly to Postgres as the database owner, which is not affected.
ALTER TABLE public."badges" ENABLE ROW LEVEL SECURITY;

ALTER TABLE public."stories" ENABLE ROW LEVEL SECURITY;

ALTER TABLE public."users" ENABLE ROW LEVEL SECURITY;

ALTER TABLE public."classes" ENABLE ROW LEVEL SECURITY;

ALTER TABLE public."feedback" ENABLE ROW LEVEL SECURITY;

ALTER TABLE public."pages" ENABLE ROW LEVEL SECURITY;

ALTER TABLE public."quizzes" ENABLE ROW LEVEL SECURITY;

ALTER TABLE public."reading_progress" ENABLE ROW LEVEL SECURITY;

ALTER TABLE public."sus_responses" ENABLE ROW LEVEL SECURITY;

ALTER TABLE public."terms" ENABLE ROW LEVEL SECURITY;

ALTER TABLE public."user_badges" ENABLE ROW LEVEL SECURITY;

ALTER TABLE public."audio_tracks" ENABLE ROW LEVEL SECURITY;

ALTER TABLE public."collected_terms" ENABLE ROW LEVEL SECURITY;

ALTER TABLE public."page_terms" ENABLE ROW LEVEL SECURITY;

ALTER TABLE public."questions" ENABLE ROW LEVEL SECURITY;

ALTER TABLE public."quiz_assignments" ENABLE ROW LEVEL SECURITY;

ALTER TABLE public."quiz_attempts" ENABLE ROW LEVEL SECURITY;

ALTER TABLE public."choices" ENABLE ROW LEVEL SECURITY;

ALTER TABLE public."attempt_answers" ENABLE ROW LEVEL SECURITY;
