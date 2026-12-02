import argparse
import json
import os
from pathlib import Path
from typing import Annotated, Literal
from tempfile import NamedTemporaryFile

from pydantic import BaseModel, Field, StrictInt
from workshop.intake.contract import Reference, audit


class Shipment(BaseModel):
    reference: Reference
    city: str
    quantity: Annotated[StrictInt, Field(gt=0)]
    priority: Literal["normal", "high"]


class DeliveryBatch(BaseModel):
    version: Literal[2] = 2
    shipments: list[Shipment]


def migrate(rows):
    result = audit(rows)
    if result["rejected"]:
        raise ValueError(f"{len(result['rejected'])} rows rejected; output not written")
    return DeliveryBatch(
        shipments=[
            Shipment(
                reference=row["ref"],
                city=row["destination"],
                quantity=row["pieces"],
                priority="high" if row["service"] == "express" else "normal",
            )
            for row in result["accepted"]
        ]
    )


def migrate_file(source: Path, destination: Path):
    if source.resolve() == destination.resolve():
        raise ValueError("Choose a different path for the output")
    batch = migrate(json.loads(source.read_text()))
    temporary = None
    try:
        with NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=destination.parent, delete=False
        ) as stream:
            temporary = Path(stream.name)
            stream.write(batch.model_dump_json(indent=2) + "\n")
        os.replace(temporary, destination)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    try:
        migrate_file(args.source, args.destination)
    except ValueError as error:
        parser.exit(1, f"{error}\n")
