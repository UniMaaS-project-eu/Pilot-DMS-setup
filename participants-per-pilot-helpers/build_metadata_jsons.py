"""Module to generate the asset.json file for all DMS participants per pilot."""

from enum import StrEnum
import json
from pathlib import Path
from typing import Any, cast
from rdflib import Graph


class RdfFormat(StrEnum):
    """Class to represent the RDF format."""

    TTL = "turtle"
    N3 = "n3"
    RDF_XML = "RDF/XML"
    JSON_LD = "json-ld"


class DatasetType(StrEnum):
    """Class to represent the dataset type."""

    DATA = "data"
    METADATA = "metadata"


def _read_in_asset_file(asset_file_path: Path) -> tuple[dict[str, Any], dict[str, Any]]:
    """Reads in the asset.json file and returns it as a dictionary.

    Args:
        asset_file_path (Path): The path to the asset.json file.
    """
    with open(asset_file_path, "r", encoding="utf-8") as f:
        asset = json.load(f)
        asset_context = asset.get("@context", {})
    return asset, asset_context


def _process_graph(dataset_dir: Path, ttl_file_type: RdfFormat) -> Any:
    for ttl_file in dataset_dir.iterdir():
        if ttl_file.is_file() and ttl_file.suffix == ".ttl":
            graph = Graph(bind_namespaces="none")
            graph.parse(ttl_file, format=ttl_file_type)
            # Here you can process the graph as needed
            # Serialize in JSON-LD format

            context = {prefix: str(ns) for prefix, ns in graph.namespaces() if prefix}
            json_ld_data = graph.serialize(format=RdfFormat.JSON_LD, context=context)
            json_loaded = json.loads(json_ld_data)

            return json_loaded

    raise FileNotFoundError(f"No TTL file found in {dataset_dir}")


def _put_json_ld_into_asset_file(
    json_ld_object: Any,
    asset_file_path: Path,
    output_dir: Path,
    relative_path_to_ttl: Path,
) -> None:
    asset_data, asset_data_context = _read_in_asset_file(asset_file_path)
    # Process the JSON-LD object and update the asset data
    asset_data["properties"] = json_ld_object["@graph"]

    def as_list(ctx: Any) -> list[Any]:
        if ctx is None:
            return []
        if isinstance(ctx, list):
            return cast(list[Any], ctx)
        return [ctx]

    def collapse(items: list[Any]) -> list[Any]:
        out: list[Any] = []
        for item in items:
            if isinstance(item, dict) and out and isinstance(out[-1], dict):
                out[-1] = {**out[-1], **item}
            else:
                out.append(item)
        return out

    # Combined context
    merged_context = collapse(
        as_list(asset_data_context) + as_list(json_ld_object.get("@context"))
    )
    asset_data["@context"] = merged_context
    asset_data["dataAddress"]["edc_rdf:filePath"] = (
        "../UniMaaS/DMS-Participants-per-Pilot/" + str(relative_path_to_ttl)
    )

    with open(
        output_dir / relative_path_to_ttl.name.replace(".ttl", ".json"),
        "w",
        encoding="utf-8",
    ) as f:
        json.dump(asset_data, f, indent=4)


def _find_data_file(dataset_dir: Path, dataset_type: DatasetType) -> Path:
    relative_path = Path(dataset_dir) / dataset_type
    for data_file in relative_path.iterdir():
        if (
            data_file.is_file()
            and data_file.suffix == ".ttl"
            and dataset_type == DatasetType.DATA
        ):
            return data_file
    raise FileNotFoundError(f"No data file found in {dataset_dir}")


def loop_through_pilots_and_participants(
    pilot_dir: Path,
    ttl_file_type: RdfFormat,
    metadata_type: DatasetType,
    dataset_type: DatasetType,
    output_dir: Path,
    asset_template_file: Path,
) -> None:
    """Loops through all the participant folders in a pilot.

    Args:
        pilot_dir (Path): The pilot directory that is used as root.
        ttl_file_type (RdfFormat): The RDF format of the TTL file.
        dataset_type (DatasetType): The type of dataset to process.
    """
    root_dir = Path(pilot_dir)

    for participant_dir in root_dir.iterdir():
        if participant_dir.is_dir():
            for dataset_dir in participant_dir.iterdir():
                if dataset_dir.is_dir() and dataset_dir.name == metadata_type:
                    json_ld_object = _process_graph(dataset_dir, ttl_file_type)
                    actual_data_file_path = _find_data_file(
                        participant_dir, dataset_type
                    )
                    _put_json_ld_into_asset_file(
                        json_ld_object,
                        asset_file_path=Path(asset_template_file),
                        output_dir=output_dir,
                        relative_path_to_ttl=actual_data_file_path,
                    )


if __name__ == "__main__":
    loop_through_pilots_and_participants(
        pilot_dir=Path("./DMS-Participants-per-Pilot/Adient"),
        ttl_file_type=RdfFormat.TTL,
        metadata_type=DatasetType.METADATA,
        dataset_type=DatasetType.DATA,
        output_dir=Path("./metadata-output/adient-output"),
        asset_template_file=Path(
            "./participants-per-pilot-helpers/asset_template.json"
        ),
    )
