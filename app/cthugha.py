#!/usr/bin/env python3
'''
 Program: RLyehCthugha
    Name: A.D.            File: cthugha.py
    Date: 27 Nov 2026
   Notes:

........1.........2.........3.........4.........5.........6.........7.........8.........9.........0.........1.........2.........3..
'''

import logging
import signal
from types import FrameType
from threading import Event


# Application globals.
LOGGER = logging.getLogger('cthugha')
SHUTDOWN_EVENT = Event()


def main() -> None:
  """
  # Main

  Initialize the application and manage its execution lifecycle.
  """

  LOGGER.info('Starting RLyehCthugha...')

  try:
    # Wait for the application shutdown signal.
    # KNOWN RISK: If a signal arrives while wait() holds the event's internal
    # lock, calling set() from the signal handler may cause a deadlock.
    # This risk is currently accepted and should be revisited if intermittent
    # shutdown hangs are observed.
    SHUTDOWN_EVENT.wait()

  finally:
    # Perform application cleanup.
    LOGGER.info('Shutting down RLyehCthugha...')
    LOGGER.info('RLyehCthugha shutdown complete.')


def onExit(signalNumber: int, frame: FrameType | None) -> None:
  """
  # Application shutdown

  Signal the application to initiate a graceful shutdown.

  ## Properties

  | Property     | Type             | Description                         |
  |:-------------|:-----------------|:------------------------------------|
  | signalNumber | int              | Signal received by the application. |
  | frame        | FrameType | None | Current execution frame.            |

  """

  SHUTDOWN_EVENT.set()


# If cthugha.py is run instead of imported as a module,
# initialize the application and call the main() function.
if __name__ == '__main__':
  # Configure application logging.
  logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S',
  )

  # Register application shutdown signal handlers.
  signal.signal(signal.SIGINT, onExit)
  signal.signal(signal.SIGTERM, onExit)

  main()
