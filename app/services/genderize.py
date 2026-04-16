import httpx
from app.clients.http_client import http_client
from app.config import settings

genderize_url = settings.genderize_url


async def get_gender(name: str) -> dict:
    try:
        response = await http_client.client.get(
            url=genderize_url, params={"name": name}
        )
        if response.status_code == 429:
            return {
                "error": "Upstream rate limit reached, try again later",
                "data": None,
            }
        if response.status_code == 200:
            result = response.json()
            if result["gender"] is None:
                return {
                    "error": "No prediction available for the provided name",
                    "data": None,
                }
            result["sample_size"] = result.pop("count")
            result["gender_probability"] = result.pop("probability")
            result["gender_probability"] = round(result["gender_probability"], 2)
            result.pop("is_confident", None)
            return result
        return {
            "error": f"Unexpected status {response.status_code}",
            "data": None,
        }
    except httpx.TimeoutException:
        return {"error": "Request to Genderize timed out", "data": None}
    except httpx.HTTPStatusError as e:
        return {"error": f"Genderize returned a bad status: {e}", "data": None}
    except httpx.RequestError:
        return {"error": "Network error", "data": None}
    except Exception as e:
        return {"error": "Some error occurred", "data": None, "detail": str(e)}
