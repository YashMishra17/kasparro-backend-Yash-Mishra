import asyncio
import httpx

async def request_with_backoff(client, method, url, **kwargs):
    backoff = 1
    for _ in range(5):
        resp = await client.request(method, url, **kwargs)
        if resp.status_code < 500:
            return resp
        await asyncio.sleep(backoff)
        backoff *= 2
    resp.raise_for_status()
