import pathlib,sys,gc
P=pathlib.Path(__file__).resolve().parent; D=P/'dependencies'
sys.path.insert(0,str(D))
import marco36 as m
m.O=P
seed=int(sys.argv[1]); mode=sys.argv[2]
sm=m.white(64,seed)
if mode=='both':
 lg=m.coupled(128,seed,sm);m.run('volume400',lg,400.,m.c.cut,48,128,seed);del lg;gc.collect()
lg=m.coupled(192,seed+300000,sm);m.run('volume600',lg,600.,m.c.cut,48,192,seed)
