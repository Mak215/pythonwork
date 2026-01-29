import azure.functions as func
import traceback
from log import initlog, log
from util import sendmsg, completemsg

app = func.FunctionApp(http_auth_level=func.AuthLevel.FUNCTION)


@app.route(route="runscraper")
def runscraper(req: func.HttpRequest) -> func.HttpResponse:
    logger = initlog()

    try:
        name = req.params.get("name")
        if name:
            sendmsg(f"Hello {name}")

            log(
                f"Successful",
                "INFO",
                "RUNSCRAPER",
                logger,
            )
            return func.HttpResponse(
                f"Hello {name}",
                status_code=200,
                mimetype="application/json",
            )
        else:
            log(f"Failed: Name unavailable", "ERROR", "RUNSCRAPER", logger)
            return func.HttpResponse(
                "Name unavailable", status_code=500, mimetype="application/json"
            )
    except Exception:
        error_traceback = traceback.format_exc()
        log(error_traceback, "ERROR", "RUNSCRAPER", logger)
