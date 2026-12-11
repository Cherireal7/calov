"""Read local experiment outcomes without loading models or executing adapters."""
import json

def status(store,model):
    latest=store.path.parent/'training'/'latest-dialogue.json'
    try:
        if latest.stat().st_size>10000:raise ValueError('Oversized report')
        recent=json.loads(latest.read_text())
        updates=recent['updates'];examples=recent['examples']
        if type(updates) is not int or type(examples) is not int or not 1<=updates<=100000 or not 1<=examples<=100000 or recent.get('deployed') is not False:raise ValueError('Invalid report')
        return {'action':'learning_status','reply':f'The latest dialogue experiment completed {updates} updates on {examples} synthetic examples. It did not pass the quality review, so I am not using its adapter. My configured model is {model}. Your saved personal facts are separate from model training.','source':'Local dialogue experiment review','entries':['Experimental adapter: not deployed','Runtime model: '+model,'Personal files and real conversations were excluded from training.']}
    except (OSError,ValueError,KeyError,TypeError):pass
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
