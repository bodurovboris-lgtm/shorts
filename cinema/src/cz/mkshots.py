import sys,re
s=open('shots_h1.py').read()+(open('shots_h2.py').read() if __import__('os').path.exists('shots_h2.py') else '')
N='RopeDrop Inferno Cruise Window Cells Denied Fill Storm Captain Ropes Puddle Wire Ground Charged Leak Spark Ignite Race Jump Soaked Escape Wreck Dawn Loop'.split()
N=[n if 'class '+n+'(' in s else 'Storm' for n in N]
open('shots.py','w').write(s+"\nC_=["+','.join(N)+"]\nSHOTS=[(CUT[i],CUT[i+1],C_[i]) for i in range(24)]\n")
