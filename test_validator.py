from validator import validate_config


def valid_config():
    return {
        "service_name": "web-api",
        "replicas": 3,
        "resources": {"cpu_limit": 0.5, "memory_limit_mb": 256},
        "health_check": {"path": "/health", "timeout_seconds": 2, "interval_seconds": 10},
    }


def test_valid_config_passes():
    ok, errors = validate_config(valid_config())
    assert ok
    assert errors == []


def test_missing_field_fails():
    config = valid_config()
    del config["service_name"]
    ok, errors = validate_config(config)
    assert not ok
    assert any("service_name" in e for e in errors)


def test_timeout_must_be_less_than_interval():
    config = valid_config()
    config["health_check"]["timeout_seconds"] = 10
    config["health_check"]["interval_seconds"] = 10
    ok, errors = validate_config(config)
    assert not ok
    assert any("timeout_seconds" in e for e in errors)


def test_high_replicas_requires_cpu():
    config = valid_config()
    config["replicas"] = 8
    config["resources"]["cpu_limit"] = 0.5
    ok, errors = validate_config(config)
    assert not ok
    assert any("cpu_limit >= 1.0" in e for e in errors)


def test_high_replicas_requires_memory():
    config = valid_config()
    config["replicas"] = 12
    config["resources"]["cpu_limit"] = 2.0
    config["resources"]["memory_limit_mb"] = 256
    ok, errors = validate_config(config)
    assert not ok
    assert any("memory_limit_mb >= 512" in e for e in errors)


def test_invalid_service_name_pattern():
    config = valid_config()
    config["service_name"] = "Web_API"
    ok, errors = validate_config(config)
    assert not ok
