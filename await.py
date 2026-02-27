# await 키워드 = I/O 대기가 발생하는 순간, 실행권을 양보하는 키워드

import asyncio
import time

#동기식 실행시간 -> 약 6초
def task_a():
    print("A 시작")
    time.sleep(3)
    print("A 끝")

def task_b():
    print("B 시작")
    time.sleep(3)
    print("B 끝")

print("==== 동기 실행 ====")
sync_start = time.time()
task_a()
task_b()
sync_end = time.time()
print(f"{sync_end-sync_start:.2f}초")


#비동기식
async def coro_a():
    print("A 시작")
    await asyncio.sleep(3)
    print("A 끝")

async def coro_b():
    print("B 시작")
    await asyncio.sleep(3)
    print("B 끝")

async def main():
    a = coro_a()
    b = coro_b()
    await asyncio.gather(a, b)

print("==== 비동기 실행 ====")
async_start =time.time()
asyncio.run(main())
async_end = time.time()
print(f"{async_end-async_start:.2f}초")

