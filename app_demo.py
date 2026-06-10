import os
import random
from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from agent_demo import get_agent
from sheets_demo import get_calendar

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "tekydoct-demo-secret-2025")

# ── Demo flag injected into every template ──────────────────────────────────
@app.context_processor
def inject_demo():
    return dict(demo_mode=True)

# ── Dashboard ────────────────────────────────────────────────────────────────
@app.route("/")
def dashboard():
    cal = get_calendar()
    items = cal.get_all_items()
    summary = cal.get_calendar_summary()
    return render_template("dashboard.html", items=items[:5], summary=summary)

# ── Generate ─────────────────────────────────────────────────────────────────
@app.route("/generate", methods=["GET", "POST"])
def generate():
    agent = get_agent()
    if request.method == "POST":
        topic   = request.form.get("topic", "").strip()
        fmt     = request.form.get("format", "LinkedIn Post (Short)")
        platform = request.form.get("platform", "LinkedIn")
        if not topic:
            flash("Please enter a topic.", "error")
            return redirect(url_for("generate"))
        content = agent.generate_content(topic, fmt, platform)
        cal = get_calendar()
        item_id = cal.add_item(topic, fmt, platform, content)
        session["draft"] = {
            "id": item_id, "topic": topic, "format": fmt,
            "platform": platform, "content": content
        }
        return redirect(url_for("review"))
    topics = agent.suggest_topics()
    return render_template("generate.html", suggested_topics=topics)

# ── Review ────────────────────────────────────────────────────────────────────
@app.route("/review")
def review():
    draft = session.get("draft")
    if not draft:
        return redirect(url_for("generate"))
    return render_template("review.html", draft=draft)

# ── Approve ───────────────────────────────────────────────────────────────────
@app.route("/approve/<item_id>", methods=["POST"])
def approve_item(item_id):
    action  = request.form.get("action")
    cal     = get_calendar()
    if action == "approve":
        edited = request.form.get("content", "").strip()
        if edited:
            cal.update_content(item_id, edited)
        cal.update_status(item_id, "approved")
        flash("Content approved!", "success")
        return redirect(url_for("approve_queue"))
    elif action == "reject":
        cal.update_status(item_id, "rejected")
        flash("Content rejected.", "error")
        return redirect(url_for("approve_queue"))
    elif action == "regenerate":
        return redirect(url_for("regenerate_item", item_id=item_id))
    return redirect(url_for("approve_queue"))

# ── Regenerate ────────────────────────────────────────────────────────────────
@app.route("/regenerate/<item_id>", methods=["POST"])
def regenerate_item(item_id):
    cal    = get_calendar()
    items  = cal.get_all_items()
    item   = next((i for i in items if i["id"] == item_id), None)
    if not item:
        flash("Item not found.", "error")
        return redirect(url_for("approve_queue"))
    feedback = request.form.get("feedback", "")
    agent    = get_agent()
    new_content = agent.regenerate_content(
        item["topic"], item["format"], item["platform"],
        item["content"], feedback
    )
    cal.update_content(item_id, new_content)
    cal.update_status(item_id, "drafted")
    session["draft"] = {
        "id": item_id,
        "topic": item["topic"],
        "format": item["format"],
        "platform": item["platform"],
        "content": new_content
    }
    return redirect(url_for("review"))

# ── Approve queue ─────────────────────────────────────────────────────────────
@app.route("/approve")
def approve_queue():
    cal   = get_calendar()
    items = cal.get_pending_approval()
    return render_template("approve.html", items=items)

# ── Calendar ──────────────────────────────────────────────────────────────────
@app.route("/calendar")
def calendar_view():
    cal      = get_calendar()
    items    = cal.get_all_items()
    summary  = cal.get_calendar_summary()
    return render_template("calendar.html", items=items, summary=summary)

@app.route("/calendar/<item_id>/status", methods=["POST"])
def update_calendar_status(item_id):
    new_status = request.form.get("status")
    cal = get_calendar()
    cal.update_status(item_id, new_status)
    if new_status == "scheduled":
        date = request.form.get("scheduled_date", "")
        if date:
            cal.set_scheduled_date(item_id, date)
    flash(f"Status updated to {new_status}.", "success")
    return redirect(url_for("calendar_view"))

@app.route("/calendar/<item_id>/view")
def view_calendar_item(item_id):
    cal   = get_calendar()
    items = cal.get_all_items()
    item  = next((i for i in items if i["id"] == item_id), None)
    if not item:
        flash("Item not found.", "error")
        return redirect(url_for("calendar_view"))
    return render_template("view_item.html", item=item)

# ── Suggest topics (AJAX) ─────────────────────────────────────────────────────
@app.route("/suggest-topics")
def suggest_topics():
    agent  = get_agent()
    topics = agent.suggest_topics()
    return jsonify({"topics": topics})

# ── Run ───────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5003))
    debug = os.environ.get("FLASK_DEBUG", "false").lower() == "true"
    print("=" * 50)
    print("  TekyDoct AI Agent — DEMO MODE")
    print("  No API keys required")
    print(f"  http://localhost:{port}")
    print("=" * 50)
    app.run(host="0.0.0.0", port=port, debug=debug)
