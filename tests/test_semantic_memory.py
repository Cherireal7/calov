import json
from unittest.mock import patch
from calov.store import Store

def store(tmp_path):
 s=Store(tmp_path/'db',semantic=True)
 s.set_fact('Orchid client','Wedding media: two reels and three posts weekly.')
 s.set_fact('Atlas project','Travel website with booking links.')
 return s

def embed(texts):
 return [[1.,0.] if 'Wedding' in t or 'bridal' in t else [0.,1.] for t in texts]

def test_meaning_retrieval_and_persistent_vectors(tmp_path):
 s=store(tmp_path)
 with patch.object(s.semantic,'embed',side_effect=embed) as call:
  results=s.relevant_facts('bridal campaign cadence',include_core=False)
 assert results[0]['name']=='Orchid client' and len(results)==1
 assert call.call_count==2
 fresh=Store(s.path,semantic=True)
 with patch.object(fresh.semantic,'embed',side_effect=embed) as call:
  assert fresh.relevant_facts('bridal campaign cadence',include_core=False)[0]['name']=='Orchid client'
 assert call.call_count==1 # Only the query; saved vectors survived the restart.

def test_update_and_forget_invalidate_vectors(tmp_path):
 s=store(tmp_path)
 with patch.object(s.semantic,'embed',side_effect=embed):s.relevant_facts('bridal')
 s.set_fact('Orchid client','Now a travel client.')
 with s.connect() as db:assert not db.execute('SELECT 1 FROM fact_vectors WHERE name=?',('Orchid client',)).fetchone()
 with patch.object(s.semantic,'embed',side_effect=embed):assert not s.relevant_facts('bridal campaign',include_core=False)
 s.delete_fact('Orchid client')
 with s.connect() as db:assert not db.execute('SELECT 1 FROM fact_vectors WHERE name=?',('Orchid client',)).fetchone()

def test_outage_falls_back_without_repeated_network_waits(tmp_path):
 s=store(tmp_path)
 with patch.object(s.semantic,'embed',side_effect=OSError('offline')) as call:
  assert s.relevant_facts('Orchid',include_core=False)
  assert s.relevant_facts('Orchid',include_core=False)
 assert call.call_count==1 and s.semantic.last_error

def test_deletion_during_index_build_never_resurrects_fact(tmp_path):
 s=store(tmp_path)
 def racing(texts):
  s.delete_fact('Orchid client');return embed(texts)
 with patch.object(s.semantic,'embed',side_effect=racing):
  assert not s.relevant_facts('Orchid bridal',include_core=False)
 with s.connect() as db:assert not db.execute('SELECT 1 FROM fact_vectors WHERE name=?',('Orchid client',)).fetchone()

def test_unrelated_vectors_and_invalid_values_are_rejected(tmp_path):
 from calov.semantic_memory import normalize
 import pytest
 s=store(tmp_path)
 with patch.object(s.semantic,'embed',side_effect=[[[1.,0.],[1.,0.]],[[0.,1.]]]):
  assert not s.relevant_facts('quantum flux',include_core=False)
 for value in [[0.,0.],[float('nan')],[float('inf')],['one'],[]]:
  with pytest.raises(ValueError):normalize(value)
