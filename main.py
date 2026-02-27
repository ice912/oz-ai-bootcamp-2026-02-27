from tokenize import Special
from sqlalchemy import select

import anyio
from contextlib import asynccontextmanager
from fastapi import FastAPI, Path, Query, Body, status, HTTPException, Depends, BackgroundTasks

from db_connection import SessionFactory, get_session
from models import User
from schema import UserSignUpRequest, UserResponse, UserUpdateRequest

from typing import List

def send_email(name: str):
    import time
    time.sleep(5)
    print(f"{name}에게 이메일 전송이 완료되었습니다.")

# users = [
#     {"id":1, "name":"alex", "age":20},
#     {"id":2, "name":"bob", "age":30},
#     {"id":3, "name":"chris", "age":40},
#         {"id":3, "name":None},
# ]

# id(사용자가 정한 id) / password
#id(=nickname, username)
# alexzzang

@asynccontextmanager
async def lifespan(_):
    limiter = anyio. to_thread.current_default_thread_limiter()
    limiter.total_tokens =200
    yield

app = FastAPI()

#전체 사용자 조회 API
@app.get("/users",
        status_code=status.HTTP_200_OK, 
        response_model=List[UserResponse])
def get_users_handlers(session = Depends(get_session)):
    #statement = 구문 -> SELECT * FROM user
    stmt = select(User)
    result = session.execute(stmt)
    #[user1, user2, ...]
    users = result.scalars().all()
    return users

#단일 사용자 조회 API
# {user_id}번 사용자 조회 API
# Path + Parameter 동적으로 바뀌는 값을 한 번에 처리
#Path Parameter type hint 명시한 타입에 맞는지 검사와 보장

# ?field = id -> id 값만 반환
# ?field = name -> name 값만 반환
# 없으면 -> id, name 반환
#http -> /users/abc -> if isinstance
#회원 검색 API
@app.get("/users/search/",
        status_code=status.HTTP_200_OK, 
        response_model=UserResponse)
def search_user_handler(
    name:str = Query(..., min_length=2), #필수값(required) 
    age: int = Query(None, ge=1) # default 값 지정 -> 선택적(optional)
):
    return{"name": name,"age":age}

@app.get("/users/{user_id}",
        status_code=status.HTTP_200_OK, 
        response_model=UserResponse)
def get_user_handler(
    user_id: int = Path(..., ge=1, description="사용자의 ID"), #greater than or equal to
# field: str = Query(None, description="출력할 필드 선택(id 또는 name)")
session = Depends(get_session)
):
        stmt = select(User).where(User.id == user_id)
        result = session.execute(stmt)
        user = result.scalar() #1개의 데이터를 가져올 때

        if user is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="존재하지 않는 사용자 ID입니다."
            )
        # if user_id > len(users):
        #     raise HTTPException(
        #         status_code=status.HTTP_404_NOT_FOUND,
        #         detail="존재하지 않는 사용자의 ID입니다.",
        #     )

        # user = users[user_id - 1]

        # if field in ("id", "name"):
        #     return {field: user[field]}
        return user

# 사용자 정보 수정 API
# PUT -> {name, age} 한번에 교체 => 리퍼폰
# PATCH -> name | age 하나씩 교체 => 부품 교체
@app.patch("/users/{user_id}", status_code=status.HTTP_200_OK, response_model=UserResponse)
def update_user_handler(
    user_id: int = Path(..., ge=1),
    body: UserUpdateRequest = Body(...),

    #Pesudo Code
    #user_id 검증
    #사용자 조회

    #수정할 새로운 데이터...
):
    
    # if user_id > len(users):
    #     raise HTTPException(
    #         status_code=status.HTTP_404_NOT_FOUND,
    #         detail="존재하지 않는 사용자의 ID입니다.",
    #     )
    
    if body.name is None and body.age is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="수정할 데이터가 없습니다."
        )
    

    with SessionFactory()as session:
        stmt=select(User).where(User.id==user_id)
        result = session.execute(stmt)
        user = result.scalar()
        
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="존재하지 않는 사용자 ID입니다."
            )
        
        if body.name is not None:
            user.metadataname=body.name
    
        if body.age is not None:
            user.age = body.age

        session.commit()

    #사용자 정보 조회 수정
    # user = users[user_id - 1]
    
    # if body.name is not None:
    #     user["name"]=body.name
    
    # if body.age is not None:
    #     user["age"] = body.age
    # 응답 반환

    

    #Path -> 자원을 식별
    #Query -> 조회 추가 정보(필터링, 정렬 등)
    #Resquest Body 
    return user

# gt 초과
# ge 이상
# lt 미만
# le 이하
# max_digits 최대 자리수

# @app.get("/users/{user_id}")
# def get_user_hander(user_id: int):
#     #1, 2, 3, 4
#     #0, -1, -2, ...
#     if user_id < 1:
#         return {"msg":"잘못된 user_id 값입니다."}
#     return users[user_id - 1]

#GET /users/1
#GET /users/2

#HTTP Method: GET, POST, PUT, PATCH, DELETE

# 1번 댓글(comment) 조회
# GET / comments/1

# 10번 댓글 삭제
# DELETE /comments / 10

#새로운 댓글 생성
# POST /comments

# 요청 = HTTP Method(동작, verb) + URL(대상, object)

#Query Parameter
#google.com/search ?q=python
# -> ?key=value 형태로 Path 뒤에 붙는 값
#회원가입 API
@app.post("/users/sign-up", status_code=201, 
    # 서버에서 원하는 데이터 형식으로 응답이 반환되는지 검증
    # 노출되면 안 되는 값을 자동으로 제거
    # API 문서에 예상되는 응답 출력
        response_model=UserResponse
        )
def sign_up_handler(body: UserSignUpRequest,
                    background_tasks:BackgroundTasks,
                    session = Depends(get_session)):
    #핸들러 함수에 선언한 매개변수의 타입힌트가 BaseModel을 상속 받은 경우,
    #요청 본문에서 가져옴
    #데이터를 가져오면서, 타입힌트에 선언한 데이터 구조와 맞는지 검사
    #body = UserSignUpRequest
    #body 데이터가 문제 없으면 핸들러 함수로 전달
    #body 데이터 문제 있으면 422 에러
    #SQLAlachemy ORM을 통해 새로운 user 인스턴스 생성
    #id 
    new_user = User(name=body.name, age=body.age)

    #DB 작업 단위 & 임시 저장소
    #with 문 벗어나는 순간 close()가 자동 호출
    # session = SessionFactory()

    #DB 작업 단위 & 임시 저장소
    # session = SessionFactory()
    # try:
    #     session.add(new_user)
    #     session.commit() #DB에 저장
    # finally:
    #     #항상 close()가 호출 -> 연결 종료
    #     session.close()
    # with SessionFactory() as session:
    session.add(new_user)
    session.commit() #DB에 저장
    #e-mail 전송
    send_email(name=body.name)

    #이메일 전송 작업을 BT에 등록
    background_tasks.add_task(send_email, body.name) #addEventListener("click")
    return new_user

#사용자 삭제(회원 탈퇴)API
@app.delete("/users/{user_id}",
            status_code=status.HTTP_204_NO_CONTENT,
)
def delete_user_handler(user_id: int = Path(..., ge=1),
                        session = Depends(get_session)
                        ):
        stmt = select(User).where(User.id == user_id)
        result = session.execute(stmt)
        user = result.scalar()

        if user is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="존재하지 않는 사용자 ID 입니다.",
            )
        
        session.delete(user)
        session.commit()
#             status_code=status.HTTP_204_NO_CONTENT, #응답 본문 없음
#             )
# def delete_user_handler(
#     #user_id ->0 또는 음수 => 422 에러(FastAPI)
#     user_id: int = Path(...,ge=1),
# ):
#     if  user_id > len(users):
#         raise HTTPException(
#             status_code=status.HTTP_404_NOT_FOUND,
#             detail="존재하지 않는 사용자의 ID입니다."
#         )
#     user = users[user_id - 1]
#     users.remove(user)
    #return