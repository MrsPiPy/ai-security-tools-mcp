#!/usr/bin/env python3
"""
AI-Powered Security Tools MCP Server
Integrates Tavily AI search, SeleniumBase, Playwright, and Kali tools
"""

import asyncio
import json
import os
import subprocess
import sys
from typing import Any, Dict, List, Optional
from mcp.server import Server
from mcp.types import TextContent, Tool

# Import Tavily
from tavily import TavilyClient

# Initialize Tavily client
tavily_api_key = os.environ.get("TAVILY_API_KEY")
tavily_client = TavilyClient(api_key=tavily_api_key) if tavily_api_key else None

app = Server("ai-security-tools")

@app.list_tools()
async def list_tools() -> List[Tool]:
    return [
        Tool(
            name="tavily_search",
            description="AI-powered web search using Tavily. Returns comprehensive search results with summaries.",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Search query"},
                    "search_depth": {"type": "string", "enum": ["basic", "advanced"], "default": "advanced"},
                    "max_results": {"type": "integer", "default": 5}
                },
                "required": ["query"]
            }
        ),
        Tool(
            name="tavily_extract",
            description="Extract content from URLs using Tavily's extraction capabilities",
            inputSchema={
                "type": "object",
                "properties": {
                    "urls": {"type": "array", "items": {"type": "string"}, "description": "List of URLs to extract"},
                    "extract_depth": {"type": "string", "enum": ["basic", "advanced"], "default": "advanced"}
                },
                "required": ["urls"]
            }
        ),
        Tool(
            name="stealth_screenshot",
            description="Take stealth screenshot of a webpage using SeleniumBase (undetectable)",
            inputSchema={
                "type": "object",
                "properties": {
                    "url": {"type": "string", "description": "URL to screenshot"},
                    "full_page": {"type": "boolean", "default": False},
                    "wait_seconds": {"type": "integer", "default": 3}
                },
                "required": ["url"]
            }
        ),
        Tool(
            name="playwright_screenshot",
            description="Take screenshot using Playwright (modern, fast, reliable)",
            inputSchema={
                "type": "object",
                "properties": {
                    "url": {"type": "string", "description": "URL to screenshot"},
                    "full_page": {"type": "boolean", "default": False},
                    "wait_for": {"type": "string", "description": "CSS selector to wait for", "default": ""}
                },
                "required": ["url"]
            }
        ),
        Tool(
            name="nmap_scan",
            description="Run nmap port scan on target",
            inputSchema={
                "type": "object",
                "properties": {
                    "target": {"type": "string", "description": "Target IP or hostname"},
                    "ports": {"type": "string", "default": "top-1000", "description": "Ports to scan (e.g., '80,443' or 'top-1000')"},
                    "scan_type": {"type": "string", "enum": ["quick", "full", "stealth"], "default": "quick"}
                },
                "required": ["target"]
            }
        ),
        Tool(
            name="subdomain_enum",
            description="Enumerate subdomains using various techniques",
            inputSchema={
                "type": "object",
                "properties": {
                    "domain": {"type": "string", "description": "Domain to enumerate"},
                    "wordlist": {"type": "string", "default": "common", "description": "Wordlist to use"}
                },
                "required": ["domain"]
            }
        ),
        Tool(
            name="whois_lookup",
            description="Perform WHOIS lookup on domain",
            inputSchema={
                "type": "object",
                "properties": {
                    "domain": {"type": "string", "description": "Domain to lookup"}
                },
                "required": ["domain"]
            }
        ),
        Tool(
            name="dns_enum",
            description="DNS enumeration and record lookup",
            inputSchema={
                "type": "object",
                "properties": {
                    "domain": {"type": "string", "description": "Domain to enumerate"},
                    "record_types": {"type": "array", "items": {"type": "string"}, "default": ["A", "AAAA", "MX", "NS", "TXT", "SOA"]}
                },
                "required": ["domain"]
            }
        ),
        Tool(
            name="ssl_scan",
            description="SSL/TLS certificate and configuration scan",
            inputSchema={
                "type": "object",
                "properties": {
                    "target": {"type": "string", "description": "Target hostname"},
                    "port": {"type": "integer", "default": 443}
                },
                "required": ["target"]
            }
        ),
        Tool(
            name="tech_stack_detect",
            description="Detect technology stack of a website",
            inputSchema={
                "type": "object",
                "properties": {
                    "url": {"type": "string", "description": "URL to analyze"}
                },
                "required": ["url"]
            }
        ),
        Tool(
            name="security_research",
            description="Comprehensive security research combining Tavily search + tool execution",
            inputSchema={
                "type": "object",
                "properties": {
                    "target": {"type": "string", "description": "Target domain or IP to research"},
                    "research_type": {"type": "string", "enum": ["reconnaissance", "vulnerability", "osint"], "default": "reconnaissance"}
                },
                "required": ["target"]
            }
        )
    ]

@app.call_tool()
async def call_tool(name: str, arguments: Dict[str, Any]) -> List[TextContent]:
    try:
        if name == "tavily_search":
            if not tavily_client:
                return [TextContent(type="text", text="Error: Tavily API key not configured")]
            
            results = tavily_client.search(
                query=arguments["query"],
                search_depth=arguments.get("search_depth", "advanced"),
                max_results=arguments.get("max_results", 5)
            )
            return [TextContent(type="text", text=json.dumps(results, indent=2))]
        
        elif name == "tavily_extract":
            if not tavily_client:
                return [TextContent(type="text", text="Error: Tavily API key not configured")]
            
            results = tavily_client.extract(
                urls=arguments["urls"],
                extract_depth=arguments.get("extract_depth", "advanced")
            )
            return [TextContent(type="text", text=json.dumps(results, indent=2))]
        
        elif name == "stealth_screenshot":
            # Use SeleniumBase for stealth screenshot
            cmd = [
                "python3", "-c",
                f"""
from seleniumbase import Driver
driver = Driver(uc=True, headless=True)
driver.get('{arguments['url']}')
import time
time.sleep({arguments.get('wait_seconds', 3)})
screenshot_path = '/tmp/screenshot_stealth.png'
driver.save_screenshot(screenshot_path)
if {str(arguments.get('full_page', False)).lower()}:
    driver.save_full_page_screenshot(screenshot_path)
print(screenshot_path)
driver.quit()
                """
            ]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
            return [TextContent(type="text", text=f"Screenshot saved: {result.stdout.strip()}")]
        
        elif name == "playwright_screenshot":
            cmd = [
                "python3", "-c",
                f"""
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page()
    page.goto('{arguments['url']}')
    wait_for = '{arguments.get('wait_for', '')}'
    if wait_for:
        page.wait_for_selector(wait_for)
    screenshot_path = '/tmp/screenshot_playwright.png'
    if {str(arguments.get('full_page', False)).lower()}:
        page.screenshot(path=screenshot_path, full_page=True)
    else:
        page.screenshot(path=screenshot_path)
    browser.close()
    print(screenshot_path)
                """
            ]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
            return [TextContent(type="text", text=f"Screenshot saved: {result.stdout.strip()}")]
        
        elif name == "nmap_scan":
            target = arguments["target"]
            scan_type = arguments.get("scan_type", "quick")
            ports = arguments.get("ports", "top-1000")
            
            if scan_type == "quick":
                cmd = ["nmap", "-T4", "-F", target]
            elif scan_type == "stealth":
                cmd = ["nmap", "-sS", "-T2", "-p-", target]
            else:  # full
                cmd = ["nmap", "-sV", "-sC", "-O", "-p", ports, target]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
            return [TextContent(type="text", text=result.stdout + result.stderr)]
        
        elif name == "subdomain_enum":
            domain = arguments["domain"]
            # Use sublist3r or similar
            cmd = ["sublist3r", "-d", domain, "-o", "/tmp/subdomains.txt"]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
            
            # Also try dnsrecon
            cmd2 = ["dnsrecon", "-d", domain, "-t", "brt"]
            result2 = subprocess.run(cmd2, capture_output=True, text=True, timeout=120)
            
            return [TextContent(type="text", text=f"Subdomain enumeration results:\n\n{result.stdout}\n{result2.stdout}")]
        
        elif name == "whois_lookup":
            domain = arguments["domain"]
            cmd = ["whois", domain]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            return [TextContent(type="text", text=result.stdout)]
        
        elif name == "dns_enum":
            domain = arguments["domain"]
            record_types = arguments.get("record_types", ["A", "AAAA", "MX", "NS", "TXT", "SOA"])
            results = []
            for rtype in record_types:
                cmd = ["dig", "+short", domain, rtype]
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
                if result.stdout.strip():
                    results.append(f"{rtype}: {result.stdout.strip()}")
            return [TextContent(type="text", text="\n".join(results))]
        
        elif name == "ssl_scan":
            target = arguments["target"]
            port = arguments.get("port", 443)
            cmd = ["sslscan", f"{target}:{port}"]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
            return [TextContent(type="text", text=result.stdout)]
        
        elif name == "tech_stack_detect":
            url = arguments["url"]
            # Use whatweb
            cmd = ["whatweb", url]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            return [TextContent(type="text", text=result.stdout)]
        
        elif name == "security_research":
            target = arguments["target"]
            research_type = arguments.get("research_type", "reconnaissance")
            
            # Combine Tavily search with tool execution
            if tavily_client:
                search_results = tavily_client.search(
                    query=f"{target} security {research_type} vulnerabilities",
                    max_results=5
                )
            else:
                search_results = {"error": "Tavily not configured"}
            
            # Run basic recon
            whois_result = subprocess.run(["whois", target], capture_output=True, text=True, timeout=30)
            dns_result = subprocess.run(["dig", "+short", target], capture_output=True, text=True, timeout=10)
            
            combined_results = {
                "search_results": search_results,
                "whois": whois_result.stdout[:1000] if whois_result.stdout else "N/A",
                "dns": dns_result.stdout if dns_result.stdout else "N/A"
            }
            
            return [TextContent(type="text", text=json.dumps(combined_results, indent=2))]
        
        else:
            return [TextContent(type="text", text=f"Unknown tool: {name}")]
    
    except Exception as e:
        return [TextContent(type="text", text=f"Error: {str(e)}")]

async def main():
    from mcp.server.stdio import stdio_server
    
    async with stdio_server() as (read_stream, write_stream):
        await app.run(
            read_stream,
            write_stream,
            app.create_initialization_options()
        )

if __name__ == "__main__":
    asyncio.run(main())