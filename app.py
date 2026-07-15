from typing import List
from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import (
    create_engine,
    Column,
    Integer,
    String,
    ForeignKey
)
from sqlalchemy.orm import (
    declarative_base,
    sessionmaker,
    relationship,
    Session
)

DATABASE_URL = "sqlite:///./classroom.db"
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)
Base = declarative_base()

class Classroom(Base):
    __tablename__ = "classrooms"
    id = Column(Integer, primary_key=True, index=True)
    class_name = Column(String(100), nullable=False)
    status = Column(String(20), nullable=False) # OPEN, CLOSED
    capacity = Column(Integer, nullable=False)
    students = relationship(
        "Student",
        back_populates="classroom"
    )

class Student(Base):
    __tablename__ = "students"
    id = Column(Integer, primary_key=True, index=True)
    student_code = Column(String(20), nullable=False, unique=True)
    full_name = Column(String(100), nullable=False)
    classroom_id = Column(
        Integer,
        ForeignKey("classrooms.id"),
        nullable=False
    )
    classroom = relationship(
        "Classroom",
        back_populates="students"
    )

Base.metadata.create_all(bind=engine)

class ClassroomCreate(BaseModel):
    class_name: str
    status: str = Field(pattern="^(OPEN|CLOSED)$")
    capacity: int = Field(gt=0)

class StudentCreate(BaseModel):
    student_code: str
    full_name: str
    classroom_id: int

class TransferClassRequest(BaseModel):
    new_classroom_id: int

class StudentResponse(BaseModel):
    id: int
    student_code: str
    full_name: str
    classroom_id: int
    model_config = ConfigDict(from_attributes=True)

class ClassroomDetailResponse(BaseModel):
    id: int
    class_name: str
    status: str
    capacity: int
    students: List[StudentResponse] = Field(default_factory=list)
    model_config = ConfigDict(from_attributes=True)

app = FastAPI(
    title="Classroom Student API"
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.post("/classrooms")
def create_classroom(
    data: ClassroomCreate,
    db: Session = Depends(get_db)
):
    classroom = Classroom(
        class_name=data.class_name,
        status=data.status,
        capacity=data.capacity
    )
    db.add(classroom)
    db.commit()
    db.refresh(classroom)
    return classroom

@app.post(
    "/students",
    response_model=StudentResponse
)
def create_student(
    data: StudentCreate,
    db: Session = Depends(get_db)
):
    # Check if classroom exists
    classroom = (
        db.query(Classroom)
        .filter(Classroom.id == data.classroom_id)
        .first()
    )
    if classroom is None:
        raise HTTPException(
            status_code=404,
            detail="Lớp học không tồn tại"
        )

    # Check classroom status
    if classroom.status != "OPEN":
        raise HTTPException(
            status_code=400,
            detail="Không thể thêm sinh viên vào lớp đã đóng"
        )

    # Check classroom capacity
    current_count = (
        db.query(Student)
        .filter(Student.classroom_id == data.classroom_id)
        .count()
    )
    if current_count >= classroom.capacity:
        raise HTTPException(
            status_code=400,
            detail="Lớp học đã đủ sinh viên, không thể thêm mới"
        )
    
    # Check if student_code already exists
    existing_student_code = db.query(Student).filter(Student.student_code == data.student_code).first()
    if existing_student_code:
        raise HTTPException(
            status_code=400,
            detail=f"Mã sinh viên '{data.student_code}' đã tồn tại"
        )

    student = Student(
        student_code=data.student_code,
        full_name=data.full_name,
        classroom_id=data.classroom_id
    )
    db.add(student)
    db.commit()
    db.refresh(student)
    return student

@app.get(
    "/classrooms/{classroom_id}",
    response_model=ClassroomDetailResponse
)
def get_classroom_detail(
    classroom_id: int,
    db: Session = Depends(get_db)
):
    classroom = (
        db.query(Classroom)
        .filter(Classroom.id == classroom_id)
        .first()
    )
    if classroom is None:
        raise HTTPException(
            status_code=404,
            detail="Lớp học không tồn tại"
        )
    
    # FIX: Filter students by classroom_id
    students_in_classroom = (
        db.query(Student)
        .filter(Student.classroom_id == classroom_id)
        .order_by(Student.id)
        .all()
    )
    
    return {
        "id": classroom.id,
        "class_name": classroom.class_name,
        "status": classroom.status,
        "capacity": classroom.capacity,
        "students": students_in_classroom
    }


@app.put(
    "/students/{student_id}/transfer",
    response_model=StudentResponse
)
def transfer_student(
    student_id: int,
    data: TransferClassRequest,
    db: Session = Depends(get_db)
):
    # 1. Tìm sinh viên theo student_id.
    student = (
        db.query(Student)
        .filter(Student.id == student_id)
        .first()
    )
    # 2. Nếu sinh viên không tồn tại, trả về 404 Not Found.
    if student is None:
        raise HTTPException(
            status_code=404,
            detail="Sinh viên không tồn tại"
        )

    # If the student is already in the new_classroom_id, no transfer is needed.
    # Return the current student information.
    if student.classroom_id == data.new_classroom_id:
        return student

    # 3. Tìm lớp học đích theo new_classroom_id.
    target_classroom = (
        db.query(Classroom)
        .filter(Classroom.id == data.new_classroom_id)
        .first()
    )
    # 4. Nếu lớp đích không tồn tại, trả về 404 Not Found.
    if target_classroom is None:
        raise HTTPException(
            status_code=404,
            detail="Lớp học đích không tồn tại"
        )

    # 5. Kiểm tra trạng thái lớp đích.
    # 6. Nếu lớp có trạng thái CLOSED, trả về 400 Bad Request.
    if target_classroom.status == "CLOSED":
        raise HTTPException(
            status_code=400,
            detail="Không thể chuyển sinh viên vào lớp đã đóng"
        )

    # 7. Đếm số sinh viên hiện tại của lớp đích.
    current_students_in_target = (
        db.query(Student)
        .filter(Student.classroom_id == data.new_classroom_id)
        .count()
    )

    # 8. Nếu số sinh viên hiện tại lớn hơn hoặc bằng sức chứa, trả về 400 Bad Request.
    if current_students_in_target >= target_classroom.capacity:
        raise HTTPException(
            status_code=400,
            detail="Lớp học đích đã đủ sinh viên, không thể chuyển vào"
        )

    # 9. Cập nhật classroom_id của sinh viên.
    student.classroom_id = data.new_classroom_id
    
    # 10. Lưu thay đổi bằng commit().
    db.commit()
    db.refresh(student) # Refresh to get updated student object

    # 11. Trả về thông tin sinh viên sau khi chuyển lớp.
    return student
