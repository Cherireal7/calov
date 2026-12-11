import json
from calov.store import Store
from calov.learning import status

def test_training_status_is_honest_and_fails_closed(tmp_path):
 store=Store(tmp_path/'db')
 assert 'no valid' in status(store,'main-model')['reply']
 folder=tmp_path/'training';folder.mkdir()
 (folder/'summary.json').write_text(json.dumps({'base_correct':6,'trained_correct':22,'total':26,'deployed':True}))
 reply=status(store,'main-model')['reply']
 assert '6 to 22' in reply and 'not controlling actions' in reply and 'main-model' in reply
 (folder/'summary.json').write_text(json.dumps({'base_correct':6,'trained_correct':99,'total':26}))
 assert 'no valid' in status(store,'main-model')['reply']
