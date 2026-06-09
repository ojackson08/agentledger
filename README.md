# AgentLedger: Multi-Agent Cost & Token Accountability Engine

## The Gap in the Landscape
AI agent billing is currently broken for multi-agent systems. When running a swarm of 50+ agents (e.g., EV+AI Hybrid model), organizations have zero visibility into which specific agent consumed what tokens, which sub-task cost the most, or where money is being wasted. Traditional cloud cost monitoring was built for single synchronous requests, not parallel agent swarms.

## The Solution
**AgentLedger** is an AWS-native metering layer that wraps any multi-agent system. It assigns a unique cost ID to each agent/task, tracks token consumption in real-time, and produces a per-agent spend breakdown dashboard. Think of it as "AWS Cost Explorer, but for your AI agent team."

## Architecture
- **Amazon API Gateway:** Provides a high-throughput `/meter` endpoint for agents to report their token usage after every LLM call.
- **AWS Lambda (Python/Boto3):** Processes incoming telemetry, calculates exact USD cost based on the specific model used (e.g., Claude 3 Opus vs Haiku), and generates unique record IDs.
- **Amazon DynamoDB:** Stores immutable, queryable ledgers of every agent action, timestamp, and cost.
- **Amazon CloudWatch:** Receives custom metric data (`TotalTokens`, `TotalCostUSD`) dimensioned by `AgentID`, enabling real-time Grafana/CloudWatch dashboards of agent spending.
- **Terraform:** Infrastructure as Code for 1-click deployment.

## Business Impact
Enables organizations to safely scale from 1 agent to 50+ agents by providing granular, auditable ROI and cost tracking per agent. CFOs and Engineering VPs can now see exactly which AI workflows are profitable and which are burning tokens unnecessarily.

## How to Deploy
```bash
cd terraform
terraform init
terraform apply
```

## Usage Example
Agents send a simple POST request after completing a task:
```json
{
  "agent_id": "CodeReviewAgent-01",
  "task_id": "PR-8492",
  "model": "claude-3-sonnet",
  "input_tokens": 4500,
  "output_tokens": 850
}
```
