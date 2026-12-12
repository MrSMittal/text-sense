import json, logging

log = logging.getLogger("ticketsense")
if not log.handlers:
    log.addHandler(logging.StreamHandler())
log.setLevel(logging.INFO)

def jlog(event, **kw):
    log.info(json.dumps({"event": event, **kw}))