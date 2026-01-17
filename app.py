# app.py
# Run:  pip install flask python-dateutil
# Then: python app.py
from jinja2 import DictLoader
from flask import Flask, request, render_template_string
from numerology_core import (
    numerology_report,
    mahadasha_antardasha_report,
)

app = Flask(__name__)

BASE_HTML = """
<!doctype html>
<html>
<head>
  <meta charset="utf-8">
  <title>Numerology Tools (Localhost)</title>
  <style>
    body { font-family: Arial, sans-serif; max-width: 980px; margin: 24px auto; padding: 0 16px; }
    .tabs a { margin-right: 12px; }
    .card { border: 1px solid #ddd; border-radius: 10px; padding: 16px; margin: 16px 0; }
    label { display:block; margin-top: 10px; }
    input, select { padding: 8px; width: 260px; }
    .row { display:flex; gap: 24px; flex-wrap: wrap; }
    table { border-collapse: collapse; width: 100%; }
    th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
    .grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; }
    .cell { border:1px solid #ddd; border-radius: 8px; padding: 10px; min-height: 44px; }
    .muted { color: #666; }
    .err { color: #b00020; white-space: pre-wrap; }
    .ok { color: #0a7a0a; }
    code { background:#f6f6f6; padding:2px 4px; border-radius:4px; }
  </style>
</head>
<body>
  <div class="tabs">
    <a href="/">Loshu + Numbers</a>
    <a href="/dasha">Mahadasha + Antardasha</a>
  </div>

  {% block body %}{% endblock %}
</body>
</html>
"""
app.jinja_loader = DictLoader({"base.html": BASE_HTML})


INDEX_HTML = """
{% extends "base.html" %}
{% block body %}
  <h2>Loshu Grid + Numerology</h2>
  <div class="card">
    <form method="post" action="/compute">
      <div class="row">
        <div>
          <label>Birth Day (1-31)</label>
          <input name="day" type="number" min="1" max="31" required>

          <label>Birth Month (1-12)</label>
          <input name="month" type="number" min="1" max="12" required>

          <label>Birth Year (e.g. 2000)</label>
          <input name="year" type="number" min="1" max="9999" required>

          <label>Gender</label>
          <select name="gender" required>
            <option value="male">male</option>
            <option value="female">female</option>
          </select>
        </div>

        <div>
          <label>Include Birth Time?</label>
          <select name="include_time">
            <option value="no">no</option>
            <option value="yes">yes</option>
          </select>

          <label>Birth Hour (0-23)</label>
          <input name="hour" type="number" min="0" max="23" value="0">

          <label>Birth Minute (0-59)</label>
          <input name="minute" type="number" min="0" max="59" value="0">

          <label>Include Lucky Day?</label>
          <select name="include_lucky">
            <option value="no">no</option>
            <option value="yes">yes</option>
          </select>

          <label>Personal Month (1-12)</label>
          <input name="personal_month" type="number" min="1" max="12" value="1">

          <label>Personal Day (1-31)</label>
          <input name="personal_day" type="number" min="1" max="31" value="1">
        </div>
      </div>

      <div style="margin-top:14px;">
        <button type="submit">Compute</button>
      </div>
    </form>
  </div>

  {% if error %}
    <div class="card err">{{ error }}</div>
  {% endif %}

  {% if result %}
    <div class="card">
      <h3>Results</h3>
      <div><b>Mulank:</b> {{ result.mulank }}</div>
      <div><b>Bhagyank:</b> {{ result.bhagyank }}</div>
      <div><b>Kua:</b> {{ result.kua }}</div>

      {% if result.hora is not none %}
        <div><b>Hora:</b> {{ result.hora }}</div>
        <div><b>Navansh:</b> {{ result.navansh }}</div>
      {% endif %}

      <div style="margin-top:10px;">
        <b>Masculine numbers present:</b> {{ result.masculine }}
        <br>
        <b>Feminine numbers present:</b> {{ result.feminine }}
      </div>

      <div style="margin-top:10px;">
        <b>Challenge numbers:</b> {{ result.challenge_numbers }}
      </div>

      <div style="margin-top:10px;">
        <b>DD(Self):</b> {{ result.self_family_society[0] }} |
        <b>MM(Family):</b> {{ result.self_family_society[1] }} |
        <b>Society(Year):</b> {{ result.self_family_society[2] }}
      </div>

      <div style="margin-top:10px;">
        <b>Personal Year (PY):</b> {{ result.personal_year }}
      </div>

      <div style="margin-top:10px;">
        <b>Missing numbers in Loshu:</b> {{ result.missing_numbers }}
      </div>

      {% if result.lucky_day is not none %}
        <div style="margin-top:10px;">
          <b>Lucky day number:</b> {{ result.lucky_day }}
        </div>
      {% endif %}
    </div>

    <div class="card">
      <h3>Loshu Grid</h3>
      <div class="grid">
        {% for r in range(3) %}
          {% for c in range(3) %}
            <div class="cell">
              <div class="muted">Cell ({{r}},{{c}})</div>
              <div>{{ result.loshu_pretty[r][c] }}</div>
            </div>
          {% endfor %}
        {% endfor %}
      </div>
      <p class="muted" style="margin-top:10px;">
        Mapping used: 4-9-2 / 3-5-7 / 8-1-6
      </p>
    </div>
  {% endif %}
{% endblock %}
"""

DASHA_HTML = """
{% extends "base.html" %}
{% block body %}
  <h2>Mahadasha + Antardasha</h2>
  <div class="card">
    <form method="post" action="/dasha">
      <label>Birth Day (1-31)</label>
      <input name="day" type="number" min="1" max="31" required>

      <label>Birth Month (1-12)</label>
      <input name="month" type="number" min="1" max="12" required>

      <label>Birth Year (e.g. 2000)</label>
      <input name="year" type="number" min="1" max="9999" required>

      <div style="margin-top:14px;">
        <button type="submit">Compute</button>
      </div>
    </form>
  </div>

  {% if error %}
    <div class="card err">{{ error }}</div>
  {% endif %}

  {% if result %}
    <div class="card">
      <h3>Current Mahadasha</h3>
      <div><b>Date of Birth:</b> {{ result.birth_date }}</div>
      <div><b>Mulank:</b> {{ result.mulank }} ({{ result.mulank_planet }})</div>
      <div><b>Today:</b> {{ result.today }}</div>
      <hr>
      <div class="ok"><b>{{ result.current_md_planet }}</b></div>
      <div><b>Period:</b> {{ result.current_md_start }} to {{ result.current_md_end }}</div>
    </div>

    <div class="card">
      <h3>Antardashas (within current Mahadasha)</h3>
      <table>
        <thead>
          <tr>
            <th>Antardasha</th>
            <th>Start</th>
            <th>End</th>
            <th>Status</th>
          </tr>
        </thead>
        <tbody>
          {% for row in result.antardashas %}
            <tr>
              <td>{{ row.name }}</td>
              <td>{{ row.start }}</td>
              <td>{{ row.end }}</td>
              <td>{{ row.status }}</td>
            </tr>
          {% endfor %}
        </tbody>
      </table>
    </div>
  {% endif %}
{% endblock %}
"""

# Jinja base template registration
app.jinja_loader.mapping = {"base.html": BASE_HTML}


@app.get("/")
def index():
    return render_template_string(INDEX_HTML, error=None, result=None)


@app.post("/compute")
def compute():
    try:
        day = int(request.form["day"])
        month = int(request.form["month"])
        year = int(request.form["year"])
        gender = request.form["gender"].strip().lower()

        include_time = request.form.get("include_time", "no") == "yes"
        include_lucky = request.form.get("include_lucky", "no") == "yes"

        hour = int(request.form.get("hour", 0))
        minute = int(request.form.get("minute", 0))

        personal_month = int(request.form.get("personal_month", 1))
        personal_day = int(request.form.get("personal_day", 1))

        result = numerology_report(
            day=day,
            month=month,
            year=year,
            gender=gender,
            include_time=include_time,
            hour=hour,
            minute=minute,
            include_lucky=include_lucky,
            personal_month=personal_month,
            personal_day=personal_day,
        )
        return render_template_string(INDEX_HTML, error=None, result=result)

    except Exception as e:
        return render_template_string(INDEX_HTML, error=str(e), result=None), 400


@app.get("/dasha")
def dasha_get():
    return render_template_string(DASHA_HTML, error=None, result=None)


@app.post("/dasha")
def dasha_post():
    try:
        day = int(request.form["day"])
        month = int(request.form["month"])
        year = int(request.form["year"])
        result = mahadasha_antardasha_report(day, month, year)
        return render_template_string(DASHA_HTML, error=None, result=result)
    except Exception as e:
        return render_template_string(DASHA_HTML, error=str(e), result=None), 400


if __name__ == "__main__":
    # Localhost server
    app.run(host="0.0.0.0", port=5000, debug=True)
