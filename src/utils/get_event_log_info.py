import json


def get_event_log_info(event, hook_type):
    """Returns the only event details that are safe to log: the event type and the entity ID.
    Do not log the event itself, it contains the access token and may contain patient data.

    Args:
        event (dict): The event.
        hook_type (string): The request type, from check_request_type.

    Returns:
        dict: The details to log.
    """
    info = {"hook_type": hook_type}

    try:
        body = json.loads(event["body"])
    except (KeyError, TypeError, ValueError):
        return info

    if not isinstance(body, dict):
        return info

    metadata = body.get("metadata") or {}
    request = body.get("request") or {}
    response = body.get("response") or {}

    if hook_type == "NOTIFICATION":
        info["entity_type_name"] = metadata.get("entityTypeName")
        info["action_name"] = metadata.get("actionName")
        info["entity_id"] = ((body.get("data") or {}).get("entity") or {}).get("_id")
    elif hook_type == "INTERCEPTOR_POST_ENTITY":
        info["api_id"] = body.get("apiId")
        info["entity_id"] = [entity.get("_id") for entity in response.get("entities") or []]
    elif hook_type in ("INTERCEPTOR_PRE", "INTERCEPTOR_POST"):
        info["api_id"] = body.get("apiId")
        path_ids = [variable.get("value") for variable in request.get("pathVariables") or []
                    if variable.get("name") == "id"]
        response_body = response.get("body")
        response_id = response_body.get("_id") if isinstance(response_body, dict) else None
        info["entity_id"] = response_id or (path_ids[0] if path_ids else None)

    return info
