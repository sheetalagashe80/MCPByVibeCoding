# MCP By Vibe Coding - VWO Test Cases Server

A local MCP (Model Context Protocol) server built with **FastMCP** that exposes 100 VWO test cases to any connected LLM. LLMs can browse, search, and retrieve detailed test case information via MCP tools.

## Features

- **List test cases** with pagination support
- **Get test case details** by ID (internal or JIRA ID)
- **Search & filter** by priority, severity, module, status, owner, labels, or free-text query

## Quick Start

1. Install dependencies:
   ```bash
   pip install mcp
   ```

2. Run the server:
   ```bash
   python tc_mcp.py
   ```

   The MCP server starts on `http://127.0.0.1:8000` using SSE transport.

3. Connect your LLM client to the MCP server endpoint.

## Data

Test case data is sourced from `testcases_vwo_100.csv` (100 VWO test cases with metadata like priority, severity, module, steps, expected results, etc.).
