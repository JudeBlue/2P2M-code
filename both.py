import random
from PulsePal import PulsePalObject
import numpy as np
from psychopy import visual, core, event, clock
import matplotlib.pyplot as plt
from time import sleep
import pyxid2
import math
import csv
from scipy import stats
import serial

# get a list of all attached XID devices 
myPulsePal = PulsePalObject('COM5')
devices = pyxid2.get_xid_devices()

if devices:
    print(devices)
else:
    print("No XID devices detected")
    #exit()
dev = devices[0] # get the first device to use TODO


Experiment_Date = '30_01_25' ################FILL IN################## UNDERSCORES NOT //////////
Experiment_Subject = 'IM_S17_30_01' #UndersCORES NOT ////////// IDIOT 

Experiment_Overview_Record = []
Trial_Record = []
Threshold_Record = []

#############################################################################################
#############################################################################################
#################                 PHYSICAL STIMULUS     #####################################
#Constants
def Trigger():
    sleepTime = 0.5
    ser = serial.Serial(port = "COM7", baudrate= 115200, bytesize= 8, timeout = 2, stopbits = serial.STOPBITS_ONE)
    ser.write('1'.encode())
    ser.write('1'.encode())

    sleep(sleepTime)
    ser.write('0'.encode())
    ser.write('0'.encode())
    ser.apply_settings

    ser.close()
    #del serSQUARE_FREQ = 175
SQUARE_FREQ = 175
PHASE_DUR = 1/SQUARE_FREQ/2
ADJUSTMENT = 0.01
LIFESAVER_ADJUSTMENT = 0.01
H2_THRESHOLD = 0.05
AT_THRESHOLD =  0.23


CHAN1_P1V = 0.65
#H1 ISI GENERATOR
def program_chan_1(ISI,Mode):
    myPulsePal.isBiphasic[1] = 1
    myPulsePal.isBiphasic[4] = 1
    myPulsePal.pulseTrainDelay[1] = 0
    myPulsePal.pulseTrainDelay[4] = 0
    myPulsePal.phase1Duration[1] = PHASE_DUR
    myPulsePal.phase1Voltage[1] = CHAN1_P1V
    myPulsePal.phase2Duration[1] = PHASE_DUR
    myPulsePal.phase2Voltage[1] = -CHAN1_P1V
    myPulsePal.phase1Duration[4] = PHASE_DUR
    myPulsePal.phase1Voltage[4] = 2
    myPulsePal.phase2Duration[4] = PHASE_DUR
    myPulsePal.phase2Voltage[4] = -2
    if float(ISI) != 0:
        myPulsePal.burstDuration[1] = float(ISI)+0.2 #ISI + len(waves)  cushion create a shorter train duration (produce single pulse only)
        myPulsePal.burstDuration[4] = float(ISI)+0.2 #ISI + len(waves)  cushion create a shorter train duration (produce single pulse only)
        myPulsePal.pulseTrainDuration[1] = float(ISI)+0.2
        myPulsePal.pulseTrainDuration[4] = float(ISI)+0.2
    elif float(ISI) == 0:
        myPulsePal.burstDuration[1] = float(ISI) + 0.2 + globals()[f"{Mode}_THRESHOLD"] #float(ISI) + len(waves)  cushion create a shorter train duration (produce single pulse only)
        myPulsePal.burstDuration[4] =  float(ISI) + 0.2 + globals()[f"{Mode}_THRESHOLD"] #ISI + len(waves)  cushion create a shorter train duration (produce single pulse only)
        myPulsePal.pulseTrainDuration[1] = float(ISI) + 0.2 + globals()[f"{Mode}_THRESHOLD"]
        myPulsePal.pulseTrainDuration[4] =  float(ISI) + 0.2 + globals()[f"{Mode}_THRESHOLD"]
    myPulsePal.linkTriggerChannel1[1] = 1
    myPulsePal.linkTriggerChannel1[4] = 1

    myPulsePal.syncAllParams()

def load_Sinwaves():
    pulseWidth_T = 0.0001
    sampling_rate_T = 1 / pulseWidth_T
    freq_T = 175  # Frequency of the sine wave in Hz
    duration_normal_T = 0.2
    hwhm_mod_T = 2# half width half maximum = SD
    num_samples_normal_T = int(duration_normal_T / pulseWidth_T)
    center_T = (num_samples_normal_T / 2) - 0.12 * sampling_rate_T
    time_T = np.arange(num_samples_normal_T) * pulseWidth_T
    sin_waveform_T = [2.5 * math.sin(2 * math.pi * freq_T * t) for t in time_T]
    normal_window_T = np.exp(-0.8 * ((np.arange(num_samples_normal_T) - center_T) / (num_samples_normal_T / hwhm_mod_T)) ** 2)

    voltages_normal_T = [1 * sin_waveform_T[i] * normal_window_T[i] for i in range(num_samples_normal_T)]

    # Send the combined waveform to PulsePal
    myPulsePal.sendCustomWaveform(1, pulseWidth_T, voltages_normal_T)

    myPulsePal.programOutputChannelParam('customTrainID', 2, 1)  # Program output channel 2 to use custom train 1
    #myPulsePal.programOutputChannelParam('customTrainID', 1, 1)  # Program output channel 1 to use custom train 1

    time_T = [i * pulseWidth_T for i in range(num_samples_normal_T)]
    #plt.plot(time_T,voltages_normal_T)
    # plt.axvline(0.2-0.03)
    # plt.xlabel('Time (s)')
    # plt.ylabel('Amplitude')
    # plt.title('Combined Gaussian Normal Waveform')
    #plt.show()
    
    # Define parameters
    pulseWidth_A = 0.0001 
    sampling_rate_A = 1 / pulseWidth_A
    freq_A = 400
    duration_normal_A = 0.2
    num_samples_normal_A = int(duration_normal_A / pulseWidth_A)
    center_A = (num_samples_normal_A / 2) - 0.12 * sampling_rate_A
    hwhm_mod_A = 2


    # Generate time axis
    time_A = np.arange(num_samples_normal_A) * pulseWidth_A

    # Generate sinusoidal waveform
    sin_waveform_A = [2 * math.sin(2 * math.pi * freq_A * t) for t in time_A]
    # Generate Gaussian window for normal portion
    normal_window_A = np.exp(-0.8 * ((np.arange(num_samples_normal_A) - center_A) / (num_samples_normal_A / hwhm_mod_A)) ** 2)

    # Combine Gaussian window with sinusoidal waveform
    voltages_normal_A = [sin_waveform_A[i] * normal_window_A[i] for i in range(num_samples_normal_A)]

    # Plot the combined waveform
    #plt.plot(time_A, voltages_normal_A)
    #plt.xlabel('Time (s)')
    #plt.ylabel('Amplitude')
    #plt.title('Combined Gaussian Normal Waveform')
    #plt.axvline(0.12)
    #plt.show()

    myPulsePal.sendCustomWaveform(2,pulseWidth_A,voltages_normal_A)
    myPulsePal.programOutputChannelParam('customTrainID',3,2)

    myPulsePal.syncAllParams()


def H2_tactile_sinewave(ISI):
    program_chan_1(ISI=ISI,Mode='H2')
    maxLength = 0.2
    myPulsePal.linkTriggerChannel1[2] = 1
    myPulsePal.linkTriggerChannel1[3] = 0

    myPulsePal.pulseTrainDelay[2] = float(ISI)
    myPulsePal.pulseTrainDuration[2] = maxLength
    myPulsePal.interPulseInterval[1:2] = [0]*2
    myPulsePal.syncAllParams()

def AT_audio_sinwave(ISI):
    program_chan_1(ISI=ISI,Mode='AT')
    maxLength = 0.2 
    myPulsePal.linkTriggerChannel1[2] = 0
    myPulsePal.linkTriggerChannel1[3] = 1
    myPulsePal.pulseTrainDelay[3] = float(ISI)
    myPulsePal.customTrainLoop[3] = 1
    myPulsePal.pulseTrainDuration[3] = maxLength
    myPulsePal.interPulseInterval[3] = 0
    myPulsePal.syncAllParams()


def Starting_Gun():

    myPulsePal.programOutputChannelParam('pulseTrainDuration', 4, 0.005)
    myPulsePal.linkTriggerChannel1[1:3] = [0]*3
    myPulsePal.linkTriggerChannel1[4] = 1
    myPulsePal.syncAllParams()
    Trigger()
    #END CHAN4 PARAMS

def ISI_generator(Threshold, S_D):
    filtered_value = np.random.normal(Threshold, S_D, 1)[0] 
    if (Threshold - S_D) <= filtered_value <= (Threshold + S_D):
        return filtered_value # trying to fit 32 bit time parameter
    else: 
        return ISI_generator(Threshold,S_D)

def Miniblock_Trial_List_Generator():
    #Conditions = ['H2_Async', 'AT_Async', 'H2_Sync', 'AT_Sync']  # Removed 'AT_3_1'
    #Mode = ['H2', 'AT', 'H2', 'AT']  # Adjusted according to the removed condition
    #Status = ['Async', 'Async', 'Sync', 'Sync']

    # Initialize counts for each condition
    counts = {'H2_Async': 0, 'H2_Sync': 0, 'AT_Async': 0, 'AT_Sync': 0}

    # Generate trials
    trials = []

    # H2_Async 8 times
    condition = 'H2_Async'
    for _ in range(8):
        trials.append((condition, 'H2', 'Async'))
        counts[condition] += 1

    # AT_Async 8 times
    condition = 'AT_Async'
    for _ in range(8):
        trials.append((condition, 'AT', 'Async'))
        counts[condition] += 1

    # Each Sync parameter twice
    sync_conditions = ['H2_Sync', 'AT_Sync']
    for condition in sync_conditions:
        for _ in range(2):
            trials.append((condition, condition[:2], 'Sync'))
            counts[condition] += 1

    # Shuffle the trials
    random.shuffle(trials)

    return trials

#Init Params
load_Sinwaves()
core.wait(0.5)
AT_audio_sinwave(0)
core.wait(0.5)
Trigger()
core.wait(0.5)
H2_tactile_sinewave(0)
core.wait(0.5)
Trigger()
#INIT OVER
#Init Globs
Macro_Trial_Response = None
Macro_Trial_Response_Binary = None
TimeOn = None
TimeOff = None
#Finish Init Globs

def Receive_Answer(waittime): 
    global Macro_Trial_Response, Macro_Trial_Response_Binary, TimeOn, TimeOff
    timer = clock.Clock()
    dev.reset_timer()
    dev.flush_serial_buffer()
    dev.clear_response_queue()
    OnOFF = []
    pressed_key = None

    while timer.getTime() < waittime and len(OnOFF) < 2:
        dev.poll_for_response()
        if dev.response_queue_size() > 0:
            response = dev.get_next_response()
            OnOFF.append(response)
            # do something with the response

    if len(OnOFF) > 1:
        if OnOFF[0]['key'] == OnOFF[1]['key']:
            TimeOn, TimeOff = OnOFF[0]['time'], OnOFF[1]['time']
            pressed_key = OnOFF[0]['key']
    elif len(OnOFF) == 1:
        TimeOn = OnOFF[0]['time']
        TimeOff = 3000
        pressed_key = OnOFF[0]['key']
        print(pressed_key)
    if pressed_key is not None:
        if pressed_key in [0, 1, 2]:  # STARTS AT 0
            Macro_Trial_Response = 'Async'
            Macro_Trial_Response_Binary = 1
        elif pressed_key in [4, 5, 6]:
            Macro_Trial_Response = 'Sync'
            Macro_Trial_Response_Binary = 0
        elif pressed_key == 3:
            Macro_Trial_Response = 'LIFESAVER'
            Macro_Trial_Response_Binary = 0
            core.wait(3)
    else:
        Timeout()
        TimeOn = TimeOff = 'NIL'
        Macro_Trial_Response = 'NIL'
        Macro_Trial_Response_Binary = 0
        central_fixation_off()
    dev.flush_serial_buffer()
    dev.clear_response_queue()
    core.wait(1)
###############             PHYSICAL STIMULUS END    #######################################
#############################################################################################
#############################################################################################


#############################################################################################
#############################################################################################
#################                 VISUAL STIMULUS     #####################################
# Create a PsychoPy window

def show_text_waitkeys(text):
    message = visual.TextStim(win, text=text, wrapWidth=30)
    message.draw()
    win.flip()
    event.waitKeys(keyList='space')  # Wait for a key press to continue
    win.flip()
def show_resttext_waitkeys():
    rest_timer = clock.Clock()
    remaining_time = 30  # Initial remaining time
    while remaining_time > 0:
        # Update text message with remaining time
        text = "MiniBlock " + str(MiniBlock_Num) + " completed, please take 30 seconds: " + str(int(remaining_time)) + "\n press the Spacebar twice to skip this rest."
        message = visual.TextStim(win, text=text, wrapWidth=30)
        message.draw()
        win.flip()
        
        # Check for key press or timeout every second
        keys = event.getKeys(keyList='space')
        if 'space' in keys or rest_timer.getTime() > 30:
            break
        
        # Update remaining time
        remaining_time = 30 - int(rest_timer.getTime())
        
        # Wait briefly before updating again
        core.wait(1)
        
    win.flip()

def show_text_corewait(text, corewait):
    message = visual.TextStim(win, text=text, wrapWidth=30)
    message.draw()
    win.flip()
    core.wait(corewait)
    win.flip()
def central_fixation_on():
    text = '+'
    message = visual.TextStim(win, text=text,wrapWidth=30)
    message.size = 2.5
    message.draw()
    win.flip()
def central_fixation_off():
    win.flip()
def Timeout():
    timeout_warning =  'Timeout!'
    core_wait = 1
    show_text_corewait(timeout_warning, core_wait)

def plot_Training_values(Floors, Ceilings, Mode, labels=('Floors', 'Ceilings')):
    """
    Plot multiple lines on the same plot.

    Parameters:
        Floors (list): Data points for the 'Floors' line.
        Ceilings (list): Data points for the 'Ceilings' line.
        Mode (str): Mode of the plot.
        labels (tuple, optional): Labels for each line. Defaults to ('Floors', 'Ceilings').
    """
    # Create x-axis values for Ceilings, plotting every 2 trials starting at 1
    x_values_ceilings = [2 * i + 1 for i in range(len(Ceilings))]

    # Create x-axis values for Floors, plotting every 2 trials starting at 2
    x_values_floors = [2 * i + 1 for i in range(len(Floors))]

    # Plotting Ceilings
    plt.plot(x_values_ceilings, Ceilings, label=labels[1], marker='o')

    # Plotting Floors
    plt.plot(x_values_floors, Floors, label=labels[0], marker='o')

    # Adding labels and title
    plt.xlabel('Trials')
    plt.ylabel('Threshold and Delivered ISI')
    plt.title(f'Implementation of Hidden Staircase Averaging for {Mode}')
    plt.grid(True,which='both')
    plt.legend()

    # Saving the plot
    plt.savefig(f'{Experiment_Subject}_{Mode}_Training_values.png',dpi = 500)

    # Clearing the plot
    plt.clf()

"""Plot the values of AT and TT over time, and the resulting ISI drawn from this value, trial bu trial """

def plot_threshold_values(AT_Thresholds, H2_Thresholds, AT_ISIs, H2_ISIs, label):
    fig, axes = plt.subplots(nrows=2, ncols=1, figsize=(8, 6), sharex=True)

    # Data for each modality
    modalities = ['AT', 'H2']
    thresholds = [AT_Thresholds, H2_Thresholds]
    ISIs = [AT_ISIs, H2_ISIs]

    # Plot each modality's thresholds, ISIs, and lines between them
    for i, ax in enumerate(axes):
        ax.plot(range(1, len(thresholds[i]) + 1), thresholds[i], label='Thresholds')
        ax.plot(range(1, len(ISIs[i]) + 1), ISIs[i], 'bo', alpha=0.5, label='ISIs',markersize = 2)
        ax.plot(range(1, max(len(thresholds[i]), len(ISIs[i])) + 1), [thresholds[i][j] - ISIs[i][j] for j in range(min(len(thresholds[i]), len(ISIs[i])))], 'r', label='Differences', linewidth = 0.2)

        ax.grid(True,which = 'both')
        # Plot lines between thresholds and ISIs without labels
        for j in range(len(thresholds[i])):
            ax.plot([j + 1, j + 1], [thresholds[i][j], ISIs[i][j]], 'k-', alpha=0.5, linewidth = 0.5)

        ax.set_ylabel(f'{modalities[i]} Thresholds')
        ax.legend()

    # Set common x-axis label and limit
    print('maxdiff',max(thresholds[i][j] - ISIs[i][j] for j in range(min(len(thresholds[i]), len(ISIs[i])))))
  
    axes[-1].set_xlabel('Trial Number')
    plt.xlim(0)  # Set x-axis limit to start at 1
    #plt.show()
    plt.savefig(f'{Experiment_Subject}_{label}_threshold_values.png', dpi = 500)
    plt.tight_layout()

 # TODO
def pauses_sec(): 
    minimumPause_sec = 0.65
    pause = (np.random.exponential(scale=0.5) + minimumPause_sec)
    return pause if pause <= minimumPause_sec + 1 else pauses_sec() #. 1.4 pre-stim wait period in between trials. 200ms buffer to allow reset from cue (Becker et al., 2008 VEP alpha ect.)/ attention allocation (-200ms seens to be the peak (Breitinger et al., 2023,Li et al., 2023 https://doi.org/10.1016/j.neuroimage.2023.120464))).

win = visual.Window([1920, 1080], monitor="testMonitor", units="deg", fullscr= False)
Text_Cues = {'AT':'AT', 'H2':'TT'}
text_stimuli = {cue: visual.TextStim(win, text=text, pos=(0, 0)) for cue,text in Text_Cues.items()}

def present_trials(ToCued,Time):
    text_stimuli[ToCued].size = 2.5
    text_stimuli[ToCued].draw()
    win.flip()
    core.wait(Time)
    win.flip()
######################          VISUAL STIMULUS END        ####################################
###############################################################################################
################# ##############################################################################

##################################################### TRAINING ##################################################


def Compare():
    show_text_waitkeys('Kew Card 1: Compare')

    AT_audio_sinwave(AT_THRESHOLD)
    present_trials('AT',1.5)
    central_fixation_on()
    core.wait(1)
    Trigger()
    core.wait(3)

    H2_tactile_sinewave(0) 
    present_trials('H2',1.5)
    central_fixation_on()
    core.wait(1)
    Trigger()
    core.wait(3)

    H2_tactile_sinewave(H2_THRESHOLD)
    present_trials('H2',1.5)
    central_fixation_on()
    core.wait(1)
    Trigger()
    core.wait(3)

    H2_tactile_sinewave(0)
    present_trials('H2',1.5)
    central_fixation_on()
    core.wait(1)
    Trigger()
    core.wait(3)

    AT_audio_sinwave(AT_THRESHOLD)
    present_trials('AT',1.5)
    central_fixation_on()
    core.wait(1)
    Trigger()
    core.wait(3)

    AT_audio_sinwave(0) 
    present_trials('AT',1.5)
    central_fixation_on()
    core.wait(1)
    Trigger()
    core.wait(4)

def Training_Block_Protocal():
    Training_AT_Threshold_Floors = []
    Training_H2_Threshold_Floors = []
    Training_AT_Threshold_Ceilings = []
    Training_H2_Threshold_Ceilings = []
    global H2_THRESHOLD
    global AT_THRESHOLD
    
    #Compare()
    #core.quit()
    TrainingBlock_List = Miniblock_Trial_List_Generator()
    Async_Only_Trainingblock_List = [Trial for Trial in TrainingBlock_List if Trial[2] != 'Sync']*2
    Async_Only_Trainingblock_List = Async_Only_Trainingblock_List[:15] #TODO
    random.shuffle(Async_Only_Trainingblock_List)


    AT_Training_Roof = AT_THRESHOLD + 0.04
    H2_Training_Roof = H2_THRESHOLD + 0.04
    AT_Training_Floor = AT_THRESHOLD - 0.04
    H2_Training_Floor = H2_THRESHOLD - 0.04
    AT_Roof_Query = True
    H2_Roof_Query = True
    BigAdj = 0.015
    SmallAdj = 0.01
    TinyAdj = 0.005
    WeenyAdj = 0.001
    show_text_waitkeys('Kew Card 2: Training Blocks')
    core.wait(5)
    for Traininblock in range(1,3):
        for IDX, Trial in enumerate(Async_Only_Trainingblock_List,1):
            print(f'{IDX},{Trial[0]}')
            PTI = pauses_sec()
            present_trials(Trial[1],1.5) # 0.8 seconds
            central_fixation_on()
            if Trial[1] == 'AT':
                if AT_Roof_Query == True:
                    AT_Roof_Query = False
                    AT_audio_sinwave(AT_Training_Roof)
                    core.wait(PTI)
                    Trigger()
                    Receive_Answer(6)
                    if Macro_Trial_Response == 'Async':
                        if -1 <= AT_Training_Roof <= WeenyAdj:
                            AT_Training_Roof = WeenyAdj
                        if WeenyAdj < AT_Training_Roof <= SmallAdj:
                            AT_Training_Roof -= WeenyAdj
                        elif SmallAdj < AT_Training_Roof <= BigAdj:
                            AT_Training_Roof -= TinyAdj
                        elif BigAdj < AT_Training_Roof:
                            AT_Training_Roof -= SmallAdj
                    elif Macro_Trial_Response == 'Sync':
                        AT_Training_Roof += SmallAdj
                    elif Macro_Trial_Response == 'LIFESAVER':
                        AT_Training_Roof += BigAdj
                    else:
                        print('NoneType, AT ROOF')
                elif AT_Roof_Query == False:    
                    AT_Roof_Query = True
                    AT_audio_sinwave(AT_Training_Floor)
                    core.wait(PTI)
                    Trigger()
                    Receive_Answer(6)
                    if Macro_Trial_Response == 'Async':
                        if -1 <= AT_Training_Roof <= WeenyAdj:
                            AT_Training_Floor = WeenyAdj
                        if WeenyAdj < AT_Training_Roof <= SmallAdj:
                            AT_Training_Floor -= WeenyAdj
                        elif BigAdj < AT_Training_Floor:
                            AT_Training_Floor -= SmallAdj
                    elif Macro_Trial_Response == 'Sync':
                        AT_Training_Floor += SmallAdj
                    elif Macro_Trial_Response == 'LIFESAVER':
                        AT_Training_Floor += BigAdj
                    else:
                        print('NoneType, AT Floor')
                Training_AT_Threshold_Floors.append(AT_Training_Floor)
                Training_AT_Threshold_Ceilings.append(AT_Training_Roof)

            if Trial[1] == 'H2':
                if H2_Roof_Query == True:
                    H2_Roof_Query = False
                    H2_tactile_sinewave(H2_Training_Roof)
                    core.wait(PTI)
                    Trigger()
                    Receive_Answer(6)

                    if Macro_Trial_Response == 'Async':
                        if -1 <= H2_Training_Roof <= WeenyAdj:
                            H2_Training_Roof = WeenyAdj
                        if WeenyAdj < H2_Training_Roof <= SmallAdj:
                            H2_Training_Roof -= WeenyAdj
                        elif SmallAdj < H2_Training_Roof <= BigAdj:
                            H2_Training_Roof -= TinyAdj
                        elif BigAdj < H2_Training_Roof:
                            H2_Training_Roof -= SmallAdj
                    elif Macro_Trial_Response == 'Sync':
                        H2_Training_Roof += SmallAdj
                    elif Macro_Trial_Response == 'LIFESAVER':
                        H2_Training_Roof += BigAdj
                    else:
                        print('NoneType, H2 ROOF')
                elif H2_Roof_Query == False:    
                    H2_Roof_Query = True
                    H2_tactile_sinewave(H2_Training_Floor)
                    core.wait(PTI)
                    Trigger()
                    Receive_Answer(6)
                    if Macro_Trial_Response == 'Async':
                        if -1 <= H2_Training_Floor <= WeenyAdj:
                            H2_Training_Floor = WeenyAdj
                        if WeenyAdj < H2_Training_Floor <= SmallAdj:
                            H2_Training_Floor -= WeenyAdj
                        elif SmallAdj < H2_Training_Floor <= BigAdj:
                            H2_Training_Floor -= TinyAdj
                        elif BigAdj < H2_Training_Floor:
                            H2_Training_Floor -= SmallAdj
                    elif Macro_Trial_Response == 'Sync':
                        H2_Training_Floor += SmallAdj
                    elif Macro_Trial_Response == 'LIFESAVER':
                        H2_Training_Floor += BigAdj
                    else:
                        print('NoneType, H2 Floor')
                Training_H2_Threshold_Floors.append(H2_Training_Floor)
                Training_H2_Threshold_Ceilings.append(H2_Training_Roof)
                print(f'RESPONSE = {Macro_Trial_Response} AT_F: {AT_Training_Floor} AT_R: {AT_Training_Roof} H2_F: {H2_Training_Floor} H2_R {H2_Training_Roof}')
                core.wait(0.5)
    AT_THRESHOLD = round(((AT_Training_Floor + AT_Training_Roof) / 2),4)
    H2_THRESHOLD = round(((H2_Training_Floor + H2_Training_Roof) / 2),4)
    plot_Training_values(Training_AT_Threshold_Floors,
            Training_AT_Threshold_Ceilings, Mode= 'AT')
    plot_Training_values(Training_H2_Threshold_Floors,
            Training_H2_Threshold_Ceilings, Mode= 'TT')
    show_text_waitkeys(f'{Trial[1]}, Training is finished. AT Threshold = {AT_THRESHOLD}. TT Threshold = {H2_THRESHOLD}. Press Spacebar to procede to Baseline Reading.')
################################################# TRAINING END ##################################################
def baseline_reading():
    show_text_waitkeys('Kew card 3: baseline')
    central_fixation_on() 
    core.wait(120)
    central_fixation_off()
##################################################### REAL DEAL ##################################################

#Training_Block_Protocal()
#baseline_reading()
#core.quit()
AT_Thresholds=[]
H2_Thresholds=[]
AT_ISIs = []
H2_ISIs = []
show_text_waitkeys('Kew Card 4: Training Finished')
for MacroBlock_Num in range(1,9):
    show_text_waitkeys(f'Ready to start macroblock {MacroBlock_Num}, take as much time as needed. Press the space bar when you\'re ready to start and settle back into the chair.')
    core.wait(8)
    if MacroBlock_Num % 2 != 0:
        Double_Binary_Block_Outcomes_TT = []
        Double_Block_ISIs_TT = []
        Double_Binary_Block_Outcomes_AT = []
        Double_Block_ISIs_AT = []
    MACROBLOCK_HITS = 0
    for MiniBlock_Num in range(1,5):
        Trial_List = Miniblock_Trial_List_Generator()
        for TRidx, Trial in enumerate(Trial_List,1):
            global Mode
            Cued = Trial[1]
            present_trials(Cued,0.8)
            central_fixation_on()
            Starting_Gun() # Takes at least 0.118 seconds + whatever the trigger sleep time to execute the trigger
            PTI = pauses_sec()
            Condition = Trial[0]
            Mode = Trial[1]
            Status = Trial[2]
            if Mode == 'AT' and Status == 'Async':
                try:
                    TRIAL_ISI = round(ISI_generator(AT_THRESHOLD, ADJUSTMENT), 4)
                    if TRIAL_ISI >= 0:  # Check if TRIAL_ISI is not less than 0
                        pass
                    else:
                        TRIAL_ISI = 0    
                except:
                    print('Sub0 ISI produced')             
                AT_Thresholds.append(AT_THRESHOLD)
                AT_ISIs.append(TRIAL_ISI)
            elif Mode == 'H2' and Status == 'Async':
                try:
                    TRIAL_ISI = round(ISI_generator(H2_THRESHOLD,ADJUSTMENT),4)
                    if TRIAL_ISI >= 0:  # Check if TRIAL_ISI is not less than 0
                        pass
                    else:
                        TRIAL_ISI = 0 
                except:
                    print('Sub0 ISI produced')             
                H2_Thresholds.append(H2_THRESHOLD)
                H2_ISIs.append(TRIAL_ISI)
            else:
                TRIAL_ISI = 0
            if Mode == 'H2':
                H2_tactile_sinewave(TRIAL_ISI)
                core.wait(PTI)
                Trigger()
                Receive_Answer(3)
                Double_Binary_Block_Outcomes_TT.append(Macro_Trial_Response_Binary)
                Double_Block_ISIs_TT.append(TRIAL_ISI)
            elif Mode == 'AT':
                AT_audio_sinwave(TRIAL_ISI)
                core.wait(PTI)
                Trigger()
                Receive_Answer(3)
                Double_Binary_Block_Outcomes_AT.append(Macro_Trial_Response_Binary)
                Double_Block_ISIs_AT.append(TRIAL_ISI)
            if Status == 'Async':
                if Mode == 'H2':
                    if 0 < round(H2_THRESHOLD,4) <= 0.0011:
                        if Macro_Trial_Response == 'Sync':
                            ADJUSTMENT = 0.001
                        elif Macro_Trial_Response == 'Async':
                            ADJUSTMENT = 0
                    elif 0.0011< round(H2_THRESHOLD,4) <= 0.005:
                        ADJUSTMENT = 0.001
                    elif 0.005 < round(H2_THRESHOLD,4) <= 0.01:
                        ADJUSTMENT = 0.0025
                    elif 0.01< round(H2_THRESHOLD,4):
                        ADJUSTMENT = 0.0035
                    if Macro_Trial_Response == 'Sync':
                        H2_THRESHOLD = round(H2_THRESHOLD + 0.005, 4)
                    elif Macro_Trial_Response == 'Async':
                        H2_THRESHOLD = round(H2_THRESHOLD - ADJUSTMENT,4)
                        print(f'{H2_THRESHOLD} - {ADJUSTMENT}')
                    elif Macro_Trial_Response == 'LIFESAVER':
                        H2_THRESHOLD = round(H2_THRESHOLD + LIFESAVER_ADJUSTMENT, 4)
                elif Mode == 'AT':
                    if 0 < round(AT_THRESHOLD,4) <= 0.0011:
                        if Macro_Trial_Response == 'Sync':
                            ADJUSTMENT = 0.001
                        elif Macro_Trial_Response == 'Async':
                            ADJUSTMENT = 0
                    elif 0.0011< round(AT_THRESHOLD,4) <= 0.005:
                        ADJUSTMENT = 0.001
                    elif 0.005 < round(AT_THRESHOLD,4) <= 0.01:
                        ADJUSTMENT = 0.0025
                    elif 0.01< round(AT_THRESHOLD,4):
                        ADJUSTMENT = 0.005
                    if Macro_Trial_Response == 'Sync':
                        AT_THRESHOLD = round(AT_THRESHOLD + ADJUSTMENT, 4)
                    elif Macro_Trial_Response == 'Async':
                        AT_THRESHOLD = round(AT_THRESHOLD - ADJUSTMENT,4)
                    elif Macro_Trial_Response == 'LIFESAVER':
                        AT_THRESHOLD = round(AT_THRESHOLD + LIFESAVER_ADJUSTMENT, 4)
            elif Status == 'Sync':
                if Mode == 'AT' and Macro_Trial_Response == 'Async':
                    AT_THRESHOLD += 0.02
                    print('Failed_Catch_Trial')
                if Mode == 'H2' and Macro_Trial_Response == 'Async':
                    H2_THRESHOLD += 0.02
                    print('Failed_Catch_Trial')
                
            if Status == f'{Macro_Trial_Response}':
                Trial_Outcome = 'Hit'
                MACROBLOCK_HITS += 1
            else:
                Trial_Outcome = 'Miss'

            Trial_Record = {
                'MacroBlock_Num': MacroBlock_Num,
                'MiniBlock_Num': MiniBlock_Num,
                'Trial_Num': TRidx,
                'Mode': Mode,
                'Status': Status,
                'Direction': Condition[3:],
                'PTI': PTI,
                'TRIAL_ISI': TRIAL_ISI,
                'H2_THRESHOLD': H2_THRESHOLD,
                'AT_THRESHOLD': AT_THRESHOLD,
                'Response': Macro_Trial_Response,
                'Response_Time': TimeOn,
                'Key Released': TimeOff,
                'Binary_Response': Macro_Trial_Response_Binary
            }
            Experiment_Overview_Record.append(Trial_Record)
            print(f'{Mode}, {Status}, {TRIAL_ISI} , {Macro_Trial_Response}')
        core.wait(2)
        show_resttext_waitkeys()
        core.wait(8)
        filename = f'{Experiment_Date}_{Experiment_Subject}_Experiment_Overview_Record.csv'
    fieldnames = [
        'MacroBlock_Num',
        'MiniBlock_Num',
        'Trial_Num',
        'Mode',
        'Status',
        'Direction',
        'PTI',
        'TRIAL_ISI',
        'H2_THRESHOLD',
        'AT_THRESHOLD',
        'Response',
        'Response_Time',
        'Key Released',
        'Binary_Response'
    ]

    with open(filename, 'w', newline='') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

        # Write the header row
        writer.writeheader()

        # Write the data for each trial
        for Trial_Record in Experiment_Overview_Record:
            
            # Write the updated record to the CSV file
            writer.writerow(Trial_Record)

    if MacroBlock_Num % 2 == 0:
        Block_R_AT,Block_P2_AT = stats.pearsonr(Double_Binary_Block_Outcomes_AT, Double_Block_ISIs_AT)
        Block_P_AT = Block_P2_AT / 2
        Block_R_TT,Block_P2_TT = stats.pearsonr(Double_Binary_Block_Outcomes_TT, Double_Block_ISIs_TT)
        Block_P_TT = Block_P2_TT / 2
        show_text_waitkeys(f'MacroBlock {MacroBlock_Num} complete. Your Hit Rate in that block was {(MACROBLOCK_HITS / 80) * 100}%. Dbl_Block_R_AT = {round(Block_R_AT,4)}, Dbl_Block_P_AT = {round(Block_P_AT,4)}. Dbl_Block_R_TT = {round(Block_R_TT,4)}, Dbl_Block_P_TT = {round(Block_P_TT,4)} Please wait for the experimenter to write these numbers down. Take as much time as you need before pressing Spacebar to commence the next block! ')   
    elif MacroBlock_Num % 2 !=1:
        show_text_waitkeys(f'MacroBlock {MacroBlock_Num} complete. Your Hit Rate in that block was {(MACROBLOCK_HITS / 80) * 100}%. Please wait for the experimenter to write this number down. Take as much time as you need before pressing Spacebar to commence the next block! ')   

    plot_threshold_values(AT_Thresholds=AT_Thresholds,H2_Thresholds=H2_Thresholds,AT_ISIs=AT_ISIs,H2_ISIs=H2_ISIs,label='Experiment')
    # Assume Experiment_Overview_Record is a list of dictionaries containing trial records






