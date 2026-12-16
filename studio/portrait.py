from locations import *
test=[]
def key(label,point,heading=-2.83,yaw=1.914,dawn=7.31,rain=.026,fov=40.,angle=.13,dist=2.52,side=.734,look=.12,lift=.073,h=-1000):
 if len(sys.argv)>1 and label not in sys.argv[1:]:return
 test.append([label,point.real,point.imag,heading,yaw,dawn,rain,fov,angle,dist,side,look,lift,h])
key("bg",-40.35-273.526j,-2.965,2.091,7.632,.019,39.3,.122,2.682,.805,.035,.078)
print(json.dumps(test))
