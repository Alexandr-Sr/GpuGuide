from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from app.extensions import SessionLocal
from app.models import Guide, User
from datetime import datetime

guides_bp = Blueprint("guides", __name__, url_prefix="/guides")


# -----------------------------
# Список всех гайдов
# -----------------------------
@guides_bp.route("/")
def guides_list():
    db = SessionLocal()
    guides = db.query(Guide).order_by(Guide.created_at.desc()).all()
    return render_template("guides.html", guides=guides)


# -----------------------------
# Страница конкретного гайда
# -----------------------------
@guides_bp.route("/<int:guide_id>")
def guide_detail(guide_id):
    db = SessionLocal()
    guide = db.query(Guide).filter(Guide.id == guide_id).first()

    if not guide:
        flash("Гайд не найден.", "danger")
        return redirect(url_for("guides.guides_list"))

    return render_template("guide_detail.html", guide=guide)


# -----------------------------
# Создание нового гайда
# -----------------------------
@guides_bp.route("/new", methods=["GET", "POST"])
def guide_new():
    db = SessionLocal()

    user_id = session.get("user_id")
    if not user_id:
        flash("Сначала войдите в аккаунт.", "warning")
        return redirect(url_for("auth.login"))

    author = db.query(User).filter(User.id == user_id).first()

    if request.method == "POST":
        title = request.form.get("title")
        text = request.form.get("text")

        if not title or not text:
            flash("Название и текст обязательны.", "danger")
            return redirect(url_for("guides.guide_new"))

        guide = Guide(
            title=title,
            text=text,
            author_id=author.id,
            created_at=datetime.utcnow()
        )

        db.add(guide)
        db.commit()

        flash("Гайд успешно создан!", "success")
        return redirect(url_for("guides.guide_detail", guide_id=guide.id))

    return render_template("guide_new.html")


# -----------------------------
# Проверка гайда администратором
# -----------------------------
@guides_bp.route("/verify/<int:guide_id>", methods=["POST"])
def verify_guide(guide_id):
    db = SessionLocal()

    user_id = session.get("user_id")
    admin = db.query(User).filter(User.id == user_id).first()

    if not admin or not admin.is_admin:
        flash("У вас нет прав.", "danger")
        return redirect(url_for("guides.guides_list"))

    guide = db.query(Guide).filter(Guide.id == guide_id).first()
    if not guide:
        flash("Гайд не найден.", "danger")
        return redirect(url_for("guides.guides_list"))

    guide.verified = True
    guide.verified_by = admin.username
    guide.verified_at = datetime.utcnow()

    db.commit()
    flash("Гайд помечен как проверенный.", "success")

    return redirect(url_for("guides.guide_detail", guide_id=guide.id))


# -----------------------------------
# Снятие проверки гайда администратором
# -----------------------------------
@guides_bp.route("/unverify/<int:guide_id>", methods=["POST"])
def unverify_guide(guide_id):
    db = SessionLocal()

    user_id = session.get("user_id")
    admin = db.query(User).filter(User.id == user_id).first()

    if not admin or not admin.is_admin:
        flash("У вас нет прав.", "danger")
        return redirect(url_for("guides.guides_list"))

    guide = db.query(Guide).filter(Guide.id == guide_id).first()
    if not guide:
        flash("Гайд не найден.", "danger")
        return redirect(url_for("guides.guides_list"))

    guide.verified = False
    guide.verified_by = None
    guide.verified_at = None

    db.commit()
    flash("Проверка снята.", "success")

    return redirect(url_for("guides.guide_detail", guide_id=guide.id))
