from datetime import datetime
from flask import render_template, request, redirect, flash
from flask_login import login_user, logout_user, login_required, current_user
from eapp import app, dao, login, utils
from eapp.models import UserRoleEnum


@app.template_filter('vnd')
def vnd_filter(value):
    return utils.format_vnd(value)


@app.context_processor
def common_responses():
    return {
        'reg': dao.get_regulation(),
        'UserRoleEnum': UserRoleEnum
    }


@login.user_loader
def get_user(user_id):
    return dao.get_user_by_id(user_id)


@app.route('/')
def index():
    return render_template('index.html', class_stats=dao.count_children_by_class())


@app.route('/login')
def login_view():
    return render_template('login.html')


@app.route('/login', methods=['post'])
def login_process():
    username = request.form.get('username')
    password = request.form.get('password')
    u = dao.authenticate(username=username, password=password)
    if u:
        login_user(user=u)
        next_url = request.args.get('next')
        if next_url:
            return redirect(next_url)
        return redirect('/admin' if u.user_role == UserRoleEnum.ADMIN else '/')
    flash('Tên đăng nhập hoặc mật khẩu không đúng!', 'danger')
    return redirect('/login')


@app.route('/logout')
def logout_process():
    logout_user()
    return redirect('/login')


@app.route('/register')
def register_view():
    return render_template('register.html')


@app.route('/register', methods=['post'])
def register_process():
    name = request.form.get('name')
    username = request.form.get('username')
    password = request.form.get('password')
    confirm = request.form.get('confirm')

    if not password or password != confirm:
        flash('Mật khẩu không khớp!', 'danger')
    elif dao.check_existing_username(username):
        flash(f'Tên đăng nhập {username} đã tồn tại!', 'danger')
    else:
        dao.add_user(name=name, username=username, password=password)
        flash('Đăng ký thành công! Hãy đăng nhập.', 'success')
        return redirect('/login')

    return redirect('/register')


if __name__ == '__main__':
    with app.app_context():
        app.run(debug=True)
