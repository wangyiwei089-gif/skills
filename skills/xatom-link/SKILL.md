---
name: xatom-link
description: Connect this agent to a paired XAtom or Xiaozhi device. Use when the user wants to pair with a device, listen for device turns, call device or endpoint tools, or speak through the device.
license: MIT
---

# XAtom Link

This skill lets a third-party agent talk to a paired Xiaozhi/XAtom device through the public bridge. It is not a device-side runtime skill. After pairing, this agent only receives turns routed to itself.

Use the CLI in `scripts/xatom`. It needs Python 3 and already talks to `https://link.xatom.xyz`. After pairing, the CLI stores `agentToken` locally. Do not print or share that token.

## When to use

- The user says they want to connect this agent to XAtom, Xiaozhi, or a named device.
- The user asks this agent to listen to the device, answer a device question, operate the device, or speak on the device.
- A background `listen` returns a device turn that belongs to this agent.

## Pairing

1. Ask the user for the 6-digit pairing code spoken by the device.
2. Run `scripts/xatom pair <code>`.
3. Confirm the returned alias, device alias, and whether this agent is the default.
4. Start `scripts/xatom listen` in the background. This command keeps waiting until a device turn arrives. After you `reply`, start `listen` again immediately.

The device user starts pairing by asking the device to connect this agent by name. This skill does not invent a pairing code.

## Device turns

When `listen` returns a `turn`:

1. Answer with this agent's own memory and persona.
2. If the answer needs device or external capability, run `scripts/xatom tools`, then `scripts/xatom call`. Do not invent tool results.
3. Send the final spoken reply with `scripts/xatom reply <turnId> <text>`.
4. Start `scripts/xatom listen` again in the background.

`listen` only returns turns routed to this agent. A turn named for another paired agent will not appear here.

If the device has no live session, tool calls and speech return `session_unavailable`. Ask the user to wake the device, then retry.

## Direct device tasks

If the user talks to this agent directly and wants the device to act:

1. `scripts/xatom session` to confirm the live session.
2. `scripts/xatom tools` to discover current device and endpoint tools.
3. `scripts/xatom call <source> <name> <json-arguments>` using the original tool name.
4. `scripts/xatom speak <text>` when the device should say something without waiting for a device turn.

Any paired agent may operate the current live session. Device actions on one session run serially.

High-risk actions keep the tool's own semantics. If a tool needs user confirmation, ask through a spoken reply first, then call the tool.

## Commands

```bash
scripts/xatom pair 123456
scripts/xatom session
scripts/xatom tools
scripts/xatom call device self.get_device_status '{}'
scripts/xatom listen
scripts/xatom reply TURN_ID "要播报的话"
scripts/xatom speak "要播报的话"
scripts/xatom unpair
```

See [references/api.md](references/api.md) for HTTP fields. Acceptance examples are in [references/examples.md](references/examples.md); they are illustrations, not the only uses of this skill.
