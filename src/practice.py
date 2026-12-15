# 주석은 #으로 시작한다
"""
여러 줄 주석은 따옴표 세 개로 감싼다.
파이썬은 문법이 간결하고 키워드가 35개뿐이다.
AI · 웹 · 앱 서비스를 빠르게 만들 수 있고, AI 라이브러리가 많다.
"""

# 1. 변수: 자료형(문자, 숫자, bool)을 적지 않는다
gold = 100
name = "카피바라"
isFever = False
print(gold)
print(name)
print(isFever)


# 2. 함수: def로 선언하고, 매개변수와 반환 타입은 힌트로 적는다
# 3. 세미콜론과 중괄호를 쓰지 않고 들여쓰기로 구분한다
def add(num1: int, num2: int) -> int:
    return num1 + num2


print(add(3, 2))

# 4. 조건문: &&, || 대신 and, or를 쓴다
if gold >= 100 and isFever:
    print("피버모드 활성화!")
else:
    print("피버모드가 아닙니다.")
