from datetime import datetime
from zoneinfo import ZoneInfo
from pydantic import BaseModel, Field, model_validator
from typing import Literal

class Preferences(BaseModel):
    quiet_enabled: bool = False
    quiet_start: str = Field(default='22:00', pattern=r'^([01]\d|2[0-3]):[0-5]\d$')
    quiet_end: str = Field(default='07:00', pattern=r'^([01]\d|2[0-3]):[0-5]\d$')
    timezone: str = 'Africa/Addis_Ababa'
    wake_enabled: bool = True
    quiet_manual: bool = False
    speech_language: Literal['en','am','auto'] = 'en'
    speech_provider: Literal['macos','voicestudio'] = 'macos'
    speech_pause_ms: Literal[650,950,1400] = 650
    followup_seconds: Literal[20,45,90] = 45
    file_read_access: bool = False
    barge_in: bool = False

    @model_validator(mode='after')
    def valid(self):
        try:ZoneInfo(self.timezone)
        except (KeyError,ValueError):raise ValueError('Unknown time zone')
        if self.quiet_start==self.quiet_end:
            raise ValueError('Quiet hours must have different start and end times')
        return self

    def is_quiet(self, instant=None):
        if self.quiet_manual:return True
        if not self.quiet_enabled:return False
        time=(instant or datetime.now(ZoneInfo(self.timezone))).astimezone(ZoneInfo(self.timezone)).strftime('%H:%M')
        if self.quiet_start<self.quiet_end:return self.quiet_start<=time<self.quiet_end
        return time>=self.quiet_start or time<self.quiet_end
