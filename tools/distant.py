"""Lightweight rigged figures for the other side of a plaza.

Real moving geometry is retained so that each person has a distinct direction,
load, dress colour and pose when observed from above or through a doorway.
"""
from actor_mesh import *
from people import CHEST,SPINE,HEAD,BODY,ARM,FORE,HAND,THIGH,SHIN,FOOT,HEM,SKIRT,TRIM,SKIN,HAIR,CLOTH,CAPE,LEATHER
from wild import skeleton,CORE,RUFF,NECK,POLL,FUR,RED,WRAP

def fixed(*ids):
    return np.array([wf(i) for i in ids])

def person(m,wear):
    cloak=(wear%2 and wear!=7) or wear in (2,3)
    skirt=wear%2
    burden=wear//2==2
    rows=[(.558,.244,.169,.012),(.855,.192,.136,.0),(1.256,.204,.149,.0),(1.352,.231,.117,.002),(1.412,.063,.068,.0)]
    if skirt:rows.insert(0,(.175,.27,.178,.003))
    def hem(p,_):
        y=p[...,1]
        side=(p[...,0]>=0.).astype(int)
        bone=np.where(y<.356,SKIRT+side,np.where(y<.61,HEM+side,np.where(y<.91,BODY,CHEST)))
        return wf(bone)
    m.ring(rows,6,.952,CLOTH,hem)
    if cloak:
        m.ring([(1.061,.28,.196),(1.352,.293,.173),(1.43,.081,.071)],5,.942,CAPE,CHEST)
    m.ellip((0.,1.515,-.002),(.115,.151,.116),.887,SKIN,HEAD,0)
    m.ellip((0.,1.567,-.053),(.132,.128,.116),.96,HAIR,HEAD,0)
    if wear in (0,4,6):
        m.ring([(1.538,.116,.118),(1.588,.116,.117)],5,.953,TRIM,HEAD)
    if wear==6:m.ellip((-.123,.89,.147),(.082,.102,.054),.87,CAPE,SPINE,0)
    if burden:m.ellip((0.,1.181,-.261),(.223,.26,.18),.849,TRIM,CHEST,0)
    for k,s in enumerate((-1,1)):
        m.tube([(.189*s,1.315,0.),(.243*s,1.085,-.029),(.238*s,.837,.059),(.231*s,.715,.09)],
            [.061,.053,.039,.033],.947,SKIN,fixed(ARM+k,FORE+k,HAND+k,HAND+k),seg=4,tip=.35)
        m.tube([(.089*s,.656,.0),(.088*s,.469,.011),(.086*s,.08,-.028),(.086*s,.034,.124)],
            [.081,.06,.043,.043],.901,SKIN,fixed(THIGH+k,SHIN+k,FOOT+k,FOOT+k),seg=4,tip=.28)

def camelid(m,soft,pack):
    k=.069 if soft else .0
    m.tube([(0.,.89,-.619),(0.,.88,-.337),(0.,.881,.287),(0.,.882,.538)],
            [.137,.282,.263,.115],.964,FUR,CORE,6,True)
    m.tube([(0.,.89,.327),(0.,1.22,.529),(0.,1.53-k,.583),(0.,1.57-k,.641),(0.,1.522-k,.851)],
            [.218,.137,.092,.105,.057],.977,FUR,fixed(CORE,RUFF,NECK,POLL,POLL),5,True)
    for i in range(4):
        loc=skeleton(i)
        base=8+4*i
        m.tube(loc,[.099,.079,.049,.044,.049],.891,FUR,fixed(*range(base,base+4),base+3),3)
    for sign in (-1,1):
        m.tube([(.071*sign,1.611-k,.61),(.066*sign,1.794-k,.569)], [.043,.014],.94,FUR,POLL,3)
        if pack:m.ellip((.254*sign,.94,-.055),(.163,.244,.312),.94,RED,CORE,0)
    if pack:m.ellip((0.,1.173,.0),(.267,.158,.368),.88,WRAP,CORE,0)

def emit():
    result=Atlas('caravan')
    for k in range(9):
        mesh=Model(0)
        person(mesh,2 if k==8 else k)
        result.add('p%d3'%k,mesh.encode())
        print('p',k,len(mesh.mesh()[1]))
    for which in ('llama','load','fleece'):
        mesh=Model(0)
        camelid(mesh,which=='fleece',which=='load')
        result.add(which+'3',mesh.encode())
        print(which,len(mesh.mesh()[1]))
    result.finish({})
if __name__=='__main__':emit()
