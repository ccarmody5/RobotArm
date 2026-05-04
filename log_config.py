'''
Set-up file to configure the logger and allow for multiple logs
'''

import logging

from logging import FileHandler
from logging import Formatter

APP_LOG_FORMAT = ('%(asctime)s - %(module)-10s %(funcName)-24s %(lineno)-4s %(levelname)-7s ' + ' -- ' + '%(message)s')
#PLOTTER_LOG_FORMAT = ('%(asctime)s - %(module)-10s %(funcName)-24s %(lineno)-4s %(levelname)-7s ' + ' -- ' + '%(message)s')
    
LOG_LEVEL = logging.INFO

# webapp logger
WEBAPP_LOG_FILE = '/home/pi/bot2/logs/logger.log'
webapp_logger = logging.getLogger("app.webapp")
webapp_logger.setLevel(LOG_LEVEL)
webapp_logger_file_handler = FileHandler(WEBAPP_LOG_FILE)
webapp_logger_file_handler.setLevel(LOG_LEVEL)
webapp_logger_file_handler.setFormatter(Formatter(APP_LOG_FORMAT))
webapp_logger.addHandler(webapp_logger_file_handler)

'''
# plotter logger
PLOTTER_LOG_FILE = '/home/pi/BrachioGraphMod/BrachioGraph/logs/logger.log'
plotter_logger = logging.getLogger("app.plotter")
plotter_logger.setLevel(LOG_LEVEL)
plotter_logger_file_handler = FileHandler(PLOTTER_LOG_FILE)
plotter_logger_file_handler.setLevel(LOG_LEVEL)
plotter_logger_file_handler.setFormatter(Formatter(PLOTTER_LOG_FORMAT))
plotter_logger.addHandler(plotter_logger_file_handler)
'''