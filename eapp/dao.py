import hashlib
from datetime import datetime, date
from sqlalchemy import func
from eapp import db, app
from eapp.models import (
    User, UserRoleEnum, Regulation, Classroom, Child,
    GenderEnum, HealthRecord, TuitionInvoice
)


# 1. ĐĂNG KÝ / ĐĂNG NHẬP
def authenticate(username, password):
    password = hashlib.md5(password.strip().encode('utf-8')).hexdigest()
    return User.query.filter(
        User.username == username.strip(),
        User.password == password
    ).first()


def get_user_by_id(id):
    return db.session.get(User, int(id))


def check_existing_username(username):
    return User.query.filter(User.username == username.strip()).first()


def add_user(name, username, password):
    password = hashlib.md5(password.strip().encode('utf-8')).hexdigest()
    u = User(name=name.strip(), username=username.strip(), password=password)
    db.session.add(u)
    db.session.commit()
    return u


# 2. YÊU CẦU 5: QUY ĐỊNH
def get_regulation():
    reg = Regulation.query.first()
    if not reg:
        reg = Regulation(
            base_tuition=1500000,
            meal_fee_per_day=25000,
            max_children_per_class=25,
            fever_threshold=37.5
        )
        db.session.add(reg)
        db.session.commit()
    return reg


# 3. LỚP HỌC & YÊU CẦU 1: DANH SÁCH TRẺ
def load_classrooms():
    return Classroom.query.order_by('id').all()


def count_children_in_class(classroom_id):
    return Child.query.filter(Child.classroom_id == int(classroom_id)).count()


def load_children(classroom_id=None, kw=None):
    query = Child.query
    if classroom_id:
        query = query.filter(Child.classroom_id == int(classroom_id))
    if kw:
        query = query.filter(Child.full_name.contains(kw.strip()))
    return query.order_by(Child.classroom_id, Child.full_name).all()


def add_child(full_name, birth_date, gender_val, parent_name, parent_phone, classroom_id):
    reg = get_regulation()
    if count_children_in_class(classroom_id) >= reg.max_children_per_class:
        raise ValueError(f"Lớp đã đạt sĩ số tối đa ({reg.max_children_per_class} trẻ)!")

    c = Child(
        full_name=full_name.strip(),
        birth_date=birth_date,
        gender=GenderEnum.MALE if gender_val == 'Nam' else GenderEnum.FEMALE,
        parent_name=parent_name.strip(),
        parent_phone=parent_phone.strip(),
        classroom_id=int(classroom_id)
    )
    db.session.add(c)
    db.session.commit()
    return c


def delete_child(child_id):
    c = db.session.get(Child, int(child_id))
    if c:
        db.session.delete(c)
        db.session.commit()


# 4. YÊU CẦU 2: SỨC KHOẺ HÀNG NGÀY
def add_health_record(child_id, weight, temperature, note='', record_date=None, user_id=None):
    reg = get_regulation()
    temp = float(temperature)
    is_fever = temp > reg.fever_threshold

    hr = HealthRecord(
        child_id=int(child_id),
        recorded_by=user_id,
        record_date=record_date or date.today(),
        weight=float(weight),
        temperature=temp,
        is_fever=is_fever,
        note=(note or ('Cảnh báo sốt!' if is_fever else 'Bình thường')).strip()
    )
    db.session.add(hr)
    db.session.commit()
    return hr


def load_health_records(record_date=None, classroom_id=None, only_fever=False):
    query = HealthRecord.query.join(Child)
    if record_date:
        query = query.filter(HealthRecord.record_date == record_date)
    if classroom_id:
        query = query.filter(Child.classroom_id == int(classroom_id))
    if only_fever:
        query = query.filter(HealthRecord.is_fever == True)
    return query.order_by(HealthRecord.record_date.desc(), HealthRecord.id.desc()).all()


# 5. YÊU CẦU 3: THU HỌC PHÍ & HÓA ĐƠN
def load_invoices(month=None, year=None):
    query = TuitionInvoice.query
    if month:
        query = query.filter(TuitionInvoice.month == int(month))
    if year:
        query = query.filter(TuitionInvoice.year == int(year))
    return query.order_by(TuitionInvoice.year.desc(), TuitionInvoice.month.desc(), TuitionInvoice.id.desc()).all()


def get_invoice_by_id(invoice_id):
    return db.session.get(TuitionInvoice, int(invoice_id))


def create_invoice(child_id, month, year, meal_days=0, note='', user_id=None):
    child_id, month, year = int(child_id), int(month), int(year)
    meal_days = max(0, int(meal_days or 0))

    if TuitionInvoice.query.filter_by(child_id=child_id, month=month, year=year).first():
        raise ValueError(f"Trẻ này đã đóng học phí tháng {month}/{year} rồi!")

    reg = get_regulation()
    meal_total = meal_days * reg.meal_fee_per_day

    inv = TuitionInvoice(
        invoice_code=f"HD{year}{month:02d}{child_id:03d}",
        child_id=child_id,
        created_by=user_id,
        month=month,
        year=year,
        base_tuition=reg.base_tuition,
        meal_days=meal_days,
        meal_fee_per_day=reg.meal_fee_per_day,
        meal_total=meal_total,
        total_amount=reg.base_tuition + meal_total,
        payment_date=datetime.now(),
        note=note.strip()
    )
    db.session.add(inv)
    db.session.commit()
    return inv


# 6. YÊU CẦU 4: THỐNG KÊ - BÁO CÁO (giống saleappv2)
def count_children_by_class():
    return (db.session.query(Classroom.id, Classroom.name, func.count(Child.id))
            .join(Child, Child.classroom_id == Classroom.id, isouter=True)
            .group_by(Classroom.id, Classroom.name).all())


def stats_revenue_by_month(year=None):
    if not year:
        year = date.today().year
    return (db.session.query(TuitionInvoice.month, func.sum(TuitionInvoice.total_amount))
            .filter(TuitionInvoice.year == int(year))
            .group_by(TuitionInvoice.month)
            .order_by(TuitionInvoice.month).all())


def stats_gender():
    rows = db.session.query(Child.gender, func.count(Child.id)).group_by(Child.gender).all()
    male = sum(cnt for g, cnt in rows if g == GenderEnum.MALE)
    female = sum(cnt for g, cnt in rows if g == GenderEnum.FEMALE)
    return {'male': male, 'female': female}
