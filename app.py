"""
TekydoCT AI Content Agent — Flask Web App

Routes:
  GET  /                    → Dashboard (summary + quick actions)
  GET  /generate            → Content generation form
  POST /generate            → Run generation, return to approval
  GET  /approve             → Approval queue (all pending_approval items)
  POST /approve/<id>        → Approve, reject, or request edit
  POST /regenerate/<id>     → Regenerate with feedback
  GET  /calendar            → Full content calendar view
  POST /calendar/<id>/schedule  → Set scheduled date
  POST /calendar/<id>/status    → Update status manually
  GET  /suggest-topics      → Get topic suggestions (AJAX)
"""

import os
import json
import traceback
from flask import Flask, render_template, request, redirect, url_for, jsonify, flash, session
from dotenv import load_dotenv

load_dotenv()

from agent import get_agent, CONTENT_FORMATS
from sheets import get_calendar

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "tekydoct-dev-secret-2024")


# ─── Helpers ─────────────────────────────────────────────────────────────────

def safe_get_calendar():
    try:
        return get_calendar(), None
    except Exception as e:
        return None, str(e)

def safe_get_agent():
    try:
        return get_agent(), None
    except Exception as e:
        return None, str(e)


# ─── Routes ──────────────────────────────────────────────────────────────────

@app.route("/")
def dashboard():
    cal, err = safe_get_calendar()
    summary = cal.get_calendar_summary() if cal else {}
    recent = cal.get_all_items()[-5:][::-1] if cal else []
    pending = cal.get_pending_approval() if cal else []
    return render_template(
        "dashboard.html",
        summary=summary,
        recent=recent,
        pending_count=len(pending),
        calendar_error=err
    )


@app.route("/generate", methods=["GET", "POST"])
def generate():
    agent, agent_err = safe_get_agent()
    cal, cal_err = safe_get_calendar()

    if request.method == "POST":
        format_key = request.form.get("format_key", "linkedin_short")
        topic = request.form.get("topic", "").strip()
        context = request.form.get("additional_context", "").strip()

        if not topic:
            flash("Please enter a topic.", "error")
            return redirect(url_for("generate"))

        if not agent:
            flash(f"AI agent error: {agent_err}", "error")
            return redirect(url_for("generate"))

        try:
            recent_topics = cal.get_recent_topics(10) if cal else []
            result = agent.generate_content(
                format_key=format_key,
                topic=topic,
                additional_context=context,
                avoid_topics=recent_topics
            )
            # Save to session for approval flow
            session["draft"] = result
            # Also save to calendar as pending_approval
            if cal:
                item_id = cal.add_item(result)
                session["draft"]["calendar_id"] = item_id
                flash(f"Draft saved to calendar as {item_id}.", "success")
            return redirect(url_for("review_draft"))

        except Exception as e:
            flash(f"Generation failed: {str(e)}", "error")
            traceback.print_exc()
            return redirect(url_for("generate"))

    # GET — load form
    recent_topics = cal.get_recent_topics(10) if cal else []
    return render_template(
        "generate.html",
        formats=CONTENT_FORMATS,
        recent_topics=recent_topics,
        agent_error=agent_err,
        cal_error=cal_err
    )


@app.route("/review")
def review_draft():
    draft = session.get("draft")
    if not draft:
        flash("No draft to review. Generate content first.", "info")
        return redirect(url_for("generate"))
    return render_template("review.html", draft=draft)


@app.route("/approve/<item_id>", methods=["POST"])
def approve_item(item_id):
    action = request.form.get("action")  # approve | reject | edit
    cal, err = safe_get_calendar()
    if not cal:
        flash(f"Calendar error: {err}", "error")
        return redirect(url_for("approve_queue"))

    if action == "approve":
        cal.update_status(item_id, "approved")
        flash(f"{item_id} approved ✓", "success")

    elif action == "reject":
        cal.update_status(item_id, "rejected")
        flash(f"{item_id} rejected.", "info")

    elif action == "edit":
        edited_content = request.form.get("edited_content", "").strip()
        if edited_content:
            cal.update_content(item_id, edited_content)
            cal.update_status(item_id, "approved")
            flash(f"{item_id} edited and approved ✓", "success")
        else:
            flash("No content provided.", "error")

    elif action == "schedule":
        date_str = request.form.get("scheduled_date", "").strip()
        if date_str:
            cal.set_scheduled_date(item_id, date_str)
            flash(f"{item_id} scheduled for {date_str} ✓", "success")
        else:
            flash("Please provide a date.", "error")

    return redirect(request.referrer or url_for("approve_queue"))


@app.route("/regenerate/<item_id>", methods=["POST"])
def regenerate_item(item_id):
    feedback = request.form.get("feedback", "").strip()
    if not feedback:
        flash("Please provide feedback for regeneration.", "error")
        return redirect(request.referrer or url_for("approve_queue"))

    agent, agent_err = safe_get_agent()
    cal, cal_err = safe_get_calendar()

    if not agent:
        flash(f"Agent error: {agent_err}", "error")
        return redirect(request.referrer or url_for("approve_queue"))

    # Find original content from calendar
    all_items = cal.get_all_items() if cal else []
    original = next((i for i in all_items if i.get("ID") == item_id), None)

    if not original:
        flash("Item not found.", "error")
        return redirect(url_for("approve_queue"))

    try:
        # Reconstruct dict for agent
        original_dict = {
            "content": original.get("Full Content", ""),
            "format": _format_label_to_key(original.get("Format", "")),
            "format_label": original.get("Format", ""),
            "platform": original.get("Platform", ""),
            "topic": original.get("Topic", "")
        }
        regenerated = agent.regenerate_content(original_dict, feedback)
        cal.update_content(item_id, regenerated["content"])
        cal.update_notes(item_id, f"Regenerated: {feedback}")
        flash(f"{item_id} regenerated ✓", "success")
    except Exception as e:
        flash(f"Regeneration failed: {str(e)}", "error")
        traceback.print_exc()

    return redirect(request.referrer or url_for("approve_queue"))


@app.route("/approve")
def approve_queue():
    cal, err = safe_get_calendar()
    if not cal:
        return render_template("approve.html", items=[], error=err)
    items = cal.get_pending_approval()
    return render_template("approve.html", items=items, error=err)


@app.route("/calendar")
def calendar_view():
    cal, err = safe_get_calendar()
    if not cal:
        return render_template("calendar.html", items=[], summary={}, error=err)

    status_filter = request.args.get("status", "all")
    if status_filter == "all":
        items = cal.get_all_items()
    else:
        items = cal.get_by_status(status_filter)

    items = list(reversed(items))  # Most recent first
    summary = cal.get_calendar_summary()
    return render_template(
        "calendar.html",
        items=items,
        summary=summary,
        active_filter=status_filter,
        error=err
    )


@app.route("/calendar/<item_id>/status", methods=["POST"])
def update_calendar_status(item_id):
    new_status = request.form.get("status")
    cal, err = safe_get_calendar()
    if cal and new_status:
        cal.update_status(item_id, new_status)
        flash(f"{item_id} → {new_status}", "success")
    return redirect(url_for("calendar_view"))


@app.route("/calendar/<item_id>/view")
def view_item(item_id):
    cal, err = safe_get_calendar()
    if not cal:
        flash(f"Calendar error: {err}", "error")
        return redirect(url_for("calendar_view"))
    all_items = cal.get_all_items()
    item = next((i for i in all_items if i.get("ID") == item_id), None)
    if not item:
        flash("Item not found.", "error")
        return redirect(url_for("calendar_view"))
    return render_template("item_detail.html", item=item)


@app.route("/suggest-topics")
def suggest_topics():
    agent, agent_err = safe_get_agent()
    cal, _ = safe_get_calendar()
    if not agent:
        return jsonify({"error": agent_err}), 500
    recent = cal.get_recent_topics(10) if cal else []
    try:
        topics = agent.suggest_topics(count=5, recent_topics=recent)
        return jsonify({"topics": topics})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ─── Utils ───────────────────────────────────────────────────────────────────

def _format_label_to_key(label: str) -> str:
    """Reverse lookup from format label to key."""
    from agent import CONTENT_FORMATS
    for key, fmt in CONTENT_FORMATS.items():
        if fmt["label"] == label:
            return key
    return "linkedin_short"


# ─── Entry Point ─────────────────────────────────────────────────────────────

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_DEBUG", "true").lower() == "true"
    print(f"\n🚀 TekydoCT Agent running at http://localhost:{port}\n")
    app.run(debug=debug, port=port, host="0.0.0.0")
