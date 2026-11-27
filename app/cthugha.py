#!/usr/bin/env python3
'''
 Program: RLyehCthugha
    Name: A.D.            File: main.py
    Date: 27 Nov 2026
   Notes:

........1.........2.........3.........4.........5.........6.........7.........8.........9.........0.........1.........2.........3..
'''

import atexit

SYMBOLS = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
SYMBOLS = SYMBOLS + SYMBOLS.lower() + '1234567890 !?.'

def main():
  # Code Beginning ----
  msg = "Hello World!"
  oprs = [msg.lower, msg.upper, msg.capitalize, msg.swapcase, msg.title]

  for m in oprs:
    print(m())

# Make sure we clean up anything we need to do if someone aborts the script
def onExit():
  try:
    # Try and do any clean up, error check as necessary
    pass
  except Exception:
    # Deal with errors, or just ignore them by leaving this as "pass"
    pass
  return

# If the main.py is run (instead of imported as a module),
# call the main() function:
if __name__ == '__main__':
# Register the function to execute on ending the script
  atexit.register(onExit)
  main()
