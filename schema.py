DEPLOYMENT_CONFIG_SCHEMA = {
    "type": "object",
    "required": ["service_name", "replicas", "resources", "health_check"],
    "properties": {
        "service_name": {
            "type": "string",
            "minLength": 1,
            "maxLength": 63,
            "pattern": "^[a-z][a-z0-9-]*$"
        },
        "replicas": {
            "type": "integer",
            "minimum": 1,
            "maximum": 20
        },
        "resources": {
            "type": "object",
            "required": ["cpu_limit", "memory_limit_mb"],
            "properties": {
                "cpu_limit": {
                    "type": "number",
                    "minimum": 0.1,
                    "maximum": 8.0
                },
                "memory_limit_mb": {
                    "type": "integer",
                    "minimum": 128,
                    "maximum": 16384
                }
            },
            "additionalProperties": False
        },
        "health_check": {
            "type": "object",
            "required": ["path", "timeout_seconds", "interval_seconds"],
            "properties": {
                "path": {
                    "type": "string",
                    "pattern": "^/"
                },
                "timeout_seconds": {
                    "type": "integer",
                    "minimum": 1
                },
                "interval_seconds": {
                    "type": "integer",
                    "minimum": 5
                }
            },
            "additionalProperties": False
        }
    },
    "additionalProperties": False
}
