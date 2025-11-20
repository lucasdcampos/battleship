import logging


def configure_logging():
    logging.basicConfig(
        format='%(asctime)s : %(levelname)s : %(filename)s : %(message)s',
        level=logging.INFO
    )
