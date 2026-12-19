from pydantic import BaseModel, Field, ConfigDict

class Package(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: int
    width: float = Field(gt=0)
    height: float = Field(gt=0)
    length: float = Field(gt=0)
    weight: float = Field(gt=0)

class PackingResponse(BaseModel):
    boxes_required: int
    box_assignments: list[dict]
