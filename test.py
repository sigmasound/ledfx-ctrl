import time
from itertools import count

import sacn

sender = sacn.sACNsender(universeDiscovery=False)
sender.start()
sender.activate_output(63999)
assert sender[63999]
sender[63999].destination = "127.0.0.1"


try:
    for i in count():
        sender[63999].dmx_data = (i % 255,) + (0,) * 511
        time.sleep(1 / 62)
finally:
    sender.stop()
