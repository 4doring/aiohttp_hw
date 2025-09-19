import json

from aiohttp import web
from sqlalchemy.exc import IntegrityError, NoResultFound
from models import AsyncDbSession, Advertisement, close_orm, init_orm


@web.middleware
async def session_middleware(request: web.Request, handler):
    async with AsyncDbSession() as session:
        request.session = session
        response = await handler(request)
        return response


async def orm_context(app):
    await init_orm()
    yield
    await close_orm()


def get_http_error(message: str, exc_class):
    error_json = json.dumps({"error": message})
    return exc_class(text=error_json, content_type="application/json")


def validate_ad_data(json_data):
    if not json_data:
        raise get_http_error("No data provided for update", web.HTTPBadRequest)
    if "title" in json_data:
        if json_data["title"] is None or len(str(json_data["title"])) > 200:
            raise get_http_error("Title too max 200", web.HTTPBadRequest)
    if "author" in json_data:
        if json_data["author"] is None or len(str(json_data["author"])) > 50:
            raise get_http_error("Author name too max 50", web.HTTPBadRequest)
    allowed_fields = {"title", "description", "author"}
    invalid_fields = set(json_data.keys()) - allowed_fields
    if invalid_fields:
        raise get_http_error(f"Invalid fields: {invalid_fields}", web.HTTPBadRequest)


async def get_advertisement_by_id(ad_id: int, session):
    ad = await session.get(Advertisement, ad_id)
    if ad is None:
        raise get_http_error("Not found", web.HTTPNotFound)
    return ad


class AdvertisementView(web.View):

    @property
    def ad_id(self):
        return int(self.request.match_info["ad_id"])

    @property
    def session(self):
        return self.request.session

    async def get_advertisement(self):
        return await get_advertisement_by_id(self.ad_id, self.session)

    async def get(self):
        ad = await self.get_advertisement()
        return web.json_response(ad.dict)
    
 
    async def post(self):
        json_data = await self.request.json()
        validate_ad_data(json_data)
        for field in ("title", "description", "author"):
            if field not in json_data:
                raise get_http_error("Bad request", web.HTTPBadRequest)   
        new_ad = Advertisement(
            title=json_data["title"],
            description=json_data["description"],
            author=json_data["author"],
        )
        self.session.add(new_ad)
        await self.session.commit()
        await self.session.refresh(new_ad)
        return web.json_response(new_ad.dict, status=201)
    
    async def patch(self):
        json_data = await self.request.json()       
        validate_ad_data(json_data)
        allowed_fields = {"title", "description", "author"}
        ad = await self.get_advertisement()
        for field in allowed_fields:
            if field in json_data:
                setattr(ad, field, json_data[field])
        try:
            await self.session.commit()
            await self.session.refresh(ad)
        except Exception as e:
            await self.session.rollback()
            print(f"Database error during patch: {e}")
            raise get_http_error("Failed to update", web.HTTPBadRequest)
        return web.json_response(ad.dict, status=200)

    async def delete(self):
        ad = await self.get_advertisement()
        try:
            await self.session.delete(ad)
            await self.session.commit()
        except Exception as e:
            await self.session.rollback()
            print(f"Error deleting ad: {e}")
            raise get_http_error("Failed to delete", web.HTTPInternalServerError)
        return web.json_response({"status": "deleted"}, status=200)


app = web.Application()
app.cleanup_ctx.append(orm_context)
app.middlewares.append(session_middleware)


app.add_routes([
    web.get(r"/ads/{ad_id:\d+}", AdvertisementView),
    web.delete(r"/ads/{ad_id:\d+}", AdvertisementView),
    web.post(r"/ads", AdvertisementView),
    web.patch(r"/ads/{ad_id:\d+}", AdvertisementView),
])


if __name__ == "__main__":
    web.run_app(app, host="localhost", port=8080)