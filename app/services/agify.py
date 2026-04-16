import httpx
from app.clients.http_client import http_client
from app.config import settings

agify_url = settings.agify_url


async def get_age(name: str) -> dict:
    try:
        response = await http_client.client.get(url=agify_url, params={"name": name})
        if response.status_code == 429:
            return {
                "error": "Upstream rate limit reached, try again later",
                "data": None,
            }
        if response.status_code == 200:
            result = response.json()
            age = result.get("age")
            if age is None:
                return {"age": None, "age_group": None}
            if age <= 12:
                age_group = "child"
            elif age <= 19:
                age_group = "teenager"
            elif age <= 59:
                age_group = "adult"
            else:
                age_group = "senior"
            return {"age": age, "age_group": age_group}
        return {
            "error": f"Unexpected status {response.status_code}",
            "data": None,
        }
    except httpx.TimeoutException:
        return {"error": "Request to Agify timed out", "data": None}
    except httpx.HTTPStatusError as e:
        return {"error": f"Agify returned bad status: {e}", "data": None}
    except httpx.RequestError:
        return {"error": "Network error", "data": None}
    except Exception as e:
        return {"error": "Some exception occurred", "data": None, "detail": str(e)}
