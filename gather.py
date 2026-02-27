# gather = 모으다

# coroutine 동시에 실행되는 함수들
import asyncio

async def hello():
    print("hello")

coro1 = hello()
coro2 = hello()

async def main():
    await asyncio.gather(coro1, coro2)

asyncio.run(main())

#비동기 실행 흐름 2개로 분리 -> 동기식으로 동작
#비동기 문법을 썼다고 반드시 비동기로 동작하는 것은 아니다
# asyncio.run(coro1)
# asyncio.run(coro2)

#coroutine은 동시에 같이 실행되기 위한 함수들이다.
# 하나만 실행될 경우 비동기로 작성할 이유가 없다.
# 비동기 문법을 쓰더라도 실제 프로그램의 동작은 동기식일수 있다.
# gather()를 사용하여 coroutine을 동시 실행하도록 할 수 있다.