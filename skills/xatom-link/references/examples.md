# Acceptance examples

These examples only show how the generic commands can support real tasks. They are not dedicated APIs.

## Start a rehearsal

Wake the device first so a live session exists. The user then talks to the paired agent directly. The agent checks `session`, finds the device status and speaker tools with `tools`, reads the current values, writes the agreed values, and later writes the original values back. The agent remembers those values itself. Another paired agent on the same device does not take over this direct control.

## Taxi after rain

Morning context stays in the third-party agent's own memory. When the user later asks the device for a ride, the voice node routes the turn to the named agent or the default agent. That agent uses `tools` and `call` on endpoint tools such as place search and ride estimates, then `reply` so the device can speak the suggestion. This acceptance path stops at estimation and speech.

## Doll question

The user asks the device directly. After pairing, the local Xiaozhi persona does not answer. If the user did not name an agent, the default agent replies in its own persona, and the device speaks that reply.
