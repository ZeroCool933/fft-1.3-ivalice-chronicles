# where the three things of yours are; build.py fills these in
import os
GAME=os.environ['FFT_GAME'].replace('\\','/').rstrip('/')+'/'
DISC=os.environ['FFT_DISC']
