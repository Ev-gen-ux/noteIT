from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from ...extensions import db
from ...forms.folder import FolderForm
from ...models import Folder

bp = Blueprint("folders", __name__, template_folder="templates")


def _own_folder_or_404(folder_id: int) -> Folder:
    folder = Folder.query.filter_by(id=folder_id, user_id=current_user.id).first()
    if not folder:
        abort(404)
    return folder


@bp.route("/", methods=["GET"])
@login_required
def list_folders():
    folders = Folder.query.filter_by(user_id=current_user.id).order_by(Folder.name.asc()).all()
    return render_template("folders/list.html", folders=folders)


@bp.route("/create", methods=["GET", "POST"])
@login_required
def create_folder():
    form = FolderForm()
    if form.validate_on_submit():
        folder = Folder(name=form.name.data, user_id=current_user.id)
        db.session.add(folder)
        db.session.commit()
        flash("Folder created.", "success")
        return redirect(url_for("folders.list_folders"))
    return render_template("folders/edit.html", form=form)


@bp.route("/<int:folder_id>/edit", methods=["GET", "POST"])
@login_required
def edit_folder(folder_id: int):
    folder = _own_folder_or_404(folder_id)
    form = FolderForm(obj=folder)
    if form.validate_on_submit():
        folder.name = form.name.data
        db.session.commit()
        flash("Folder updated.", "success")
        return redirect(url_for("folders.list_folders"))
    return render_template("folders/edit.html", form=form, folder=folder)


@bp.route("/<int:folder_id>/delete", methods=["POST"])
@login_required
def delete_folder(folder_id: int):
    folder = _own_folder_or_404(folder_id)
    db.session.delete(folder)
    db.session.commit()
    flash("Folder deleted.", "info")
    return redirect(url_for("folders.list_folders"))

