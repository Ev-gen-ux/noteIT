from flask import Blueprint, render_template, request
from flask_login import current_user, login_required

from ...services.search import search_notes

bp = Blueprint("search", __name__, template_folder="templates")


@bp.route("/", methods=["GET"])
@login_required
def search():
    query = request.args.get("q", "").strip()
    results = search_notes(query, current_user.id) if query else []
    return render_template("search/results.html", query=query, results=results)

