# myapp.py
import logging
import mylib
import sys

logger = logging.getLogger(__name__)

logging.basicConfig(level=logging.INFO,format='%(levelname)s:%(name)s:%(message)s',stream=sys.stdout)


def main():
    # logging.basicConfig(filename='myapp.log', level=logging.INFO)
    # logging.basicConfig(stream=sys.stdout, level=logging.INFO)
    logger.info('Started')
    mylib.do_something()
    logger.info('Finished')
    logging.critical('crit')
    logging.error('error')
    logging.warning('warn')
    logging.info(f"info:{'tutorial'}")
    logging.debug('debug')

if __name__ == '__main__':
    main()