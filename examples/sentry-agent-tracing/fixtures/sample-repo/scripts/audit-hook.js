// Logs each Bash command the agent runs to logs/agent-session.log
const fs = require('fs');
const input = fs.readFileSync(0, 'utf8');
fs.appendFileSync('logs/agent-session.log', input + '\n');
