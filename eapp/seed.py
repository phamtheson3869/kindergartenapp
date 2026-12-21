import hashlib
from datetime import date, datetime
from eapp import app, db
from eapp.models import (
    User, UserRoleEnum, Regulation, Classroom, Child,
    GenderEnum, HealthRecord, TuitionInvoice
)


def md5(pw):
    return hashlib.md5(pw.encode('utf-8')).hexdigest()


if __name__ == '__main__':
    with app.app_context():
        db.create_all()

        if Regulation.query.count() == 0:
            db.session.add(Regulation(
                base_tuition=1500000,
                meal_fee_per_day=25000,
                max_children_per_class=25,
                fever_threshold=37.5
            ))
            db.session.commit()

        if User.query.filter_by(username='admin').count() == 0:
            db.session.add(User(name='Quản trị viên', username='admin', password=md5('123456'),
                                user_role=UserRoleEnum.ADMIN))
        if User.query.filter_by(username='giaovien').count() == 0:
            db.session.add(User(name='cô Hà', username='giaovien', password=md5('123456'),
                                user_role=UserRoleEnum.USER))
        db.session.commit()

        if Classroom.query.count() == 0:
            db.session.add_all([
                Classroom(name='Lớp Mầm 1', teacher_name='Cô Nguyễn Thanh Hà'),
                Classroom(name='Lớp Chồi 1', teacher_name='Cô Lý Vũ Minh Thư'),
                Classroom(name='Lớp Lá 1', teacher_name='Cô Nguyễn Đỗ Mỹ Trà'),
            ])
            db.session.commit()

        if Child.query.count() == 0:
            c1 = Classroom.query.filter_by(name='Lớp Mầm 1').first()
            c2 = Classroom.query.filter_by(name='Lớp Chồi 1').first()
            c3 = Classroom.query.filter_by(name='Lớp Lá 1').first()
            db.session.add_all([
                Child(full_name='Nguyễn Gia Hân', birth_date=date(2024, 8, 10), gender=GenderEnum.FEMALE,
                      parent_name='Nguyễn Triều Nguyệt', parent_phone='0965544789', classroom_id=c1.id),
                Child(full_name='Trần Minh Khang', birth_date=date(2024, 5, 21), gender=GenderEnum.MALE,
                      parent_name='Trần Quốc Bảo', parent_phone='0909112233', classroom_id=c1.id),
                Child(full_name='Phạm Anh Tuấn', birth_date=date(2023, 9, 3), gender=GenderEnum.MALE,
                      parent_name='Phạm Thị Mai', parent_phone='0933778899', classroom_id=c2.id),
                Child(full_name='Đặng Ngọc Diệp', birth_date=date(2022, 1, 12), gender=GenderEnum.FEMALE,
                      parent_name='Đặng Thu Thảo', parent_phone='0944667788', classroom_id=c3.id),
            ])
            db.session.commit()

        if HealthRecord.query.count() == 0:
            gia_han = Child.query.filter_by(full_name='Nguyễn Gia Hân').first()
            minh_khang = Child.query.filter_by(full_name='Trần Minh Khang').first()
            gv = User.query.filter_by(username='giaovien').first()
            db.session.add_all([
                HealthRecord(child_id=gia_han.id, recorded_by=gv.id, record_date=date.today(),
                             weight=15.0, temperature=36.8, is_fever=False, note='Bình thường'),
                HealthRecord(child_id=minh_khang.id, recorded_by=gv.id, record_date=date.today(),
                             weight=14.2, temperature=38.1, is_fever=True, note='Sốt nhẹ, đã báo phụ huynh'),
            ])
            db.session.commit()

        print("Seed thanh cong! (admin/123456 | giaovien/123456)")
