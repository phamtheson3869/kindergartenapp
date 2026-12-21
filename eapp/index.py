from datetime import datetime
from flask import render_template, request, redirect, flash
from flask_login import login_user, logout_user, login_required, current_user
from eapp import app, dao, login, utils
from eapp.models import UserRoleEnum
from datetime import datetime, date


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

# ==================== YÊU CẦU 1: QUẢN LÝ LỚP & DANH SÁCH TRẺ ====================
@app.route('/children')
@login_required
def children_view():
    classroom_id = request.args.get('classroom_id', type=int)
    kw = request.args.get('kw', '').strip()
    classrooms = dao.load_classrooms()
    class_counts = {c.id: dao.count_children_in_class(c.id) for c in classrooms}
    children = dao.load_children(classroom_id=classroom_id, kw=kw)

    return render_template(
        'children.html',
        classrooms=classrooms,
        class_counts=class_counts,
        children=children,
        selected_classroom_id=classroom_id,
        kw=kw
    )


@app.route('/children/add', methods=['post'])
@login_required
def add_child_process():
    try:
        birth_date = datetime.strptime(request.form.get('birth_date'), '%Y-%m-%d').date()
        dao.add_child(
            full_name=request.form.get('full_name'),
            birth_date=birth_date,
            gender_val=request.form.get('gender'),
            parent_name=request.form.get('parent_name'),
            parent_phone=request.form.get('parent_phone'),
            classroom_id=request.form.get('classroom_id')
        )
        flash('Thêm trẻ vào lớp thành công!', 'success')
    except ValueError as ex:
        flash(str(ex), 'danger')
    return redirect(f"/children?classroom_id={request.form.get('classroom_id')}")


@app.route('/children/delete/<int:child_id>', methods=['post'])
@login_required
def delete_child_process(child_id):
    dao.delete_child(child_id)
    flash('Đã xóa hồ sơ trẻ!', 'info')
    return redirect('/children')


# ==================== YÊU CẦU 2: SỨC KHOẺ HÀNG NGÀY ====================
@app.route('/health', methods=['get', 'post'])
@login_required
def health_view():
    reg = dao.get_regulation()
    if request.method == 'POST':
        record_date = datetime.strptime(request.form.get('record_date'), '%Y-%m-%d').date()
        rec = dao.add_health_record(
            child_id=request.form.get('child_id'),
            weight=request.form.get('weight'),
            temperature=request.form.get('temperature'),
            note=request.form.get('note', ''),
            record_date=record_date,
            user_id=current_user.id
        )
        if rec.is_fever:
            flash(f'CẢNH BÁO SỐT: Bé {rec.child.full_name} đang sốt {rec.temperature}°C (> {reg.fever_threshold}°C)!', 'danger')
        else:
            flash(f'Đã ghi nhận sức khoẻ cho bé {rec.child.full_name}.', 'success')
        return redirect('/health')

    filter_date_str = request.args.get('date', '')
    filter_date = datetime.strptime(filter_date_str, '%Y-%m-%d').date() if filter_date_str else None
    classroom_id = request.args.get('classroom_id', type=int)
    only_fever = request.args.get('only_fever') == '1'

    return render_template(
        'health.html',
        records=dao.load_health_records(record_date=filter_date, classroom_id=classroom_id, only_fever=only_fever),
        children=dao.load_children(),
        classrooms=dao.load_classrooms(),
        today_str=date.today().strftime('%Y-%m-%d'),
        filter_date=filter_date_str,
        selected_classroom_id=classroom_id,
        only_fever=only_fever
    )


if __name__ == '__main__':
    with app.app_context():
        app.run(debug=True)
