import json
import boto3
import os
from datetime import datetime
import uuid

dynamodb = boto3.resource('dynamodb')
cloudwatch = boto3.client('cloudwatch')
table_name = os.environ.get('DYNAMODB_TABLE', 'AgentLedger-Usage')
table = dynamodb.Table(table_name)

# Hardcoded token costs (in a real app, this would be fetched from a pricing table or API)
MODEL_PRICING = {
    "claude-3-opus": {"input": 0.015, "output": 0.075},
    "claude-3-sonnet": {"input": 0.003, "output": 0.015},
    "claude-3-haiku": {"input": 0.00025, "output": 0.00125},
    "gpt-4-turbo": {"input": 0.01, "output": 0.03},
}

def lambda_handler(event, context):
    """
    Records AI agent token usage, calculates cost, and stores it in DynamoDB.
    Also emits custom CloudWatch metrics for real-time dashboarding.
    """
    try:
        # Parse the incoming payload
        body = json.loads(event.get('body', '{}')) if isinstance(event.get('body'), str) else event
        
        agent_id = body.get('agent_id')
        task_id = body.get('task_id')
        model = body.get('model', 'claude-3-sonnet')
        input_tokens = body.get('input_tokens', 0)
        output_tokens = body.get('output_tokens', 0)
        
        if not agent_id or not task_id:
            return {"statusCode": 400, "body": json.dumps({"error": "agent_id and task_id are required"})}

        # Calculate cost
        pricing = MODEL_PRICING.get(model, MODEL_PRICING["claude-3-sonnet"])
        input_cost = (input_tokens / 1000) * pricing["input"]
        output_cost = (output_tokens / 1000) * pricing["output"]
        total_cost = input_cost + output_cost

        # Generate a unique record ID
        record_id = str(uuid.uuid4())
        timestamp = datetime.utcnow().isoformat()

        # Store in DynamoDB
        item = {
            'record_id': record_id,
            'agent_id': agent_id,
            'task_id': task_id,
            'timestamp': timestamp,
            'model': model,
            'input_tokens': input_tokens,
            'output_tokens': output_tokens,
            'total_cost_usd': str(total_cost) # DynamoDB prefers strings for floats to avoid precision issues
        }
        table.put_item(Item=item)

        # Emit CloudWatch Metrics
        cloudwatch.put_metric_data(
            Namespace='AgentLedger/CostMetrics',
            MetricData=[
                {
                    'MetricName': 'TotalTokens',
                    'Dimensions': [{'Name': 'AgentID', 'Value': agent_id}],
                    'Value': input_tokens + output_tokens,
                    'Unit': 'Count'
                },
                {
                    'MetricName': 'TotalCostUSD',
                    'Dimensions': [{'Name': 'AgentID', 'Value': agent_id}],
                    'Value': total_cost,
                    'Unit': 'None'
                }
            ]
        )

        return {
            "statusCode": 200,
            "body": json.dumps({
                "message": "Usage recorded successfully",
                "record_id": record_id,
                "cost_usd": total_cost
            })
        }

    except Exception as e:
        print(f"Error recording usage: {e}")
        return {"statusCode": 500, "body": json.dumps({"error": "Internal server error"})}
