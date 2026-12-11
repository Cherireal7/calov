import tempfile,time,json
from pathlib import Path
from calov.conversation import Conversation
from calov.store import Store
with tempfile.TemporaryDirectory() as temp:
    conversation=Conversation(Store(Path(temp)/'benchmark.db'),'qwen3:4b')
    results=[]
    for text in ['I need to finish the Fida report tomorrow.', 'Remind me to call the designer.', 'In ten minutes.', 'What should I work on first?']:
        start=time.monotonic()
        result=conversation.turn(text)
        results.append({'input':text,**result,'seconds':round(time.monotonic()-start,2)})
    print(json.dumps({'turns':results,'tasks':conversation.store.snapshot()['tasks'],'reminders':conversation.store.snapshot()['reminders']},indent=2))
