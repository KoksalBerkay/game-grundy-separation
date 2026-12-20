"""Exact finite verifiers for the certificates, no discovery search required."""
from functools import lru_cache
if not __debug__:
    raise RuntimeError("Run without Python optimization so all assertions execute.")


GUARD = ((3,4),(2,),(1,),(0,),(0,),())
ROLE = (1,1,2,2,3,3) # crown sides where a guard blocks its color
GREEDY = {
'000000':{0:2,1:3,2:0,3:1,4:1,5:0},
'101000':{1:3,3:1,4:1,5:4},
'121200':{4:5,5:4},'121020':{3:5,5:3},'101021':{1:3,3:1},
'010100':{0:2,2:0,4:5,5:4},'212100':{4:5,5:4},
'010111':{0:2,2:0},'010010':{0:2,2:0,3:5,5:3},
'212010':{3:5,5:3},'100001':{1:4,2:4,3:4,4:1},
'110021':{2:3,3:2},'100221':{1:2,2:1}}
ORDINARY = {
'000000':(4,1),'010010':(3,2),'010212':(2,2),
'001010':(1,2),'021210':(5,1),'021012':(0,3),
'000110':(2,1),'001111':(0,2),'001112':(0,3),
'000011':(1,2),'020211':(2,1),
'000012':(3,2),'020212':(2,1),'001212':(0,3),'002212':(0,3)}
def digits(s): return tuple(map(int,s))
def word(s): return ''.join(map(str,s))
def change(s,j,c): return s[:j]+(c,)+s[j+1:]
def colors(s,j):
    return [c for c in range(1,max(s)+2) if c not in {s[k] for k in GUARD[j]}]
def balanced(s):
    for c in set(s)-{0}:
        z=0
        for j,y in enumerate(s):
            if y==c: z|=ROLE[j]
        if z!=3: return False
    return True

def tables():
    gseen=set(); terminals=set(); obligations=0
    def greedy(s):
        nonlocal obligations
        if 0 not in s:
            terminals.add(word(s))
            assert len(set(s))==2
            return
        w=word(s)
        if w in gseen: return
        gseen.add(w)
        row=GREEDY[w]
        assert set(row)=={j for j,c in enumerate(s) if c==0}
        for j,k in row.items():
            obligations+=1
            t=change(s,j,colors(s,j)[0])
            assert t[k]==0
            u=change(t,k,colors(t,k)[0])
            assert balanced(u)
            greedy(u)
    greedy((0,)*6)
    assert gseen==set(GREEDY)
    assert terminals=={'121221','212111','112221'}
    oseen=set(); replies=0; continuing=0
    def ordinary(s):
        nonlocal replies,continuing
        w=word(s)
        if w in oseen: return
        oseen.add(w)
        assert 0 in s, "A balanced completed guard board is an escape"
        j,c=ORDINARY[w]
        assert s[j]==0 and c in colors(s,j)
        t=change(s,j,c)
        for k,y in enumerate(t):
            if not y:
                for d in colors(t,k):
                    replies+=1
                    u=change(t,k,d)
                    if balanced(u):
                        continuing+=1
                        ordinary(u)
    ordinary((0,)*6)
    assert oseen==set(ORDINARY)
    print(f'greedy: {len(gseen)} states, {obligations} obligations, {len(terminals)} terminals')
    print(f'ordinary: {len(oseen)} states, {replies} replies, {continuing} balanced continuations')

@lru_cache(None)
def board_graph(n):
    def adjacent(i,j):
        if i<6 and j<6: return j in GUARD[i]
        if i<6: return bool(ROLE[i] & (1<<(1-(j-6)%2)))
        if j<6: return bool(ROLE[j] & (1<<(1-(i-6)%2)))
        return (i-j)%2!=0 and (i-6)//2!=(j-6)//2
    return tuple(tuple(j for j in range(n) if adjacent(i,j)) for i in range(n))
def literal(k,horizon,target):
    # Every state in the search represents all N >= 11.
    allc=(1<<(k+1))-2
    @lru_cache(None)
    def dfs(guards,pairs,remaining):
        s=guards+tuple(c for pair in pairs for c in pair)+(0,0)
        n=len(s); adj=board_graph(n)
        maps={}
        for i,c in enumerate(s):
            if not c:
                mask=allc
                for j in adj[i]: mask &= ~(1<<s[j])
                if not mask: return target=='B'
                maps[i]=mask
        if guards[4] and guards[5]:
            # L-role guards connect to R crown vertices, so a,b are on L.
            left=[m for i,m in maps.items() if i in (0,1) or i>=6 and i%2==0]
            right=[m for i,m in maps.items() if i in (2,3) or i>=6 and i%2==1]
            def safe(ss,tt):
                a=allc
                for x in ss: a &= x
                for x in tt: a &= ~x
                return a!=0
            if safe(left,right) and safe(right,left): return target=='A'
        if remaining==0: return False
        newcolor=max(s)+1
        color_mask=(1<<min(newcolor+1,k+1))-1
        alice=(horizon-remaining)%2==0
        own=(alice==(target=='A'))
        tried=set()
        for i,mask in maps.items():
            if i>=6:
                q=(i-6)//2; side=i%2
                key=(s[6+2*q:8+2*q],side)
                if key in tried: continue
                tried.add(key)
            mask &= color_mask
            while mask:
                b=mask & -mask; mask ^= b; c=b.bit_length()-1
                if i<6:
                    got=dfs(change(guards,i,c),pairs,remaining-1)
                else:
                    t=list(pairs)+[(0,0)]
                    t[q]=change(t[q],side,c)
                    got=dfs(guards,tuple(sorted(p for p in t if any(p))),remaining-1)
                if got==own: return own
        return not own
    assert dfs((0,)*6,(),horizon)
    stats=dfs.cache_info()
    print(f'palette {k}, horizon {horizon}, winner {target}: {stats.currsize} states, {stats.hits} cache hits')
    dfs.cache_clear()

def exact_greedy(n,bound):
    """Independent literal exhaustive check on small full greedy games."""
    @lru_cache(None)
    def game(guards,pairs):
        fresh=len(pairs)<n
        pool=pairs+(((0,0),) if fresh else ())
        flat=guards+tuple(c for pair in pool for c in pair)
        adj=board_graph(len(flat))
        alice=sum(bool(c) for c in flat)%2==0
        tried=set()
        found=False
        for i,col in enumerate(flat):
            if col: continue
            found=True
            if i>=6:
                q=(i-6)//2; side=i%2; key=(pool[q],side)
                if key in tried: continue
                tried.add(key)
            seen={flat[j] for j in adj[i]}
            c=1
            while c in seen: c+=1
            if c>bound: ok=False
            elif i<6: ok=game(change(guards,i,c),pairs)
            else:
                nxt=list(pool); nxt[q]=change(nxt[q],side,c)
                ok=game(guards,tuple(sorted(p for p in nxt if any(p))))
            if ok==alice: return alice
        if not found: return True
        return not alice
    r=game((0,)*6,())
    game.cache_clear()
    return r

if __name__=='__main__':
    tables()
    for k,h,w in [(3,5,'B'),(4,8,'B'),(5,10,'B'),(6,9,'A')]:
        literal(k,h,w)
    for n in range(2,6):
        assert not exact_greedy(n,n+1) and exact_greedy(n,n+2)
    print("full greedy minimax: exact N+2 for N=2,3,4,5")
