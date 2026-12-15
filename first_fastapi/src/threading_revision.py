import asyncio

async def f():


async def main():
    print("Before sleeping")
    await asyncio.sleep(2)
    print("After sleeping")




if __name__ == "__main__":
    asyncio.run(main())
