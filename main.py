import uvicorn
from fastapi import FastAPI
from fastapi.responses import FileResponse, PlainTextResponse

# 서버 하나를 대표하는 앱 객체
app = FastAPI()


# GET /hello 요청이 오면 이 함수가 응답한다
@app.get("/hello")
def hello():
    return {"message": "안녕하세요!!!!!!!!!!!! 하지호입니다."}


# GET /notice 요청에 공지 글을 글자 그대로 돌려준다
@app.get("/notice", response_class=PlainTextResponse)
def notice():
    return "오늘은 카피바라 온천 개장일입니다!"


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


# GET /tables/attendance 요청에 출석 보상표 CSV 파일을 돌려준다
@app.get("/tables/attendance")
def attendance_table():
    return FileResponse("tables/attendance_rewards.csv", media_type="text/csv")


# 이 파일을 직접 실행하면 Uvicorn으로 서버를 켠다
if __name__ == "__main__":
    uvicorn.run("main:app", reload=True, host="0.0.0.0")
