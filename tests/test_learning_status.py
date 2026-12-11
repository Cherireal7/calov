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

def test_latest_dialogue_report_does_not_claim_deployment(tmp_path):
 import json
 from calov.store import Store
 from calov.learning import status
 store=Store(tmp_path/'db');folder=tmp_path/'training';folder.mkdir()
 (folder/'latest-dialogue.json').write_text(json.dumps({'updates':120,'examples':104,'deployed':False}))
 result=status(store,'actual-runtime-model')
 assert '120 updates' in result['reply']
 assert 'not using its adapter' in result['reply']
 assert 'actual-runtime-model' in result['reply']
