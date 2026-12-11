"""Local BM25 retrieval over explicitly supplied Markdown/text files. No LLM/API calls."""
import argparse,json
from pathlib import Path
from llama_index.core.schema import TextNode
from llama_index.retrievers.bm25 import BM25Retriever

def search(files,query):
    nodes=[]
    for filename in files:
        path=Path(filename).resolve(strict=True)
        if path.suffix.lower() not in ('.md','.txt'):raise ValueError('Only explicit Markdown/text files are supported')
        if path.stat().st_size>1_000_000:raise ValueError('File exceeds 1 MB limit')
        text=path.read_text()
        for start in range(0,len(text),1600):
            nodes.append(TextNode(text=text[start:start+1800],metadata={'source':path.name,'offset':start}))
    if not nodes:return []
    retriever=BM25Retriever.from_defaults(nodes=nodes,similarity_top_k=min(3,len(nodes)))
    return [{'source':r.node.metadata['source'],'offset':r.node.metadata['offset'],'text':r.node.text,'score':float(r.score)} for r in retriever.retrieve(query) if r.score>0]

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('query');parser.add_argument('files',nargs='+');args=parser.parse_args()
    print(json.dumps(search(args.files,args.query),indent=2))
