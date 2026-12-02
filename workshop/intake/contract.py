from typing import Annotated, Literal
from pydantic import BaseModel, ConfigDict, Field, StrictInt, ValidationError

Reference = Annotated[str, Field(pattern=r"^[A-Z]{2}-[0-9]{3}$")]


class Legacy(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    ref: Reference
    destination: Annotated[str, Field(min_length=2)]
    pieces: Annotated[StrictInt, Field(gt=0)]
    service: Literal["standard", "express"]


def audit(rows):
    if not isinstance(rows, list):
        raise ValueError("Expected an array of shipments")
    accepted, rejected = [], []
    seen = set()
    for line, raw in enumerate(rows, 1):
        try:
            record = Legacy.model_validate(raw)
        except ValidationError as error:
            rejected.append(
                {
                    "row": line,
                    "errors": [
                        {
                            "path": ".".join(map(str, issue["loc"])),
                            "type": issue["type"],
                        }
                        for issue in error.errors()
                    ],
                }
            )
            continue
        if record.ref in seen:
            rejected.append(
                {"row": line, "errors": [{"path": "ref", "type": "duplicate"}]}
            )
            continue
        seen.add(record.ref)
        accepted.append(record.model_dump())
    return {"accepted": accepted, "rejected": rejected}
