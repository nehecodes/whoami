import httpx


class HTTPClient:
    def __init__(self):
        self.client = httpx.AsyncClient(
            timeout=httpx.Timeout(5.0),
            limits=httpx.Limits(max_connections=(100), max_keepalive_connections=20),
        )

    async def get(self, url: str, params: dict):
        response = await self.client.get(url=url, params=params)
        response.raise_for_status()
        return response.json()

    async def close(self):
        await self.client.aclose()


http_client = HTTPClient()
