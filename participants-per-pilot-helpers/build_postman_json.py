"""Module to generate the JSON files for the postman requests for the different RDF service asset files of the pilot."""

from pathlib import Path
import json


def build_postman_json(
    output_dir_input: str,
    postman_json_template_path: str,
) -> None:
    """Builds the postman JSON files for the different RDF service asset files of the pilot.

    Args:
        output_dir_input (str): The given output directory.
        postman_json_template_path (str): The path to the postman JSON template file.
    """

    # Load the postman JSON template
    with open(postman_json_template_path, "r", encoding="utf-8") as f:
        postman_json_template = json.load(f)

    long_json_file_path = (
        Path(output_dir_input) / "postman" / "postman_all_combined.json"
    )
    long_json_string = ""
    json_code = 431

    # Iterate over all JSON files in the output directory
    for json_file in Path(output_dir_input).glob("*.json"):
        # Create a new postman JSON object based on the template
        new_postman_json = postman_json_template.copy()
        with open(json_file, "r", encoding="utf-8") as f:
            asset_json_content = json.load(f)
        new_postman_json["request"]["body"]["raw"] = json.dumps(
            asset_json_content, indent=4, ensure_ascii=False
        )
        new_postman_json["name"] = new_postman_json["name"].replace(
            "{{CODE}}", str(json_code)
        )
        json_code += 1
        new_postman_json["name"] = new_postman_json["name"].replace(
            "{{ASSET_NAME}}", json_file.stem
        )

        # Save the new postman JSON file
        new_postman_json_path = (
            Path(output_dir_input) / "postman" / f"postman_{json_file.name}"
        )
        with open(new_postman_json_path, "w", encoding="utf-8") as f:
            json.dump(new_postman_json, f, indent=4)

        long_json_string += (
            json.dumps(new_postman_json, indent=4, ensure_ascii=False) + ",\n"
        )

    # Save the long JSON string to a file
    with open(long_json_file_path, "w", encoding="utf-8") as f:
        f.write(long_json_string)


if __name__ == "__main__":
    build_postman_json(
        output_dir_input="./metadata-output/adient-output",
        postman_json_template_path="./participants-per-pilot-helpers/template_request_asset_creation.json",
    )
