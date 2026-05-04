'''
' This Class is store configuration functions for the main program
'''

import os, sys, pickle

from log_config import webapp_logger

class Config():
    
    webapp_logger.info('Created Config Class')
    
    def __init__(self):
    
        # Default values
        self.paramDict = {
            'move_deg':10,
            'a_cycles':1,
            'p_lift':15,
            'p_reach':88,
            'p_base':115,
            'c_lift':100,
            'c_reach':30,
            'c_base':105,
            'd_lift':110,
            'd_reach':88,
            'd_base':65
            }
            
        self.settingDict = {
            'l_ch':0,
            'l_home':50,
            'l_speed':.005,
            'r_ch':1,
            'r_home':65,
            'r_speed':.005,
            'b_ch':2,
            'b_home':90,
            'b_speed':.01,
            'g_ch':3,
            'g_open':50,
            'g_close':15,
            'g_speed':0,
            'ga_ch':4,
            'ga_open':100,
            'ga_close':60,
            'ga_speed':0
            }
        
        self.paramPickleDir = '/home/pi/bot2/config/parameters'
        self.settingPickleDir = '/home/pi/bot2/config/settings'

    '''*******************************************************************************************************************************************************'''
    '''****************************************************************** saveConfig Function: ***************************************************************'''
    '''*******************************************************************************************************************************************************'''
    '''
    ' Save configuration dictionary to pickle file
    '''

    def save_config(self, set, settings = None):
        webapp_logger.info('set: %s, settings: %s', set, settings)

        if set == 'params':
            dir = self.paramPickleDir
            values = self.paramDict
            
            if(settings):
                self.paramDict.update(settings)
            else:
                webapp_logger.info('Load parameters default values')
                
        if set == 'settings':
            dir = self.settingPickleDir
            values = self.settingDict
            
            if(settings):
                self.settingDict.update(settings)
            else:
                webapp_logger.info('Load settings default values')
                
        try:
            # open the file for writing, save information to file
            fileObject = open(dir,'wb') 
            pickle.dump(values,fileObject)   

            # close the fileObject
            fileObject.close()
        except Exception as e:
            webapp_logger.error(e, exc_info=True)
        
        settings = self.load_config(set)
                
        return settings

        '''*******************************************************************************************************************************************************'''
        '''****************************************************************** loadConfig Function: ***************************************************************'''
        '''*******************************************************************************************************************************************************'''
        '''
        ' Load pickle file into configuration Dictionary
        '''

    def load_config(self, set):

        if set == 'params':

            try:
                # open the file 
                fileObject = open(self.paramPickleDir,'rb')

                # load the object from the file into dictionary
                self.paramDict = pickle.load(fileObject)
                fileObject.close()

            except Exception as e:
                webapp_logger.error(e, exc_info=True)
                webapp_logger.error('No Parameters File Found!')
                return None

            webapp_logger.info(self.paramDict)
        
            return self.paramDict

        if set == 'settings':

            try:
                # open the file 
                fileObject = open(self.settingPickleDir,'rb')

                # load the object from the file into dictionary
                self.settingDict = pickle.load(fileObject)
                fileObject.close()

            except Exception as e:
                webapp_logger.error(e, exc_info=True)
                webapp_logger.error('No Settings File Found!')
                return None

            webapp_logger.info(self.settingDict)
        
            return self.settingDict