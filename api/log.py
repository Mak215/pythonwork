import logging
from opencensus.ext.azure.log_exporter import AzureLogHandler
from util import getsecret


def initlog():
    instrumentation_key = getsecret("INSTRUMENTATIONKEY")
    logger = logging.getLogger("AzureLogger")
    azure_handler = AzureLogHandler(connection_string=f'InstrumentationKey={instrumentation_key}')
    logger.addHandler(azure_handler)
    return logger


def log(msg, level, operation, logger):
    if level == "INFO":
        logger.setLevel(logging.INFO)
        logger.info({
            "msg": msg,
            "operation": operation
        })
    if level == "ERROR":
        logger.setLevel(logging.ERROR)
        logger.error(msg)