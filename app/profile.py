from flask import Blueprint, render_template, redirect, url_for, session
from app.extensions import SessionLocal
from app.models import User

profile_bp = Blueprint("profile", __name__, url_prefix="/profile")


@profile_bp.route("/")
def profile():
    db = SessionLocal()

    user_id = session.get("user_id")
    if not user_id:
        return redirect(url_for("main.index"))

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        return redirect(url_for("main.index"))

    return render_template("profile.html", user=user)
