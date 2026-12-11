"""Read local experiment outcomes without loading models or executing adapters."""
import json

def status(store,model):
    path=store.path.parent/'training'/'summary.json'
    try:
        if path.stat().st_size>10_000:raise ValueError('Oversized summary')
        report=json.loads(path.read_text())
        base,trained,total=(report[k] for k in ('base_correct','trained_correct','total'))
        if not all(type(n) is int for n in (base,trained,total)) or not 0<=base<=total or not 0<=trained<=total or not 1<=total<=10000:raise ValueError('Invalid scores')
        reply=f'The small Qwen command-routing experiment improved from {base} to {trained} correct out of {total} synthetic test commands. It remains experimental and is not controlling actions. My configured conversation model is still {model}. Your personal memory is separate from model training.'
        return {'action':'learning_status','reply':reply,'source':'Local training experiment summary','entries':[f'Base candidate: {base}/{total}',f'Trained candidate: {trained}/{total}','No experimental adapter is enabled in the action executor.']}
    except (OSError,ValueError,KeyError,TypeError):
        return {'action':'learning_status','reply':f'I have no valid local training summary available. My configured conversation model is {model}. Saved memories are separate from training.'}
