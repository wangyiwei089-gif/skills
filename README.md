# Skills

Public Agent Skills for third-party agents.

## xatom-link

Connect a third-party agent to a paired Xiaozhi / XAtom device through the public bridge.

Install:

```bash
npx skills add wangyiwei089-gif/skills --skill xatom-link
```

Or copy `skills/xatom-link/` into the agent's skills directory.

Requirements:

- Python 3
- `XATOM_BRIDGE_URL` set to the public bridge HTTPS URL

After install, ask the device to connect this agent by name. The device speaks a 6-digit pairing code. Then run:

```bash
scripts/xatom pair <code>
scripts/xatom listen
```

The CLI stores the pairing token in `~/.xatom-link`. Do not commit or share that token.

See [skills/xatom-link/SKILL.md](skills/xatom-link/SKILL.md) for pairing, listening, tool calls, and speech.
