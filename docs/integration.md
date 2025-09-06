# Eigent Orchestrator Integration Guide

This document explains how to run Eigent as the central multi‑agent orchestrator with Mem0 as the first‑class memory layer and connect external MCP servers like Bytebot (computer‑use) and DeepCode (code synthesis). It also shows how to expose Eigent itself as an MCP server so Opcode can act as the developer cockpit.

## Overview
- Eigent (FastAPI + Electron) manages agent workflows (Workforce), toolkits, and MCP servers.
- Mem0 is the canonical memory layer. Eigent reads/writes user‑ and agent‑scoped memories on every turn.
- Bytebot desktop daemon runs an MCP SSE endpoint providing computer‑use tools.
- DeepCode provides MCP tools for code generation (via SSE or stdio wrapper).
- Eigent exposes an MCP server at /mcp so Opcode (or any MCP client) can call orchestration and memory tools.

## 1) Setup environment
Create `~/.eigent/.env` or copy the project example:

```
cp .env.example ~/.eigent/.env
```

Populate keys:
- MEM0_API_KEY (required to enable memory)
- MEM0_ORG_ID, MEM0_PROJECT_ID (optional, recommended)
- BYTEBOT_BASE_URL (e.g., http://127.0.0.1:9990)
- DEEPCODE_SERVER_URL (e.g., http://127.0.0.1:8765/mcp) or DEEPCODE_SERVER_CMD
- EIGENT_MCP_TOKEN for local MCP auth

## 2) Run locally (dev)
Use the dev compose (host‑network for simplicity):

```
docker compose -f docker-compose.dev.yml up
```

Services:
- eigent-backend: FastAPI at http://127.0.0.1:5001
- deepcode-mcp: SSE MCP at http://127.0.0.1:8765/mcp
- bytebot-desktop: SSE MCP at http://127.0.0.1:9990/mcp

Health:
- http://127.0.0.1:5001/health
- http://127.0.0.1:5001/mcp/health

## 3) Mem0 memory in Eigent
- Wrapper: `backend/app/memory/mem0_client.py`
- Service/Controller: `backend/app/service/memory_service.py`, `backend/app/controller/memory_controller.py`
- Hooks:
  - User message ingested in `chat_controller.post` → `memory_service.add` (role=user)
  - Pre‑LLM step in `ListenChatAgent.step/astep` → Mem0 `search` injects top‑k memories into context
  - Post tool execution in `_execute_tool/_aexecute_tool` → add durable memory with tool results

APIs:
- POST /memory/add
- GET /memory/search?q=...&user_id=...
- GET /memory?user_id=...&agent_id=...
- DELETE /memory/{id}

## 4) Bytebot computer‑use via MCP
- Toolkit: `backend/app/utils/toolkit/bytebot_mcp_toolkit.py`
- Enable with `BYTEBOT_BASE_URL` env
- Developer agent auto‑loads Bytebot MCP tools when configured

## 5) DeepCode via MCP
- Wrapper toolkit: `backend/app/utils/toolkit/deepcode_mcp_toolkit.py`
- SSE server wrapper: `DeepCode/deepcode/mcp_server/main.py` (tools: deepcode_generate_from_paper, deepcode_text2web, deepcode_text2backend)
- Configure via `DEEPCODE_SERVER_URL` or `DEEPCODE_SERVER_CMD`

## 6) Eigent as an MCP server
- Server: `backend/app/mcp/server.py` (SSE)
- Mounted at `/mcp` with token auth (`EIGENT_MCP_TOKEN`)
- Tools:
  - eigent_chat(session_id, message)
  - eigent_start_workflow(type, inputs)
  - eigent_memory_search(q, user_id, k)
  - eigent_memory_add(messages, user_id, agent_id?, metadata?)

Electron auto‑adds local entry to `~/.eigent/mcp.json` when backend starts: `eigent → http://127.0.0.1:<port>/mcp`.

## 7) Opcode
Add Eigent’s MCP server in Opcode’s MCP registry (or accept the auto‑entry) then invoke:
- `eigent_chat`
- `eigent_start_workflow`
- Memory tools to read/write preferences

## 8) Tests
- Unit: memory client wrapper (add/search/list/delete)
- Integration: mock MCP servers, start backend, verify sequence: memory search → tool invoke → memory persist.

## 9) Notes
- Health endpoints: `/health` and `/mcp/health`
- Logging: Loguru to `~/.eigent/runtime/log/app.log`
- Host networking is for dev only.
