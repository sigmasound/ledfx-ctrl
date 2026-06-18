import logging
from typing import Literal

from aiohttp import ClientError, ClientSession

log = logging.getLogger(__name__)


class LedFXClient:
    def __init__(self, session: ClientSession, host: str) -> None:
        self.session = session
        self.host = host

    async def request(
        self,
        url: str,
        method: Literal["get", "put", "post"] = "get",
        json: dict | None = None,
    ) -> None:
        try:
            async with self.session.request(
                url=f"http://{self.host}{url}",
                method=method,
                json=json,
                raise_for_status=True,
            ) as resp:
                resp = await resp.json()

        except ClientError as e:
            log.error(f"Error while sending query: {e}")
            return

        match resp.get("status"):
            case "success":
                log.debug(f"LedFX success: {resp['payload']['reason']}")
            case "failed":
                log.error(f"LedFX error: {resp}")
            case unknown:
                log.warning(f"Unexpected {unknown} response status from LedFX")

    async def set_brightness(self, value: float) -> None:
        await self.request(
            "/api/config", method="put", json={"global_brightness": value}
        )

    async def set_colors(self, primary: str, secondary: str) -> None:
        await self.request(
            "/api/colors",
            method="post",
            json={
                "@primary": primary,
                "@secondary": secondary,
                "@primary-to-secondary": f"linear-gradient(90deg, {primary} 0%, {secondary} 100%)",
            },
        )
