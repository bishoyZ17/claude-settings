/**
 * Reddit Research Agent - Main Entry Point
 */

import { runScanCycle, startScheduledAgent, printStats } from './runner.js';
import { initDatabase, addTrackedSource, getTrackedSources } from '../db/index.js';
import { startDashboard } from '../dashboard/index.js';
import { createMultiAgentScanner } from './multiAgent.js';

async function main() {
  const args = process.argv.slice(2);
  const command = args[0] || 'run';

  console.log('🔍 Reddit Research Agent\n');

  switch (command) {
    case 'run':
      // Run a single scan cycle
      console.log('Running single scan cycle...\n');
      const result = await runScanCycle({ verbose: true });
      console.log(`\n✅ Complete! Scanned ${result.threadsScanned} threads, found ${result.insightsFound} insights.`);
      break;

    case 'schedule':
      // Start scheduled agent
      const schedule = args[1] || '0 9 * * *';
      console.log(`Starting scheduled agent (${schedule})...\n`);
      startScheduledAgent(schedule, { verbose: true });
      break;

    case 'stats':
      // Print stats
      initDatabase();
      printStats();
      break;

    case 'add':
      // Add a tracked source
      const subreddit = args[1];
      const query = args[2];
      if (!subreddit) {
        console.log('Usage: agent add <subreddit> [query]');
        process.exit(1);
      }
      initDatabase();
      addTrackedSource(subreddit, query);
      console.log(`✅ Added: r/${subreddit}${query ? ` (query: "${query}")` : ''}`);
      break;

    case 'sources':
      // List tracked sources
      initDatabase();
      const sources = getTrackedSources();
      console.log('Tracked Sources:\n');
      for (const source of sources) {
        console.log(`  r/${source.subreddit}${source.query ? ` - "${source.query}"` : ''}`);
        if (source.lastScanned) {
          console.log(`    Last scanned: ${source.lastScanned}`);
        }
      }
      if (sources.length === 0) {
        console.log('  No sources configured. Run: agent add <subreddit>');
      }
      break;

    case 'dashboard':
      // Start web dashboard
      const dashboardPort = parseInt(args[1] || '3456', 10);
      console.log(`Starting dashboard on port ${dashboardPort}...\n`);
      initDatabase();
      startDashboard(dashboardPort);
      break;

    case 'parallel':
      // Run multi-agent parallel scan
      const subredditsArg = args[1];
      if (!subredditsArg) {
        console.log('Usage: agent parallel <subreddits> [--queries <queries>]');
        console.log('Example: agent parallel "SaaS,entrepreneur,smallbusiness" --queries "wish existed,looking for"');
        process.exit(1);
      }
      const subreddits = subredditsArg.split(',').map(s => s.trim()).filter(Boolean);
      if (subreddits.length === 0) {
        console.log('Error: No valid subreddits provided');
        process.exit(1);
      }
      const queriesFlag = args.indexOf('--queries');
      const queries = queriesFlag > -1 && args[queriesFlag + 1]
        ? args[queriesFlag + 1].split(',').map(q => q.trim()).filter(Boolean)
        : undefined;

      console.log(`Starting parallel scan of ${subreddits.length} subreddits...\n`);
      initDatabase();
      const scanner = createMultiAgentScanner({ maxConcurrency: 3, verbose: true });
      const results = await scanner.scanSubreddits(subreddits, { queries, useClaudeAnalysis: false });
      const stats = scanner.getAggregatedStats(results);

      console.log('\n📊 Parallel Scan Complete\n');
      console.log(`Total Threads: ${stats.totalThreads}`);
      console.log(`Total Insights: ${stats.totalInsights}`);
      console.log(`Duration: ${Math.round(stats.totalDuration / 1000)}s`);
      console.log('\nBy Subreddit:');
      for (const [sub, data] of Object.entries(stats.bySubreddit)) {
        console.log(`  r/${sub}: ${data.threads} threads, ${data.insights} insights`);
      }
      console.log('\nTop 5 Threads:');
      for (const thread of stats.topThreads.slice(0, 5)) {
        console.log(`  [${thread.goldmineScore}] ${thread.title.slice(0, 50)}...`);
      }
      break;

    case 'help':
    default:
      console.log(`
Usage: npx tsx src/agent/index.ts <command>

Commands:
  run         Run a single scan cycle (default)
  schedule    Start scheduled agent (runs daily at 9 AM)
  stats       Show database statistics
  add         Add a tracked subreddit: add <subreddit> [query]
  sources     List tracked sources
  dashboard   Start web dashboard to explore insights
  parallel    Run parallel scan of multiple subreddits
  help        Show this help

Examples:
  npx tsx src/agent/index.ts run
  npx tsx src/agent/index.ts schedule "0 */6 * * *"  # Every 6 hours
  npx tsx src/agent/index.ts add SaaS "wish existed"
  npx tsx src/agent/index.ts add entrepreneur
  npx tsx src/agent/index.ts dashboard 8080
  npx tsx src/agent/index.ts parallel "SaaS,entrepreneur" --queries "wish existed,looking for"

Environment Variables:
  ANTHROPIC_API_KEY    - Enable Claude analysis
  SLACK_WEBHOOK_URL    - Enable Slack alerts
  EMAIL_API_KEY        - Enable email alerts (Resend or SendGrid)
  EMAIL_PROVIDER       - Email provider (resend or sendgrid)
  EMAIL_FROM           - Sender email address
  EMAIL_TO             - Recipient email address
  NOTION_API_KEY       - Enable Notion sync
  NOTION_DATABASE_ID   - Notion database for threads
`);
  }
}

main().catch(console.error);
