from datetime import datetime,timedelta,timezone
import json
from calov.store import Store
from calov.automation import collect,latest
from calov.integrations import NotConnected

def test_connected_briefing_is_read_only_and_partial_failures_are_explicit(tmp_path):
 s=Store(tmp_path/'db')
 class Readers:
  def unread_mail(self):return [{'subject':'Invoice ready','from':'Test sender'}]
  def calendar_today(self):raise NotConnected('Missing sign in')
 result=collect(s,Readers())
 assert result['sections']['gmail']['status']=='ready'
 assert result['sections']['calendar']['status']=='not_connected'
 assert 'not connected' in result['reply'] and not result['external_writes'] and not result['llm_used']
 assert not s.snapshot()['tasks'] and 'Invoice ready' in latest(s)['reply']
 path=tmp_path/'connected-briefing.json';assert path.stat().st_mode&0o777==0o600
 result['generated_at']=(datetime.now(timezone.utc)-timedelta(hours=3)).isoformat();path.write_text(json.dumps(result))
 assert 'Invoice ready' not in latest(s)['reply'] and 'No fresh' in latest(s)['reply']

def test_unknown_provider_error_never_becomes_empty_inbox_or_leaks_detail(tmp_path):
 class Readers:
  def unread_mail(self):raise RuntimeError('secret-provider-url')
  def calendar_today(self):return []
 result=collect(Store(tmp_path/'db'),Readers())
 assert result['sections']['gmail']['status']=='unavailable'
 assert 'secret-provider-url' not in str(result)
 assert 'unknown' in result['reply']
