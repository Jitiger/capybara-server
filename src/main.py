import os.path
import sys
from datetime import datetime, timedelta, timezone

import uvicorn
from fastapi import Depends, FastAPI, HTTPException
from fastapi.responses import FileResponse, PlainTextResponse
from fastapi.security import HTTPBearer
from pydantic import BaseModel
from supabase_auth.errors import AuthApiError

from src.core.supabase import make_supabase_client

# 서버 하나를 대표하는 앱 객체
app = FastAPI()

# HTTP(S) Request에서 헤더에 있는 "Bearer"를 의미
bearer_scheme = HTTPBearer()


# 토큰을 검사해서 누구인지 알아내는 함수
def get_current_user(credentials=Depends(bearer_scheme)):
    # 요청 헤더에 토큰이 없으면 401 에러
    if credentials is None:
        raise HTTPException(status_code=401, detail="로그인이 필요합니다.")

    # 수파베이스 연결
    client = make_supabase_client()

    # 클라이언트가 넘겨준 Bearer 토큰을 통해 수파베이스에게 누구인지 물어본다
    try:
        result = client.auth.get_user(credentials.credentials)
    except AuthApiError:
        raise HTTPException(status_code=401, detail="로그인이 필요합니다.")

    # 있다면? 계정 ID를 반환
    return {"user_id": result.user.id}


# GET /player 요청에 그 계정이 저장해 둔 진행 데이터를 돌려준다. 저장한 적이 없으면 {}를 돌려준다
@app.get("/player")
def get_player(user=Depends(get_current_user)):
    # 수파베이스 연결
    client = make_supabase_client()

    result = (
        client.table("player_data")  # 해당 테이블에서
        .select("data")  # 해당 컬럼의 데이터를 선택
        .eq("user_id", user["user_id"])  # 유저 ID가 같은 것만
        .execute()
    )

    # 아직 저장한 적이 없으면 빈 객체를 돌려준다
    if not result.data:
        return {}

    return result.data[0]["data"]


# POST /player 요청이 오면 그 계정의 진행 데이터를 본문의 내용으로 통째로 바꾼다
@app.post("/player")
def save_player(player_data: dict, user=Depends(get_current_user)):
    # 수파베이스 연결
    client = make_supabase_client()

    # upsert와 update의 차이점: 넘겨주지 않은 데이터는 null이 아니라 기존 것을 쓴다
    client.table("player_data").upsert(
        {
            "user_id": user["user_id"],
            "data": player_data,
        },
        on_conflict="user_id",
    ).execute()

    return player_data


# 플레이어의 재화와 업그레이드 정보를 담는 곳
currencies = {}
upgrades = {}


# GET /player/currency 요청에 저장해 둔 재화를 돌려준다
@app.get("/player/currency")
def get_currency():
    return currencies


# POST /player/currency 요청이 오면 본문의 재화로 통째로 바꾼다
@app.post("/player/currency")
def save_currency(currency_data: dict):
    currencies.clear()
    currencies.update(currency_data)
    return currencies


# GET /player/upgrade 요청에 저장해 둔 업그레이드를 돌려준다
@app.get("/player/upgrade")
def get_upgrade():
    return upgrades


# POST /player/upgrade 요청이 오면 본문의 업그레이드로 통째로 바꾼다
@app.post("/player/upgrade")
def save_upgrade(upgrade_data: dict):
    upgrades.clear()
    upgrades.update(upgrade_data)
    return upgrades


# GET / 요청에 서버가 살아 있다고 알린다
@app.get("/")
def root():
    return "카피바라 서버"


# GET /hello?name=몽일 요청에 이름을 넣어 인사한다
@app.get("/hello")
def hello(name: str = "카피바라"):
    return {"message": f"안녕하세요, {name}님"}


# GET /notice 요청에 공지 글을 글자 그대로 돌려준다
@app.get("/notice", response_class=PlainTextResponse)
def notice():
    return "오늘은 카피바라 온천 개장일입니다!"


# GET /image/capybara 요청에 카피바라 그림 파일을 돌려준다
@app.get("/image/capybara")
def capybara():
    return FileResponse("images/capybara.png")


# 경로 매개변수: 경로를 변수로 받는다
# GET /image/{name} 요청에 name과 같은 이름의 그림을 돌려준다
@app.get("/image/{name}")
def image(name: str):
    """name에 따라 이미지를 제공합니다"""
    if os.path.exists(f"images/{name}.png"):
        return FileResponse(f"images/{name}.png")
    else:
        raise HTTPException(status_code=404, detail="그런 이미지는 없습니다.")


# GET /images/gohome1 요청에 그림 파일을 돌려준다
@app.get("/images/gohome1")
def gohome1_image():
    return FileResponse("images/gohome1.png")


# GET /images/gohome2 요청에 그림 파일을 돌려준다
@app.get("/images/gohome2")
def gohome2_image():
    return FileResponse("images/gohome2.jpg")


# GET /images/gohome3 요청에 그림 파일을 돌려준다
@app.get("/images/gohome3")
def gohome3_image():
    return FileResponse("images/gohome3.jpg")


# GET /tables/attendance 요청에 Supabase의 출석 보상표를 CSV 글자로 만들어 돌려준다
# 게임이 이 주소에서 CSV를 받아 읽으므로 머리글과 열 차례를 파일로 주던 때와 똑같이 맞춘다
@app.get("/tables/attendance")
def attendance_table():
    # 수파베이스 연결
    client = make_supabase_client()

    result = (
        client.table("attendance_rewards")  # 해당 테이블에서
        .select("day,type,amount")  # 해당 컬럼의 데이터를 선택
        .order("day")  # 1일차부터 차례로 정렬
        .execute()
    )

    # 머리글 한 줄을 먼저 두고 보상을 한 줄씩 이어 붙인다
    lines = ["day,type,amount"]
    for reward in result.data:
        lines.append(f"{reward['day']},{reward['type']},{reward['amount']}")

    return PlainTextResponse("\n".join(lines) + "\n", media_type="text/csv")


# GET /tables/attendance_reward 요청에 Supabase의 출석 보상표를 JSON으로 돌려준다
# JsonUtility는 맨 바깥이 목록인 JSON을 읽지 못하므로 rewards라는 이름을 붙여 보낸다
@app.get("/tables/attendance_reward")
def attendance_reward():
    # 수파베이스 연결
    client = make_supabase_client()

    result = (
        client.table("attendance_rewards")  # 해당 테이블에서
        .select("day,type,amount")  # 해당 컬럼의 데이터를 선택
        .order("day")  # 1일차부터 차례로 정렬
        .execute()
    )

    return {"rewards": result.data}


# GET /tables/upgrade_specs 요청에 Supabase의 업그레이드 스펙 표를 JSON으로 돌려준다
# JsonUtility는 맨 바깥이 목록인 JSON을 읽지 못하므로 specs라는 이름을 붙여 보낸다
@app.get("/tables/upgrade_specs")
def upgrade_specs():
    # 수파베이스 연결
    client = make_supabase_client()

    result = (
        client.table("upgrade_specs")  # 해당 테이블에서
        .select("type,display_name,description_format,cost_currency_type,base_cost,cost_growth_rate,effect_per_level,max_level")  # 해당 컬럼의 데이터를 선택
        .execute()
    )

    # 게임은 type 글자로 업그레이드를 찾으므로 줄 순서는 정하지 않는다
    return {"specs": result.data}


# GET /add?number1=1&number2=2 요청에 두 수를 더해 돌려준다
# 교안은 /add, 수업은 /calculate/add를 쓰므로 두 주소 다 받는다
@app.get("/add")
@app.get("/calculate/add")
def add(number1: int, number2: int):
    return {"result": number1 + number2}


# GET /sub?number1=5&number2=2 요청에 앞의 수에서 뒤의 수를 빼 돌려준다
@app.get("/sub")
@app.get("/calculate/sub")
def sub(number1: int, number2: int):
    return {"result": number1 - number2}


# GET /mul?number1=3&number2=4 요청에 두 수를 곱해 돌려준다
@app.get("/mul")
@app.get("/calculate/mul")
def mul(number1: int, number2: int):
    return {"result": number1 * number2}


# GET /div?number1=7&number2=2 요청에 앞의 수를 뒤의 수로 나눠 돌려준다
@app.get("/div")
@app.get("/calculate/div")
def div(number1: int, number2: int):
    # 0으로는 나눌 수 없으므로 400으로 답한다
    if number2 == 0:
        raise HTTPException(status_code=400, detail="0으로 나눌 수 없습니다.")
    return {"result": number1 / number2}


# 한국 시간(UTC+9)
KST = timezone(timedelta(hours=9))


# GET /time 요청에 서버의 지금 시각을 돌려준다
@app.get("/time")
def server_time():
    now = datetime.now(KST)
    return {"now": now.isoformat(timespec="seconds")}


# 가입과 로그인 요청이 같이 쓰는 본문의 모양. 필드 이름이 JSON의 키가 된다
class AccountRequest(BaseModel):
    email: str
    password: str


# POST /auth/register 요청이 오면 Supabase Auth에 가입시킨다
@app.post("/auth/register")
def register(body: AccountRequest):
    client = make_supabase_client()

    try:
        result = client.auth.sign_up({"email": body.email, "password": body.password})
    except AuthApiError as error:
        # 중복된 계정이면 에러코드 400과 이유를 반환한다
        if error.code == "user_already_exists":
            raise HTTPException(status_code=400, detail="이미 가입한 이메일입니다.")
        raise

    return {"email": body.email, "access_token": result.session.access_token}


# POST /auth/login 요청이 오면 Supabase Auth에 로그인하고 이메일과 토큰을 돌려준다
@app.post("/auth/login")
def login(body: AccountRequest):
    client = make_supabase_client()

    try:
        result = client.auth.sign_in_with_password({"email": body.email, "password": body.password})
    except AuthApiError:
        # 없거나 틀린 계정은 401로 반환한다
        raise HTTPException(status_code=401, detail="이메일 또는 비밀번호가 올바르지 않습니다.")

    return {"email": body.email, "access_token": result.session.access_token}


# 이 파일을 직접 실행하면 Uvicorn으로 8000번 문을 열고 서버를 켠다
if __name__ == "__main__":
    # python src/main.py로 켜면 src 폴더가 경로의 맨 앞에 와서 src 패키지를 찾지 못한다.
    # 프로젝트 폴더를 경로에 넣어 "src.main:app"을 찾을 수 있게 한다
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    uvicorn.run("src.main:app", reload=True, host="0.0.0.0", port=8000)
