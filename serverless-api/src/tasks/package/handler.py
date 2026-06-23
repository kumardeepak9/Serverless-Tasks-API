import json
import logging
import os
import uuid
from datetime import datetime, timezone
from decimal import Decimal

import boto3

logger = logging.getLogger()
logger.setLevel(os.environ.get("LOG_LEVEL", "INFO"))

TABLE_NAME = os.environ["TABLE_NAME"]
dynamodb = boto3.resource("dynamodb")
table = dynamodb.Table(TABLE_NAME)

JSON_HEADERS = {"Content-Type": "application/json"}


def _json_default(obj):
    if isinstance(obj, Decimal):
        return int(obj) if obj % 1 == 0 else float(obj)
    raise TypeError(f"Object of type {type(obj).__name__} is not JSON serializable")


def _response(status_code, body):
    return {
        "statusCode": status_code,
        "headers": JSON_HEADERS,
        "body": json.dumps(body, default=_json_default),
    }


def _normalize_path(event):
    path = event["requestContext"]["http"].get("path") or event.get("rawPath", "")
    stage = event["requestContext"].get("stage")
    if stage:
        prefix = f"/{stage}"
        if path.startswith(prefix):
            path = path[len(prefix) :] or "/"
    return path


def _parse_body(event):
    raw = event.get("body")
    if not raw:
        return {}
    return json.loads(raw)


def list_tasks():
    items = []
    response = table.scan()
    items.extend(response.get("Items", []))

    while "LastEvaluatedKey" in response:
        response = table.scan(ExclusiveStartKey=response["LastEvaluatedKey"])
        items.extend(response.get("Items", []))

    logger.info("Listed tasks", extra={"count": len(items)})
    return _response(200, {"tasks": items, "count": len(items)})


def get_task(task_id):
    response = table.get_item(Key={"id": task_id})
    item = response.get("Item")
    if not item:
        logger.info("Task not found", extra={"task_id": task_id})
        return _response(404, {"error": "Task not found"})

    logger.info("Retrieved task", extra={"task_id": task_id})
    return _response(200, item)


def create_task(body):
    task_id = str(uuid.uuid4())
    created_at = datetime.now(timezone.utc).isoformat()

    item = {
        "id": task_id,
        "created_at": created_at,
        **{k: v for k, v in body.items() if k not in ("id", "created_at")},
    }

    table.put_item(Item=item)
    logger.info("Created task", extra={"task_id": task_id})
    return _response(201, item)


def update_task(task_id, body):
    existing = table.get_item(Key={"id": task_id})
    if "Item" not in existing:
        logger.info("Task not found for update", extra={"task_id": task_id})
        return _response(404, {"error": "Task not found"})

    updates = {k: v for k, v in body.items() if k not in ("id", "created_at")}
    if not updates:
        return _response(200, existing["Item"])

    expr_names = {}
    expr_values = {}
    set_parts = []

    for index, (key, value) in enumerate(updates.items()):
        name_token = f"#f{index}"
        value_token = f":v{index}"
        expr_names[name_token] = key
        expr_values[value_token] = value
        set_parts.append(f"{name_token} = {value_token}")

    response = table.update_item(
        Key={"id": task_id},
        UpdateExpression="SET " + ", ".join(set_parts),
        ExpressionAttributeNames=expr_names,
        ExpressionAttributeValues=expr_values,
        ReturnValues="ALL_NEW",
    )

    logger.info("Updated task", extra={"task_id": task_id})
    return _response(200, response["Attributes"])


def delete_task(task_id):
    existing = table.get_item(Key={"id": task_id})
    if "Item" not in existing:
        logger.info("Task not found for delete", extra={"task_id": task_id})
        return _response(404, {"error": "Task not found"})

    table.delete_item(Key={"id": task_id})
    logger.info("Deleted task", extra={"task_id": task_id})
    return _response(200, {"message": "Task deleted", "id": task_id})


def lambda_handler(event, context):
    try:
        method = event["requestContext"]["http"]["method"]
        path = _normalize_path(event)
        task_id = (event.get("pathParameters") or {}).get("id")

        logger.info(
            "Incoming request",
            extra={"method": method, "path": path, "task_id": task_id},
        )

        if method == "GET" and path == "/tasks":
            return list_tasks()
        if method == "GET" and path.startswith("/tasks/") and task_id:
            return get_task(task_id)
        if method == "POST" and path == "/tasks":
            return create_task(_parse_body(event))
        if method == "PUT" and path.startswith("/tasks/") and task_id:
            return update_task(task_id, _parse_body(event))
        if method == "DELETE" and path.startswith("/tasks/") and task_id:
            return delete_task(task_id)

        logger.warning("Route not found", extra={"method": method, "path": path})
        return _response(404, {"error": "Route not found"})

    except json.JSONDecodeError:
        logger.exception("Invalid JSON in request body")
        return _response(400, {"error": "Invalid JSON body"})
    except Exception:
        logger.exception("Unhandled error processing request")
        return _response(500, {"error": "Internal server error"})
