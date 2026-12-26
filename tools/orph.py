"""자투리 줄 붙이기 결과 미리보기"""
import sys;sys.path[:0]=['tools'];import ktext,build_msg,build_ev
build_msg.build();build_ev.build();print(len(ktext.ORPH))
for u,l,m in ktext.ORPH:
    if l!=m:print(u,'|'.join(l)[:150],'\n   =>','|'.join(m)[:150])
