import logging


def configure_logging(level=logging.INFO):
    fmt = '%(asctime)s %(levelname)s [%(name)s] %(message)s'
    logging.basicConfig(level=level, format=fmt)
    # reduce overly verbose logs from libraries
    logging.getLogger('urllib3').setLevel(logging.WARNING)
    logging.getLogger('sqlalchemy.engine').setLevel(logging.WARNING)


__all__ = ['configure_logging']
