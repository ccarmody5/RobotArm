'''
'
' This is a package to control the bot arm.
' For use with PCA9685 16 Channel 12 Bit PWM Servo Driver
'
'''

# Import libraries
import os, time, logging, validate, threading
from gpiozero import CPUTemperature
from config import Config
from log_config import webapp_logger
from adafruit_servokit import ServoKit

class Main:
    
    def __init__(self):
        webapp_logger.info('Created Main Class')   
        
        # Create config class
        self.config = Config()
        
        # Get Parameters and Settings 
        self.params = {}
        self.settingSet = {}

        self.params = self.config.load_config('params')
        if self.params == None:
            self.params = self.config.save_config('params') 
        
        self.settingSet = self.config.load_config('settings')
        if self.settingSet == None:
            self.settingSet = self.config.save_config('settings')
    

        '''
        ' Initial Servo Set-up
        '''
        servoKit = ServoKit(channels=16)
                
        # Lift Servo
        self.liftServo = servoKit.servo[self.settingSet['l_ch']]
        self.liftCurrent = 0                                            # Current position
        self.liftHome = self.settingSet['l_home']                       # Home position
        self.liftSpeed = self.settingSet['l_speed']                     # Speed based on delay


        # Reach Servo
        self.reachServo = servoKit.servo[self.settingSet['r_ch']]
        self.reachCurrent = 0                                           # Current position
        self.reachHome = self.settingSet['r_home']                      # Home position
        self.reachSpeed = self.settingSet['r_speed']                    # Speed based on delay
        
        # Base Servo
        self.baseServo = servoKit.servo[self.settingSet['b_ch']]
        self.baseCurrent = 0                                            # Current position
        self.baseHome = self.settingSet['b_home']                       # Home position
        self.baseSpeed = self.settingSet['b_speed']                     # Speed based on delay

        # Grip Servo
        self.gripServo = servoKit.servo[self.settingSet['g_ch']]
        self.gripCurrent = 0                                            # Current position
        self.gripOpen = self.settingSet['g_open']                       # Open position
        self.gripClosed = self.settingSet['g_close']                    # Closed position
        self.gripSpeed = self.settingSet['g_speed']                     # Speed based on delay

        # Gate Servo
        self.gateServo = servoKit.servo[4]
        self.gateCurrent = 0                                            # Current position
        self.gateOpen = self.settingSet['ga_open']                      # Open position
        self.gateClosed = self.settingSet['ga_close']                   # Closed position
        self.gateSpeed = self.settingSet['ga_speed']                    # Speed based on delay
        
        # Other Variables:
        self.cpuHigh = 0
        self.cpuLow = 1000
        self.runEnabled = 1
        self.cycles = 0
        
        self.home()
        
    ''' ***********************************************************************************************************************'''
    ''' ******************************************************** HOME *********************************************************'''
    ''' ***********************************************************************************************************************'''
    '''
    ' Home Function
    '''              
    def home(self):
        webapp_logger.info('Home Positions - lift: %s, reach: %s, grip: %s, base: %s',        
        self.liftHome, self.reachHome, self.gripOpen, self.baseHome)
        
        status = 's'
        message = 's'
        
        try:
            status, message = self.move('gate', self.gateClosed)
            status, message = self.move('grip', self.gripOpen)
            status, message = self.move('reach', self.reachHome)
            time.sleep(.5)
            status, message = self.move('lift', self.liftHome)
            time.sleep(.5)
            status, message = self.move('base', self.baseHome)    

        except Exception as e:
            webapp_logger.error(e, exc_info=True)
            status = 'e'
            message = e

        return status, message
            
    ''' ***********************************************************************************************************************'''
    ''' ****************************************************** MOVE DEG *******************************************************'''
    ''' ***********************************************************************************************************************'''
    '''
    ' move_deg API Call Function
    '''         
    def move_deg(self, servo, angle):
        webapp_logger.info('Servo: %s, Angle: %s', servo, angle)
        status = 's'
        message = 's'
               
        try:
            if servo == 'grip':
                if angle == 'open':
                    status, message = self.move(servo, self.gripOpen)
                elif angle == 'close':
                    status, message = self.move(servo, self.gripClosed)
            elif servo == 'gate':
                if angle == 'open':
                    status, message = self.move(servo, self.gateOpen)
                elif angle == 'close':
                    status, message = self.move(servo, self.gateClosed)
            elif servo == 'lift':
                movePos = float(self.get_pos(servo)) + float(angle)

                # Get validation values 
                reachCurrent = self.get_pos('reach')
                min, max = validate.lift_is_valid(reachCurrent)

                # Validate move:
                if min <= float(movePos) <= max:
                    status, message = self.move(servo, movePos) 
                else:
                    status = 'e'
                    message = 'MOVEMENT IS OUT OF BOUNDS'
                
            elif servo == 'reach': 
                movePos = float(self.get_pos(servo)) + float(angle)

                # Get validation values 
                liftCurrent = self.get_pos('lift')
                min, max = validate.reach_is_valid(liftCurrent)
                
                # Validate move:
                if min <= float(movePos) <= max:
                    status, message = self.move(servo, movePos) 
                else:
                    status = 'e'
                    message = 'MOVEMENT IS OUT OF BOUNDS'
            
            elif servo == 'base':
                movePos = float(self.get_pos(servo)) + float(angle)
                
                # Validate move:
                if 0 <= float(movePos) <= 180:
                    status, message = self.move(servo, movePos) 
                else:
                    status = 'e'
                    message = 'MOVEMENT IS OUT OF BOUNDS'
                

        except Exception as e:
            webapp_logger.error(e, exc_info=True)
            status = 'e'
            message = e
            
        return status, message
        
    ''' ***********************************************************************************************************************'''
    ''' ******************************************************** MOVE *********************************************************'''
    ''' ***********************************************************************************************************************'''
    '''
    ' Move Function
    '''           
    def move(self, servo, angle):
        status = 's'
        message = 's'
        
        self.liftCurrent, self.reachCurrent, self.gripCurrent, self.baseCurrent, self.gateCurrent  = self.get_pos()
        
        angle = int(angle)
        
        webapp_logger.info('Move servo: %s to angle: %s', servo, angle)
        
        try:
            if servo == 'lift':
                moveServo = self.liftServo
                moveCurrent = self.liftCurrent
                moveSpeed = self.liftSpeed
                
            elif servo == 'reach':
                moveServo = self.reachServo
                moveCurrent = self.reachCurrent
                moveSpeed = self.reachSpeed
                
            elif servo == 'grip':                
                moveServo = self.gripServo
                moveCurrent = self.gripCurrent
                moveSpeed = self.gripSpeed
                
            elif servo == 'base':
                moveServo = self.baseServo
                moveCurrent = self.baseCurrent
                moveSpeed = self.baseSpeed
                        
            elif servo == 'gate':
                moveServo = self.gateServo
                moveCurrent = self.gateCurrent
                moveSpeed = self.gateSpeed
            
            if moveSpeed > 0:
                if moveCurrent < angle:
                    for x in range(moveCurrent, angle):
                        moveServo.angle = x
                        time.sleep(moveSpeed)
                        
                if moveCurrent > angle:
                    for x in range(moveCurrent, angle, -1):
                        moveServo.angle = x
                        time.sleep(moveSpeed)  
            else:
                moveServo.angle = angle
                
        except Exception as e:
            webapp_logger.error(e, exc_info=True)
            status = 'e'
            message = e
            
        self.set_pos(servo, angle)
        
        return status, message
    
    ''' ***********************************************************************************************************************'''
    ''' ***************************************************** MULTI MOVE ******************************************************'''
    ''' ***********************************************************************************************************************'''
    '''
    ' multi_move Function
    '''           
    def multi_move(self, lift, reach, base, grip=''):
        webapp_logger.info('lift: %s, reach: %s, base: %s, grip: %s', lift, reach, base, grip)
        status = 's'
        message = 's'
    
        try:
            # Create Threads
            tLift = threading.Thread(target=self.move, args=('lift',lift)) 
            tReach = threading.Thread(target=self.move, args=('reach',reach))
            tBase = threading.Thread(target=self.move, args=('base', base))
            
            # Start threads
            tLift.start()
            tReach.start()
            tBase.start()
            
            # Wait for the threads to finish
            tLift.join()
            tReach.join()
            tBase.join()
            
            if grip == 'close':
                self.move('gate', self.gateOpen)
                time.sleep(1)
                self.move('grip', self.gripClosed)
                self.move('gate', self.gateClosed)
            elif grip == 'open':
                self.move('grip', self.gripOpen)
            
            
        except Exception as e:
            webapp_logger.error(e, exc_info=True)
            status = 'e'
            message = e
            
        return status, message
    
    ''' ***********************************************************************************************************************'''
    ''' ******************************************************** RUN **********************************************************'''
    ''' ***********************************************************************************************************************'''
    '''
    ' run Function
    '''           
    def run(self):
    
        import webapp as app
        
        webapp_logger.info('Run')
        status = 's'
        message = 's'
        self.cycles = 0
        
        pause = 0.5
                
        params = self.get_params()
        
        a_cycles = params['a_cycles']
        p_lift = params['p_lift']
        p_reach = params['p_reach']
        p_base = params['p_base']
        c_lift = params['c_lift']
        c_reach = params['c_reach']
        c_base = params['c_base']
        d_lift = params['d_lift']
        d_reach = params['d_reach']
        d_base = params['d_base']
        
        try:
            for x in range(int(a_cycles)):
                if self.runEnabled != 1:
                    break
                
                self.cycles += 1
                app.set_cycles(self.cycles)
                #Move to clear
                status, message = self.multi_move(lift=c_lift, reach=c_reach, base=c_base)
                time.sleep(pause)
                #Move to pickup
                status, message = self.multi_move(lift=p_lift, reach=p_reach, base=p_base, grip='close')
                time.sleep(pause)            
                #Move to clear
                status, message = self.multi_move(lift=c_lift, reach=c_reach, base=c_base)
                time.sleep(pause)            
                #Move to dropoff
                status, message = self.multi_move(lift=d_lift, reach=d_reach, base=d_base, grip='open')
                time.sleep(pause)

            
        except Exception as e:
            webapp_logger.error(e, exc_info=True)
            status = 'e'
            message = e
            
        status, message = self.home()
        
        self.runEnabled = 1

        return status, message
    
    ''' ***********************************************************************************************************************'''
    ''' ****************************************************** SET POS ********************************************************'''
    ''' ***********************************************************************************************************************'''
    '''
    ' set_pos Function
    '''           
    def set_pos(self, servo, angle):
        webapp_logger.info('liftCurrent: %s, reachCurrent: %s, gripCurrent: %s, baseCurrent: %s, gateCurrent: %s'
        , self.liftCurrent, self.reachCurrent, self.gripCurrent, self.baseCurrent, self.gateCurrent)

        if servo == 'lift':
            self.liftCurrent = angle
        elif servo == 'reach':
            self.reachCurrent = angle
        elif servo == 'grip':
            self.gripCurrent = angle
        elif servo == 'base':
            self.baseCurrent = angle
        elif servo== 'gate':
            self.gateCurrent = angle

        webapp_logger.info('liftCurrent: %s, reachCurrent: %s, gripCurrent: %s, baseCurrent: %s'
        , self.liftCurrent, self.reachCurrent, self.gripCurrent, self.baseCurrent)

    ''' ***********************************************************************************************************************'''
    ''' ****************************************************** GET POS ********************************************************'''
    ''' ***********************************************************************************************************************'''
    '''
    ' get_pos Function
    '''           
    def get_pos(self, servo = 'all'):
        webapp_logger.info('Servo: %s', servo)
        if servo == 'lift':
            return self.liftCurrent
        elif servo == 'reach':
            return self.reachCurrent
        elif servo == 'grip':
            return self.gripCurrent
        elif servo == 'base':
            return self.baseCurrent
        elif servo == 'gate':
            return self.gateCurrent
        else:
            return int(self.liftCurrent), int(self.reachCurrent), int(self.gripCurrent), int(self.baseCurrent), int(self.gateCurrent)
            
    ''' ***********************************************************************************************************************'''
    ''' *************************************************** GET PARAMETERS ****************************************************'''
    ''' ***********************************************************************************************************************'''
    '''
    ' get_params function
    '''
    def get_params(self):
        
        params = self.config.load_config('params')
        
        webapp_logger.info(params)
        
        return(params)

    ''' ***********************************************************************************************************************'''
    ''' *************************************************** SET PARAMETERS ****************************************************'''
    ''' ***********************************************************************************************************************'''
    '''
    ' set_params function
    '''
    def set_params(self, params):
        webapp_logger.info(params)        
        
        self.config.save_config('params', params) 
            
    ''' ***********************************************************************************************************************'''
    ''' **************************************************** GET SETTINGS *****************************************************'''
    ''' ***********************************************************************************************************************'''
    '''
    ' get_settings function
    '''
    def get_settings(self):
        
        settings = self.config.load_config('settings')
        
        self.liftHome = settings['l_home']                  
        self.liftSpeed = settings['l_speed']                 
        self.reachHome = settings['r_home']                    
        self.reachSpeed = settings['r_speed']                  
        self.baseHome = settings['b_home']                    
        self.baseSpeed = settings['b_speed']               
        self.gripOpen = settings['g_open']                      
        self.gripClosed = settings['g_close']                    
        self.gripSpeed = settings['g_speed']  
        self.gateOpen = settings['ga_open']                      
        self.gateClosed = settings['ga_close']                    
        self.gateSpeed = settings['ga_speed'] 
        
        webapp_logger.info(settings)
        
        return(settings)

    ''' ***********************************************************************************************************************'''
    ''' ************************************************** SET RUN ENABLED ****************************************************'''
    ''' ***********************************************************************************************************************'''
    '''
    ' set_run_enabled function
    '''
    def set_run_enabled(self, setting):
        webapp_logger.info(setting)
        
        self.runEnabled = setting
    
    ''' ***********************************************************************************************************************'''
    ''' **************************************************** SET SETTINGS *****************************************************'''
    ''' ***********************************************************************************************************************'''
    '''
    ' set_settings function
    '''
    def set_settings(self, settings):
        webapp_logger.info(settings)
        
        self.config.save_config('settings', settings) 
                        
    ''' ***********************************************************************************************************************'''
    ''' ****************************************************** get_logs *******************************************************'''
    ''' ***********************************************************************************************************************'''
    '''
    ' Get logs
    '''
    def get_logs(self, log_app):
        webapp_logger.info(log_app)
        status = 's'
        
        try:
            if (log_app == 'webApp'):
                log = open('logs/' + 'logger.log', 'r')
            
            logs = log.read()
            
        except Exception as e:
            webapp_logger.error(e, exc_info=True)
            status = 'e'
            logs = e
        finally: 
            try:
                log.close()
            except Exception as e:
                webapp_logger.error(e, exc_info=True)
                status = 'e'
                logs = ('Log File Does Not Exist')
                
        return status, logs

    ''' ***********************************************************************************************************************'''
    ''' *************************************************** delete_file ******************************************************'''
    ''' ***********************************************************************************************************************'''
    '''
    ' Get image directory list
    '''
    def delete_file(self, filename, log_type = None):
        webapp_logger.info(filename)
        
        file = filename.split('.')[0]
        type = filename.split('.')[1]

        try:
            if type == 'log':
                if log_type == 'webApp':
                    open('logs/' + filename, 'w').close()
                    
                webapp_logger.info('DELETED %s log file', log_type)
                
            status = 's'
            message = 'File deleted'
                
        except Exception as e:
            webapp_logger.error(e, exc_info=True)
            status = 'e'
            message = e

        return status, message
        
    ''' ***********************************************************************************************************************'''
    ''' **************************************************** measure temp *****************************************************'''
    ''' ***********************************************************************************************************************'''
    '''
    ' Measure CPU temperature
    '''
    def measure_temp(self):

        try:
            cpu = CPUTemperature()
        except:
            webapp_logger.error('ERROR reading CPU temp', exc_info=True)
        
        cpuTemp = round(cpu.temperature, 1)
       
        if cpuTemp <= self.cpuLow:
            self.cpuLow = cpuTemp
        if cpuTemp >= self.cpuHigh:
            self.cpuHigh = cpuTemp
        
        webapp_logger.info('CPU Temp: %s, CPU Low: %s, CPU High: %s', cpuTemp, self.cpuLow, self.cpuHigh)
        
        return(cpuTemp, self.cpuLow, self.cpuHigh)
        
    ''' ***********************************************************************************************************************'''
    ''' ******************************************************** QUIT *********************************************************'''
    ''' ***********************************************************************************************************************'''
    '''
    ' Quit Function
    '''   
    def quit(self):
        webapp_logger.info('User Exit')
        exit()      