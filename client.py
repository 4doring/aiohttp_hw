import asyncio
import aiohttp


async def main():
    async with aiohttp.ClientSession() as session:

        print("Создание нового объявления (POST /ads)")
        response = await session.post(
            'http://localhost:8080/ads',
            json={
                "title": "Продам ноутбук",
                "description": "MacBook, состояние отличное",
                "author": "Алексей"
            }
        )
        print("Ответ сервера:", await response.json())
        print("Статус:", response.status)
        ad_data = await response.json()
        ad_id = ad_data["id"]
        print(f"Создано объявление с ID: {ad_id}\n")

        
        print("Получение существующего объявления (GET /ads/{id})")
        response = await session.get(f'http://localhost:8080/ads/{ad_id}')
        print("Ответ сервера:", await response.json())
        print("Статус:", response.status)


        print("Удаление объявления (DELETE /ads/{id})")
        response = await session.delete(f'http://localhost:8080/ads/{ad_id}')
        print("Ответ сервера:", await response.json())
        print("Статус:", response.status)


        print("Попытка получить удаленное объявление (статус 404)")
        response = await session.get(f'http://localhost:8080/ads/{ad_id}')
        print("Ответ сервера:", await response.json())
        print("Статус:", response.status)


        print("Попытка создать объявление без обязательных полей (статус 400)")
        response = await session.post(
            'http://localhost:8080/ads',
            json={"title": "Только заголовок"}
        )
        print("Ответ сервера:", await response.json())
        print("Статус:", response.status)


        print("Попытка получить объявление с несуществующим ID (например, 2333)")
        response = await session.get('http://localhost:8080/ads/2333')
        print("Ответ сервера:", await response.json())
        print("Статус:", response.status)


        print("Попытка удалить несуществующее объявление (статус 404)")
        response = await session.delete('http://localhost:8080/ads/2333')
        print("Ответ сервера:", await response.json())
        print("Статус:", response.status)


        print("Обновление существующего объявления (PATCH /ads/{id})")
        response = await session.post(
            'http://localhost:8080/ads',
            json={
                "title": "Старый заголовок",
                "description": "Старое описание",
                "author": "Старый автор"
            }
        )
        old_ad = await response.json()
        print("Старое объявление:", old_ad)
        ad_update_id = old_ad["id"]
        response = await session.patch(
            f'http://localhost:8080/ads/{ad_update_id}',
            json={"title": "Новый заголовок", "description": "Новое описание"}
        )
        new_ad = await response.json()
        print("Новое объявление:", new_ad)
        print("Статус:", response.status)


if __name__ == "__main__":
    asyncio.run(main())