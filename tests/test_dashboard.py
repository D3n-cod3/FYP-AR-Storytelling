from tests.test_reports import scenario  # noqa: F401  (re-use the same test data)


def test_dashboard_shows_summary_and_pupils(client, scenario, login):
    login(client, scenario["teacher"])
    r = client.get(f"/dashboard/{scenario['class'].id}")
    assert r.status_code == 200
    assert b"Ana" in r.data and b"75.0" in r.data
    assert b'id="chart-data"' in r.data


def test_teacher_home_redirects_to_dashboard(client, scenario, login):
    login(client, scenario["teacher"])
    r = client.get("/teacher")
    assert r.headers["Location"].endswith(f"/dashboard/{scenario['class'].id}")


def test_teacher_home_without_class_goes_to_classes(client, make_teacher, login):
    login(client, make_teacher())
    assert client.get("/teacher").headers["Location"].endswith("/classes")


def test_dashboard_other_teacher_404(client, scenario, make_teacher, login):
    login(client, make_teacher())
    cid = scenario["class"].id
    assert client.get(f"/dashboard/{cid}").status_code == 404
    assert client.get(f"/dashboard/{cid}/export/pupils.csv").status_code == 404
    assert client.get(f"/dashboard/{cid}/pupil/{scenario['p1'].id}").status_code == 404


def test_pupil_cannot_see_dashboard(client, scenario, login):
    login(client, scenario["p1"])
    assert client.get(f"/dashboard/{scenario['class'].id}").status_code == 403


def test_individual_pupil_report(client, scenario, login):
    login(client, scenario["teacher"])
    r = client.get(f"/dashboard/{scenario['class'].id}/pupil/{scenario['p1'].id}")
    assert r.status_code == 200 and b"Ana" in r.data and b"Culture quiz" in r.data and b"tapai" in r.data


def test_pupil_report_wrong_class_404(client, scenario, make_class, make_pupil, login):
    other = make_pupil(make_class(scenario["teacher"]))
    login(client, scenario["teacher"])
    assert client.get(f"/dashboard/{scenario['class'].id}/pupil/{other.id}").status_code == 404


def test_quiz_report_page(client, scenario, login):
    login(client, scenario["teacher"])
    r = client.get(f"/dashboard/{scenario['class'].id}/quiz/{scenario['quiz'].id}")
    assert r.status_code == 200 and b"Question 2" in r.data


def test_csv_export_default_anonymised(client, scenario, login):
    login(client, scenario["teacher"])
    r = client.get(f"/dashboard/{scenario['class'].id}/export/pupils.csv")
    assert r.status_code == 200 and r.mimetype == "text/csv"
    assert b"Ana" not in r.data and b"P01" in r.data


def test_csv_export_with_names_when_asked(client, scenario, login):
    login(client, scenario["teacher"])
    r = client.get(f"/dashboard/{scenario['class'].id}/export/pupils.csv?anonymise=0")
    assert b"Ana" in r.data


def test_quiz_csv_export(client, scenario, login):
    login(client, scenario["teacher"])
    r = client.get(f"/dashboard/{scenario['class'].id}/export/quiz-{scenario['quiz'].id}.csv")
    assert r.status_code == 200 and b"Ana" not in r.data and b"best_score" in r.data
