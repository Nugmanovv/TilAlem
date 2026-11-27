from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, SecretStr, StrictBool, StrictInt, field_validator, model_validator

Level = Literal['A1','A2','B1','B2','C1','C2']


class CourseWrite(BaseModel):
    model_config = ConfigDict(extra='forbid', str_strip_whitespace=True, json_schema_extra={'examples': [{
        'title':'Француз тіліне алғашқы қадам', 'language':'Француз', 'level':'A1',
        'description':'Күнделікті сөйлесуге арналған бастапқы француз тілі курсы.',
        'price':15900, 'weeks':6, 'active':True}]})
    title: str = Field(min_length=2, max_length=120)
    language: str = Field(min_length=2, max_length=40)
    level: Level
    description: str = Field(min_length=10, max_length=5000)
    price: StrictInt = Field(ge=0, le=10000000)
    weeks: StrictInt = Field(ge=1, le=104)
    active: StrictBool = True


class CoursePatch(BaseModel):
    model_config = ConfigDict(extra='forbid', str_strip_whitespace=True, json_schema_extra={'examples':[{'price':17900}]})
    title: str | None = Field(default=None, min_length=2, max_length=120)
    language: str | None = Field(default=None, min_length=2, max_length=40)
    level: Level | None = None
    description: str | None = Field(default=None, min_length=10, max_length=5000)
    price: StrictInt | None = Field(default=None, ge=0, le=10000000)
    weeks: StrictInt | None = Field(default=None, ge=1, le=104)
    active: StrictBool | None = None

    @field_validator('*', mode='before')
    @classmethod
    def cannot_clear(cls, value):
        if value is None:
            raise ValueError('Өрісті null етуге болмайды; өзгермейтін өрісті жібермеңіз.')
        return value

    @model_validator(mode='after')
    def at_least_one(self):
        if not self.model_fields_set:
            raise ValueError('Кемінде бір өзгертілетін өрісті көрсетіңіз.')
        return self


class CourseRead(BaseModel):
    id: int
    title: str
    language: str
    level: Level
    description: str
    price: int
    weeks: int
    active: bool


class ApiLogin(BaseModel):
    model_config = ConfigDict(extra='forbid')
    identity: str = Field(min_length=1, max_length=254, description='Сайтқа тіркелген логиніңіз немесе поштаңыз')
    password: SecretStr = Field(min_length=8, max_length=128, description='Сайттағы құпиясөзіңіз')
