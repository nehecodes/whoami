import httpx
from app.clients.http_client import http_client
from app.config import settings

nationalize_url = settings.nationalize_url


async def get_nationality(name: str) -> dict:
    try:
        response = await http_client.client.get(
            url=nationalize_url, params={"name": name}
        )
        if response.status_code == 429:
            return {
                "error": "Upstream rate limit reached, try again later",
                "data": None,
            }
        if response.status_code == 200:
            result = response.json()
            countries = result.get("country", [])
            if not countries:
                return {
                    "error": "No nationality data available for the provided name",
                    "data": None,
                }
            best = max(countries, key=lambda x: x["probability"])
            best["country_probability"] = best.pop("probability")
            best["country_probability"] = round(best["country_probability"], 2)
            return best
        return {
            "error": f"Unexpected status {response.status_code}",
            "data": None,
        }
    except httpx.TimeoutException:
        return {"error": "Request to Nationalize timed out", "data": None}
    except httpx.HTTPStatusError as e:
        return {"error": f"Nationalize returned bad status: {e}", "data": None}
    except httpx.RequestError:
        return {"error": "Network error", "data": None}
    except Exception as e:
        return {"error": "Some exception occurred", "data": None, "detail": str(e)}
