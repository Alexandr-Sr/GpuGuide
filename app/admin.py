from flask import (
    Blueprint, render_template, redirect,
    url_for, flash, session, request
)
from .extensions import SessionLocal
from .models import User, Guide
from datetime import datetime
from flask import jsonify

admin_bp = Blueprint('admin_bp', __name__)


def require_admin():
    """Проверка прав администратора."""
    return session.get("role") == "admin"


# -------------------------------------------------
# 🟦 Панель администратора
# -------------------------------------------------
@admin_bp.route('/admin', methods=['GET'])
def dashboard():
    if not require_admin():
        flash('Доступ запрещён', 'danger')
        return redirect(url_for('main.index'))

    db = SessionLocal()

    try:
        users = db.query(User).order_by(User.created_at.desc()).all()
        guides = db.query(Guide).order_by(Guide.created_at.desc()).all()
        stats = {
            'users': len(users),
            'guides': len(guides)
        }

        return render_template('admin.html', users=users, guides=guides, stats=stats)

    finally:
        db.close()


# -------------------------------------------------
# � ВРЕМЕННЫЙ РОУТ: Сделать админом alex.good.00@list.ru (УДАЛИТЬ ПОСЛЕ ИСПОЛЬЗОВАНИЯ)
# -------------------------------------------------
@admin_bp.route('/temp_make_admin', methods=['GET'])
def temp_make_admin():
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.email == 'alex.good.00@list.ru').first()
        if user:
            user.role = 'admin'
            user.is_admin = True
            db.commit()
            flash('Роль обновлена на admin для alex.good.00@list.ru', 'success')
        else:
            flash('Пользователь не найден', 'danger')
        return redirect(url_for('main.index'))
    finally:
        db.close()


# -------------------------------------------------
# �🟧 Выдача / снятие роли (админка)
# -------------------------------------------------
@admin_bp.route('/admin/role', methods=['POST'])
def set_role():
    if not require_admin():
        flash('Доступ запрещён', 'danger')
        return redirect(url_for('main.index'))

    db = SessionLocal()
    try:
        uid = int(request.form.get('user_id'))
        role = request.form.get('role', 'user')

        user = db.query(User).get(uid)
        if not user:
            flash("Пользователь не найден", "danger")
            return redirect(url_for('admin_bp.dashboard'))

        # ❗ Админ не может снять админку с самого себя
        if user.id == session.get("user_id") and role != "admin":
            flash("Ты не можешь снять админку сам с себя", "warning")
            return redirect(url_for('admin_bp.dashboard'))

        user.role = role
        user.is_admin = (role == "admin")

        db.commit()
        flash('Роль обновлена', 'success')

        return redirect(url_for('admin_bp.dashboard'))

    finally:
        db.close()


# -------------------------------------------------
# 🟥 Удаление гайда админом
# -------------------------------------------------
@admin_bp.route('/admin/guide/delete', methods=['POST'])
def delete_guide():
    if not require_admin():
        flash('Доступ запрещён', 'danger')
        return redirect(url_for('main.index'))

    db = SessionLocal()
    try:
        gid = int(request.form.get('guide_id'))

        guide = db.query(Guide).get(gid)
        if not guide:
            flash("Гайд не найден", "danger")
            return redirect(url_for('admin_bp.dashboard'))

        db.delete(guide)
        db.commit()

        flash('Гайд удалён', 'info')
        return redirect(url_for('admin_bp.dashboard'))

    finally:
        db.close()


# -------------------------------------------------
# 🔄 Toggle guide verification (AJAX)
# -------------------------------------------------
@admin_bp.route('/admin/verify_guide', methods=['POST'])
def verify_guide_ajax():
    if not require_admin():
        return jsonify({'error': 'Требуются права администратора'}), 403

    data = request.get_json(silent=True) or request.form or {}
    gid = data.get('guide_id')
    if not gid:
        return jsonify({'error': 'guide_id required'}), 400

    db = SessionLocal()
    try:
        g = db.query(Guide).get(int(gid))
        if not g:
            return jsonify({'error': 'Guide not found'}), 404

        new_val = not bool(g.verified_by_admin)
        g.verified_by_admin = new_val
        if new_val:
            g.verified_by_id = session.get('user_id')
            g.verified_at = datetime.utcnow()
        else:
            g.verified_by_id = None
            g.verified_at = None

        db.add(g)
        db.commit()

        return jsonify({
            'guide_id': g.id,
            'verified_by_admin': g.verified_by_admin,
            'verified_by_id': g.verified_by_id,
            'verified_at': g.verified_at.isoformat() if g.verified_at else None
        })

    finally:
        db.close()


# -------------------------------------------------
# 🔁 Toggle admin flag for a user (AJAX)
# -------------------------------------------------
@admin_bp.route('/admin/toggle_admin', methods=['POST'])
def toggle_admin_ajax():
    if not require_admin():
        return jsonify({'error': 'Требуются права администратора'}), 403

    data = request.get_json(silent=True) or request.form or {}
    uid = data.get('user_id')
    if not uid:
        return jsonify({'error': 'user_id required'}), 400

    db = SessionLocal()
    try:
        u = db.query(User).get(int(uid))
        if not u:
            return jsonify({'error': 'User not found'}), 404

        # запрет на снятие/выдачу админки самому себе via toggle
        if u.id == session.get('user_id'):
            return jsonify({'error': 'Нельзя менять админку самому себе'}), 400

        # toggle
        u.is_admin = not bool(u.is_admin)
        u.role = 'admin' if u.is_admin else 'user'
        db.add(u)
        db.commit()

        return jsonify({'user_id': u.id, 'is_admin': u.is_admin})

    finally:
        db.close()


# -------------------------------------------------
# 🟥 Удаление пользователя админом
# -------------------------------------------------
@admin_bp.route('/admin/user/delete', methods=['POST'])
def delete_user():
    if not require_admin():
        flash('Доступ запрещён', 'danger')
        return redirect(url_for('main.index'))

    db = SessionLocal()
    try:
        # support both POST form and query string (profile page uses query param)
        uid_raw = request.values.get('user_id')
        try:
            uid = int(uid_raw)
        except (TypeError, ValueError):
            flash("user_id required", "danger")
            return redirect(url_for('admin_bp.dashboard'))

        user = db.query(User).get(uid)
        if not user:
            flash("Пользователь не найден", "danger")
            return redirect(url_for('admin_bp.dashboard'))

        # ❗ Админ НЕ может удалить самого себя
        if user.id == session.get("user_id"):
            flash("Ты не можешь удалить СВОЙ аккаунт из админки", "warning")
            return redirect(url_for('admin_bp.dashboard'))

        # ❗ Запретить удаление других админов
        if getattr(user, 'is_admin', False) or user.role == 'admin':
            flash("Нельзя удалить аккаунт администратора через админку.", "warning")
            return redirect(url_for('admin_bp.dashboard'))

        db.delete(user)
        db.commit()

        flash("Аккаунт пользователя удалён.", "warning")
        return redirect(url_for('admin_bp.dashboard'))

    finally:
        db.close()
