SOL = {}

SOL["k01"] = '''
import re
A='0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ'
def gstin_valid(s):
    if not isinstance(s,str) or len(s)!=15: return False
    if not re.fullmatch(r'[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z][0-9A-Z]Z[0-9A-Z]',s): return False
    if not 1<=int(s[:2])<=38: return False
    t=0
    for i,ch in enumerate(s[:14]):
        p=A.index(ch)*(2 if i%2 else 1)
        t+=p//36+p%36
    return s[14]==A[(36-t%36)%36]
'''

SOL["k02"] = '''
from fractions import Fraction
def split_paise(total, weights):
    if not weights or sum(weights)==0: raise ValueError("weights empty or zero")
    s=sum(weights); base=[]; rem=[]
    for i,w in enumerate(weights):
        q=Fraction(total*w, s); fl=q.numerator//q.denominator
        base.append(fl); rem.append((q-fl, i))
    left=total-sum(base)
    order=sorted(range(len(weights)), key=lambda i:(-rem[i][0], i))
    for j in range(left): base[order[j%len(weights)]]+=1
    return base
'''

SOL["k03"] = '''
import re
def parse_amount(s):
    if not isinstance(s,str): raise ValueError
    t=s.strip()
    m=re.match(r'^(?:(?:Rs\\.?|INR|\\u20b9)\\s*)?(.*)$', t, re.I)
    t=m.group(1).strip()
    neg=False
    if t.startswith('-'): neg=True; t=t[1:].strip()
    if not re.fullmatch(r'(?:\\d{1,2}(?:,\\d{2})*,\\d{3}|\\d{1,3})(?:\\.\\d{1,2})?', t):
        raise ValueError(s)
    if '.' in t: whole,frac=t.split('.')
    else: whole,frac=t,''
    paise=int(whole.replace(',',''))*100 + int((frac+'00')[:2])
    return -paise if neg else paise
'''

SOL["k04"] = '''
from datetime import date
def fy_bucket(d):
    if not isinstance(d,str): raise ValueError
    try: dt=date.fromisoformat(d)
    except Exception: raise ValueError(d)
    y = dt.year if dt.month>=4 else dt.year-1
    q = ((dt.month-4)%12)//3 + 1
    return "FY%d-%02d Q%d" % (y, (y+1)%100, q)
'''

SOL["k05"] = '''
from datetime import date, timedelta
def merge_ranges(rs):
    p=date.fromisoformat
    for a,b in rs:
        if p(b)<p(a): raise ValueError((a,b))
    out=[]
    for a,b in sorted(rs, key=lambda t:(t[0],t[1])):
        if out and p(a)<=p(out[-1][1])+timedelta(days=1):
            if p(b)>p(out[-1][1]): out[-1]=(out[-1][0], b)
        else: out.append((a,b))
    return [tuple(x) for x in out]
'''

SOL["k06"] = '''
import re
def to_e164(s):
    if not isinstance(s,str): raise ValueError
    t=re.sub(r'[\\s\\-().\\.]','',s)
    if t.startswith('+91'): t=t[3:]
    elif t.startswith('0091'): t=t[4:]
    elif len(t)==12 and t.startswith('91'): t=t[2:]
    elif len(t)==11 and t.startswith('0'): t=t[1:]
    if not re.fullmatch(r'[6-9]\\d{9}', t): raise ValueError(s)
    return '+91'+t
'''

# These are not the benchmark's answers -- they exist so the test suite can
# prove each code task IS solvable. A hidden test that no correct program
# satisfies would score every model zero and look like a finding.
