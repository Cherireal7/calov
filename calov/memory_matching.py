"""Bounded typo resolution for memory retrieval only; never rewrites commands."""
import re

def distance(a,b):
    # Optimal string alignment: insertion, deletion, substitution, transposition.
    rows=[list(range(len(b)+1))]
    for i,x in enumerate(a,1):
        row=[i]
        for j,y in enumerate(b,1):
            value=min(row[-1]+1,rows[-1][j]+1,rows[-1][j-1]+(x!=y))
            if i>1 and j>1 and x==b[j-2] and a[i-2]==y:value=min(value,rows[-2][j-2]+1)
            row.append(value)
        rows.append(row)
    return rows[-1][-1]

def resolve(query,facts):
    tokens=lambda text:re.findall(r'[^\W_]+',text.casefold())
    generic={'work','roles','project','workflow','style','photo','video','delivery','narration','visuals','tools','tracking','preference','preferences','interaction','processing','language','primary','local','computer','hardware','access','boundaries','content','planning','branding','studio','communication','personal','reels','tour','packages'}
    vocabulary={w for fact in facts for w in tokens(fact['name']) if 4<=len(w)<=40 and w not in generic}
    exact={w for fact in facts for w in tokens(fact['name']+' '+fact['value'])}
    matches=[];ambiguous=[]
    for word in list(dict.fromkeys(tokens(query)))[:64]:
        if word in exact or not 4<=len(word)<=40:continue
        candidates=[]
        for name in vocabulary:
            if abs(len(name)-len(word))>2:continue
            edits=distance(word,name)
            if edits<= (1 if min(len(word),len(name))<=5 else 2):
                score=1-edits/max(len(word),len(name))
                if score>=.75:candidates.append((score,name))
        candidates.sort(key=lambda item:(-item[0],item[1]))
        if not candidates:continue
        if len(candidates)>1 and candidates[0][0]-candidates[1][0]<.12:
            ambiguous.append({'input':word,'candidates':[n for score,n in candidates if candidates[0][0]-score<.12][:5]})
        else:matches.append({'input':word,'match':candidates[0][1]})
    replacements={m['input']:m['match'] for m in matches}
    expanded=re.sub(r'[^\W_]+',lambda m:replacements.get(m[0].casefold(),m[0]),query)
    return {'query':expanded,'matches':matches,'ambiguous':ambiguous}
