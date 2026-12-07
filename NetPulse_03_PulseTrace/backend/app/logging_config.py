import logging, structlog
SENSITIVE={"password","token","api_key","authorization","secret"}
def redact_sensitive(_, __, event_dict):
    for key in list(event_dict):
        if key.lower() in SENSITIVE: event_dict[key]="***"
    return event_dict
def configure_logging():
    timestamper=structlog.processors.TimeStamper(fmt="iso",utc=True)
    structlog.configure(processors=[structlog.contextvars.merge_contextvars,structlog.processors.add_log_level,timestamper,redact_sensitive,structlog.processors.StackInfoRenderer(),structlog.processors.format_exc_info,structlog.processors.JSONRenderer()],wrapper_class=structlog.make_filtering_bound_logger(logging.INFO),logger_factory=structlog.PrintLoggerFactory(),cache_logger_on_first_use=True)
    logging.basicConfig(level=logging.INFO,format="%(message)s")
