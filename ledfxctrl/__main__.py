import asyncio
import logging
from typing import Literal

import sacn
from aiohttp import ClientSession

from ledfxctrl.ledfx import LedFXClient

log = logging.getLogger(__name__)


LEDFX_ADDR = "127.0.0.1:8888"
SACN_HOST = "127.0.0.1"
DMX_UNIVERSE = 63999  # 1 -> 63999
DMX_CHANNEL = 1  # 1 -> 512


async def main():
    loop = asyncio.get_running_loop()
    http_session = ClientSession()
    ledfx = LedFXClient(http_session, LEDFX_ADDR)
    receiver = sacn.sACNreceiver(bind_address=SACN_HOST)

    @receiver.listen_on("availability")
    def callback_avail(universe: int, changed: Literal["timeout", "avalaible"]):
        if universe == DMX_UNIVERSE:
            log.info(f"Universe {DMX_UNIVERSE:05d} is now {changed}")

    @receiver.listen_on("universe", universe=DMX_UNIVERSE)
    def callback_data(packet: sacn.DataPacket):
        if packet.dmxStartCode == 0x00:  # Ignore non DMX data packets
            value = packet.dmxData[DMX_CHANNEL - 1]
            log.debug(f"Received value: {value}")

            asyncio.run_coroutine_threadsafe(ledfx.set_brightness(value / 255), loop)

    log.info(f"Now listening to {SACN_HOST}:u{DMX_UNIVERSE:05d}:ch{DMX_CHANNEL:03d}...")
    receiver.start()

    try:
        while True:
            await asyncio.sleep(1)
    finally:
        receiver.stop()
        await http_session.close()
        return


asyncio.run(main())
