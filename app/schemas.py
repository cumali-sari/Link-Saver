from pydantic import BaseModel, ConfigDict, EmailStr, Field, model_validator, field_validator

class User(BaseModel):
    id: int
    email: str
    password: str
    model_config = ConfigDict(from_attributes= True)

class Resource(BaseModel):
    id: int
    title: str
    url: str
    tags: str
    owner_id: str
    description: str
    model_config= ConfigDict(from_attributes=True)

def validate_http_url(v: str) -> str:
    if not v.lower().startswith(("http://", "https://")):
        raise ValueError("URL must start with http:// or https://")
    return v

class ResourceCreate(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    url: str = Field(max_length=2048)
    tags: str = Field(max_length=200)
    description: str = Field(max_length=1000)
    @field_validator("url")
    @classmethod
    def check_url(cls, v: str) -> str:
        return validate_http_url(v)
    model_config= ConfigDict(from_attributes=True)

class ResourceUpdate(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    url: str = Field(max_length=2048)
    tags: str = Field(max_length=200)
    description: str = Field(max_length=1000)
    @field_validator("url")
    @classmethod
    def check_url(cls, v: str) -> str:
        return validate_http_url(v)
    model_config= ConfigDict(from_attributes=True)

class ResourceResponse(Resource):
    id: int
    owner_id: str
    model_config= ConfigDict(from_attributes=True)

class UserCreate(BaseModel):
    email:EmailStr
    password: str = Field(min_length=8, max_length=64)
    password_confirm: str = Field(min_length=8, max_length=64)

    @model_validator(mode="after")
    def passwords_match(self) -> "UserCreate":
        if self.password != self.password_confirm:
            raise ValueError("Passwords do not match")
        return self
    model_config = ConfigDict(from_attributes= True)

class UserLogin(BaseModel):
    email:EmailStr
    password: str = Field(min_length=8, max_length=64)
    model_config = ConfigDict(from_attributes= True)