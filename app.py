import math
import os
from pathlib import Path
import joblib
import pandas as pd
from flask import Flask, render_template_string, request

app = Flask(__name__)
model = joblib.load(Path(__file__).with_name('Decision_Tree.pkl'))
YES_NO = [(0, 'No'), (1, 'Yes')]
PROGRAMS = [(i, f'Program {i}') for i in range(8)]
GROUPS = {
 'Student profile': {
 'first_generation': ('First-generation student', YES_NO),
 'scholarship': ('Has a scholarship', YES_NO),
 'program': ('Program', PROGRAMS),
 'high_school_gpa': ('High school GPA (0–4)',0,4,.01,3.0),
 'admission_score': ('Admission score (0–100)',0,100,.1,72),
 'tuition_debt': ('Has tuition debt',YES_NO)},
 'Habits and wellbeing': {
 'attendance_pct': ('Attendance (%)',0,100,.1,80),
 'study_hours_week': ('Study hours per week',0,80,.1,10),
 'part_time_job_hours': ('Job hours per week',0,80,.5,10),
 'lms_logins_week': ('LMS logins per week',0,100,.1,7),
 'stress_index': ('Stress index (1–10)',1,10,.1,5)},
 'Academic results': {
 'sem1_gpa': ('Semester 1 GPA (0–4)',0,4,.01,2.6),
 'sem1_credits_passed_pct': ('Semester 1 credits passed (%)',0,100,.1,80),
 'sem2_gpa': ('Semester 2 GPA (0–4)',0,4,.01,2.6),
 'final_gpa': ('Final GPA (0–4)',0,4,.01,2.6)}}
PAGE = '''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>EduInsight | Retention Analytics</title>
<style>
:root{--navy:#111c35;--blue:#4f46e5;--ink:#18243b;--muted:#64748b;--line:#e2e8f0;--bg:#f3f6fc}*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:14px/1.6 system-ui,sans-serif}a{color:inherit;text-decoration:none}nav{position:fixed;inset:0 auto 0 0;width:230px;background:var(--navy);color:#cbd5e1;padding:30px 20px;display:flex;flex-direction:column;gap:12px}.brand{font-size:25px;font-weight:800;color:white;letter-spacing:-1px}.brand span{color:#a5b4fc}.navlabel{font-size:11px;letter-spacing:2px;margin-top:32px;color:#94a3b8}nav a{padding:12px;border-radius:9px}nav a:hover,nav a.active{background:#29365a;color:white}.navfoot{margin-top:auto;font-size:12px;color:#94a3b8}.shell{margin-left:230px;padding:28px 36px;max-width:1800px}.top{display:flex;justify-content:space-between;align-items:center;margin-bottom:24px;color:var(--muted)}.pill{border:1px solid #c7d2fe;background:#eef2ff;color:#4338ca;border-radius:30px;padding:5px 12px;font-size:12px;font-weight:700}.hero{background:linear-gradient(115deg,#18264a,#3730a3);color:white;border-radius:20px;padding:32px;margin-bottom:24px}.hero small{letter-spacing:2px;color:#c7d2fe}.hero h1{font-size:clamp(25px,3vw,38px);line-height:1.2;margin:10px 0}.hero p{color:#dbeafe;margin:0}.stats{display:grid;grid-template-columns:repeat(3,1fr);gap:16px;margin-bottom:24px}.stat,.panel{background:white;border:1px solid var(--line);border-radius:16px;box-shadow:0 5px 20px #17255408}.stat{padding:18px 22px}.stat strong{display:block;font-size:22px}.muted{color:var(--muted);font-size:13px}.layout{display:grid;grid-template-columns:minmax(0,1fr) 300px;gap:22px;align-items:start}.panel{padding:24px;margin-bottom:18px}h2{font-size:19px;margin:0 0 4px}fieldset{border:0;padding:0;margin:0;min-width:0}legend{font-weight:750;font-size:17px;margin-bottom:18px;padding:0}.num{display:inline-grid;place-items:center;background:#eef2ff;color:var(--blue);border-radius:8px;width:32px;height:32px;margin-right:8px}.grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px}label{font-weight:600;font-size:13px;display:flex;flex-direction:column;gap:7px}input,select{width:100%;height:45px;border:1px solid #dbe2ed;border-radius:9px;padding:0 12px;background:#f8fafc;color:var(--ink);font:inherit}input:focus,select:focus{outline:2px solid #818cf8;outline-offset:1px}button,.btn{font:inherit;font-weight:700;border-radius:10px;padding:13px 18px;cursor:pointer;border:1px solid var(--line);background:white;color:var(--ink);text-align:center}button:hover,.btn:hover{filter:brightness(.96)}.primary{background:var(--blue);color:white;border:0;flex:1}.actions{display:flex;gap:10px;flex-wrap:wrap}.result{position:sticky;top:24px;text-align:center}.ring{--tone:#64748b;--pct:0%;width:150px;height:150px;margin:26px auto;display:grid;place-items:center;border-radius:50%;background:conic-gradient(var(--tone) var(--pct),#e2e8f0 0)}.ring div{width:126px;height:126px;border-radius:50%;background:white;display:grid;place-content:center;font-size:29px;font-weight:800;line-height:1.2}.ring small{font-size:11px;font-weight:500;color:var(--muted)}.risk{--tone:#dc2626}.safe{--tone:#059669}.status{font-size:21px;font-weight:800;color:var(--tone,#334155)}.note{background:#f8fafc;border-radius:10px;padding:14px;text-align:left;font-size:12px;color:var(--muted);margin-top:20px}.error{color:#b91c1c}.footer{color:var(--muted);font-size:12px;margin:20px 0}html{scroll-behavior:smooth}@media(max-width:1100px){.layout{grid-template-columns:1fr}.result{position:static}}@media(max-width:760px){nav{position:static;width:auto;padding:15px 20px}nav a,nav .navlabel,.navfoot{display:none}.shell{margin:0;padding:18px}.stats{grid-template-columns:1fr}.grid{grid-template-columns:1fr}.hero{padding:24px}.top{gap:10px}.panel{padding:18px}}@media(prefers-reduced-motion:no-preference){button,input,select{transition:background .2s,outline .2s}.panel{animation:appear .35s ease-out}@keyframes appear{from{opacity:.5;transform:translateY(5px)}to{opacity:1;transform:translateY(0)}}}
</style></head><body><nav><div class="brand">Edu<span>Insight.</span></div><div class="muted">Student success analytics</div><div class="navlabel">WORKSPACE</div><a class="active" href="#overview">▦ &nbsp; Overview</a><a href="#assessment">☷ &nbsp; Assessment</a><a href="#result">◉ &nbsp; Prediction result</a><div class="navfoot">MACHINE LEARNING PROJECT<br>Decision Tree Classifier</div></nav>
<div class="shell" id="overview"><div class="top"><span>Workspace / Retention analysis</span><span class="pill">Decision Tree · ML</span></div><header class="hero"><small>STUDENT SUCCESS INTELLIGENCE</small><h1>Student Retention Predictor</h1><p>Explore student information and identify potential dropout risk to guide supportive interventions.</p></header>
<div class="stats"><div class="stat"><span class="muted">Input features</span><strong>15</strong></div><div class="stat"><span class="muted">Model architecture</span><strong>Decision Tree</strong></div><div class="stat"><span class="muted">Prediction type</span><strong>Binary classification</strong></div></div>
<div class="layout"><form id="assessment" method="post" action="/#result">{% for title, fields in groups.items() %}<section class="panel"><fieldset><legend><span class="num">{{ loop.index }}</span>{{ title }}</legend><div class="grid">{% for name,f in fields.items() %}<label>{{ f[0] }}{% if f|length == 2 %}<select name="{{ name }}" data-sample="{{ f[1][0][0] }}">{% for value,text in f[1] %}<option value="{{ value }}" {% if values.get(name) == value|string %}selected{% endif %}>{{ text }}</option>{% endfor %}</select>{% else %}<input type="number" name="{{ name }}" min="{{ f[1] }}" max="{{ f[2] }}" step="any" required data-sample="{{ f[4] }}" value="{{ values.get(name,'') }}" placeholder="e.g. {{ f[4] }}">{% endif %}</label>{% endfor %}</div></fieldset></section>{% endfor %}<div class="actions"><button class="primary" type="submit">Analyze dropout risk →</button><button type="button" onclick="document.querySelectorAll('[data-sample]').forEach(el=>el.value=el.dataset.sample)">Sample data</button><a class="btn" href="/">Reset</a></div></form>
<aside id="result" aria-live="polite" class="panel result"><h2>Prediction overview</h2><div class="muted">Model assessment</div><div class="ring {{ 'risk' if result == 1 else 'safe' if result == 0 else '' }}" style="--pct:{{ probability if probability is not none else 0 }}%"><div>{{ ('%.1f'|format(probability)) ~ '%' if probability is not none else '—' }}<small>Dropout probability</small></div></div>{% if error %}<div class="status error">Assessment unavailable</div><p>{{ error }}</p>{% elif result == 1 %}<div class="status risk">At risk of dropout</div><p>Consider offering academic or personal support.</p>{% elif result == 0 %}<div class="status safe">Likely to continue</div><p>The model does not flag this student as at risk.</p>{% else %}<div class="status">Awaiting assessment</div><p class="muted">Complete the form to generate a prediction.</p>{% endif %}<div class="note"><strong>Responsible AI</strong><br>Model probabilities may be uncalibrated. Use this educational prototype for support, not automated admission, grading or disciplinary decisions.</div></aside></div><div class="footer">EduInsight • Machine Learning &amp; Student Analytics</div></div></body></html>'''

def read_inputs(form):
    row = {}
    for fields in GROUPS.values():
        for name, spec in fields.items():
            value = float(form[name])
            valid = math.isfinite(value) and (value in [v for v, _ in spec[1]] if len(spec)==2 else spec[1]<=value<=spec[2])
            if not valid:
                raise ValueError(name)
            row[name] = value
    return pd.DataFrame([row])[list(model.feature_names_in_)]

@app.route('/', methods=['GET','POST'])
def home():
    result = probability = error = None
    if request.method == 'POST':
        try:
            data = read_inputs(request.form)
            result = int(model.predict(data)[0])
            if result not in (0,1):
                raise ValueError('Unexpected class')
            if hasattr(model,'predict_proba') and 1 in model.classes_:
                probability = float(model.predict_proba(data)[0][list(model.classes_).index(1)] * 100)
        except (KeyError, ValueError, AttributeError, TypeError):
            result = probability = None
            error = 'Check the input ranges and model feature configuration.'
    return render_template_string(PAGE,groups=GROUPS,values=request.form,result=result,probability=probability,error=error)

if __name__ == '__main__':
    app.run(host="127.0.0.1", port=5002, debug=True)