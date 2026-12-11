from datetime import datetime
from zoneinfo import ZoneInfo
import pytest
from calov.preferences import Preferences
from calov.store import Store

ZONE=ZoneInfo('Africa/Addis_Ababa')
def at(hour):return datetime(2026,12,11,hour,0,tzinfo=ZONE)

def test_overnight_quiet_hours_boundaries():
 p=Preferences(quiet_enabled=True)
 assert p.is_quiet(at(22)) and p.is_quiet(at(6))
 assert not p.is_quiet(at(7)) and not p.is_quiet(at(21))

def test_daytime_and_manual_quiet():
 p=Preferences(quiet_enabled=True,quiet_start='12:00',quiet_end='14:00')
 assert p.is_quiet(at(12)) and not p.is_quiet(at(14))
 assert Preferences(quiet_manual=True).is_quiet(at(12))

def test_preferences_persist_and_validate(tmp_path):
 store=Store(tmp_path/'data.db')
 store.save_preferences(Preferences(quiet_enabled=True,wake_enabled=False))
 assert Store(store.path).preferences().quiet_enabled
 assert not Store(store.path).preferences().wake_enabled
 with pytest.raises(ValueError):Preferences(quiet_start='25:00')
 with pytest.raises(ValueError):Preferences(quiet_start='07:00',quiet_end='07:00')

def test_pause_preference_survives_restart_and_rejects_unsafe_values(tmp_path):
 store=Store(tmp_path/'pause.db')
 assert store.preferences().speech_pause_ms==650
 store.save_preferences(Preferences(speech_pause_ms=1400))
 assert Store(store.path).preferences().speech_pause_ms==1400
 with pytest.raises(ValueError):Preferences(speech_pause_ms=0)
