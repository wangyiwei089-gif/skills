# XAtom Link HTTP API

Base URL: `https://link.xatom.xyz`. A self-hosted bridge can override it with `XATOM_BRIDGE_URL`.

Except `POST /v1/pair/complete`, send `Authorization: Bearer <agentToken>`.

One token represents one pairing. Session, inbox, tools, and replies stay inside that pairing.

## Pairing

`POST /v1/pair/complete`

```json
{"code": "123456"}
```

Success:

```json
{
  "agentToken": "...",
  "pairingId": "...",
  "alias": "Dot",
  "deviceAlias": "馒头",
  "isDefault": true,
  "bridgeUrl": "https://bridge.example.com",
  "capabilities": {
    "deviceTools": true,
    "endpointTools": true,
    "speak": true,
    "turns": true
  }
}
```

`POST /v1/unpair` removes only the pairing for the current token.

## Session

`GET /v1/session`

Returns alias, default flag, device alias, whether a live voice session exists, and current capabilities.

If there is no live session, later tool calls and speech return `session_unavailable`.

## Tools

`GET /v1/tools`

Each tool has `source` (`device` or `endpoint`), original `name`, `description`, and `inputSchema`.

`POST /v1/tools/call`

```json
{
  "source": "device",
  "name": "self.get_device_status",
  "arguments": {},
  "turnId": "optional-turn-id"
}
```

Use the original tool name from the device or endpoint. If `turnId` is present, it must belong to the current agent.

## Turns and speech

`GET /v1/inbox/next?timeout=25`

Long-polls the next turn routed to this agent. `scripts/xatom listen` repeats this poll until a turn arrives and retries temporary network and server errors with backoff. Use `scripts/xatom listen --once` to poll only once.

```json
{"turn": null}
```

or

```json
{
  "turn": {
    "turnId": "...",
    "text": "今天天气怎么样",
    "named": true,
    "alias": "Dot",
    "deviceAlias": "馒头",
    "createdAt": 0
  }
}
```

`POST /v1/turns/{turnId}/reply`

```json
{"text": "要让设备播报的话"}
```

Only the target agent of that turn may reply.

`POST /v1/device/speak`

```json
{"text": "要让设备播报的话"}
```

Speaks on the current live session without a device turn.

## Errors

Errors are JSON objects with `error` and `message`. Common codes: `invalid_code`, `session_unavailable`, `invalid_turn`, `rate_limited`.
