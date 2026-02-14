"""
CLOUD RUN HTTP SERVER
======================

Thin Flask wrapper around auto_post.py for Cloud Run.
Cloud Scheduler hits POST /run -> triggers the posting pipeline.

Routes:
    GET  /          -> Health check (Cloud Run uses this)
    POST /run       -> Run the auto_post pipeline
    GET  /status    -> Show current rotation state
"""

import os
import sys
import json
import traceback
from datetime import datetime
from flask import Flask, jsonify, request

app = Flask(__name__)


@app.route("/", methods=["GET"])
def health():
    """Health check endpoint."""
    return jsonify({
        "status": "healthy",
        "service": "presentation-deployer",
        "timestamp": datetime.now().isoformat(),
    })


@app.route("/run", methods=["POST"])
def run_pipeline():
    """
    Trigger the auto_post pipeline.
    Cloud Scheduler sends POST requests here on schedule.
    """
    try:
        # Import here to avoid startup overhead on health checks
        from auto_post import (
            _load_state, _save_state, pick_next_file,
            run_pipeline as auto_run_pipeline, CATEGORY_ROTATION, log
        )

        state = _load_state()
        today = datetime.now().strftime("%Y-%m-%d")

        # Reset daily counter if new day
        if state.get("last_post_date") != today:
            state["posts_today"] = 0

        # Check daily limit
        if state["posts_today"] >= 2:
            msg = f"Already posted {state['posts_today']} times today. Skipping."
            log.info(msg)
            return jsonify({"status": "skipped", "reason": msg}), 200

        # Pick next file
        result = pick_next_file(state)
        if result is None:
            msg = "No files available in any category!"
            log.warning(msg)
            return jsonify({"status": "error", "reason": msg}), 200

        file_path, category = result

        # Run pipeline
        pipeline_result = auto_run_pipeline(file_path, category, dry_run=False)

        if pipeline_result:
            # Update state
            state["posts_today"] += 1
            state["total_posts"] += 1
            state["last_post_date"] = today
            state["last_post_time"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            state["history"].append({
                "file": pipeline_result["file"],
                "theme": pipeline_result.get("theme"),
                "post_id": pipeline_result.get("post_id"),
                "timestamp": pipeline_result.get("timestamp"),
            })
            state["history"] = state["history"][-100:]
            _save_state(state)

            return jsonify({
                "status": "success",
                "file": pipeline_result["file"],
                "theme": pipeline_result.get("theme"),
                "post_id": pipeline_result.get("post_id"),
                "posts_today": state["posts_today"],
                "total_posts": state["total_posts"],
            }), 200

        return jsonify({"status": "error", "reason": "Pipeline returned None"}), 500

    except Exception as e:
        error_msg = f"{type(e).__name__}: {str(e)}"
        tb = traceback.format_exc()
        print(f"[ERROR] {error_msg}\n{tb}", file=sys.stderr)
        return jsonify({"status": "error", "reason": error_msg}), 500


@app.route("/status", methods=["GET"])
def status():
    """Show current rotation state."""
    try:
        from auto_post import _load_state, CATEGORY_ROTATION, INBOX_DIR

        state = _load_state()

        # Count files per category
        available = {}
        for cat in CATEGORY_ROTATION:
            if cat not in available:
                count = len(list(INBOX_DIR.glob(f"{cat}_*.txt")))
                available[cat] = count

        return jsonify({
            "next_category": CATEGORY_ROTATION[state["category_index"]],
            "posts_today": state["posts_today"],
            "total_posts": state["total_posts"],
            "last_post": state.get("last_post_time", "Never"),
            "available_files": available,
            "recent_history": state.get("history", [])[-5:],
        })

    except Exception as e:
        return jsonify({"status": "error", "reason": str(e)}), 500


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port, debug=True)
