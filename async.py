#비동기 프로그래밍
# 동기 프로그래밍에서 발생하는 대기 시간동안 다른 작업을 할 수 있게 하는 프로그래밍 방식

#동기식 -> 물을 끓이는 동안, 그 자리에서 계속 기다림
#비동기식 -> 물 끓이는 동안 반찬 준비 또는 카톡 또는 물 마시기 등

#asyncio 라이브러리(표준 라이브러리)

#Async + IO -> I/O(Input/Output) 작업에서 발생하는 대기 시간 동안 비동기
import asyncio

# 비동기용 함수 (coroutine 함수)
async def hello():
    print("hello")

# 비동기 함수를 호출() 하면, 즉시 실행되지 않고, coroutine 생성
# 코루틴 = 여러개 같이 동작하는 함수
# 비동기 함수를 실행 
#asyncio.run(hello())

coroutine = hello()
asyncio.run(coroutine)

# async def 코루틴 함수 생성
# 코루틴 함수 호출하면 즉시 실행되지 않고 코루틴을 생성
# 코루틴은 동시에 같이 실행되기 위한 함수들이다


