"""번역 자료 읽기: U{번호:단위}, K{번호:번역}, F{번호:파일}"""
import json,glob,os
W=os.path.dirname(os.path.abspath(__file__))+'/..'
def load(fix=True):
    U={u['id']:u for u in json.load(open(W+'/trans/units.json',encoding='utf8'))};K={};F={}
    for f in [W+'/trans/ko/auto.tsv']+sorted(glob.glob(W+'/trans/ko/job*.tsv'))+(sorted(glob.glob(W+'/trans/ko/fix*.tsv')) if fix else []):
        for l in open(f,encoding='utf8'):
            a=l.rstrip('\n').split('\t')
            if len(a)>1:K[int(a[0])]=a[1];F[int(a[0])]=os.path.basename(f)
    return U,K,F
