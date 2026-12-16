# Extension after completing the pre-specified L200/400 paired experiment.
import pathlib, sys
from marco36 import white,coupled,run,c
seed=int(sys.argv[1]) if len(sys.argv)>1 else 20261230
sm=white(64,seed);lg=coupled(192,seed+300000,sm)
run('volume600',lg,600.,c.cut,48,192,seed)
