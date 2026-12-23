"""Module for building curl requests to send to the QNA provider to build assets."""

from pathlib import Path


def build_curl_request(
    output_dir_input: str,
    curl_request_str_input: str,
) -> None:
    """Builds all the different curl requests for the given output directory.

    Args:
        output_dir_input (str): The given output directory.
        curl_request_str_input (str): The given curl request to fill in.
    """
    for json_file in Path(output_dir_input).glob("*.ttl"):
        new_curl_request_str = curl_request_str_input.replace(
            "{{ASSET_JSON_PATH}}", str(output_dir_input + "/" + json_file.name)
        )
        print(f"curl request for {json_file.name}:\n{new_curl_request_str}\n")


if __name__ == "__main__":
    output_dir = "adient_output"
    password = "password"
    url = "http://localhost:8191/api/management/v3/assets"
    curl_request_str = (
        f"curl -X POST {url} "
        "-H 'Content-Type: application/json' "
        f"-H 'X-Api-Key: {password}' "
        "-d @{{ASSET_JSON_PATH}}"
    )
    build_curl_request(output_dir, curl_request_str)
