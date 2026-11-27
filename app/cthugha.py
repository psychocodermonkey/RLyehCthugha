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
import subprocess
from enum import IntEnum
from types import FrameType
from threading import Event


# Application globals.
LOGGER = logging.getLogger('cthugha')
SHUTDOWN_EVENT = Event()


class ExitCode(IntEnum):
  """Application exit codes."""

  SUCCESS = 0
  FAILURE = 1
  SAMBA_STARTUP = 10
  SAMBA_TERMINATED = 11
  HTTP_STARTUP = 20
  HTTP_TERMINATED = 21
  WORKER_STARTUP = 30
  WORKER_TERMINATED = 31


class Service:
  """Constants for service lifecycle configuration."""

  CHECK_INTERVAL = 1.0
  SHUTDOWN_TIMEOUT = 5.0


def main() -> ExitCode:
  """
  # Main

  Initialize the application, supervise services, and manage
  the application execution lifecycle.
  """

  LOGGER.info('Starting RLyehCthugha...')

  sambaProcess: subprocess.Popen[bytes] | None = None
  exitCode = ExitCode.SUCCESS

  try:
    # Start Samba.
    sambaProcess = startSamba()

    if sambaProcess is None:
      return ExitCode.SAMBA_STARTUP

    # Monitor service health and wait for application shutdown.
    # KNOWN RISK: If a signal arrives while wait() holds the event's internal
    # lock, calling set() from the signal handler may cause a deadlock.
    # This risk is currently accepted and should be revisited if intermittent
    # shutdown hangs are observed.
    while not SHUTDOWN_EVENT.wait(Service.CHECK_INTERVAL):
      returnCode = sambaProcess.poll()

      if returnCode is not None:
        LOGGER.error('Samba terminated unexpectedly (exit code: %d).', returnCode)
        exitCode = ExitCode.SAMBA_TERMINATED
        break

  except Exception:
    LOGGER.exception('Unhandled application failure.')
    exitCode = ExitCode.FAILURE

  finally:
    # Perform application cleanup.
    LOGGER.info('Shutting down RLyehCthugha...')

    if sambaProcess is not None:
      try:
        stopSamba(sambaProcess)
      except Exception:
        LOGGER.exception('Failed to stop Samba.')
        if exitCode == ExitCode.SUCCESS:
          exitCode = ExitCode.FAILURE

    LOGGER.info('RLyehCthugha shutdown complete.')

  return exitCode


def startSamba() -> subprocess.Popen[bytes] | None:
  """
  # Start Samba

  Launch Samba as a foreground child process managed by the application.
  """

  LOGGER.info('Starting Samba...')

  try:
    sambaProcess = subprocess.Popen(['smbd', '--foreground', '--no-process-group'])

  except OSError:
    LOGGER.exception('Failed to start Samba.')
    return None

  LOGGER.info('Samba process launched (PID: %d).', sambaProcess.pid)

  return sambaProcess


def stopSamba(sambaProcess: subprocess.Popen[bytes]) -> None:
  """
  # Stop Samba

  Gracefully terminate and reap the Samba child process.

  ## Properties

  | Property     | Type                    | Description          |
  |:-------------|:------------------------|:---------------------|
  | sambaProcess | subprocess.Popen[bytes] | Samba child process. |

  """

  if sambaProcess.poll() is not None:
    return

  LOGGER.info('Stopping Samba...')

  sambaProcess.terminate()

  try:
    sambaProcess.wait(timeout=Service.SHUTDOWN_TIMEOUT)

  except subprocess.TimeoutExpired:
    LOGGER.warning('Samba shutdown timed out. Forcing termination.')
    sambaProcess.kill()
    sambaProcess.wait()

  LOGGER.info('Samba stopped.')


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

  raise SystemExit(main())
