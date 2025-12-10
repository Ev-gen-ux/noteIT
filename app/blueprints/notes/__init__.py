from flask import Blueprint, abort, flash, jsonify, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from ...extensions import db
from ...models import Note
from ...forms.note import NoteForm
from ...services.markdown import render_markdown

bp = Blueprint("notes", __name__, template_folder="templates")


def _own_note_or_404(note_id: int) -> Note:
    note = Note.query.filter_by(id=note_id, user_id=current_user.id).first()
    if not note:
        abort(404)
    return note


@bp.route("/", methods=["GET"])
@login_required
def list_notes():
    folder_filter = request.args.get("folder")
    query = Note.query.filter_by(user_id=current_user.id)
    if folder_filter:
        query = query.filter_by(folder_id=None) if folder_filter == "uncategorized" else query
        if folder_filter not in ("uncategorized",):
            # if using name filter like 'work','personal','ideas', fallback to notes with title hint
            pass
    notes = query.order_by(Note.updated_at.desc()).all()
    return render_template("notes/list.html", notes=notes, folder_filter=folder_filter)


@bp.route("/create", methods=["GET", "POST"])
@login_required
def create_note():
    form = NoteForm()
    if form.validate_on_submit():
        note = Note(
            title=form.title.data,
            content_md=form.content.data,
            content_html=render_markdown(form.content.data),
            user_id=current_user.id,
            folder_id=form.folder_id.data or None,
        )
        db.session.add(note)
        db.session.commit()
        flash("Note created.", "success")
        return redirect(url_for("notes.view_note", note_id=note.id))
    return render_template("notes/edit.html", form=form)


@bp.route("/<int:note_id>/edit", methods=["GET", "POST"])
@login_required
def edit_note(note_id: int):
    note = _own_note_or_404(note_id)
    form = NoteForm(obj=note)
    if form.validate_on_submit():
        note.title = form.title.data
        note.content_md = form.content.data
        note.content_html = render_markdown(form.content.data)
        note.folder_id = form.folder_id.data or None
        db.session.commit()
        flash("Note updated.", "success")
        return redirect(url_for("notes.view_note", note_id=note.id))
    form.content.data = note.content_md
    return render_template("notes/edit.html", form=form, note=note)


@bp.route("/<int:note_id>/delete", methods=["POST"])
@login_required
def delete_note(note_id: int):
    note = _own_note_or_404(note_id)
    db.session.delete(note)
    db.session.commit()
    flash("Note deleted.", "info")
    return redirect(url_for("notes.list_notes"))


@bp.route("/<int:note_id>", methods=["GET"])
@login_required
def view_note(note_id: int):
    note = _own_note_or_404(note_id)
    return render_template("notes/view.html", note=note)


@bp.route("/preview", methods=["POST"])
@login_required
def preview_markdown():
    data = request.get_json(silent=True) or {}
    content = data.get("content", "")
    html = render_markdown(content)
    return jsonify({"html": html})

