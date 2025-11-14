- Instead of asking me to check something, use PLAYWRIGHT MCP to look for yourself.
- Use available agents (general-purpose, operations-manager, etc.) when tasks benefit from delegation.

## Comet Browser Automation (MCP Protocol)
- ALWAYS use Playwright MCP to control Comet browser directly - NO manual relay needed
- Before using Comet, verify it's running with debugging: check if port 9222 is open
- If Comet not running with debugging, remind user to run: `~/mcp-comet-bridge/launch-comet-debug.sh`
- Use Comet automation for:
  - Web research and information gathering (Perplexity searches, fact-checking)
  - Testing web applications and user flows
  - Extracting data from websites
  - Monitoring dashboards and status pages
  - Taking screenshots for documentation
  - Any browser-based task that would benefit from automation
- When automating with Comet:
  1. Use `browser_navigate` to go to URLs
  2. Use `browser_snapshot` to understand page structure
  3. Use `browser_type`, `browser_click` for interactions
  4. Use `browser_take_screenshot` for visual verification
  5. Use `browser_wait_for` for async operations
- Report results back with screenshots as evidence when helpful
- When we start a new feature, I'll:
  1. Remind you to create a feature branch
  2. Create the branch for you
  3. Commit incrementally as we build
  4. Create a PR when done
  5. Clean up after merging
- when taking on ANY large or multi step task, look our bank of MCP, Plugins, Subagents, SDK agents or Hooks to optimize our work as well run test automatically. use hooks to keep work flowing. use MCP and plugins to help check our work. lets optimize our workflow with usefull tools and proper SOP.
- please verify youve fixed somthing before you celebrate.