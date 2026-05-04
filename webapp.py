from flask import Flask, render_template, request, redirect, url_for, jsonify
from werkzeug.utils import secure_filename
#from arm_api import Main
from log_config import webapp_logger
import os, sys, arm_api, time

webapp_logger.info('\nXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX Application started XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX')

app = Flask(__name__)

app.config['SECRET_KEY'] = 'GDtfDCFYjD' 
app.config['ENV'] = 'dev'

arm = arm_api.Main()

''' ***********************************************************************************************************************'''
''' **************************************************** ROUTER CALLS *****************************************************'''
''' ***********************************************************************************************************************'''
'''
' INDEX Page
'''
@app.route('/')
def index():
    webapp_logger.info('index')
    
    return render_template('index.html')

'''
' Control page - manual control response
'''
@app.route('/control_arm', methods=['GET', 'POST'])
def control_arm():
    webapp_logger.info(request.method)
    
    status = 's'
    message = 's'
    params = get_params()
        
    if request.method == 'POST':
        process = request.form
        webapp_logger.info(process)
        
        if 'mcdir' in process:
            dir = request.form['mcdir']
            
            move_deg = request.form['move_deg']
            params.update(move_deg = move_deg)
            
            if dir == 'Lift+':
                status, message = arm.move_deg('lift', move_deg)
            elif dir == 'Lift-':
                status, message = arm.move_deg('lift', '-' + move_deg)
            elif dir == 'Reach+':
                status, message = arm.move_deg('reach', move_deg)
            elif dir == 'Reach-':
                status, message = arm.move_deg('reach', '-' + move_deg)
            elif dir == 'Open':
                status, message = arm.move_deg('grip', 'open')
            elif dir == 'Close':
                status, message = arm.move_deg('grip', 'close')
            elif dir == 'Base+':
                status, message = arm.move_deg('base', move_deg)
            elif dir == 'Base-':
                status, message = arm.move_deg('base', '-' + move_deg)
            elif dir == 'Home':
                status, message = arm.home()
            else:
                status = 'e'
                message = 'UNKNOWN COMMAND'
                

                
        elif 'ga_close' in process:
            status, message = arm.move_deg('gate', 'close')

        elif 'ga_open' in process:
            status, message = arm.move_deg('gate', 'open') 
            
        params = set_params(params)


        return return_control_template(status, message, params)
            
    return return_control_template(status, message, params)

'''
' Control page - Auto Control repsponse
'''
@app.route('/auto_control', methods=['GET', 'POST'])
def auto_control():
    webapp_logger.info(request.method)
    
    params = {}
    a_cycles = 1
    status = 's'
    message = 's'
    
    if request.method == 'POST':
        process = request.form
        webapp_logger.info(process)

        if 'stop' in process:
            arm.set_run_enabled(0)

            params = get_params()
            return return_control_template(status, message, params)  
            
        params['p_lift'] = request.form['p_lift']
        params['p_reach'] = request.form['p_reach']
        params['p_base'] = request.form['p_base']
        params['c_lift'] = request.form['c_lift']
        params['c_reach'] = request.form['c_reach']
        params['c_base'] = request.form['c_base']
        params['d_lift'] = request.form['d_lift']
        params['d_reach'] = request.form['d_reach']
        params['d_base'] = request.form['d_base']
        params['a_cycles'] = request.form['a_cycles']
        
        set_params(params)
        
        if 'p_go_to' in process:
        
            lift = params['p_lift']
            reach = params['p_reach']
            base = params['p_base']
            grip = 'close'
            
        elif 'c_go_to' in process:
            lift = params['c_lift']
            reach = params['c_reach']
            base = params['c_base']
            grip = ''
            
        elif 'd_go_to' in process:
            lift = params['d_lift']
            reach = params['d_reach']
            base = params['d_base']
            grip = 'open'
        
        elif 'save' in process:
            params = set_params(params)
            
            return return_control_template(status, message, params)      
        
        elif 'run' in process:
            params = get_params()
            
            status, message = arm.run()
            
            return return_control_template(status, message, params)  
            
        else:
            status = 'e'
            message = 'UNKNOWN COMMAND'
            params = set_params(params)
            
            return return_control_template(status, message, params)     
            
        status, message = arm.multi_move(lift, reach, base, grip)
    
        params = set_params(params)
        
        return return_control_template(status, message, params)      
'''
' Logs page
'''
@app.route('/logs', methods=['GET', 'POST'])
def logs():
    webapp_logger.info(request.method)
    
    cpuTemp, cpuLow, cpuHigh = arm.measure_temp()

    if request.method == 'POST':
        process = request.form
        webapp_logger.info(process)
        
        if 'webApp' in process:
            function = request.form['webApp']
            
            if function == 'Load':    
                status, param1 = arm.get_logs(log_app='webApp') 
                return render_template('logs.html', status=status, message=param1, cpuTemp=cpuTemp, cpuLow=cpuLow, cpuHigh=cpuHigh)                               

            elif function == 'Delete':
                status, param1 = arm.delete_file(filename='logger.log', log_type='webApp')
                webapp_logger.info('DELETED webApp log file', )

                return render_template('logs.html', status=status, message=param1, cpuTemp=cpuTemp, cpuLow=cpuLow, cpuHigh=cpuHigh)
    else:
        status, param1 = arm.get_logs(log_app='webApp') 
        return render_template('logs.html', status=status, message=param1, cpuTemp=cpuTemp, cpuLow=cpuLow, cpuHigh=cpuHigh)

'''
' Control page - Auto Control repsponse
'''
@app.route('/settings', methods=['GET', 'POST'])
def settings():
    webapp_logger.info(request.method)

    status = 's'
    message = 's'
    
    settingSet = get_settings()
    
    if request.method == 'POST':
        process = request.form
        webapp_logger.info(process)
        
        settingSet['l_ch'] = int(request.form['l_ch'])
        settingSet['l_home'] = int(request.form['l_home'])
        settingSet['l_speed'] = float(request.form['l_speed'])
        settingSet['r_ch'] = int(request.form['r_ch'])
        settingSet['r_home'] = int(request.form['r_home'])
        settingSet['r_speed'] = float(request.form['r_speed'])
        settingSet['b_ch'] = int(request.form['b_ch'])
        settingSet['b_home'] = int(request.form['b_home'])
        settingSet['b_speed'] = float(request.form['b_speed'])
        settingSet['g_ch'] = int(request.form['g_ch'])
        settingSet['g_open'] = int(request.form['g_open'])
        settingSet['g_close'] = int(request.form['g_close'])
        settingSet['g_speed'] = float(request.form['g_speed'])
        settingSet['ga_ch'] = int(request.form['ga_ch'])
        settingSet['ga_open'] = int(request.form['ga_open'])
        settingSet['ga_close'] = int(request.form['ga_close'])
        settingSet['ga_speed'] = float(request.form['ga_speed'])
        
        webapp_logger.info(settingSet)

        if 'save' in process:
            function = request.form['save']
        
            if function == 'Save':  
                settingSet = set_settings(settingSet)
                
        return return_settings_template(status, message, settingSet)   
        
        
    return return_settings_template(status, message, settingSet)

''' ***********************************************************************************************************************'''
''' *********************************************** RETURN CONTROL TEMPLATE ***********************************************'''
''' ***********************************************************************************************************************'''
'''
' return_control_template function
'''
def return_control_template(status, message, params):
    webapp_logger.info('status: %s, message: %s, params: %s', status, message, params)
    
    cpuTemp, cpuLow, cpuHigh = arm.measure_temp()

    if message == 's' or message == 'S':
        message = ''
        
    return render_template('control.html', cpuTemp=cpuTemp, cpuLow=cpuLow, cpuHigh=cpuHigh, move_deg=params['move_deg'], a_cycles=params['a_cycles'],
    liftPos=params['liftCurrent'], reachPos=params['reachCurrent'], basePos=params['baseCurrent'], gripPos=params['gripCurrent'], gatePos=params['gateCurrent'],
    p_lift=params['p_lift'], p_reach=params['p_reach'], p_base=params['p_base'], 
    c_lift=params['c_lift'], c_reach=params['c_reach'], c_base=params['c_base'], 
    d_lift=params['d_lift'], d_reach=params['d_reach'], d_base=params['d_base'],
    message=message)

''' ***********************************************************************************************************************'''
''' *********************************************** RETURN SETTINGS TEMPLATE **********************************************'''
''' ***********************************************************************************************************************'''
'''
' return_settings_template function
'''
def return_settings_template(status, message, settings):
    webapp_logger.info('status: %s, message: %s, settings: %s', status, message, settings)
    
    cpuTemp, cpuLow, cpuHigh = arm.measure_temp()

    if message == 's' or message == 'S':
        message = ''
        
    return render_template('settings.html', cpuTemp=cpuTemp, cpuLow=cpuLow, cpuHigh=cpuHigh,
    l_ch=settings['l_ch'], l_home=settings['l_home'], l_speed=settings['l_speed'],
    r_ch=settings['r_ch'], r_home=settings['r_home'], r_speed=settings['r_speed'],
    b_ch=settings['b_ch'], b_home=settings['b_home'], b_speed=settings['b_speed'],
    g_ch=settings['g_ch'], g_open=settings['g_open'], g_close=settings['g_close'], g_speed=settings['g_speed'],
    ga_ch=settings['ga_ch'], ga_open=settings['ga_open'], ga_close=settings['ga_close'], ga_speed=settings['ga_speed'],
    message=message)
    
''' ***********************************************************************************************************************'''
''' *************************************************** GET PARAMETERS ****************************************************'''
''' ***********************************************************************************************************************'''
'''
' get_params function
'''
def get_params():
    webapp_logger.info('get_params')
    
    liftCurrent, reachCurrent, gripCurrent, baseCurrent, gateCurrent = arm.get_pos()
    
    # call to arm to get parameters
    params = arm.get_params()
    params['liftCurrent'] = liftCurrent
    params['reachCurrent'] = reachCurrent
    params['gripCurrent'] = gripCurrent
    params['baseCurrent'] = baseCurrent
    params['gateCurrent'] = gateCurrent
        
    return params
    
''' ***********************************************************************************************************************'''
''' *************************************************** SET PARAMETERS ****************************************************'''
''' ***********************************************************************************************************************'''
'''
' set_params function
'''
def set_params(params):
    webapp_logger.info(params)
    
    arm.set_params(params)
    
    return get_params()
 
''' ***********************************************************************************************************************'''
''' **************************************************** GET SETTINGS *****************************************************'''
''' ***********************************************************************************************************************'''
'''
' get_settings function
'''
def get_settings():
    webapp_logger.info('get_settings')
    
    settings = arm.get_settings()

    return settings
    
''' ***********************************************************************************************************************'''
''' **************************************************** SET SETTINGS *****************************************************'''
''' ***********************************************************************************************************************'''
'''
' set_settings function
'''
def set_settings(settings):
    webapp_logger.info(settings)
    
    arm.set_settings(settings)
    
    return get_settings()
    
''' ***********************************************************************************************************************'''
''' ***************************************************** SET CYCLES ******************************************************'''
''' ***********************************************************************************************************************'''
'''
' set_cycles
'''
def set_cycles(cycles):
    
    webapp_logger.info(cycles)
    
    return jsonify(cycles = cycles)
    
if __name__ == '__main__':
    app.run(debug=True, host='192.168.86.52')